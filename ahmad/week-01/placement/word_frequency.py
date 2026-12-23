def top_three_words(text: str) -> list[tuple[str, int]]:
    """
    تستقبل نصًا وتُرجع قائمة بأكثر 3 كلمات تكرارًا مع عدد مرات ظهورها
    على شكل [(word, count), ...] دون استخدام مكتبات خارجية.
    """
    if not text or not text.strip():
        return []

    # تنظيف النص من علامات الترقيم الشائعة
    punctuation = '.,!?;:"\'()[]{}—-،؛؟'
    cleaned_text = text.lower()
    for char in punctuation:
        cleaned_text = cleaned_text.replace(char, " ")

    words = cleaned_text.split()
    counts: dict[str, int] = {}

    for word in words:
        counts[word] = counts.get(word, 0) + 1

    # الفرز تنازليًا حسب التكرار، وعند التساوي أبجديًا حسب الكلمة
    sorted_words = sorted(counts.items(), key=lambda item: (-item[1], item[0]))

    return sorted_words[:3]


if __name__ == "__main__":
    sample_text = "Python is great! I love Python because python is clean, simple, and great."
    print(top_three_words(sample_text))