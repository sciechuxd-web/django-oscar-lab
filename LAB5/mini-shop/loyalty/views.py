from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .models import LoyaltyAccount


@login_required(login_url="customer:login")
def account(request):
    loyalty, _ = LoyaltyAccount.objects.get_or_create(user=request.user)
    return render(request, "loyalty/account.html", {
        "loyalty": loyalty,
        "point_value": settings.LOYALTY_POINT_VALUE,
    })
