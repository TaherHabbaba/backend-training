class InsufficientFundsError(Exception):
    """استثناء مخصص يُرفع عند محاولة سحب مبلغ يتجاوز الرصيد المتاح."""
    pass


class BankAccount:
    def __init__(self, owner: str, balance: float = 0.0) -> None:
        if balance < 0:
            raise ValueError("الرصيد الافتتاحي لا يمكن أن يكون سالبًا.")
        self.owner = owner
        self._balance = float(balance)

    @property
    def balance(self) -> float:
        return self._balance

    def deposit(self, amount: float) -> float:
        if amount <= 0:
            raise ValueError("مبلغ الإيداع يجب أن يكون أكبر من الصفر.")
        self._balance += amount
        return self._balance

    def withdraw(self, amount: float) -> float:
        if amount <= 0:
            raise ValueError("مبلغ السحب يجب أن يكون أكبر من الصفر.")
        if amount > self._balance:
            raise InsufficientFundsError(
                f"الرصيد غير كافٍ: المتاح {self._balance:.2f} والمطلوب {amount:.2f}"
            )
        self._balance -= amount
        return self._balance

    def __repr__(self) -> str:
        return f"BankAccount(owner={self.owner!r}, balance={self._balance:.2f})"


if __name__ == "__main__":
    acc = BankAccount("Ahmad", 100.0)
    print(acc)                # BankAccount(owner='Ahmad', balance=100.00)
    acc.deposit(50.0)
    print(acc.balance)        # 150.0
    acc.withdraw(30.0)
    print(acc.balance)        # 120.0

    try:
        acc.withdraw(500.0)
    except InsufficientFundsError as e:
        print(f"تم التقاط الاستثناء بنجاح: {e}")