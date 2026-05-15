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


if __name__ == "__main__":
    unittest.main()
