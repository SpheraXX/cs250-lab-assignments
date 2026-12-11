# Exercise 01 - Python Unit Test

Tutorial: https://colab.research.google.com/drive/1vtpchjeFBzVZb9VUBlnX_NjUrcjpr5Xu

Code in [`src/`](src/): `calculator.py` (the code under test), `test_calculator_unittest.py` (unittest), `test_calculator_pytest.py` (pytest), and `python_unit_test.ipynb` (my notebook version of the tutorial). The output of every run is in [`run-output.txt`](run-output.txt).

# **What the Tutorial Shows**

The notebook has two cells:

1. The code to test: `add(a, b)` and `divide(a, b)`, which raises `ValueError("Division by zero")` when `b == 0`.
2. A `unittest.TestCase` with three tests, run with `unittest.TextTestRunner()`.

```python
class TestCalculator(unittest.TestCase):
    def test_add(self):
        self.assertEqual(add(2, 4), 5)
    def test_divide(self):
        self.assertEqual(divide(10, 2), 5)
    def test_divide_by_zero(self):
        with self.assertRaises(ValueError):
            divide(10, 0)
```

Its saved output is `FAILED (failures=1)` with `AssertionError: 6 != 5`.

**The failure is in the test, not in the code.** `2 + 4` is `6`, so the expected value `5` is wrong. This is an important lesson: when a test fails, first check whether the *expectation* is right before "fixing" the code. I fixed the expected value and kept the wrong one as an `@unittest.expectedFailure` test to show the failure on purpose.

# **Unit Testing Ideas**

## What a unit test is

A unit test checks **one small piece of code** (a function or a class) **in isolation**, with a known input and a known expected output. Good unit tests are:

| Property | Meaning |
|---|---|
| Fast | Milliseconds, so they can run on every change |
| Independent | No test depends on another test or on run order |
| Repeatable | Same result every time: no network, no clock, no randomness |
| Self-checking | Pass/fail automatically, no human reading output |
| Clear | The name says what is tested, e.g. `test_divide_by_zero` |

## Arrange - Act - Assert

```python
def test_average():
    scores = [7, 8, 9]          # Arrange: prepare input
    result = average(scores)    # Act: call the code
    assert result == 8          # Assert: check the output
```

## What to test

- **Normal cases**: `divide(10, 2) == 5`.
- **Edge cases**: zero, negative numbers, empty lists, very large numbers, floats.
- **Error cases**: the right exception with the right message (`assertRaises` / `pytest.raises`).
- **Floats**: never compare with `==`. `0.1 + 0.2` is `0.30000000000000004`, so use `assertAlmostEqual` or `pytest.approx`.

# **unittest (standard library)**

| Feature | How |
|---|---|
| Test class | `class TestX(unittest.TestCase)`, methods named `test_*` |
| Checks | `assertEqual`, `assertTrue`, `assertAlmostEqual`, `assertIn`, `assertRaises` |
| Setup per test | `setUp()` runs before each test, `tearDown()` after |
| Expected failure | `@unittest.expectedFailure` |
| Run | `python -m unittest -v` or `unittest.main()` |

# **pytest (the most used third-party tool)**

The same tests are shorter: a plain function and a plain `assert`.

```python
@pytest.mark.parametrize("a, b, expected", [(2, 4, 6), (-1, 1, 0), (0, 0, 0)])
def test_add(a, b, expected):
    assert add(a, b) == expected
```

| Feature | Why it helps |
|---|---|
| Plain `assert` | pytest shows both values when it fails, no `assertEqual` needed |
| `@pytest.mark.parametrize` | One test function, many cases; each case is reported separately |
| Fixtures (`@pytest.fixture`) | Reusable test data or objects, injected by parameter name |
| `pytest.raises(Error, match=...)` | Checks the exception type and message |
| `pytest.approx` | Safe float comparison |
| Runs unittest tests too | `pytest` also collects `unittest.TestCase` classes |

# **Mocking**

Real code often calls the outside world (a web API, a database, the clock). Unit tests should not, because that is slow, costs money and fails when the network is down. A **mock** replaces the dependency with a fake object whose answers we choose and whose calls we can check.

```python
rates = Mock()
rates.get_rate.return_value = 25_000          # pretend 1 USD = 25,000 VND
assert convert_price(2, "VND", rates) == 50_000
rates.get_rate.assert_called_once_with("VND")
rates.get_rate.side_effect = TimeoutError()   # simulate the service being down
```

`convert_price` receives the rate service as a parameter (**dependency injection**), which makes it easy to pass a mock. This is the same idea I used in Week 05, where a scripted fake chat model replaced a paid LLM.

# **Coverage**

Coverage measures which lines the tests executed:

```bash
pytest --cov=calculator --cov-report=term-missing
```

100% coverage does **not** mean the code is correct. The original notebook's `test_add` ran every line of `add()` and still had a wrong expectation. Coverage only shows what is *not* tested at all.

# **Personal Conclusion**

- The most useful lesson came from the tutorial's own failure: **a red test can be a wrong test**. Check the expected value first.
- Test **edge and error cases**, not only the happy path. Most bugs live there (zero, empty lists, floats).
- I prefer **pytest**: `parametrize` turned five near-identical tests into one, and failure messages are clearer. But knowing `unittest` matters because pytest runs it too, and many projects use it.
- **Mocks** make tests fast, free and repeatable. Code that receives its dependencies as parameters is much easier to test.
- Coverage is a tool for finding untested code, not a proof of correctness.
