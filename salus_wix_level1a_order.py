"""Fail-closed validation of an authenticated Wix Level 1A plan-order readback.

This module does not fetch Wix data or create an entitlement. Callers must use
the authenticated Wix Orders API, then bind the returned proof to a purchaser
and intake before issuing a secure file-transfer invitation.
"""

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation


LEVEL1A_WIX_PLAN_ID = '4553d0b0-1e87-43dd-95b5-b02bbe079e94'
LEVEL1A_WIX_PRICE = Decimal('1495.00')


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
    price = order.get('priceDetails')
    if not isinstance(buyer, dict) or not isinstance(price, dict):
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
    if price.get('currency') != 'USD':
        raise WixOrderVerificationError('The Wix order currency differs from the offer.')
    if (order.get('freeTrialDays') not in (None, 0) or
            price.get('freeTrialDays') not in (None, 0) or
            price.get('coupon') or _money(price.get('discount', '0')) != 0):
        raise WixOrderVerificationError('The Wix order uses an unapproved trial or discount.')
    amount = _money(price.get('total'))
    if amount != LEVEL1A_WIX_PRICE or _money(price.get('planPrice')) != LEVEL1A_WIX_PRICE:
        raise WixOrderVerificationError('The paid amount differs from the current offer.')
    return WixPaidOrderProof(order_id, member_id, payment_order_id,
                             LEVEL1A_WIX_PLAN_ID, amount, 'USD')

