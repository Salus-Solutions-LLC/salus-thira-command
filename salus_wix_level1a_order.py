"""Fail-closed validation of an authenticated Wix Level 1A plan-order readback.

This module does not fetch Wix data or create an entitlement. Callers must use
the authenticated Wix Orders API, then bind the returned proof to a purchaser
and intake before issuing a secure file-transfer invitation.
"""

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import re

import httpx


LEVEL1A_WIX_PLAN_ID = '4553d0b0-1e87-43dd-95b5-b02bbe079e94'
LEVEL1A_WIX_PRICE = Decimal('1495.00')
LEVEL1A_WIX_SITE_ID = '7cbbad7e-e0ae-43e1-8266-0140cff3e74e'
_ORDER_ID = re.compile(r'[0-9a-fA-F-]{36}\Z')


class WixOrderVerificationError(ValueError):
    pass


@dataclass(frozen=True)
class WixPaidOrderProof:
    order_id: str
    member_id: str
    payment_order_id: str
    plan_id: str
    amount: Decimal
    currency: str


def _money(value):
    if isinstance(value, bool) or value is None:
        raise WixOrderVerificationError('The Wix order price is incomplete.')
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise WixOrderVerificationError('The Wix order price is invalid.') from exc
    if not result.is_finite() or result.as_tuple().exponent < -2:
        raise WixOrderVerificationError('The Wix order price is invalid.')
    return result


def verify_wix_level1a_paid_order(order: dict, *, order_id: str,
                                  member_id: str) -> WixPaidOrderProof:
    """Accept only a current online, fully paid exact-plan, exact-price order.

    Do not use a webhook payload alone: Wix purchase events also include free
    and offline orders. Re-read the order at the Orders API immediately before
    granting buyer file-transfer access and again after a payment-state change.
    """
    if not isinstance(order, dict) or not isinstance(order_id, str) or not order_id:
        raise WixOrderVerificationError('The Wix order is missing.')
    if not isinstance(member_id, str) or not member_id:
        raise WixOrderVerificationError('The Wix buyer identity is missing.')
    buyer = order.get('buyer')
    pricing = order.get('pricing')
    if not isinstance(buyer, dict) or not isinstance(pricing, dict):
        raise WixOrderVerificationError('The Wix buyer or payment detail is missing.')
    if (order.get('id') != order_id or
            buyer.get('memberId') != member_id or
            order.get('planId') != LEVEL1A_WIX_PLAN_ID or
            order.get('type') != 'ONLINE' or
            order.get('status') != 'ACTIVE' or
            order.get('lastPaymentStatus') != 'PAID'):
        raise WixOrderVerificationError('The Wix order is not the current paid buyer order.')
    payment_order_id = order.get('wixPayOrderId')
    if not isinstance(payment_order_id, str) or not payment_order_id:
        raise WixOrderVerificationError('The Wix payment order is missing.')
    prices = pricing.get('prices')
    if (not isinstance(prices, list) or len(prices) != 1 or
            not isinstance(prices[0], dict) or
            not isinstance(prices[0].get('price'), dict)):
        raise WixOrderVerificationError('The Wix one-payment price is missing.')
    if pricing.get('subscription') or not (
            pricing.get('singlePaymentForDuration') or
            pricing.get('singlePaymentUnlimited') is True):
        raise WixOrderVerificationError('The Wix order is not a single payment.')
    duration = prices[0].get('duration')
    if not isinstance(duration, dict) or duration.get('cycleFrom') != 1 or duration.get('numberOfCycles') != 1:
        raise WixOrderVerificationError('The Wix order has an unexpected payment cycle.')
    price = prices[0]['price']
    if price.get('currency') != 'USD':
        raise WixOrderVerificationError('The Wix order currency differs from the offer.')
    if (order.get('freeTrialDays') not in (None, 0) or
            price.get('coupon') or
            _money(price.get('discount', '0')) != 0 or
            _money(price.get('proration', '0')) != 0):
        raise WixOrderVerificationError('The Wix order uses an unapproved trial or discount.')
    tax = price.get('tax')
    if tax is not None and (not isinstance(tax, dict) or
                            _money(tax.get('amount')) != 0):
        raise WixOrderVerificationError(
            'Hold this order for Salus tax review. Do not request another payment.')
    amount = _money(price.get('total'))
    if (amount != LEVEL1A_WIX_PRICE or
            _money(price.get('subtotal')) != LEVEL1A_WIX_PRICE or
            _money(order.get('planPrice')) != LEVEL1A_WIX_PRICE):
        raise WixOrderVerificationError('The paid amount differs from the current offer.')
    return WixPaidOrderProof(order_id, member_id, payment_order_id,
                             LEVEL1A_WIX_PLAN_ID, amount, 'USD')


