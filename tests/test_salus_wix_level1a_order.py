"""The Wix purchase event alone must never grant secure file-transfer access."""

import copy

import pytest

from salus_wix_level1a_order import (LEVEL1A_WIX_PLAN_ID,
                                     WixOrderVerificationError,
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

