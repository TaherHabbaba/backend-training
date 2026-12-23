"""structures.py - list, dict, set, tuple, comprehensions, sorted(key=...), collections.

How to work:
  1. Read each exercise.
  2. Replace the `...` line with your code.
  3. Run:  python structures.py
  When every assert passes you will see "structures.py: all exercises passed".
"""
from collections import Counter, defaultdict


# Exercise 1 (list + slicing)
def last_three_reversed(nums):
    """Return the last three items of nums, in reverse order.
    [1, 2, 3, 4, 5] -> [5, 4, 3]"""
    return nums[-3:][::-1]


# Exercise 2 (dict comprehension)
def invert_dict(d):
    """Swap keys and values. {"a": 1, "b": 2} -> {1: "a", 2: "b"}"""
    return {value: key for key, value in d.items()}


# Exercise 3 (set operations + tuple)
def compare_sets(a, b):
    """Return a tuple (common, only_in_a), both as sorted lists.
    a=[1, 2, 3, 3], b=[3, 4, 2] -> ([2, 3], [1])"""
    sa, sb = set(a), set(b)
    return (sorted(sa & sb), sorted(sa - sb))


# Exercise 4 (list comprehension with a condition)
def squares_of_evens(nums):
    """Return the squares of only the even numbers, using ONE list comprehension.
    [1, 2, 3, 4] -> [4, 16]"""
    return [n * n for n in nums if n % 2 == 0]


# Exercise 5 (set comprehension)
def first_letters(words):
    """Return the SET of lowercase first letters, using a set comprehension.
    ["Apple", "avocado", "Banana"] -> {"a", "b"}"""
    return {w[0].lower() for w in words}


# Exercise 6 (sorted with key)
def sort_people(people):
    """people is a list of (name, age) tuples.
    Sort by age, oldest first; if ages are equal, by name A-Z.
    Use sorted() with key=.
    [("Sara", 30), ("Ali", 30), ("Omar", 40)] -> [("Omar", 40), ("Ali", 30), ("Sara", 30)]"""
    return sorted(people, key=lambda p: (-p[1], p[0]))


# Exercise 7 (collections.Counter)
def top_two_words(text):
    """Return the 2 most common words as [(word, count), ...] using Counter.
    "a b b c c c" -> [("c", 3), ("b", 2)]"""
    return Counter(text.split()).most_common(2)


# Exercise 8 (collections.defaultdict)
def group_by_length(words):
    """Return a dict mapping word length -> list of words of that length,
    using defaultdict(list). Return a normal dict: dict(result).
    ["hi", "yo", "hey"] -> {2: ["hi", "yo"], 3: ["hey"]}"""
    groups = defaultdict(list)
    for w in words:
        groups[len(w)].append(w)
    return dict(groups)


# Exercise 9 (tuple unpacking)
def min_max(nums):
    """Return (smallest, largest) as a tuple."""
    return (min(nums), max(nums))


assert last_three_reversed([1, 2, 3, 4, 5]) == [5, 4, 3], "ex1"
assert last_three_reversed([7, 8]) == [8, 7], "ex1: fewer than 3 items"

assert invert_dict({"a": 1, "b": 2}) == {1: "a", 2: "b"}, "ex2"

assert compare_sets([1, 2, 3, 3], [3, 4, 2]) == ([2, 3], [1]), "ex3"
assert compare_sets([], [1]) == ([], []), "ex3: empty"

assert squares_of_evens([1, 2, 3, 4]) == [4, 16], "ex4"
assert squares_of_evens([1, 3]) == [], "ex4: no evens"

assert first_letters(["Apple", "avocado", "Banana"]) == {"a", "b"}, "ex5"
assert isinstance(first_letters(["x"]), set), "ex5: must return a set"

assert sort_people([("Sara", 30), ("Ali", 30), ("Omar", 40)]) == [
    ("Omar", 40), ("Ali", 30), ("Sara", 30)], "ex6"

assert top_two_words("a b b c c c") == [("c", 3), ("b", 2)], "ex7"

assert group_by_length(["hi", "yo", "hey"]) == {2: ["hi", "yo"], 3: ["hey"]}, "ex8"
assert type(group_by_length(["hi"])) is dict, "ex8: return a normal dict"

assert min_max([3, 9, 1]) == (1, 9), "ex9"
assert isinstance(min_max([1, 2]), tuple), "ex9: must be a tuple"

print("structures.py: all exercises passed")
