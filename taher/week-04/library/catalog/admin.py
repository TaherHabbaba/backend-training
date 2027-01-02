from django.contrib import admin

from circulation.models import Copy

from .models import Author, Book, Category


class CopyInline(admin.TabularInline):
    """The copies of a book, edited on the book's own page."""

    model = Copy
    extra = 1


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ["full_name"]
    search_fields = ["full_name"]
    ordering = ["full_name"]


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name"]
    search_fields = ["name"]
    ordering = ["name"]


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ["title", "isbn", "category", "published_year", "available"]
    list_filter = ["category"]
    search_fields = ["title", "isbn", "authors__full_name"]
    ordering = ["title"]
    autocomplete_fields = ["category", "authors"]
    readonly_fields = ["available"]
    inlines = [CopyInline]
    list_select_related = ["category"]

    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related("copies__loans")

    @admin.display(description="النسخ المتاحة")
    def available(self, book):
        return sum(
            1
            for copy in book.copies.all()
            if all(loan.returned_at for loan in copy.loans.all())
        )
