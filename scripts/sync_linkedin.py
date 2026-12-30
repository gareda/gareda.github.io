import json
import os
from contextlib import closing
from http.client import HTTPSConnection, HTTPException
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlencode

from scripts.build import SRC, load


DOMAIN = 'POSITIONS'
PERIOD_SEPARATOR = ' — '


def fetch_positions(connection, token):
    headers = {
        'Authorization': f'Bearer {token}',
        'LinkedIn-Version': '202312',
        'X-Restli-Protocol-Version': '2.0.0',
    }
    positions = []
    # LinkedIn counts pages in `start`; `paging.total` can underestimate them.
    for start in range(100):
        query = urlencode({'q': 'criteria', 'domain': DOMAIN, 'start': start})
        connection.request('GET', f'/rest/memberSnapshotData?{query}', headers=headers)
        with connection.getresponse() as response:
            if response.status != 200:
                body = response.read() if response.status == 404 else b''
                if any(marker in body for marker in (
                    b'No data found for this memberId', b'No data found for this domain and memberId',
                )):
                    break
                if response.status in (401, 403):
                    raise ValueError(f'LinkedIn devolvió HTTP {response.status}. Revisa el permiso y la vigencia del token.')
                raise ValueError(f'LinkedIn devolvió HTTP {response.status}.')
            try:
                elements = json.load(response)['elements']
                element, = elements
                rows = element['snapshotData']
                if element['snapshotDomain'] != DOMAIN or not isinstance(rows, list):
                    raise ValueError
            except (KeyError, TypeError, ValueError):
                raise ValueError('LinkedIn devolvió una página de experiencia con formato inesperado.') from None
        positions.extend(rows)
    else:
        raise ValueError('La consulta superó el límite de páginas; no se guarda una trayectoria parcial.')
    if not positions:
        raise ValueError('LinkedIn aún no devolvió puestos; se conserva la trayectoria existente.')
    return positions


def linkedin_experience(positions, previous):
    descriptions = {
        (job['organization'], job['position'], job['period'].partition(PERIOD_SEPARATOR)[0]): job['description']
        for job in previous
    }
    experience = []
    for row in positions:
        try:
            organization = row['Company Name'].strip()
            position = row['Title'].strip()
            start = row['Started On'].strip()
            end = (row.get('Finished On') or '').strip()
            if not all((organization, position, start)):
                raise ValueError
        except (AttributeError, KeyError, TypeError, ValueError):
            raise ValueError('LinkedIn devolvió un puesto sin empresa, cargo o fecha de inicio válidos.') from None
        experience.append({
            'period': PERIOD_SEPARATOR.join((start, end or 'Actualidad')),
            'organization': organization,
            'position': position,
            'description': descriptions.get((organization, position, start), ''),
        })
    return experience


def main():
    token = os.environ.get('LINKEDIN_ACCESS_TOKEN', '').strip()
    if not token:
        raise SystemExit('Configura el secreto LINKEDIN_ACCESS_TOKEN para consultar LinkedIn.')
    try:
        with closing(HTTPSConnection('api.linkedin.com', timeout=30)) as connection:
            positions = fetch_positions(connection, token)
        profile = load('profile')
        experience = linkedin_experience(positions, profile['experience'])
    except (OSError, HTTPException):
        raise SystemExit('No se pudo completar la conexión con LinkedIn.') from None
    except ValueError as error:
        raise SystemExit(str(error)) from None

    if experience == profile['experience']:
        print('La trayectoria no ha cambiado.')
        return

    profile['experience'] = experience
    destination = SRC / 'data/profile.json'
    with TemporaryDirectory(dir=destination.parent) as directory:
        temporary = Path(directory) / destination.name
        temporary.write_text(json.dumps(profile, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
        temporary.replace(destination)
    print('Trayectoria actualizada en src/data/profile.json.')


if __name__ == '__main__':
    main()
