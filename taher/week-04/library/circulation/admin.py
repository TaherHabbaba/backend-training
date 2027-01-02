from django.contrib import admin
from django.utils import timezone

from .models import Copy, Fine, Loan, Member


@admin.register(Copy)
class CopyAdmin(admin.ModelAdmin):
    list_display = ["barcode", "book"]
    search_fields = ["barcode", "book__title"]
    ordering = ["barcode"]
    autocomplete_fields = ["book"]
    list_select_related = ["book"]


@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ["full_name", "email", "joined_on"]
    list_filter = ["joined_on"]
    search_fields = ["full_name", "email"]
    ordering = ["full_name"]


@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = [
        "copy",
        "member",
        "start_date",
        "due_date",
        "returned_at",
        "overdue",
    ]
    list_filter = ["returned_at", "start_date", "due_date"]
    search_fields = ["copy__barcode", "copy__book__title", "member__full_name"]
    ordering = ["-start_date", "-id"]
    autocomplete_fields = ["copy", "member"]
    readonly_fields = ["overdue"]
    list_select_related = ["copy__book", "member"]
    actions = ["mark_returned"]

    @admin.display(boolean=True, description="متأخرة؟")
    def overdue(self, loan):
        return bool(loan.pk) and loan.is_overdue

    @admin.action(description="تسجيل إرجاع", permissions=["change"])
    def mark_returned(self, request, queryset):
        count = queryset.filter(returned_at__isnull=True).update(
            returned_at=timezone.localdate()
        )
        self.message_user(request, f"تم تسجيل إرجاع {count} إعارة.")


@admin.register(Fine)
class FineAdmin(admin.ModelAdmin):
    list_display = ["loan", "amount", "is_paid"]
    list_filter = ["is_paid"]
    search_fields = ["loan__member__full_name", "loan__copy__barcode"]
    ordering = ["is_paid", "-id"]
    autocomplete_fields = ["loan"]
    list_select_related = ["loan__copy", "loan__member"]
