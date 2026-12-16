"""Residential terms from the Penrith LEP 2010 Land Use Table.

Based on content from the New South Wales Legislation website at 14 December 2026
(CC BY 4.0). Only residential terms are recorded. For the latest information go to
https://legislation.nsw.gov.au.
"""

from datetime import date, timedelta

from aiyo_au_nsw_shared.functions.land_use import LandUse, RESIDENTIAL_GROUP, ZoneTable

INSTRUMENT = 'Penrith Local Environmental Plan 2010'
VERSION_DATE = '2026-11-17'
RETRIEVED_ON = '2026-12-14'
URL = 'https://legislation.nsw.gov.au/view/html/inforce/current/epi-2010-0540'
# The table is re-read at least this often; later screenings get no verdict.
MAX_AGE = timedelta(days=90)

_PERMITTED = {
    'R1': ('dwelling house', 'multi dwelling housing', 'residential flat building',
           'shop top housing', RESIDENTIAL_GROUP),
    'R2': ('dual occupancy', 'dwelling house', 'secondary dwelling', 'shop top housing'),
    'R3': ('dual occupancy', 'dwelling house', 'multi dwelling housing', 'secondary dwelling',
           'shop top housing'),
    'R4': (RESIDENTIAL_GROUP, 'shop top housing'),
    'E1': ('shop top housing',),
    'E2': (),
    'MU1': (RESIDENTIAL_GROUP, 'shop top housing'),
}


class PenrithLandUseTables:
    def zone_table(self, instrument: str, zone: str, as_of: str) -> ZoneTable | None:
        if instrument != INSTRUMENT or zone not in _PERMITTED:
            return None
        stale_after = date.fromisoformat(RETRIEVED_ON) + MAX_AGE
        if not date.fromisoformat(VERSION_DATE) <= date.fromisoformat(as_of) <= stale_after:
            return None
        return ZoneTable(INSTRUMENT, zone, VERSION_DATE, RETRIEVED_ON, URL,
                         frozenset(_PERMITTED[zone]), frozenset(), LandUse.PROHIBITED)
