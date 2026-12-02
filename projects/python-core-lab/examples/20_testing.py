"""Unit test, mock, logging và debug — ví dụ chạy độc lập."""
import unittest
from unittest.mock import Mock

def deliver(sender, message):
    sender.send(message)

class DeliveryTests(unittest.TestCase):
    def test_delivery(self):
        sender = Mock()
        deliver(sender, "ready")
        sender.send.assert_called_once_with("ready")

if __name__ == "__main__":
    unittest.main()
