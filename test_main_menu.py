import unittest
from ui import main_menu
from unittest.mock import patch


class TestMainMenu(unittest.TestCase):

    @patch("builtins.input", side_effect=["3"])
    def test_valid_input(self, mock_input):
        result = main_menu()
        self.assertEqual(result, 3)
