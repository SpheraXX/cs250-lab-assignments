"""The two functions from the course notebook, plus a small extension used to practise mocking."""


def add(a, b):
    return a + b


def divide(a, b):
    if b == 0:
        raise ValueError("Division by zero")
    return a / b


def average(numbers):
    """Mean of a non-empty list of numbers."""
    if not numbers:
        raise ValueError("Cannot average an empty list")
    total = 0
    for n in numbers:
        total = add(total, n)
    return divide(total, len(numbers))


def convert_price(amount, currency, rate_service):
    """Convert an amount in USD to `currency` using an outside rate service.

    `rate_service.get_rate(currency)` would call a real web API; tests replace it with a mock,
    so they are fast, free and do not depend on the network.
    """
    if amount < 0:
        raise ValueError("Amount must not be negative")
    rate = rate_service.get_rate(currency)
    if rate is None:
        raise LookupError(f"No exchange rate for {currency}")
    return round(amount * rate, 2)
