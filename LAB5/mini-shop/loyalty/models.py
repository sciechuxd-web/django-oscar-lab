from django.conf import settings
from django.db import models


class LoyaltyAccount(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="loyalty_account",
    )
    points = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.user}: {self.points} pkt"


class LoyaltyTransaction(models.Model):
    account = models.ForeignKey(
        LoyaltyAccount, on_delete=models.CASCADE, related_name="transactions"
    )
    order_number = models.CharField(max_length=64, unique=True)
    points = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-pk"]

    def __str__(self):
        return f"{self.order_number}: +{self.points} pkt"
