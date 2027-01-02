from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models
from django.db.models import Q


class Author(models.Model):
    full_name = models.CharField(max_length=200)

    class Meta:
        ordering = ["full_name"]
        indexes = [models.Index(fields=["full_name"])]

    def __str__(self):
        return self.full_name


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class Book(models.Model):
    title = models.CharField(max_length=200)
    isbn = models.CharField(
        max_length=13,
        unique=True,
        validators=[RegexValidator(r"^[0-9]{13}$", "ISBN must be 13 digits.")],
    )
    # PROTECT: a category that still has books cannot be deleted.
    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="books"
    )
    authors = models.ManyToManyField(Author, related_name="books")
    published_year = models.PositiveIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1450), MaxValueValidator(2100)],
    )

    class Meta:
        ordering = ["title"]
        indexes = [models.Index(fields=["title"])]
        constraints = [
            models.CheckConstraint(
                condition=Q(isbn__regex=r"^[0-9]{13}$"), name="book_isbn_13_digits"
            ),
            models.CheckConstraint(
                condition=Q(published_year__isnull=True)
                | Q(published_year__range=(1450, 2100)),
                name="book_year_sensible",
            ),
        ]

    def __str__(self):
        return self.title
