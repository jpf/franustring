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


if __name__ == "__main__":
    unittest.main()
