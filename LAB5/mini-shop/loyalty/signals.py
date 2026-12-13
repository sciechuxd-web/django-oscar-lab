from decimal import Decimal

from django.conf import settings
from django.db import transaction
from django.db.models import F
from django.dispatch import receiver
from oscar.apps.order.signals import order_placed

from .models import LoyaltyAccount, LoyaltyTransaction


@receiver(order_placed, dispatch_uid="loyalty.award_points_after_order")
def award_points_after_order(sender, order, **kwargs):
    if not order.user_id:
        return
    point_value = Decimal(str(settings.LOYALTY_POINT_VALUE))
    points = int((order.total_incl_tax or Decimal("0.00")) // point_value)
    if points <= 0:
        return

    with transaction.atomic():
        account, _ = LoyaltyAccount.objects.get_or_create(user_id=order.user_id)
        tx, created = LoyaltyTransaction.objects.get_or_create(
            order_number=str(order.number),
            defaults={"account": account, "points": points},
        )
        if created:
            LoyaltyAccount.objects.filter(pk=account.pk).update(points=F("points") + points)
