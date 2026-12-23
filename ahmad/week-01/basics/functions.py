import functools
import time
from typing import Callable, TypeVar

T = TypeVar("T")


def timer(func: Callable[..., T]) -> Callable[..., T]:
    """مزخرف يقيس زمن تنفيذ الدالة مع الحفاظ على بياناتها الوصفية."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs) -> T:
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed_ms = (time.perf_counter() - start) * 1000
        wrapper.last_elapsed_ms = elapsed_ms  # مفيد للاختبار والتتبع
        return result

    wrapper.last_elapsed_ms = 0.0  # type: ignore[attr-defined]
    return wrapper


def add_donation(amount: float, history: list[float] | None = None) -> list[float]:
    """تجنب mutable default argument عبر إنشاء قائمة جديدة عند الحاجة."""
    updated = list(history) if history is not None else []
    updated.append(amount)
    return updated


def summarize_campaign(*amounts: float, **meta: str) -> dict[str, object]:
    """استخدام *args و **kwargs لتجميع ملخص حملة."""
    currency = meta.get("currency", "USD")
    return {
        "count": len(amounts),
        "total": sum(amounts),
        "currency": currency,
        "meta": meta,
    }


def make_multiplier(factor: float) -> Callable[[float], float]:
    """Closure يضرب القيمة بمعامل ثابت."""
    def multiply(value: float) -> float:
        return value * factor
    return multiply


@timer
def slow_sum(n: int) -> int:
    return sum(range(n))


if __name__ == "__main__":
    first = add_donation(25.0)
    second = add_donation(50.0)
    assert first == [25.0] and second == [50.0]

    summary = summarize_campaign(10, 20, 30, campaign="Winter", currency="EUR")
    assert summary["count"] == 3 and summary["total"] == 60 and summary["currency"] == "EUR"

    double = make_multiplier(2)
    assert double(15) == 30

    apply_sort_discount = lambda prices, rate: [p * (1 - rate) for p in prices]
    assert apply_sort_discount([100.0, 200.0], 0.1) == [90.0, 180.0]

    total = slow_sum(10_000)
    assert total == 49_995_000
    assert slow_sum.last_elapsed_ms >= 0  # type: ignore[attr-defined]
