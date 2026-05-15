import unittest

from harness import reference


class ReferenceTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(reference(0), "")

    def test_single_digit(self):
        self.assertEqual(reference(1), "1")

    def test_up_to_eight(self):
        self.assertEqual(reference(8), "12345678")

    def test_position_nine_is_open_paren(self):
        # The marker for milestone 10 begins at position 9, so the
        # digit 9 never appears.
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
        # Marker for milestone 100 is "(100)" — 5 chars starting at
        # position 99. So reference(99) ends with "(" only.
        out = reference(99)
        self.assertEqual(len(out), 99)
        self.assertTrue(out.endswith("(90)345678("),
                        f"unexpected tail: {out[-20:]!r}")

    def test_full_three_digit_marker(self):
        out = reference(103)
        self.assertEqual(len(out), 103)
        self.assertTrue(out.endswith("(100)"),
                        f"unexpected tail: {out[-10:]!r}")


from harness import validate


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
        # Position 4 should be "4", not "9".
        reason = validate("1239", 4)
        self.assertIsNotNone(reason)
        self.assertIn("position 4", reason)

    def test_missing_open_paren(self):
        # Position 9 should be "(", not "9".
        reason = validate("123456789", 9)
        self.assertIsNotNone(reason)
        self.assertIn("position 9", reason)

    def test_wrong_marker_digit(self):
        # Position 10 should be "1" (digit of milestone 10), not "9".
        reason = validate("12345678(9", 10)
        self.assertIsNotNone(reason)
        self.assertIn("position 10", reason)

    def test_missing_close_paren(self):
        # Position 12 should be ")", not "X".
        reason = validate("12345678(10X", 12)
        self.assertIsNotNone(reason)
        self.assertIn("position 12", reason)

    def test_digit_after_marker(self):
        # Position 13 should be "3", not "9".
        reason = validate("12345678(10)9", 13)
        self.assertIsNotNone(reason)
        self.assertIn("position 13", reason)


class ValidateAcceptsReferenceTests(unittest.TestCase):
    def test_sweep_0_to_250(self):
        for n in range(251):
            with self.subTest(n=n):
                self.assertIsNone(validate(reference(n), n))


from harness import run_case


class RunCaseTests(unittest.TestCase):
    def test_echo(self):
        # A one-liner that prints whatever integer it received.
        cmd = ["python3", "-c", "import sys; print(sys.argv[1])"]
        stdout, exit_code, stderr = run_case(cmd, 42)
        self.assertEqual(stdout, "42")
        self.assertEqual(exit_code, 0)
        self.assertEqual(stderr, "")

    def test_strips_exactly_one_trailing_newline(self):
        # Print "abc\n\n" — should strip exactly one newline.
        cmd = ["python3", "-c", "import sys; sys.stdout.write('abc\\n\\n')"]
        stdout, exit_code, stderr = run_case(cmd, 0)
        self.assertEqual(stdout, "abc\n")
        self.assertEqual(exit_code, 0)

    def test_no_trailing_newline(self):
        cmd = ["python3", "-c", "import sys; sys.stdout.write('abc')"]
        stdout, exit_code, stderr = run_case(cmd, 0)
        self.assertEqual(stdout, "abc")

    def test_nonzero_exit_captured(self):
        cmd = ["python3", "-c",
               "import sys; sys.stderr.write('boom'); sys.exit(2)"]
        stdout, exit_code, stderr = run_case(cmd, 0)
        self.assertEqual(exit_code, 2)
        self.assertEqual(stderr, "boom")


from harness import parse_argv, build_cases, UsageError


class ParseArgvTests(unittest.TestCase):
    def test_simple(self):
        # argv[0] is the script name, argv[1:] is the user input.
        cmd = parse_argv(["harness.py", "--", "python3", "franustring.py"])
        self.assertEqual(cmd, ["python3", "franustring.py"])

    def test_single_command(self):
        cmd = parse_argv(["harness.py", "--", "./franustring"])
        self.assertEqual(cmd, ["./franustring"])

    def test_no_double_dash_raises(self):
        with self.assertRaises(UsageError):
            parse_argv(["harness.py", "python3", "franustring.py"])

    def test_nothing_after_double_dash_raises(self):
        with self.assertRaises(UsageError):
            parse_argv(["harness.py", "--"])

    def test_no_args_raises(self):
        with self.assertRaises(UsageError):
            parse_argv(["harness.py"])


class BuildCasesTests(unittest.TestCase):
    def test_total_count(self):
        cases = build_cases()
        # Boundary list has 15 entries, 13 of which are in [0,200].
        # Sweep is 0..200 inclusive (201). Unique total = 15 + 201 - 13 = 203.
        self.assertEqual(len(cases), 203)

    def test_unique(self):
        cases = build_cases()
        self.assertEqual(len(cases), len(set(cases)))

    def test_boundary_runs_first(self):
        cases = build_cases()
        boundary = [0, 1, 2, 5, 9, 10, 11, 19, 20, 21,
                    99, 100, 101, 999, 1000]
        self.assertEqual(cases[: len(boundary)], boundary)

    def test_sweep_follows_in_order(self):
        cases = build_cases()
        sweep_section = cases[15:]
        # Sweep should be ascending and contain only values in [0,200]
        # that are not already in the boundary list.
        boundary_set = {0, 1, 2, 5, 9, 10, 11, 19, 20, 21, 99, 100, 101}
        expected = [n for n in range(201) if n not in boundary_set]
        self.assertEqual(sweep_section, expected)


