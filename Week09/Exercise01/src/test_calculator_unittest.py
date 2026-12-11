"""The course notebook's tests with the standard-library `unittest` module.

The notebook's original `test_add` expected `add(2, 4) == 5`, so it failed with
"AssertionError: 6 != 5". The function was right and the test was wrong: a failing test can
mean a bug in the test itself. `test_add_original_bug` keeps that case to show the failure,
marked as an expected failure.
"""
import unittest

from calculator import add, average, divide


class TestCalculator(unittest.TestCase):
    def test_add(self):
        self.assertEqual(add(2, 4), 6)          # fixed: the notebook expected 5

    @unittest.expectedFailure
    def test_add_original_bug(self):
        self.assertEqual(add(2, 4), 5)          # the notebook's wrong expectation, kept on purpose

    def test_add_negative_and_float(self):
        self.assertEqual(add(-3, 3), 0)
        self.assertAlmostEqual(add(0.1, 0.2), 0.3)   # 0.1 + 0.2 is 0.30000000000000004

    def test_divide(self):
        self.assertEqual(divide(10, 2), 5)

    def test_divide_by_zero(self):
        with self.assertRaises(ValueError) as ctx:
            divide(10, 0)
        self.assertEqual(str(ctx.exception), "Division by zero")

    def test_average(self):
        self.assertEqual(average([1, 2, 3, 4]), 2.5)

    def test_average_empty(self):
        with self.assertRaises(ValueError):
            average([])


class TestWithSetUp(unittest.TestCase):
    """setUp runs before every test, so each test gets fresh data."""

    def setUp(self):
        self.scores = [8, 9, 10]

    def test_average_of_scores(self):
        self.assertEqual(average(self.scores), 9)

    def test_scores_not_changed(self):
        average(self.scores)
        self.assertEqual(self.scores, [8, 9, 10])


if __name__ == "__main__":
    unittest.main(verbosity=2)
