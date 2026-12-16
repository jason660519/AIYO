"""Order, payment and data-boundary rules used by the G1 acceptance tests."""

from dataclasses import dataclass, field
from enum import StrEnum


class CommissioningError(Exception):
    """Base class for commissioning rule violations."""


class IsolationError(CommissioningError):
    """Raised when one account tries to reach another account's data."""


class StateError(CommissioningError):
    """Raised for an operation that the current order state does not allow."""


class OrderState(StrEnum):
    AWAITING_PAYMENT = 'awaiting_payment'
    PAID = 'paid'
    DELIVERED = 'delivered'


class ChargeStatus(StrEnum):
    SUCCEEDED = 'succeeded'
    FAILED = 'failed'


@dataclass(frozen=True)
class Charge:
    idempotency_key: str
    amount_aud: float
    status: ChargeStatus
    attempt: int


@dataclass
class Order:
    order_id: str
    account_id: str
    job_id: str
    revision: str
    state: OrderState = OrderState.AWAITING_PAYMENT
    charges: list[Charge] = field(default_factory=list)
    successful_charge: Charge | None = None
    delivered_revision: str | None = None
    expired_revisions: tuple[str, ...] = ()

    @property
    def successful_charges(self) -> int:
        return 1 if self.successful_charge else 0


class CommissioningStore:
    """In-memory commissioning store. Never persists to disk or a network."""

    def __init__(self):
        self._orders: dict[str, Order] = {}
        self._documents: dict[tuple[str, str, str], dict] = {}
        self._facts: dict[tuple[str, str], dict] = {}
        self._counter = 0

    def create_order(self, account_id: str, job_id: str, revision: str) -> Order:
        self._counter += 1
        order = Order(f'ORD-{self._counter:04d}', account_id, job_id, revision)
        self._orders[order.order_id] = order
        return order

    def get_order(self, account_id: str, order_id: str) -> Order:
        order = self._orders.get(order_id)
        if order is None or order.account_id != account_id:
            raise IsolationError('Order not found for this account')
        return order

    def charge(self, account_id: str, order_id: str, idempotency_key: str,
               amount_aud: float, succeed: bool = True) -> Charge:
        """Charge at most once per order; repeat calls return the successful charge."""
        order = self.get_order(account_id, order_id)
        if order.successful_charge is not None:
            return order.successful_charge
        attempt = sum(1 for c in order.charges if c.idempotency_key == idempotency_key) + 1
        charge = Charge(idempotency_key, amount_aud,
                        ChargeStatus.SUCCEEDED if succeed else ChargeStatus.FAILED, attempt)
        order.charges.append(charge)
        if succeed:
            order.successful_charge = charge
            order.state = OrderState.PAID
        return charge

    def deliver(self, account_id: str, order_id: str, revision: str) -> Order:
        order = self.get_order(account_id, order_id)
        if order.state is not OrderState.PAID:
            raise StateError('Order must be paid before delivery')
        if revision != order.revision:
            raise StateError('Delivered revision must match the commissioned revision')
        order.state = OrderState.DELIVERED
        order.delivered_revision = revision
        return order

    def invalidate(self, account_id: str, order_id: str, new_revision: str) -> Order:
        """Mark an earlier result expired when parcels, purpose or rules change."""
        order = self.get_order(account_id, order_id)
        if new_revision != order.revision:
            order.expired_revisions = order.expired_revisions + (order.revision,)
            order.revision = new_revision
            order.state = OrderState.AWAITING_PAYMENT
            order.successful_charge = None
        return order

    # MVP-10: a valid planning document is shared by every address in its council.
    def cache_document(self, jurisdiction: str, doc_id: str, version: str) -> None:
        self._documents[(jurisdiction, doc_id, version)] = {
            'jurisdiction': jurisdiction, 'doc_id': doc_id, 'version': version}

    def lookup_document(self, jurisdiction: str, doc_id: str, version: str) -> dict | None:
        return self._documents.get((jurisdiction, doc_id, version))

    # MVP-09/10: address-specific facts stay inside the owning account.
    def record_fact(self, account_id: str, address_id: str, key: str, value) -> None:
        self._facts.setdefault((account_id, address_id), {})[key] = value

    def read_fact(self, account_id: str, address_id: str, key: str):
        return self._facts.get((account_id, address_id), {}).get(key)
