"""errors.py - try/except/else/finally, custom exceptions, raise ... from ...

Replace each `...` line with your code, then run:  python errors.py
"""
import json


# Exercise 1 (try/except)
def safe_divide(a, b):
    """Return a / b, or None if b is zero."""
    try:
        return a / b
    except ZeroDivisionError:
        return None


# Exercise 2 (try/except/else/finally)
def parse_with_log(text, log):
    """Convert text to int and return it. Also append to the list `log`:
      - "error" if the conversion failed (and return None)
      - "ok" if it worked
      - "done" ALWAYS, at the very end
    parse_with_log("5", log)   -> 5,    log == ["ok", "done"]
    parse_with_log("abc", log) -> None, log == ["error", "done"]"""
    try:
        value = int(text)
    except ValueError:
        log.append("error")
        return None
    else:
        log.append("ok")
        return value
    finally:
        log.append("done")


# Exercise 3 (custom exception)
class NegativeAmountError(ValueError):
    """Raised when an amount is below zero."""
    pass


def check_amount(x):
    """Return x if it is zero or more; otherwise raise NegativeAmountError."""
    if x < 0:
        raise NegativeAmountError(f"amount cannot be negative: {x}")
    return x


# Exercise 4 (raise ... from ...)
class ConfigError(Exception):
    """Raised when the config text is not valid."""
    pass


def load_config(text):
    """Parse JSON text and return the result.
    If the JSON is invalid, raise ConfigError("bad config") FROM the original
    json.JSONDecodeError, so the original error is kept as __cause__."""
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        raise ConfigError("bad config") from e


assert safe_divide(10, 2) == 5, "ex1"
assert safe_divide(1, 0) is None, "ex1: zero"

log = []
assert parse_with_log("5", log) == 5 and log == ["ok", "done"], "ex2: success path"
log = []
assert parse_with_log("abc", log) is None and log == ["error", "done"], "ex2: failure path"

assert issubclass(NegativeAmountError, ValueError), "ex3: inherit from ValueError"
assert check_amount(5) == 5, "ex3"
try:
    check_amount(-1)
    raise AssertionError("ex3: should have raised NegativeAmountError")
except NegativeAmountError:
    pass

assert load_config('{"debug": true}') == {"debug": True}, "ex4"
try:
    load_config("{not json")
    raise AssertionError("ex4: should have raised ConfigError")
except ConfigError as err:
    assert isinstance(err.__cause__, json.JSONDecodeError), "ex4: use `raise ... from e`"

print("errors.py: all exercises passed")
