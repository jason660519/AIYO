"""Synthetic, offline evidence for G1 screening tests.

Four demo jurisdictions cover the acceptance cases: a conflict and a failing
critical source (TEST-A), an unsupported council (TEST-B), a valid zero-option
result (TEST-C) and a clean result with one option worth investigating (TEST-D).
No fixture reproduces a real council document or a private case.
"""

from aiyo_all_countries_shared.intake.domain import Address, Jurisdiction, Parcel
from aiyo_au_nsw_feasibility_report.intake.synthetic import SyntheticResolver

from aiyo_all_countries_shared.evidence.domain import Control, EvidenceStatus, Finding, Option, Source

AS_OF = '2026-12-15'  # synthetic data cut-off used by every fixture

SOURCES = {
    'SYN-LEP-ZONE': Source('SYN-LEP-ZONE', 'Synthetic LEP zoning map', 'Cl 2.1',
                           '2024-07-01', AS_OF, 'https://example.test/lep/zone'),
    'SYN-LEP-HOB': Source('SYN-LEP-HOB', 'Synthetic LEP height of buildings', 'Cl 4.3',
                          '2024-07-01', AS_OF, 'https://example.test/lep/hob'),
    'SYN-EPI-FSR': Source('SYN-EPI-FSR', 'Synthetic EPI floor space ratio layer', 'Cl 4.4',
                          '2024-07-01', AS_OF, 'https://example.test/epi/fsr'),
    'SYN-DCP-FSR': Source('SYN-DCP-FSR', 'Synthetic DCP floor space ratio clause', 'DCP 4.1',
                          '2023-11-01', AS_OF, 'https://example.test/dcp/fsr'),
    'SYN-FLOOD': Source('SYN-FLOOD', 'Synthetic flood planning layer', 'FP',
                        '2022-02-01', AS_OF, 'https://example.test/risk/flood'),
    'SYN-HERITAGE': Source('SYN-HERITAGE', 'Synthetic heritage layer', 'HE',
                           '2021-05-01', AS_OF, 'https://example.test/risk/heritage'),
    'SYN-DCP-PARK': Source('SYN-DCP-PARK', 'Synthetic DCP parking rate', 'DCP 7.2',
                           '2023-11-01', AS_OF, 'https://example.test/dcp/parking'),
}

_DEMO_A = Jurisdiction('TEST-A', True, 'Synthetic screening available')
_DEMO_B = Jurisdiction('TEST-B', False, 'Outside synthetic pilot coverage')
_DEMO_C = Jurisdiction('TEST-C', True, 'Synthetic screening available')
_DEMO_D = Jurisdiction('TEST-D', True, 'Synthetic screening available')


def _confirmed(source_id, value):
    return Finding(source_id, EvidenceStatus.CONFIRMED, value)


CONTROLS = {
    'TEST-A': (
        Control('zoning', True, (_confirmed('SYN-LEP-ZONE', 'R2 Low Density Residential'),)),
        Control('height', True, (_confirmed('SYN-LEP-HOB', '9.0 m'),)),
        Control('fsr', True, (_confirmed('SYN-EPI-FSR', '0.5'), _confirmed('SYN-DCP-FSR', '1.0'))),
        Control('flood', True, (Finding('SYN-FLOOD', EvidenceStatus.UNKNOWN, '',
                                        'Layer request timed out'),)),
        Control('heritage', True, (Finding('SYN-HERITAGE', EvidenceStatus.CONFIRMED_ABSENT),)),
        Control('parking', False, (_confirmed('SYN-DCP-PARK', '1 space per dwelling'),)),
    ),
    'TEST-C': (
        Control('zoning', True, (_confirmed('SYN-LEP-ZONE', 'SP2 Infrastructure'),)),
        Control('height', True, (_confirmed('SYN-LEP-HOB', '9.0 m'),)),
    ),
    'TEST-D': (
        Control('zoning', True, (_confirmed('SYN-LEP-ZONE', 'R2 Low Density Residential'),)),
        Control('height', True, (_confirmed('SYN-LEP-HOB', '9.0 m'),)),
        Control('fsr', True, (_confirmed('SYN-EPI-FSR', '0.5'),)),
        Control('flood', True, (Finding('SYN-FLOOD', EvidenceStatus.CONFIRMED_ABSENT),)),
        Control('heritage', True, (Finding('SYN-HERITAGE', EvidenceStatus.CONFIRMED_ABSENT),)),
    ),
}

_OPTIONS = {
    'TEST-A': (
        Option('Secondary dwelling (granny flat)', ('zoning', 'height', 'flood'),
               'Permitted in R2; depends on the flood check'),
        Option('Dual occupancy', ('zoning', 'height', 'fsr', 'flood'),
               'Depends on FSR and the flood check'),
        Option('Multi-dwelling housing', ('zoning', 'height', 'fsr', 'flood'),
               'Depends on FSR and the flood check'),
    ),
    'TEST-C': (
        Option('Secondary dwelling (granny flat)', ('zoning',),
               'Checked against zoning',
               'Zoning SP2 does not permit residential dwellings'),
        Option('Dual occupancy', ('zoning',), 'Checked against zoning',
               'Zoning SP2 does not permit residential dwellings'),
        Option('Multi-dwelling housing', ('zoning',), 'Checked against zoning',
               'Zoning SP2 does not permit residential dwellings'),
    ),
    'TEST-D': (
        Option('Secondary dwelling (granny flat)', ('zoning', 'height', 'flood'),
               'Permitted in R2 with a clear flood check'),
        Option('Dual occupancy', ('zoning', 'height', 'fsr'), 'Permitted in R2 within the FSR'),
        Option('Multi-dwelling housing', ('zoning', 'height', 'fsr'), 'Checked against zoning',
               'Site area below the minimum for multi-dwelling housing'),
    ),
}


class SyntheticEvidence:
    def known(self, jurisdiction: str) -> bool:
        return jurisdiction in CONTROLS

    def controls(self, jurisdiction: str) -> tuple[Control, ...]:
        return CONTROLS.get(jurisdiction, ())

    def options(self, jurisdiction: str, purpose: str) -> tuple[Option, ...]:
        return _OPTIONS.get(jurisdiction, ())


class ScreeningResolver(SyntheticResolver):
    """G0 addresses plus two extra synthetic addresses for the G1 cases."""

    _extra = (
        Address('5 Clean Lane', 'synthetic-v1', (Parcel('5/DP100', _DEMO_D),)),
        Address('6 Excluded Lane', 'synthetic-v1', (Parcel('6/DP100', _DEMO_C),)),
    )

    def resolve(self, query: str) -> Address | None:
        found = super().resolve(query)
        if found:
            return found
        for address in self._extra:
            if query.casefold() == address.canonical.casefold():
                return address
            for parcel in address.parcels:
                if query.casefold() == parcel.parcel_id.casefold():
                    return Address(address.canonical, address.source, (parcel,))
        return None
