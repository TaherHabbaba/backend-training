"""Fill an empty library with test data.  Run: DB_ROLE=owner manage.py seed_library"""

import datetime
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from catalog.models import Author, Book, Category
from circulation.models import Copy, Fine, Loan, Member

CATEGORIES = ["Programming", "Databases", "Networks", "Literature", "History"]
TITLES = [
    "Python Basics", "Clean Functions", "Testing in Practice", "Web Services",
    "SQL Step by Step", "Indexes Explained", "Safe Transactions", "Data Modelling",
    "TCP and IP", "Routing Guide", "Home Networks", "Network Security",
    "The Old City", "Winter Letters", "A Quiet River", "Short Stories",
    "Ancient Trade", "Maps and Empires", "Cities of the East", "Oral History",
]
AUTHORS = [
    "Layla Haddad", "Omar Saleh", "Nour Aziz", "Sami Khoury",
    "Rana Darwish", "Yazan Mansour", "Hiba Najjar", "Fadi Issa",
]
OPEN_COPIES = [0, 20, 10, 11, 12, 1, 2, 3, 24, 13]
FINE_PER_DAY = Decimal("500.00")


class Command(BaseCommand):
    help = "Add 20 books, 10 members and 30 loans to an empty library."

    @transaction.atomic
    def handle(self, *args, **options):
        if Book.objects.exists():
            raise CommandError("The library already has books; nothing was changed.")

        today = timezone.localdate()
        day = datetime.timedelta
        categories = Category.objects.bulk_create(
            [Category(name=name) for name in CATEGORIES]
        )
        authors = Author.objects.bulk_create([Author(full_name=a) for a in AUTHORS])
        books = Book.objects.bulk_create(
            Book(
                title=title,
                isbn=str(9780000000001 + i),
                category=categories[i // 4],
                published_year=2001 + i,
            )
            for i, title in enumerate(TITLES)
        )
        links = [
            Book.authors.through(book=book, author=authors[i % 8])
            for i, book in enumerate(books)
        ]
        links += [
            Book.authors.through(book=book, author=authors[(i + 1) % 8])
            for i, book in enumerate(books)
            if i % 5 == 4
        ]
        Book.authors.through.objects.bulk_create(links)

        copies = [Copy(book=b, barcode=f"C1-{i + 1}") for i, b in enumerate(books)]
        copies += [
            Copy(book=b, barcode=f"C2-{i + 1}") for i, b in enumerate(books[:10])
        ]
        copies = Copy.objects.bulk_create(copies)
        members = Member.objects.bulk_create(
            Member(full_name=f"Member {n}", email=f"member{n}@example.com")
            for n in range(1, 11)
        )

        loans = []
        for n in range(1, 21):  # finished loans
            start = today - day(days=90 - n * 3)
            loans.append(
                Loan(
                    copy=copies[n % 12],
                    member=members[n % 8],
                    start_date=start,
                    due_date=start + day(days=14),
                    returned_at=start + day(days=7 + n % 14),
                )
            )
        for n, index in enumerate(OPEN_COPIES, start=1):  # open loans
            start = today - day(days=n * 3)
            loans.append(
                Loan(
                    copy=copies[index],
                    member=members[n % 8],
                    start_date=start,
                    due_date=start + day(days=14),
                )
            )
        loans = Loan.objects.bulk_create(loans)

        Fine.objects.bulk_create(
            Fine(
                loan=loan,
                amount=(loan.returned_at - loan.due_date).days * FINE_PER_DAY,
                is_paid=i % 2 == 0,
            )
            for i, loan in enumerate(loans)
            if loan.returned_at and loan.returned_at > loan.due_date
        )
        self.stdout.write(self.style.SUCCESS("Library filled with test data."))
