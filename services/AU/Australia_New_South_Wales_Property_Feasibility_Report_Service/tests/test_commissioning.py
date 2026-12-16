from pathlib import Path
import sys
import unittest

SRC = Path(__file__).resolve().parents[1] / 'src' / 'aiyo_au_nsw_feasibility_report'

from aiyo_au_nsw_feasibility_report.commissioning.domain import (ChargeStatus, CommissioningStore, IsolationError,
                                       OrderState, StateError)


class CommissioningTests(unittest.TestCase):
    def setUp(self):
        self.store = CommissioningStore()

    def test_one_successful_charge_per_order_with_idempotent_key(self):
        order = self.store.create_order('acct-a', 'job-1', 'rev-1')
        first = self.store.charge('acct-a', order.order_id, 'pay-key', 490.0)
        repeat = self.store.charge('acct-a', order.order_id, 'pay-key', 490.0)
        other_key = self.store.charge('acct-a', order.order_id, 'pay-key-2', 490.0)
        self.assertEqual(first, repeat)
        self.assertEqual(first, other_key)  # at most one successful charge per order
        self.assertEqual(order.successful_charges, 1)
        self.assertEqual(order.state, OrderState.PAID)

    def test_failed_charge_is_tracked_and_retry_succeeds(self):
        order = self.store.create_order('acct-a', 'job-1', 'rev-1')
        failed = self.store.charge('acct-a', order.order_id, 'pay-key', 490.0, succeed=False)
        self.assertEqual(failed.status, ChargeStatus.FAILED)
        self.assertEqual(order.state, OrderState.AWAITING_PAYMENT)
        self.assertEqual(order.successful_charges, 0)
        retry = self.store.charge('acct-a', order.order_id, 'pay-key', 490.0)
        self.assertEqual(retry.status, ChargeStatus.SUCCEEDED)
        self.assertEqual(retry.attempt, 2)
        self.assertEqual(order.state, OrderState.PAID)
        self.assertEqual([c.status for c in order.charges],
                         [ChargeStatus.FAILED, ChargeStatus.SUCCEEDED])

    def test_second_account_cannot_reach_first_account_order(self):
        order = self.store.create_order('acct-a', 'job-1', 'rev-1')
        with self.assertRaises(IsolationError):
            self.store.get_order('acct-b', order.order_id)
        with self.assertRaises(IsolationError):
            self.store.charge('acct-b', order.order_id, 'pay-key', 490.0)
        with self.assertRaises(IsolationError):
            self.store.get_order('acct-a', 'ORD-9999')

    def test_shared_document_reuse_and_private_facts(self):
        self.store.cache_document('TEST-D', 'LEP-2024', 'v1')
        # A second address in the same council reuses the same valid document.
        self.assertIsNotNone(self.store.lookup_document('TEST-D', 'LEP-2024', 'v1'))
        self.assertIsNone(self.store.lookup_document('TEST-D', 'LEP-2024', 'v2'))
        self.store.record_fact('acct-a', '5 Clean Lane', 'target_price', 1_200_000)
        self.store.record_fact('acct-b', '5 Clean Lane', 'target_price', 1_100_000)
        self.assertEqual(self.store.read_fact('acct-a', '5 Clean Lane', 'target_price'), 1_200_000)
        self.assertEqual(self.store.read_fact('acct-b', '5 Clean Lane', 'target_price'), 1_100_000)
        self.assertIsNone(self.store.read_fact('acct-b', '5 Clean Lane', 'unknown'))

    def test_invalidation_blocks_delivery_until_recompute(self):
        order = self.store.create_order('acct-a', 'job-1', 'rev-1')
        self.store.charge('acct-a', order.order_id, 'pay-key', 490.0)
        self.store.deliver('acct-a', order.order_id, 'rev-1')
        self.assertEqual(order.state, OrderState.DELIVERED)
        self.store.invalidate('acct-a', order.order_id, 'rev-2')
        self.assertEqual(order.expired_revisions, ('rev-1',))
        self.assertEqual(order.state, OrderState.AWAITING_PAYMENT)
        with self.assertRaises(StateError):
            self.store.deliver('acct-a', order.order_id, 'rev-2')  # must be paid again
        self.store.charge('acct-a', order.order_id, 'pay-key-2', 490.0)
        with self.assertRaises(StateError):
            self.store.deliver('acct-a', order.order_id, 'rev-1')  # stale revision
        self.store.deliver('acct-a', order.order_id, 'rev-2')
        self.assertEqual(order.delivered_revision, 'rev-2')

    def test_deliver_requires_payment_and_matching_revision(self):
        order = self.store.create_order('acct-a', 'job-1', 'rev-1')
        with self.assertRaises(StateError):
            self.store.deliver('acct-a', order.order_id, 'rev-1')
        self.store.charge('acct-a', order.order_id, 'pay-key', 490.0)
        with self.assertRaises(StateError):
            self.store.deliver('acct-a', order.order_id, 'rev-other')
        self.store.deliver('acct-a', order.order_id, 'rev-1')
        self.assertEqual(order.delivered_revision, 'rev-1')


if __name__ == '__main__':
    unittest.main()
