"""functions.py - defaults, *args/**kwargs, lambda, closures, decorators.

Replace each `...` line with your code, then run:  python functions.py
"""
import functools
import time


# Exercise 1 (the mutable default value bug)
def append_item(item, items=None):
    """Add item to items and return it. If no list is given, start a NEW list.
    This must NOT share one list between calls (do not write items=[]).
    append_item(1) -> [1]   then   append_item(2) -> [2]   (not [1, 2]!)"""
    if items is None:
        items = []
    items.append(item)
    return items


# Exercise 2 (*args)
def total(*args):
    """Return the sum of any number of arguments. total() -> 0"""
    return sum(args)


# Exercise 3 (**kwargs)
def describe(**kwargs):
    """Return "key=value" pairs sorted by key and joined by ", ".
    describe(b=2, a=1) -> "a=1, b=2" """
    return ", ".join(f"{k}={v}" for k, v in sorted(kwargs.items()))


# Exercise 4 (lambda)
def sort_by_last_char(words):
    """Sort words by their LAST character, using sorted() with a lambda.
    ["apple", "kiwi", "banana"] -> ["banana", "apple", "kiwi"]"""
    return sorted(words, key=lambda w: w[-1])


# Exercise 5 (closure)
def make_multiplier(n):
    """Return a function that multiplies its input by n.
    double = make_multiplier(2); double(5) -> 10"""
    def multiply(x):
        return x * n
    return multiply


# Exercise 6 (closure that remembers and changes state: nonlocal)
def make_counter():
    """Return a function that returns 1, then 2, then 3... each time it is called.
    Hint: you need the `nonlocal` keyword."""
    count = 0

    def counter():
        nonlocal count
        count += 1
        return count
    return counter


# Exercise 7 (decorator)
def timed(func):
    """Decorator. The decorated function must:
      - still return what the original returns
      - keep its own name (use functools.wraps)
      - store how long the last call took, in seconds, in wrapper.last_duration
    Hint: time.perf_counter() before and after the call."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        wrapper.last_duration = time.perf_counter() - start
        return result
    wrapper.last_duration = None
    return wrapper


assert append_item(1) == [1], "ex1"
assert append_item(2) == [2], "ex1: the default list is being shared between calls!"
assert append_item(3, [1, 2]) == [1, 2, 3], "ex1: with a given list"

assert total() == 0, "ex2: no arguments"
assert total(1, 2, 3, 4) == 10, "ex2"

assert describe(b=2, a=1) == "a=1, b=2", "ex3"
assert describe() == "", "ex3: no arguments"

assert sort_by_last_char(["apple", "kiwi", "banana"]) == ["banana", "apple", "kiwi"], "ex4"

double = make_multiplier(2)
triple = make_multiplier(3)
assert double(5) == 10 and triple(5) == 15, "ex5"

c1, c2 = make_counter(), make_counter()
assert (c1(), c1(), c1()) == (1, 2, 3), "ex6"
assert c2() == 1, "ex6: each counter must have its own state"


@timed
def slow_add(a, b):
    """adds two numbers"""
    time.sleep(0.01)
    return a + b


assert slow_add(1, 2) == 3, "ex7: must return the original result"
assert slow_add.__name__ == "slow_add", "ex7: use functools.wraps"
assert slow_add.last_duration is not None and slow_add.last_duration >= 0.01, "ex7: last_duration"

print("functions.py: all exercises passed")
