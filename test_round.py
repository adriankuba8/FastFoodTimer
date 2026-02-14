import unittest
from round import RoundWeight


class TestRoundWeight(unittest.TestCase):

    def test_range_0_1_to_10(self):
        values = [i / 10 for i in range(1, 101)]

        for value in values:
            with self.subTest(value=value):
                result = RoundWeight(value)
                self.assertIsInstance(result, float)

                if value < 2.5:
                    expected = 0
                elif value < 7.5:
                    expected = 5
                else:
                    expected = 10

                self.assertEqual(result, expected)


if __name__ == "__main__":
    unittest.main()
