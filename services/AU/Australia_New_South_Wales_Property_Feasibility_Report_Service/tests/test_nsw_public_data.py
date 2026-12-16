from http.client import IncompleteRead
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError

from aiyo_au_nsw_feasibility_report.workflows.pilot import run
from aiyo_au_nsw_shared.functions.public_data import FETCH_ATTEMPTS, PublicData, fetch
from aiyo_au_nsw_shared.functions.casepack import casepack_from_dict
from aiyo_au_nsw_shared.functions.synthetic_casepack import SYNTHETIC_CASEPACK_V2


def response(*rows):
    return json.dumps(dict(Application=rows, TotalCount=len(rows))).encode()


ROW = dict(CouncilApplicationNumber='DA21/1234', Council={'CouncilName': 'Sample'},
           CostOfDevelopment=60000000, NumberOfNewDwellings=9,
           Location=[{'Lot': [{'Lot': '10', 'PlanLabel': 'DP900001', 'Section': '1'}]}])


class PortalTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.client = PublicData(Path(temp.name), lambda req: response(ROW))
        self.pack = casepack_from_dict(SYNTHETIC_CASEPACK_V2)

    def test_cache_binds_filters_and_council(self):
        for council in ('Sample', 'Sample', 'Other'):
            rows = self.client.applications(council, ['DA21/1234'])
            self.assertEqual(len(rows), int(council == 'Sample'))
        self.assertEqual([e['cached'] for e in self.client.events], [False, True, False])

    def test_fetch_retries_dropped_connections_but_not_http_errors(self):
        stream = MagicMock()
        stream.__enter__.return_value.read.side_effect = [IncompleteRead(b'x'), b'ok']
        with patch('aiyo_au_nsw_shared.functions.public_data.sleep'), patch('aiyo_au_nsw_shared.functions.public_data.urlopen') as opened:
            opened.return_value = stream
            self.assertEqual(fetch('request'), b'ok')
            self.assertEqual(opened.call_count, 2)
            for error, calls in ((ConnectionResetError(), FETCH_ATTEMPTS), (HTTPError('u', 404, 'x', {}, None), 1)):
                opened.reset_mock()
                opened.side_effect = error
                with self.assertRaises(type(error)):
                    fetch('request')
                self.assertEqual(opened.call_count, calls)

    def test_rejects_truncation(self):
        self.client.transport = lambda req: b'{"TotalCount":2,"Application":[]}'
        with self.assertRaises(ValueError):
            self.client.applications('Sample', ['DA21/1234'])
        self.assertFalse(list(self.client.cache.iterdir()))

    def test_corrupt_or_expired_cache_refetched(self):
        self.client.applications('Sample', ['DA21/1234'])
        file, = self.client.cache.iterdir()
        for key, value in [('at', '2020-01-01T00:00:00+00:00'), ('data', {})]:
            cached = json.loads(file.read_text())
            cached[key] = value
            file.write_text(json.dumps(cached))
            self.client.applications('Sample', ['DA21/1234'])
            self.assertFalse(self.client.events[-1]['cached'])

    def test_lot_filter(self):
        with self.assertRaises(ValueError):
            self.client.lots(["1//DP10' OR 1=1"])
        self.assertFalse(self.client.events)

    def test_conflicts_do_not_change_inputs(self):
        def get(req):
            if 'OnlineDA' in req.full_url:
                return response(ROW)
            return b'{"features":[]}'
        self.client.transport = get
        result = run(self.client, 'Sample', [(self.pack, 'DA21/1234'), (self.pack, None)])
        one, two = result['cases']
        self.assertIn('dwelling_count', one['review'])
        self.assertIn('parcel_scope', one['review'])
        self.assertEqual(one['reported_parcels'], ['10/1/DP900001'])
        self.assertEqual(two['application'], 'out_of_scope')
        self.assertEqual(self.pack.proposal.civ_aud, 18000000)
        self.assertFalse(result['prd_s8_eligible'])
        self.assertFalse(result['release_ready'])

    def test_failed_source_does_not_mean_no_matches(self):
        def offline(req):
            raise TimeoutError()
        self.client.transport = offline
        result = run(self.client, 'Sample', [(self.pack, 'DA21/1234')])
        self.assertEqual(result['cases'][0]['application'], 'unavailable')
        self.assertEqual(result['maps']['10//DP900001']['status'], 'unavailable')
        self.assertEqual(len(result['errors']), 2)

    def test_multiple_layers_are_preserved(self):
        def get(req):
            if '/8/query' in req.full_url:
                return b'{"features":[{"attributes":{"lotidstring":"10//DP900001"},"geometry":{"rings":[[[1,2]]]}}]}'
            return b'{"features":[{"attributes":{"LABEL":"A"}},{"attributes":{"LABEL":"B"}}]}'
        self.client.transport = get
        result = run(self.client, 'Sample', [(self.pack, None)])
        zone = result['maps']['10//DP900001']['zone']
        self.assertEqual(zone['status'], 'multiple')
        self.assertEqual(len(zone['features']), 2)
