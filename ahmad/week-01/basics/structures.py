from collections import Counter, defaultdict


def sort_donations_by_amount(donations: list[tuple[str, float]]) -> list[tuple[str, float]]:
    """ترتيب التبرعات تنازلياً حسب القيمة ثم تصاعدياً حسب الاسم."""
    return sorted(donations, key=lambda item: (-item[1], item[0]))


def top_categories(categories: list[str], n: int = 2) -> list[tuple[str, int]]:
    """أكثر الفئات تكراراً باستخدام Counter."""
    return Counter(categories).most_common(n)


def group_donors_by_city(records: list[tuple[str, str]]) -> dict[str, list[str]]:
    """تجميع أسماء المتبرعين حسب المدينة باستخدام defaultdict."""
    grouped: defaultdict[str, list[str]] = defaultdict(list)
    for city, donor in records:
        grouped[city].append(donor)
    return dict(grouped)


def unique_high_value_tags(amounts: list[int], tags: list[str], threshold: int) -> set[str]:
    """استخراج وسوم فريدة عبر comprehension مع دمج القوائم."""
    return {tag.strip().lower() for amount, tag in zip(amounts, tags) if amount >= threshold}


if __name__ == "__main__":
    sorted_d = sort_donations_by_amount([("sara", 50.0), ("ali", 100.0), ("omar", 100.0)])
    assert sorted_d == [("ali", 100.0), ("omar", 100.0), ("sara", 50.0)]

    assert top_categories(["food", "health", "food", "edu", "food", "health"], 2) == [
        ("food", 3),
        ("health", 2),
    ]

    grouped = group_donors_by_city([("Aleppo", "Ahmad"), ("Damascus", "Lina"), ("Aleppo", "Rami")])
    assert grouped == {"Aleppo": ["Ahmad", "Rami"], "Damascus": ["Lina"]}

    tags = unique_high_value_tags([10, 200, 150, 300], [" Urgent ", "health", "URGENT", "food"], 100)
    print(repr(tags))
    assert tags == {"urgent", "health", "food"}
