import contextlib
import importlib.util
import io
import os.path
import shutil
import subprocess
import tempfile
import unittest


REPO_ROOT = os.path.dirname(os.path.abspath(__file__))
FIXTURES_DIR = os.path.join(REPO_ROOT, "test_fixtures")


def _load_test_all():
    """Import test-all.py as a module.

    The script is named with a hyphen so it cannot be imported with a
    normal `import` statement; load it explicitly by path.
    """
    path = os.path.join(REPO_ROOT, "test-all.py")
    spec = importlib.util.spec_from_file_location("test_all", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


test_all = _load_test_all()

BOUNDARY_CASES = test_all.BOUNDARY_CASES
SWEEP_MAX = test_all.SWEEP_MAX
UsageError = test_all.UsageError
build_cases = test_all.build_cases
main = test_all.main
parse_argv = test_all.parse_argv
reference = test_all.reference
run_case = test_all.run_case
validate = test_all.validate


def _write_makefile(directory: str, recipe: str) -> str:
    """Write a Makefile into `directory` whose `run` target executes the
    single-line shell `recipe` (with $(N) available). Returns directory.
    """
    with open(os.path.join(directory, "Makefile"), "w") as f:
        f.write("N ?= 0\n\nrun:\n\t" + recipe + "\n\n.PHONY: run\n")
    return directory


def fixture_example_dir(parent: str, fixture_name: str) -> str:
    """Create an example directory under `parent` whose `make run N=<n>`
    invokes the given test-fixture script with N as its argument.

    This adapts the command-based fixtures to the directory-based
    interface test-all.py now expects.
    """
    script = os.path.join(FIXTURES_DIR, fixture_name)
    directory = tempfile.mkdtemp(dir=parent)
    return _write_makefile(directory, f"@python3 {script} $(N)")


class ReferenceTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(reference(0), "")

    def test_single_digit(self):
        self.assertEqual(reference(1), "1")

    def test_up_to_eight(self):
        self.assertEqual(reference(8), "12345678")

    def test_position_nine_is_open_paren(self):
        # The marker for milestone 10 begins with "(" at position 9,
        # so position 9 never holds the digit "9".
        self.assertEqual(reference(9), "12345678(")

    def test_marker_partial(self):
        self.assertEqual(reference(10), "12345678(1")
        self.assertEqual(reference(11), "12345678(10")

    def test_marker_complete(self):
        self.assertEqual(reference(12), "12345678(10)")

    def test_after_first_marker(self):
        self.assertEqual(reference(13), "12345678(10)3")
        self.assertEqual(reference(16), "12345678(10)3456")

    def test_two_markers(self):
        self.assertEqual(reference(23), "12345678(10)345678(20)3")

    def test_three_digit_marker(self):
        out = reference(99)
        self.assertEqual(len(out), 99)
        self.assertTrue(out.endswith("(90)345678("),
                        f"unexpected tail: {out[-20:]!r}")

    def test_full_three_digit_marker(self):
        out = reference(103)
        self.assertEqual(len(out), 103)
        self.assertTrue(out.endswith("(100)"),
                        f"unexpected tail: {out[-10:]!r}")


class ValidateTests(unittest.TestCase):
    def test_empty_ok(self):
        self.assertIsNone(validate("", 0))

    def test_simple_ok(self):
        self.assertIsNone(validate("12345678", 8))
        self.assertIsNone(validate("12345678(10)3456", 16))
        self.assertIsNone(validate("12345678(10)345678(20)3", 23))

    def test_truncated_marker_ok(self):
        self.assertIsNone(validate("12345678(", 9))
        self.assertIsNone(validate("12345678(1", 10))
        self.assertIsNone(validate("12345678(10", 11))

    def test_length_mismatch(self):
        reason = validate("123", 5)
        self.assertIsNotNone(reason)
        self.assertIn("length", reason)

    def test_wrong_digit(self):
        reason = validate("1239", 4)
        self.assertIsNotNone(reason)
        self.assertIn("position 4", reason)

    def test_missing_open_paren(self):
        reason = validate("123456789", 9)
        self.assertIsNotNone(reason)
        self.assertIn("position 9", reason)

    def test_wrong_marker_digit(self):
        reason = validate("12345678(9", 10)
        self.assertIsNotNone(reason)
        self.assertIn("position 10", reason)

    def test_missing_close_paren(self):
        reason = validate("12345678(10X", 12)
        self.assertIsNotNone(reason)
        self.assertIn("position 12", reason)

    def test_digit_after_marker(self):
        reason = validate("12345678(10)9", 13)
        self.assertIsNotNone(reason)
        self.assertIn("position 13", reason)


class ValidateAcceptsReferenceTests(unittest.TestCase):
    def test_sweep_0_to_250(self):
        for n in range(251):
            with self.subTest(n=n):
                self.assertIsNone(validate(reference(n), n))


class RunCaseTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def test_passes_arg_as_N(self):
        directory = fixture_example_dir(self.tmp, "echo_arg.py")
        stdout, exit_code, stderr = run_case(directory, 42)
        self.assertEqual(stdout, "42")
        self.assertEqual(exit_code, 0)
        self.assertEqual(stderr, "")

    def test_strips_exactly_one_trailing_newline(self):
        directory = fixture_example_dir(self.tmp, "write_abc_double_newline.py")
        stdout, exit_code, stderr = run_case(directory, 0)
        self.assertEqual(stdout, "abc\n")
        self.assertEqual(exit_code, 0)

    def test_no_trailing_newline(self):
        directory = fixture_example_dir(self.tmp, "write_abc.py")
        stdout, exit_code, stderr = run_case(directory, 0)
        self.assertEqual(stdout, "abc")

    def test_nonzero_exit_captured(self):
        directory = fixture_example_dir(self.tmp, "stderr_boom_exit2.py")
        stdout, exit_code, stderr = run_case(directory, 0)
        self.assertEqual(exit_code, 2)
        # make appends its own "Error 2" line to stderr on failure, so
        # the fixture's "boom" is present but not the whole of stderr.
        self.assertIn("boom", stderr)


class ParseArgvTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def test_directory_with_makefile(self):
        directory = _write_makefile(tempfile.mkdtemp(dir=self.tmp), "@true")
        self.assertEqual(parse_argv(["test-all.py", directory]), directory)

    def test_no_args_raises(self):
        with self.assertRaises(UsageError):
            parse_argv(["test-all.py"])

    def test_too_many_args_raises(self):
        with self.assertRaises(UsageError):
            parse_argv(["test-all.py", "python", "bash"])

    def test_not_a_directory_raises(self):
        missing = os.path.join(self.tmp, "does-not-exist")
        with self.assertRaises(UsageError):
            parse_argv(["test-all.py", missing])

    def test_directory_without_makefile_raises(self):
        bare = tempfile.mkdtemp(dir=self.tmp)
        with self.assertRaises(UsageError):
            parse_argv(["test-all.py", bare])


class BuildCasesTests(unittest.TestCase):
    def test_total_count(self):
        cases = build_cases()
        self.assertEqual(len(cases), 203)

    def test_unique(self):
        cases = build_cases()
        self.assertEqual(len(cases), len(set(cases)))

    def test_boundary_runs_first(self):
        cases = build_cases()
        self.assertEqual(cases[: len(BOUNDARY_CASES)], BOUNDARY_CASES)

    def test_sweep_follows_in_order(self):
        cases = build_cases()
        sweep_section = cases[len(BOUNDARY_CASES):]
        boundary_set = set(BOUNDARY_CASES)
        expected = [n for n in range(SWEEP_MAX + 1) if n not in boundary_set]
        self.assertEqual(sweep_section, expected)


class MainHappyPathTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def test_success_against_good_fixture(self):
        directory = fixture_example_dir(self.tmp, "good_franustring.py")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            exit_code = main(["test-all.py", directory])
        self.assertEqual(exit_code, 0)
        self.assertIn("PASS", buf.getvalue())
        self.assertIn("203 cases", buf.getvalue())

    def test_usage_error_returns_2(self):
        buf = io.StringIO()
        with contextlib.redirect_stderr(buf):
            exit_code = main(["test-all.py"])
        self.assertEqual(exit_code, 2)
        self.assertIn("usage", buf.getvalue().lower())


class MainFailureOutputTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def _run(self, fixture_name: str) -> tuple[int, str, str]:
        directory = fixture_example_dir(self.tmp, fixture_name)
        out_buf = io.StringIO()
        err_buf = io.StringIO()
        with contextlib.redirect_stdout(out_buf), \
                contextlib.redirect_stderr(err_buf):
            exit_code = main(["test-all.py", directory])
        return exit_code, out_buf.getvalue(), err_buf.getvalue()

    def test_nonzero_exit_format(self):
        exit_code, stdout, _ = self._run("stderr_boom_exit1.py")
        self.assertEqual(exit_code, 1)
        self.assertIn("n=0", stdout)
        self.assertIn("expected: ''", stdout)
        self.assertIn("error:", stdout)
        self.assertIn("exit", stdout)
        self.assertIn("boom", stdout)

    def test_length_mismatch_format(self):
        # print_abc.py always prints "abc\n"; run_case strips one
        # newline so stdout is "abc". At n=0 expected length is 0,
        # got 3.
        exit_code, stdout, _ = self._run("print_abc.py")
        self.assertEqual(exit_code, 1)
        self.assertIn("n=0", stdout)
        self.assertIn("expected:", stdout)
        self.assertIn("(length 0)", stdout)
        self.assertIn("got:", stdout)
        self.assertIn("(length 3)", stdout)

    def test_structural_failure_format(self):
        # print_x_times_n.py prints "X" * n. n=0 passes (empty); first
        # failure is at n=1.
        exit_code, stdout, _ = self._run("print_x_times_n.py")
        self.assertEqual(exit_code, 1)
        self.assertIn("n=1", stdout)
        self.assertIn("reason:", stdout)
        self.assertIn("position 1", stdout)
        self.assertIn("expected: '1'", stdout)
        self.assertIn("got:      'X'", stdout)


class EndToEndTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def test_passes_against_python_example(self):
        result = subprocess.run(
            ["python3", "test-all.py", "python"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(
            result.returncode, 0,
            msg=f"stdout={result.stdout!r} stderr={result.stderr!r}",
        )
        self.assertIn("PASS", result.stdout)
        self.assertIn("203 cases", result.stdout)

    def test_fails_against_broken_impl(self):
        directory = fixture_example_dir(self.tmp, "print_x_times_n.py")
        result = subprocess.run(
            ["python3", "test-all.py", directory],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("n=1", result.stdout)


if __name__ == "__main__":
    unittest.main()
