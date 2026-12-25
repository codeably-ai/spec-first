import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, "src"))
from greet import greeting  # noqa: E402


class GreetingTests(unittest.TestCase):
    def test_default_greeting(self):
        self.assertEqual("Hello, Ada.", greeting("Ada"))

    def test_shouted_greeting(self):
        self.assertEqual("HELLO, ADA!", greeting("Ada", shout=True))


if __name__ == "__main__":
    unittest.main()
