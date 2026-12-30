import io
import json
import unittest
from unittest.mock import Mock

from scripts.build import home, load
from scripts.sync_linkedin import fetch_positions, linkedin_experience


def response(status, data):
    result = io.BytesIO(json.dumps(data).encode('utf8'))
    result.status = status
    return result


def page(*positions):
    return response(200, {
        'elements': [{'snapshotDomain': 'POSITIONS', 'snapshotData': positions}],
        'paging': {'total': 1},
    })


class LinkedInSync(unittest.TestCase):
    def test_reads_all_pages_even_when_total_underestimates_them(self):
        first = {'Title': 'Cargo de prueba 1'}
        second = {'Title': 'Cargo de prueba 2'}
        connection = Mock()
        connection.getresponse.side_effect = [
            page(first), page(second),
            response(404, {'message': 'No data found for this domain and memberId'}),
        ]
        self.assertEqual(fetch_positions(connection, 'token-de-prueba'), [first, second])
        self.assertEqual([call.args[1] for call in connection.request.call_args_list], [
            f'/rest/memberSnapshotData?q=criteria&domain=POSITIONS&start={start}' for start in range(3)
        ])

    def test_rejects_empty_or_incomplete_trajectory(self):
        end = {'message': 'No data found for this memberId'}
        for responses, message in (
            ([response(404, end)], 'aún no devolvió puestos'),
            ([page({'Title': 'Cargo de prueba'}), response(429, {})], 'HTTP 429'),
            ([response(200, {'elements': []})], 'formato inesperado'),
        ):
            with self.subTest(message=message):
                connection = Mock()
                connection.getresponse.side_effect = responses
                with self.assertRaisesRegex(ValueError, message):
                    fetch_positions(connection, 'token-de-prueba')

    def test_only_imports_employment_fields_and_keeps_editorial_descriptions(self):
        current = {'Company Name': 'Empresa de prueba', 'Title': 'Cargo & función', 'Started On': 'Jan 2024',
                   'Finished On': '', 'Description': 'Texto sin revisar', 'Location': 'Ubicación sin revisar'}
        former = dict(current, **{'Started On': 'Apr 2023', 'Finished On': 'Dec 2023'})
        previous = [{'period': 'Jan 2024 — Jan 2025', 'organization': 'Empresa de prueba',
                     'position': 'Cargo & función', 'description': 'Texto editorial'}]
        experience = linkedin_experience([current, former], previous)
        self.assertEqual(experience, [
            {**previous[0], 'period': 'Jan 2024 — Actualidad'},
            {**previous[0], 'period': 'Apr 2023 — Dec 2023', 'description': ''},
        ])
        html = home({**load('profile'), 'experience': experience})
        self.assertIn('Cargo &amp; función', html)
        self.assertIn('<p>Texto editorial</p>', html)
        self.assertNotIn('<p></p>', html)
        self.assertNotIn('sin revisar', html)
