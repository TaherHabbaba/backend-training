"""Ten reports from week 3 (sql/03_queries.sql), written with the Django ORM.

Each function returns a queryset (or a value). Nothing runs until it is used.
"""

import datetime

from django.db.models import (
    Avg,
    Count,
    DateField,
    DecimalField,
    DurationField,
    Exists,
    ExpressionWrapper,
    F,
    OuterRef,
    Q,
    Subquery,
    Sum,
    Value,
    Window,
)
from django.db.models.functions import Coalesce, Rank, TruncMonth
from django.utils import timezone

from catalog.models import Book, Category

from .models import Copy, Fine, Loan, Member


def books_with_authors():
    """1. Which books are there, and who wrote each one?"""
    return Book.objects.prefetch_related("authors").order_by("title")


def books_without_available_copy():
    """2. Which books have no available copy right now?"""
    open_loan = Loan.objects.filter(copy=OuterRef("pk"), returned_at__isnull=True)
    free_copy = Copy.objects.filter(book=OuterRef("pk")).exclude(Exists(open_loan))
    return Book.objects.filter(~Exists(free_copy)).order_by("title")


def members_who_never_borrowed():
    """3. Which members never borrowed a book?"""
    any_loan = Loan.objects.filter(member=OuterRef("pk"))
    return Member.objects.filter(~Exists(any_loan)).order_by("id")


def loans_per_category():
    """4. How many loans does each category have, busiest first?"""
    return Category.objects.annotate(
        loan_count=Count("books__copies__loans")
    ).order_by("-loan_count", "name")


def busy_categories():
    """5. Which categories have more than 5 loans? (filter after annotate = HAVING)"""
    return loans_per_category().filter(loan_count__gt=5)


def top_books_last_30_days():
    """6. Which 3 books were borrowed most in the last 30 days?"""
    since = timezone.localdate() - datetime.timedelta(days=30)
    return (
        Book.objects.annotate(
            loan_count=Count(
                "copies__loans", filter=Q(copies__loans__start_date__gte=since)
            )
        )
        .filter(loan_count__gt=0)
        .order_by("-loan_count", "title")[:3]
    )


def overdue_loans():
    """7. Which loans are overdue now, and by how much?"""
    today = timezone.localdate()
    return (
        Loan.objects.filter(returned_at__isnull=True, due_date__lt=today)
        .annotate(
            late_by=ExpressionWrapper(
                Value(today, output_field=DateField()) - F("due_date"),
                output_field=DurationField(),
            )
        )
        .select_related("member", "copy__book")
        .order_by("due_date")
    )


def members_with_fines_above_average():
    """8. Total fines per member, only those above the average member total."""
    totals = Member.objects.annotate(total=Sum("loans__fine__amount")).filter(
        total__isnull=False
    )
    average = totals.aggregate(average=Avg("total"))["average"] or 0
    return totals.filter(total__gt=average).order_by("-total")


def members_ranked_by_loans():
    """9. How do members rank by number of loans? (window function)"""
    return (
        Member.objects.annotate(loan_count=Count("loans"))
        .annotate(
            position=Window(expression=Rank(), order_by=F("loan_count").desc())
        )
        .order_by("position", "full_name")
    )


def monthly_report():
    """10. Per month: loans, returns on time and late returns. Only .values()."""
    return (
        Loan.objects.annotate(month=TruncMonth("start_date"))
        .values("month")
        .annotate(
            loans=Count("id"),
            on_time=Count("id", filter=Q(returned_at__lte=F("due_date"))),
            late=Count("id", filter=Q(returned_at__gt=F("due_date"))),
        )
        .order_by("month")
    )


def unpaid_per_member():
    """Extra. Unpaid fines per member, 0 when there are none (Subquery, Coalesce)."""
    unpaid = (
        Fine.objects.filter(loan__member=OuterRef("pk"), is_paid=False)
        .values("loan__member")
        .annotate(total=Sum("amount"))
        .values("total")
    )
    money = DecimalField(max_digits=12, decimal_places=2)
    return Member.objects.annotate(
        unpaid=Coalesce(Subquery(unpaid), Value(0), output_field=money)
    ).order_by("-unpaid", "full_name")
