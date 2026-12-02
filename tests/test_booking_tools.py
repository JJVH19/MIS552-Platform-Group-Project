import unittest
from unittest.mock import patch

from tools.booking_tools import confirm_mock_booking, create_booking_proposal, reject_booking


class BookingToolsTests(unittest.TestCase):
    def setUp(self):
        self.request = {'event_id': 'EVT-001', 'slot_id': 'SLOT-0002',
                        'venue_id': 'VEN-001', 'date': '2026-12-13',
                        'start_time': '10:00', 'end_time': '14:00'}

    def test_approval_is_required_and_confirmation_is_separate(self):
        booking = create_booking_proposal(self.request)
        self.assertEqual(booking['status'], 'pending_approval')
        with self.assertRaises(PermissionError):
            confirm_mock_booking(booking)
        confirmed = confirm_mock_booking(booking, approved=True)
        self.assertEqual(confirmed['proposal']['status'], 'approved')
        self.assertEqual(booking['proposal']['status'], 'pending_approval')
        self.assertEqual(confirmed['trace'][-1]['action'], 'confirm_mock_booking')

    def test_rejection_cannot_be_confirmed(self):
        rejected = reject_booking(create_booking_proposal(self.request))
        self.assertEqual(rejected['status'], 'rejected')
        with self.assertRaises(ValueError):
            confirm_mock_booking(rejected, approved=True)

    def test_unavailable_and_recheck(self):
        invalid = create_booking_proposal({**self.request, 'slot_id': 'SLOT-0001'})
        self.assertEqual(invalid['status'], 'error')
        booking = create_booking_proposal(self.request)
        with patch('tools.booking_tools._check_availability', return_value=False):
            result = confirm_mock_booking(booking, approved=True)
        self.assertEqual(result['status'], 'error')
        self.assertEqual(result['proposal']['status'], 'pending_approval')


if __name__ == '__main__':
    unittest.main()
