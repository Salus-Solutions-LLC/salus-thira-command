"""The Wix purchase event alone must never grant secure file-transfer access."""

import copy

import httpx
import pytest

from salus_wix_level1a_order import (LEVEL1A_WIX_PLAN_ID,
                                     WixOrderVerificationError,
                                     read_wix_member_binding,
                                     read_wix_level1a_paid_order,
                                     verify_wix_member_binding,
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
        'planPrice': '1495.00',
        'pricing': {
            'singlePaymentForDuration': {'count': 1, 'unit': 'MONTH'},
            'prices': [{
                'duration': {'cycleFrom': 1, 'numberOfCycles': 1},
                'price': {'currency': 'USD', 'subtotal': '1495.00',
                          'total': '1495.00'},
            }],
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
    ('total', '0.00'), ('subtotal', '1500.00'),
    ('currency', 'EUR'), ('discount', '1.00'), ('coupon', {'code': 'FREE'}),
    ('proration', '1.00'),
])
def test_wrong_price_or_currency_is_rejected(field, value):
    order = paid_order()
    order['pricing']['prices'][0]['price'][field] = value
    with pytest.raises(WixOrderVerificationError):
        verify_wix_level1a_paid_order(order, order_id='order-1',
                                      member_id='member-1')


def test_deprecated_price_details_cannot_replace_current_price():
    order = paid_order()
    order['priceDetails'] = {'currency': 'USD', 'total': '1495.00'}
    del order['pricing']
    with pytest.raises(WixOrderVerificationError):
        verify_wix_level1a_paid_order(order, order_id='order-1',
                                      member_id='member-1')


@pytest.mark.parametrize('mutation', ['subscription', 'extra_price', 'extra_cycle',
                                     'wrong_plan_price'])
def test_one_payment_and_exact_plan_price_are_required(mutation):
    order = paid_order()
    if mutation == 'subscription':
        order['pricing']['subscription'] = {'cycleCount': 2}
    elif mutation == 'extra_price':
        order['pricing']['prices'].append(copy.deepcopy(order['pricing']['prices'][0]))
    elif mutation == 'extra_cycle':
        order['pricing']['prices'][0]['duration']['numberOfCycles'] = 2
    else:
        order['planPrice'] = '1500.00'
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


def test_approved_verified_wix_member_matches_separate_sign_in():
    member_id = '2e61d6fa-2e39-4523-88e5-b97a46e850ac'
    member = {'id': member_id, 'status': 'APPROVED',
              'loginEmailVerified': True,
              'loginEmail': ' Buyer@Example.com '}
    assert verify_wix_member_binding(member, member_id=member_id,
                                     signed_in_email='buyer@example.com') == 'buyer@example.com'


@pytest.mark.parametrize('change', [
    {'status': 'BLOCKED'}, {'status': 'PENDING'},
    {'loginEmailVerified': False}, {'loginEmail': ''},
    {'id': 'another-member'},
])
def test_wix_member_mismatch_is_rejected(change):
    member_id = '2e61d6fa-2e39-4523-88e5-b97a46e850ac'
    member = {'id': member_id, 'status': 'APPROVED',
              'loginEmailVerified': True,
              'loginEmail': 'buyer@example.com'}
    member.update(change)
    with pytest.raises(WixOrderVerificationError):
        verify_wix_member_binding(member, member_id=member_id,
                                  signed_in_email='buyer@example.com')


def test_wix_member_readback_uses_pinned_site_and_email():
    member_id = '2e61d6fa-2e39-4523-88e5-b97a46e850ac'

    def respond(request):
        assert request.method == 'GET'
        assert str(request.url) == (
            f'https://www.wixapis.com/members/v1/members/{member_id}?fieldsets=FULL')
        assert request.headers['wix-site-id'] == '7cbbad7e-e0ae-43e1-8266-0140cff3e74e'
        assert request.headers['authorization'] == 'protected-key'
        return httpx.Response(200, json={'member': {
            'id': member_id, 'status': 'APPROVED',
            'loginEmailVerified': True, 'loginEmail': 'buyer@example.com'}})

    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        assert read_wix_member_binding(member_id=member_id,
                                       signed_in_email='Buyer@Example.com',
                                       api_key='protected-key',
                                       client=client) == 'buyer@example.com'



@pytest.mark.parametrize('profile', [
    {'status': 'UNKNOWN'},
    {'status': 'APPROVED', 'loginEmail': 'buyer@example.com'},
    {'status': 'APPROVED', 'loginEmail': 'buyer@example.com', 'loginEmailVerified': False},
    {'status': 'APPROVED', 'loginEmail': 'different@example.com', 'loginEmailVerified': True},
])
def test_member_readback_never_falls_back_to_contact_email(profile):
    member_id = '2e61d6fa-2e39-4523-88e5-b97a46e850ac'
    requests = []

    def respond(request):
        requests.append(request.url.path)
        member = {'id': member_id, 'contact': {'emails': ['buyer@example.com']}, **profile}
        return httpx.Response(200, json={'member': member})

    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        with pytest.raises(WixOrderVerificationError) as failure:
            read_wix_member_binding(member_id=member_id, signed_in_email='buyer@example.com',
                                    api_key='protected-key', client=client)
    assert requests == [f'/members/v1/members/{member_id}']
    assert str(failure.value) == 'The verified buyer sign-in does not match Wix.'


def test_wix_default_member_fields_lack_login_proof():
    member_id = '2e61d6fa-2e39-4523-88e5-b97a46e850ac'

    def respond(request):
        member = {'id': member_id, 'status': 'UNKNOWN'}
        if request.url.params.get_list('fieldsets') == ['FULL']:
            member.update(status='APPROVED', loginEmailVerified=True,
                          loginEmail='buyer@example.com')
        return httpx.Response(200, json={'member': member})

    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        assert read_wix_member_binding(member_id=member_id, signed_in_email='buyer@example.com',
                                       api_key='protected-key', client=client) == 'buyer@example.com'


@pytest.mark.parametrize('subtotal,total,tax,accept', [
    ('1495.00', '1599.65', {'amount': '104.65', 'includedInPrice': False}, False),
    ('1400.00', '1495.00', {'amount': '95.00', 'includedInPrice': True}, False),
    ('1495.00', '1495.00', {'amount': '0.00'}, True),
    ('1495.00', '1496.00', None, False),
    ('1495.00', '1496.00', {'amount': '1.00'}, False),
    ('1495.00', '1496.00', {'amount': '1.00', 'includedInPrice': True}, False),
    ('1495.00', '1496.00', {'amount': '1.01', 'includedInPrice': False}, False),
    ('1495.00', '1494.00', {'amount': '-1.00', 'includedInPrice': False}, False),
    ('1495.00', '1495.00', {'amount': '1.00', 'includedInPrice': False}, False),
    ('1495.00', '1495.00', {'amount': '0.001', 'includedInPrice': False}, False),
    ('1495.00', '1495.00', {'amount': 'NaN'}, False),
])
def test_hold_wix_tax_discrepancies(subtotal, total, tax, accept):
    order = paid_order()
    order['pricing']['singlePaymentForDuration']['unit'] = 'YEAR'
    price = order['pricing']['prices'][0]['price']
    price.update(subtotal=subtotal, total=total, tax=tax)
    def verify():
        return verify_wix_level1a_paid_order(order, order_id='order-1',
                                             member_id='member-1')
    if accept:
        assert str(verify().amount) == total
    else:
        with pytest.raises(WixOrderVerificationError):
            verify()
