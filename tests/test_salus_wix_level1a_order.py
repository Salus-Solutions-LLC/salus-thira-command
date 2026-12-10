"""The Wix purchase event alone must never grant secure file-transfer access."""

import copy

import httpx
import pytest

from salus_wix_level1a_order import (LEVEL1A_WIX_PLAN_ID,
                                     WixOrderVerificationError,
                                     read_wix_level1a_paid_order,
                                     verify_wix_level1a_paid_order)


def paid_order():
    return {
        'id': 'order-1',
        'planId': LEVEL1A_WIX_PLAN_ID,
        'buyer': {'memberId': 'member-1'},
        'wixPayOrderId': 'payment-1',
        'type': 'ONLINE',
        'status': 'ACTIVE',
        'lastPaymentStatus': 'PAID',
        'priceDetails': {
            'currency': 'USD', 'planPrice': '1495.00', 'total': '1495.00'
        },
    }


def test_exact_online_paid_order_is_bound_to_buyer():
    proof = verify_wix_level1a_paid_order(paid_order(), order_id='order-1',
                                          member_id='member-1')
    assert proof.payment_order_id == 'payment-1'
    assert str(proof.amount) == '1495.00'


@pytest.mark.parametrize('change', [
    {'type': 'OFFLINE'}, {'status': 'DRAFT'},
    {'lastPaymentStatus': 'REFUNDED'}, {'planId': 'other'},
    {'wixPayOrderId': ''}, {'freeTrialDays': 7},
])
def test_wrong_or_unpaid_order_is_rejected(change):
    order = paid_order()
    order.update(change)
    with pytest.raises(WixOrderVerificationError):
        verify_wix_level1a_paid_order(order, order_id='order-1',
                                      member_id='member-1')


@pytest.mark.parametrize('field,value', [
    ('total', '0.00'), ('planPrice', '1500.00'),
    ('currency', 'EUR'), ('discount', '1.00'), ('coupon', {'code': 'FREE'}),
])
def test_wrong_price_or_currency_is_rejected(field, value):
    order = paid_order()
    order['priceDetails'][field] = value
    with pytest.raises(WixOrderVerificationError):
        verify_wix_level1a_paid_order(order, order_id='order-1',
                                      member_id='member-1')


def test_order_and_buyer_binding_are_required():
    order = paid_order()
    for requested_order, requested_member in [('other', 'member-1'),
                                              ('order-1', 'other')]:
        with pytest.raises(WixOrderVerificationError):
            verify_wix_level1a_paid_order(copy.deepcopy(order),
                                          order_id=requested_order,
                                          member_id=requested_member)


def test_authenticated_readback_uses_pinned_site_and_order():
    order_id = '3f2a1b4c-5d6e-4f70-8a9b-0c1d2e3f4a5b'
    order = paid_order()
    order['id'] = order_id

    def respond(request):
        assert str(request.url) == f'https://www.wixapis.com/pricing-plans/v2/orders/{order_id}'
        assert request.headers['wix-site-id'] == '7cbbad7e-e0ae-43e1-8266-0140cff3e74e'
        assert request.headers['authorization'] == 'protected-key'
        return httpx.Response(200, json={'order': order})

    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        proof = read_wix_level1a_paid_order(order_id=order_id,
                                            member_id='member-1',
                                            api_key='protected-key',
                                            client=client)
    assert proof.order_id == order_id


def test_wix_readback_rejects_failed_lookup_and_unpaid_payload():
    order_id = '3f2a1b4c-5d6e-4f70-8a9b-0c1d2e3f4a5b'
    for response in [httpx.Response(403),
                     httpx.Response(200, json={'order': None}),
                     httpx.Response(200, json={'order': {**paid_order(),
                                                        'id': order_id,
                                                        'lastPaymentStatus': 'UNPAID'}})]:
        with httpx.Client(transport=httpx.MockTransport(lambda request: response)) as client:
            with pytest.raises(WixOrderVerificationError):
                read_wix_level1a_paid_order(order_id=order_id,
                                            member_id='member-1',
                                            api_key='protected-key',
                                            client=client)