import io
import contextlib

from harness import main


class MainHappyPathTests(unittest.TestCase):
    def test_success_against_reference_oneliner(self):
        # A one-liner that *is* a correct franustring generator,
        # implemented inline using the same algorithm as franustring.py.
        # This lets us test main() without depending on franustring.py.
        generator = (
            "import sys\n"
            "n = int(sys.argv[1])\n"
            "chars = []\n"
            "p = 1\n"
            "while p <= n:\n"
            "    if (p + 1) % 10 == 0:\n"
            "        for c in f'({p + 1})':\n"
            "            if p > n: break\n"
            "            chars.append(c)\n"
            "            p += 1\n"
            "    else:\n"
            "        chars.append(str(p % 10))\n"
            "        p += 1\n"
            "print(''.join(chars))\n"
        )
        argv = ["harness.py", "--", "python3", "-c", generator]
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            exit_code = main(argv)
        self.assertEqual(exit_code, 0)
        self.assertIn("PASS", buf.getvalue())
        self.assertIn("203 cases", buf.getvalue())

    def test_usage_error_returns_2(self):
        argv = ["harness.py"]
        buf = io.StringIO()
        with contextlib.redirect_stderr(buf):
            exit_code = main(argv)
        self.assertEqual(exit_code, 2)
        self.assertIn("usage", buf.getvalue().lower())


class MainFailureOutputTests(unittest.TestCase):
    def _run(self, snippet: str) -> tuple[int, str, str]:
        argv = ["harness.py", "--", "python3", "-c", snippet]
        out_buf = io.StringIO()
        err_buf = io.StringIO()
        with contextlib.redirect_stdout(out_buf), \
                contextlib.redirect_stderr(err_buf):
            exit_code = main(argv)
        return exit_code, out_buf.getvalue(), err_buf.getvalue()

    def test_nonzero_exit_format(self):
        # Always exits 1 on stderr.
        snippet = ("import sys\n"
                   "sys.stderr.write('boom')\n"
                   "sys.exit(1)\n")
        exit_code, stdout, _ = self._run(snippet)
        self.assertEqual(exit_code, 1)
        self.assertIn("n=0", stdout)
        self.assertIn("expected: ''", stdout)
        self.assertIn("error:", stdout)
        self.assertIn("exit 1", stdout)
        self.assertIn("boom", stdout)

    def test_length_mismatch_format(self):
        # Always prints "abc" regardless of n. Will fail at n=0
        # (expected length 0, got 3).
        snippet = "print('abc')\n"
        exit_code, stdout, _ = self._run(snippet)
        self.assertEqual(exit_code, 1)
        self.assertIn("n=0", stdout)
        self.assertIn("expected:", stdout)
        self.assertIn("(length 0)", stdout)
        self.assertIn("got:", stdout)
        self.assertIn("(length 3)", stdout)

    def test_structural_failure_format(self):
        # Right length, wrong content: prints 'X' * n.
        snippet = ("import sys\n"
                   "n = int(sys.argv[1])\n"
                   "print('X' * n)\n")
        exit_code, stdout, _ = self._run(snippet)
        self.assertEqual(exit_code, 1)
        # n=0 passes (length 0 vs length 0, no structural check fires
        # at all). First failure is n=1.
        self.assertIn("n=1", stdout)
        self.assertIn("reason:", stdout)
        self.assertIn("position 1", stdout)
        self.assertIn("expected: '1'", stdout)
        self.assertIn("got:      'X'", stdout)


import os.path
import subprocess as _sp


class EndToEndTests(unittest.TestCase):
    def test_harness_passes_against_franustring_py(self):
        repo_root = os.path.dirname(os.path.abspath(__file__))
        result = _sp.run(
            ["python3", "harness.py", "--",
             "python3", os.path.join(repo_root, "franustring.py")],
            cwd=repo_root,
            capture_output=True,
            text=True,
        )
        self.assertEqual(
            result.returncode, 0,
            msg=f"stdout={result.stdout!r} stderr={result.stderr!r}",
        )
        self.assertIn("PASS", result.stdout)
        self.assertIn("203 cases", result.stdout)

    def test_harness_fails_against_broken_impl(self):
        repo_root = os.path.dirname(os.path.abspath(__file__))
        # Deliberately wrong: always prints 'X' * n.
        broken = ("import sys\n"
                  "n = int(sys.argv[1])\n"
                  "print('X' * n)\n")
        result = _sp.run(
            ["python3", "harness.py", "--",
             "python3", "-c", broken],
            cwd=repo_root,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 1)
        # First failing n in the boundary list is n=1 (n=0 passes
        # since the broken impl emits an empty line).
        self.assertIn("n=1", result.stdout)


if __name__ == "__main__":
    unittest.main()
