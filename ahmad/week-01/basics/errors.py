class DonationError(Exception):
    """استثناء أساسي لأخطاء التبرعات."""


class InvalidAmountError(DonationError):
    """يُرفع عندما تكون قيمة التبرع غير صالحة."""


class ParserFailureError(DonationError):
    """يُرفع عند فشل تحويل نص إلى رقم."""


def validate_amount(amount: float) -> float:
    if amount <= 0:
        raise InvalidAmountError("Donation amount must be greater than zero.")
    return amount


def parse_and_validate_amount(raw_value: str) -> float:
    try:
        parsed = float(raw_value)
    except (ValueError, TypeError) as exc:
        raise ParserFailureError(f"Cannot parse amount from: {raw_value!r}") from exc
    return validate_amount(parsed)


def process_donation_with_audit(raw_value: str, audit_log: list[str]) -> float | None:
    amount: float | None = None
    try:
        value = parse_and_validate_amount(raw_value)
    except DonationError:
        audit_log.append("failed")
        return None
    else:
        amount = value
        audit_log.append("succeeded")
        return amount
    finally:
        audit_log.append("closed")


if __name__ == "__main__":
    log_ok: list[str] = []
    assert process_donation_with_audit("75.5", log_ok) == 75.5
    assert log_ok == ["succeeded", "closed"]

    log_bad: list[str] = []
    assert process_donation_with_audit("-5", log_bad) is None
    assert log_bad == ["failed", "closed"]

    try:
        parse_and_validate_amount("abc")
        assert False, "Expected ParserFailureError"
    except ParserFailureError as exc:
        assert isinstance(exc.__cause__, ValueError)
