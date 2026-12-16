from dataclasses import asdict, dataclass
from hashlib import sha256
import json
from typing import Protocol


@dataclass(frozen=True)
class Jurisdiction:
    code: str
    supported: bool
    reason: str


@dataclass(frozen=True)
class Parcel:
    parcel_id: str
    jurisdiction: Jurisdiction


@dataclass(frozen=True)
class Address:
    canonical: str
    source: str
    parcels: tuple[Parcel, ...]


class AddressResolver(Protocol):
    def resolve(self, query: str) -> Address | None: ...


@dataclass(frozen=True)
class Scope:
    address: Address
    purpose: str
    included: tuple[str, ...]
    excluded: tuple[str, ...]

    @property
    def revision(self) -> str:
        data = json.dumps(asdict(self), sort_keys=True, separators=(',', ':'))
        return sha256(data.encode()).hexdigest()


@dataclass(frozen=True)
class Assessment:
    status: str
    scope: Scope | None = None

    @property
    def payment_eligible(self) -> bool:
        return self.status == 'confirmed'


def assess(resolver: AddressResolver, query: str, purpose: str,
           included: list[str], excluded: list[str], confirm: str | None) -> Assessment:
    match = resolver.resolve(' '.join(query.split()))
    if not match or not match.parcels:
        return Assessment('address_required')

    parcels = tuple(sorted(match.parcels, key=lambda p: p.parcel_id))
    ids = {p.parcel_id for p in parcels}
    if len(ids) != len(parcels) or any(not x.strip() for x in ids):
        return Assessment('invalid_candidates')

    scope = Scope(Address(match.canonical, match.source, parcels), purpose.strip(),
                  tuple(sorted(included)), tuple(sorted(excluded)))
    selection = included + excluded
    if len(set(selection)) != len(selection) or not set(selection) <= ids:
        return Assessment('invalid_selection', scope)
    relevant = ids - set(excluded)
    if any(p.parcel_id in relevant and p.jurisdiction.supported is not True for p in parcels):
        return Assessment('unsupported_jurisdiction', scope)
    if not included or set(selection) != ids:
        return Assessment('selection_required', scope)
    if not scope.purpose:
        return Assessment('purpose_required', scope)
    if confirm is None:
        return Assessment('confirmation_required', scope)
    if confirm != scope.revision:
        return Assessment('stale_confirmation', scope)
    return Assessment('confirmed', scope)
