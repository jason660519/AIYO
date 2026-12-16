"""Synthetic `nsw-casepack.v2` sample used by the tests of several services."""

SYNTHETIC_CASEPACK_V2 = {
    'version': 'nsw-casepack.v2',
    'jurisdiction': {'code': 'TEST-NSW-WEST', 'supported': True, 'reason': 'Synthetic council'},
    'as_of': '2026-12-15',
    'address': {
        'canonical': '10 Synthetic Avenue, Sampletown NSW 2750',
        'source': 'synthetic-v1',
        'parcels': ['10//DP900001'],
    },
    'provenance': {
        'data_source': 'Synthetic test casepack',
        'verification': 'not_verified',
        'release_ready': False,
    },
    'sources': [
        {
            'source_id': 'SYN-ZONE',
            'title': 'Synthetic Zoning Layer',
            'clause': 'Cl 2.2',
            'effective_date': '2025-01-01',
            'retrieved_at': '2026-12-15',
            'url': 'https://example.test/zone',
        },
        {
            'source_id': 'SYN-HOB',
            'title': 'Synthetic Height of Buildings Map',
            'clause': 'Cl 4.3',
            'effective_date': '2025-01-01',
            'retrieved_at': '2026-12-15',
            'url': 'https://example.test/hob',
        },
        {
            'source_id': 'SYN-FSR',
            'title': 'Synthetic Floor Space Ratio Map',
            'clause': 'Cl 4.4',
            'effective_date': '2025-01-01',
            'retrieved_at': '2026-12-15',
            'url': 'https://example.test/fsr',
        },
    ],
    'controls': [
        {
            'name': 'zoning',
            'critical': True,
            'findings': [{'source_id': 'SYN-ZONE', 'status': 'confirmed', 'value': 'R4 High Density'}],
        },
        {
            'name': 'height',
            'critical': True,
            'findings': [{'source_id': 'SYN-HOB', 'status': 'confirmed', 'value': '24.0 m'}],
        },
        {
            'name': 'fsr',
            'critical': True,
            'findings': [{'source_id': 'SYN-FSR', 'status': 'confirmed', 'value': '2.5:1'}],
        },
    ],
    'options': [
        {
            'name': 'Residential flat building',
            'requires': ['zoning', 'height', 'fsr'],
            'basis': 'Synthetic permissible use',
        },
    ],
    'pathway': 'local_da',
    'proposal': {
        'height_m': 22.0,
        'storeys': 7,
        'fsr': 2.2,
        'dwellings': 40,
        'parking': 48,
        'submitted_on': '2022-02-01',
        'civ_qs_ref': 'synthetic-qs',
        'civ_aud': 18_000_000,
        'edc_aud': 19_000_000,
        'building_type': 'residential_flat_building',
        'affordable_ratio': 0.0,
        'region': 'greater_sydney',
        'category': 'general',
        'ministerial_ssd': False,
    },
}