def read_wix_level1a_paid_order(*, order_id: str, member_id: str,
                                api_key: str, client=None) -> WixPaidOrderProof:
    """Re-read the current Wix order through the authenticated site Orders API.

    The API key belongs in the protected secret store. Never accept an order
    URL from a buyer, and never use a cached webhook payload as payment proof.
    """
    if not isinstance(order_id, str) or not _ORDER_ID.fullmatch(order_id):
        raise WixOrderVerificationError('The Wix order reference is invalid.')
    if not isinstance(api_key, str) or not api_key.strip():
        raise WixOrderVerificationError('Wix order verification is unavailable.')
    url = f'https://www.wixapis.com/pricing-plans/v2/orders/{order_id}'
    headers = {
        'Authorization': api_key,
        'wix-site-id': LEVEL1A_WIX_SITE_ID,
    }
    try:
        if client is None:
            with httpx.Client(timeout=8, follow_redirects=False) as caller:
                response = caller.get(url, headers=headers)
        else:
            response = client.get(url, headers=headers)
    except httpx.HTTPError as exc:
        raise WixOrderVerificationError('The current Wix order could not be verified.') from exc
    if response.status_code != 200:
        raise WixOrderVerificationError('The current Wix order could not be verified.')
    try:
        payload = response.json()
    except ValueError as exc:
        raise WixOrderVerificationError('The Wix order response is invalid.') from exc
    if not isinstance(payload, dict):
        raise WixOrderVerificationError('The Wix order response is invalid.')
    return verify_wix_level1a_paid_order(payload.get('order'),
                                          order_id=order_id,
                                          member_id=member_id)


def verify_wix_member_binding(member: dict, *, member_id: str,
                              signed_in_email: str) -> str:
    """Bind an approved Wix buyer to the separate verified sign-in email."""
    if not isinstance(member, dict) or member.get('id') != member_id:
        raise WixOrderVerificationError('The Wix buyer identity could not be verified.')
    email = member.get('loginEmail')
    if (member.get('status') != 'APPROVED' or
            member.get('loginEmailVerified') is not True or
            not isinstance(email, str) or not email.strip() or
            not isinstance(signed_in_email, str) or
            email.strip().casefold() != signed_in_email.strip().casefold()):
        raise WixOrderVerificationError('The verified buyer sign-in does not match Wix.')
    return email.strip().casefold()


def read_wix_member_binding(*, member_id: str, signed_in_email: str,
                            api_key: str, client=None) -> str:
    """Read the exact Wix member; contact email cannot replace login email."""
    if not isinstance(member_id, str) or not _ORDER_ID.fullmatch(member_id):
        raise WixOrderVerificationError('The Wix buyer reference is invalid.')
    if not isinstance(api_key, str) or not api_key.strip():
        raise WixOrderVerificationError('Wix buyer verification is unavailable.')
    # PUBLIC returns UNKNOWN status. Only FULL documents the verification flag.
    # Use the verified login email only. Do not store or log the returned profile.
    url = f'https://www.wixapis.com/members/v1/members/{member_id}?fieldsets=FULL'
    headers = {
        'Authorization': api_key,
        'wix-site-id': LEVEL1A_WIX_SITE_ID,
    }
    try:
        if client is None:
            with httpx.Client(timeout=8, follow_redirects=False) as caller:
                response = caller.get(url, headers=headers)
        else:
            response = client.get(url, headers=headers)
    except httpx.HTTPError as exc:
        raise WixOrderVerificationError('The Wix buyer could not be verified.') from exc
    if response.status_code != 200:
        raise WixOrderVerificationError('The Wix buyer could not be verified.')
    try:
        payload = response.json()
    except ValueError as exc:
        raise WixOrderVerificationError('The Wix buyer response is invalid.') from exc
    if not isinstance(payload, dict):
        raise WixOrderVerificationError('The Wix buyer response is invalid.')
    return verify_wix_member_binding(payload.get('member'),
                                     member_id=member_id,
                                     signed_in_email=signed_in_email)

