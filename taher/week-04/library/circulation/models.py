import datetime

from django.db import models
from django.db.models import F, Q
from django.utils import timezone


def default_due_date():
    return timezone.localdate() + datetime.timedelta(days=14)


class Copy(models.Model):
    # PROTECT: physical copies are removed on purpose, not as a side effect.
    book = models.ForeignKey(
        "catalog.Book", on_delete=models.PROTECT, related_name="copies"
    )
    barcode = models.CharField(max_length=30, unique=True)

    class Meta:
        ordering = ["barcode"]
        verbose_name_plural = "copies"

    def __str__(self):
        return f"{self.barcode} ({self.book.title})"


class Member(models.Model):
    full_name = models.CharField(max_length=200)
    email = models.EmailField(unique=True)
    joined_on = models.DateField(default=timezone.localdate)

    class Meta:
        ordering = ["full_name"]
        indexes = [models.Index(fields=["full_name"])]

    def __str__(self):
        return self.full_name


class Loan(models.Model):
    # PROTECT on both: loan history must never disappear silently.
    copy = models.ForeignKey(Copy, on_delete=models.PROTECT, related_name="loans")
    member = models.ForeignKey(Member, on_delete=models.PROTECT, related_name="loans")
    start_date = models.DateField(default=timezone.localdate)
    due_date = models.DateField(default=default_due_date)
    returned_at = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["-start_date", "-id"]
        indexes = [
            models.Index(fields=["start_date"]),
            models.Index(
                fields=["due_date"],
                condition=Q(returned_at__isnull=True),
                name="loan_open_due_idx",
            ),
        ]
        constraints = [
            # A copy can have only one open loan.
            models.UniqueConstraint(
                fields=["copy"],
                condition=Q(returned_at__isnull=True),
                name="one_open_loan_per_copy",
                violation_error_message="This copy is already on loan.",
            ),
            models.CheckConstraint(
                condition=Q(due_date__gt=F("start_date")), name="loan_due_after_start"
            ),
            models.CheckConstraint(
                condition=Q(returned_at__isnull=True)
                | Q(returned_at__gte=F("start_date")),
                name="loan_returned_after_start",
            ),
        ]

    def __str__(self):
        return f"{self.copy.barcode} → {self.member} ({self.start_date})"

    @property
    def is_overdue(self):
        return self.returned_at is None and self.due_date < timezone.localdate()


class Fine(models.Model):
    # OneToOne: one fine per loan. PROTECT: money records are kept.
    loan = models.OneToOneField(Loan, on_delete=models.PROTECT, related_name="fine")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    is_paid = models.BooleanField(default=False)

    class Meta:
        ordering = ["is_paid", "-id"]
        constraints = [
            models.CheckConstraint(condition=Q(amount__gt=0), name="fine_positive")
        ]

    def __str__(self):
        return f"{self.amount} ({'paid' if self.is_paid else 'unpaid'})"
