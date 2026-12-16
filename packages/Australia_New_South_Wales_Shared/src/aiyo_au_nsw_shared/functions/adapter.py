"""Expose local NSW case packs through the service's intake and screening ports.

The atlas implements the intake ``AddressResolver`` port and the screening
``EvidenceProvider`` port, so the G0 and G1 use cases run unchanged on real data.
One pack covers one jurisdiction code (the evidence unit); the atlas refuses two
packs that share a code, because a control set is parcel-specific.
"""

from __future__ import annotations

from aiyo_all_countries_shared.intake.domain import Address

from aiyo_au_nsw_shared.functions.casepack import CasePack, CasePackError, load_casepack


class NswAtlas:
    def __init__(self, packs):
        self._packs = tuple(packs)
        by_code = {}
        for pack in self._packs:
            code = pack.jurisdiction.code
            if code in by_code:
                raise CasePackError(f'Two case packs share the jurisdiction {code!r}')
            by_code[code] = pack
        self._by_code = by_code

    @classmethod
    def from_paths(cls, paths):
        return cls(load_casepack(path) for path in paths)

    # AddressResolver port
    def resolve(self, query: str) -> Address | None:
        needle = ' '.join(query.split()).casefold()
        if not needle:
            return None
        for pack in self._packs:
            if needle == pack.address.canonical.casefold():
                return pack.address
            for parcel in pack.address.parcels:
                if needle == parcel.parcel_id.casefold():
                    return Address(pack.address.canonical, pack.address.source, (parcel,))
        return None

    # EvidenceProvider port
    def known(self, jurisdiction: str) -> bool:
        return jurisdiction in self._by_code

    def controls(self, jurisdiction: str):
        pack = self._by_code.get(jurisdiction)
        return pack.controls if pack else ()

    def options(self, jurisdiction: str, purpose: str):
        pack = self._by_code.get(jurisdiction)
        return pack.options if pack else ()

    def as_of(self, jurisdiction: str) -> str | None:
        pack = self._by_code.get(jurisdiction)
        return pack.as_of if pack else None

    def provenance(self, jurisdiction: str) -> dict | None:
        pack = self._by_code.get(jurisdiction)
        return pack.provenance.as_dict() if pack else None
