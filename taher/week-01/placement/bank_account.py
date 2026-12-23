"""Placement test, exercise 2: BankAccount with deposit/withdraw and a custom exception."""


class InsufficientFundsError(Exception):
    """Raised when a withdrawal is bigger than the account balance."""


class BankAccount:
    def __init__(self, balance=0):
        if balance < 0:
            raise ValueError("Starting balance cannot be negative")
        self.balance = balance

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Deposit amount must be positive")
        self.balance += amount

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")
        if amount > self.balance:
            raise InsufficientFundsError(
                f"Cannot withdraw {amount}: balance is only {self.balance}"
            )
        self.balance -= amount


acct = BankAccount(100)
acct.deposit(50)
assert acct.balance == 150, "deposit"

acct.withdraw(30)
assert acct.balance == 120, "withdraw"

acct.withdraw(120)                       # withdrawing exactly the balance is allowed
assert acct.balance == 0, "withdraw everything"

acct.deposit(10)
try:
    acct.withdraw(1000)
    raise AssertionError("overdraft should raise InsufficientFundsError")
except InsufficientFundsError:
    pass
assert acct.balance == 10, "balance must not change after a failed withdrawal"

for bad in (0, -5):
    try:
        acct.deposit(bad)
        raise AssertionError("bad deposit should raise ValueError")
    except ValueError:
        pass
    try:
        acct.withdraw(bad)
        raise AssertionError("bad withdrawal should raise ValueError")
    except ValueError:
        pass
assert acct.balance == 10, "balance unchanged after rejected amounts"

assert issubclass(InsufficientFundsError, Exception)
assert BankAccount().balance == 0, "default balance is 0"

print("bank_account.py: all checks passed")
