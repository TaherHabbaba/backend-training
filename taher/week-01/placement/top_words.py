"""Placement test, exercise 1: the 3 most common words in a text."""

PUNCTUATION = ".,!?;:\"'()[]{}-_"


def top_words(text):
    """Return the 3 most common words as [(word, count), ...], most common first.

    - Case does not matter: "The" and "the" are the same word.
    - Punctuation around a word is ignored: "cat," counts as "cat".
    - Words with the same count are ordered alphabetically, so the result
      is always the same.
    - No external libraries: counting is done with a plain dict.
    """
    counts = {}

    for word in text.lower().split():
        word = word.strip(PUNCTUATION)
        if word:                                   # skip pieces that were only punctuation
            counts[word] = counts.get(word, 0) + 1

    # biggest count first; ties broken alphabetically
    ordered = sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))
    return ordered[:3]


assert top_words("a b b c c c") == [("c", 3), ("b", 2), ("a", 1)], "basic"
assert top_words("The the THE cat") == [("the", 3), ("cat", 1)], "ignores case"
assert top_words("cat, cat. dog!") == [("cat", 2), ("dog", 1)], "ignores punctuation"
assert top_words("") == [], "empty text"
assert top_words("one two") == [("one", 1), ("two", 1)], "fewer than 3 words"
assert top_words("x y z w w") == [("w", 2), ("x", 1), ("y", 1)], "ties sorted A-Z, only 3 returned"
assert top_words("the cat sat on the mat the end cat") == [("the", 3), ("cat", 2), ("end", 1)], "sentence"

print("top_words.py: all checks passed")
