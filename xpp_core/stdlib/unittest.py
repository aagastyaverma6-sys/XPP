"""
unittest - Full Unit Testing, Mocking & Benchmarking Framework for X++ v0.5.0
"""

import sys
import time as _time
from . import XModule


class TestCase:
    def __init__(self, name="XppTest"):
        self.name = name
        self.passed = 0
        self.failed = 0
        self.errors = []

    def assert_true(self, condition, msg="Expected true"):
        if condition:
            self.passed += 1
        else:
            self.failed += 1
            self.errors.append(f"FAIL: {msg}")

    def assert_false(self, condition, msg="Expected false"):
        self.assert_true(not condition, msg)

    def assert_eq(self, a, b, msg=None):
        if a == b:
            self.passed += 1
        else:
            self.failed += 1
            self.errors.append(msg or f"FAIL: {a!r} != {b!r}")

    def assert_ne(self, a, b, msg=None):
        self.assert_true(a != b, msg or f"FAIL: {a!r} == {b!r}")

    def assert_approx(self, a, b, tol=1e-5, msg=None):
        if abs(a - b) <= tol:
            self.passed += 1
        else:
            self.failed += 1
            self.errors.append(msg or f"FAIL: {a} not approx {b} (diff={abs(a-b)})")

    def assert_in(self, member, container, msg=None):
        self.assert_true(member in container, msg or f"FAIL: {member!r} not in {container!r}")

    def assert_none(self, val, msg=None):
        self.assert_true(val is None, msg or f"FAIL: expected None, got {val!r}")

    def assert_not_none(self, val, msg=None):
        self.assert_true(val is not None, msg or "FAIL: expected non-None value")

    def assert_raises(self, fn, exc_type=Exception, msg=None):
        try:
            fn()
        except exc_type:
            self.passed += 1
            return True
        except Exception as e:
            self.failed += 1
            self.errors.append(msg or f"FAIL: raised {type(e).__name__} instead of {exc_type.__name__}")
            return False
        self.failed += 1
        self.errors.append(msg or f"FAIL: expected {exc_type.__name__}, nothing raised")
        return False

    def summary(self):
        total = self.passed + self.failed
        print(f"\n===== Test Suite '{self.name}': {self.passed}/{total} passed =====")
        for err in self.errors:
            print(f"  * {err}", file=sys.stderr)
        return self.failed == 0


class MockFn:
    """Lightweight spy/stub function."""
    def __init__(self, return_value=None):
        self.return_value = return_value
        self.calls = []

    def __call__(self, *args, **kwargs):
        self.calls.append((args, kwargs))
        return self.return_value

    @property
    def call_count(self):
        return len(self.calls)

    def was_called_with(self, *args, **kwargs):
        return (args, kwargs) in self.calls


def test_case(name="XppTest"):
    return TestCase(name)


def assertEqual(a, b, msg=None):
    if a != b:
        raise AssertionError(msg or f"AssertionError: {a} != {b}")


def assertTrue(cond, msg=None):
    if not cond:
        raise AssertionError(msg or "AssertionError: Condition is not true")


def benchmark(fn, iterations=1000):
    t0 = _time.perf_counter()
    for _ in range(iterations):
        fn()
    dt = _time.perf_counter() - t0
    return {"iterations": iterations, "total_sec": dt, "ops_per_sec": iterations / dt if dt > 0 else float("inf")}


TestSuite = TestCase

EXPORT = XModule(
    "unittest",
    TestCase=TestCase, TestSuite=TestSuite, test_case=test_case,
    assertEqual=assertEqual, assertTrue=assertTrue,
    MockFn=MockFn, benchmark=benchmark,
)
