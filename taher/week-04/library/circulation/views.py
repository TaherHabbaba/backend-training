from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render

from .models import Loan


def _page(request, loans, title):
    return render(request, "circulation/loans.html", {"loans": loans, "title": title})


# Staff only: the page shows members' names.
@staff_member_required
def loans_naive(request):
    """First version: every loan asks the database again (the N+1 problem)."""
    return _page(request, Loan.objects.all(), "Loans (naive)")


@staff_member_required
def loans_optimised(request):
    """select_related joins one-to-one links; prefetch_related loads authors once."""
    loans = Loan.objects.select_related("member", "copy__book").prefetch_related(
        "copy__book__authors"
    )
    return _page(request, loans, "Loans (optimised)")
