from django.contrib import admin

from .models import LoyaltyAccount, LoyaltyTransaction


@admin.register(LoyaltyAccount)
class LoyaltyAccountAdmin(admin.ModelAdmin):
    list_display = ("user", "points")
    readonly_fields = ("points",)


@admin.register(LoyaltyTransaction)
class LoyaltyTransactionAdmin(admin.ModelAdmin):
    list_display = ("order_number", "account", "points", "created_at")
    readonly_fields = ("account", "order_number", "points", "created_at")

    def has_add_permission(self, request):
        return False
