import re
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin

from scripts.build import ROOT, MARK, build, home, load, render


class Document(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.tags = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


class Portfolio(unittest.TestCase):
    def test_internal_schema_uses_english_keys(self):
        self.assertEqual(set(load('config')), {'siteUrl', 'projectDetails'})
        profile = load('profile')
        self.assertTrue({'firstName', 'lastName', 'introduction', 'specialties', 'experience', 'socialLinks'} <= profile.keys())
        for key in ('projects', 'certifications', 'events'):
            for item in load(key):
                self.assertIn('isExample', item)
                self.assertNotIn('ejemplo', item)

    def test_experience_description_line_breaks(self):
        profile = {
            'firstName': 'Nombre',
            'lastName': 'Apellido',
            'introduction': '',
            'specialties': [],
            'experience': [{
                'period': 'Periodo',
                'position': 'Puesto',
                'organization': 'Organización',
                'description': 'Primera línea\r\nSegunda línea <segura>',
            }],
            'socialLinks': {},
        }
        self.assertIn('<p>Primera línea<br>Segunda línea &lt;segura&gt;</p>', home(profile))

    def test_professional_trajectory_has_no_introductory_description(self):
        profile = load('profile')
        page = home(profile)
        self.assertIn('<section class="block" id="trayectoria"><h2>Trayectoria profesional</h2><article', page)
        self.assertNotIn('Vivo y respiro tecnología', page)

    def test_generated_files(self):
        expected = render()
        self.assertTrue({'index.html', 'src/pages/projects.html', 'src/pages/certifications.html', 'src/pages/events.html'} <= expected.keys())
        for name, text in expected.items():
            self.assertEqual((ROOT / name).read_text(), text, name)
        for path in ROOT.rglob('*.html'):
            if MARK in path.read_text().splitlines()[:2]:
                self.assertIn(path.relative_to(ROOT).as_posix(), expected)

    def test_links_and_structure(self):
        for enabled in (True, False):
            pages = render(enabled)
            for name, text in pages.items():
                tags = Document(text).tags
                self.assertEqual(sum(tag == 'h1' for tag, _ in tags), 1, name)
                self.assertEqual(sum('aria-current' in a for _, a in tags), 1, name)
                for tag, attrs in tags:
                    if tag == 'img':
                        self.assertIn('alt', attrs)
                    url = attrs.get('href', attrs.get('src'))
                    if url is None or url.startswith('https://'):
                        continue
                    self.assertTrue(url and '[' not in url, name)
                    if url.startswith('#'):
                        self.assertIn(url[1:], [a.get('id') for _, a in tags])
                    elif url.endswith('.html'):
                        self.assertIn(urljoin(name, url), pages)
                    else:
                        self.assertTrue((ROOT / urljoin(name, url)).is_file(), url)
        css = ROOT / 'src/css/main.css'
        for font in re.findall(r"url\('([^']+)'\)", css.read_text()):
            self.assertTrue((css.parent / font).is_file(), font)

    def test_details_switch(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            manual = root / 'src/pages/projects/manual.html'
            manual.parent.mkdir(parents=True)
            manual.write_text('manual')
            for enabled in (True, False):
                build(root, enabled)
                listing = (root / 'src/pages/projects.html').read_text()
                cards = [(t, a) for t, a in Document(listing).tags if 'data-sector' in a]
                self.assertEqual(len(cards), len(load('projects')))
                for (tag, attrs), item in zip(cards, load('projects')):
                    filename = f'projects/{item["id"]}.html'
                    self.assertEqual((root / 'src/pages' / filename).exists(), enabled)
                    self.assertEqual(attrs.get('href'), filename if enabled else None)
                    self.assertEqual(tag, 'a' if enabled else 'article')
                self.assertEqual(manual.read_text(), 'manual')
                if not enabled:
                    self.assertNotIn('Ver proyecto', listing)

    def test_examples_and_credentials(self):
        pages = render()
        for key in ('projects', 'events', 'certifications'):
            text = pages[f'src/pages/{key}.html']
            self.assertEqual(text.count('Ejemplo ficticio'), sum(i['isExample'] for i in load(key)))
        certs = Document(pages['src/pages/certifications.html']).tags
        images = [a['src'] for t, a in certs if t == 'img' and a.get('class') == 'badge']
        self.assertEqual(images, ['../images/certifications/' + i['image'] for i in load('certifications')])
        cards = [a for _, a in certs if a.get('class') == 'card']
        self.assertEqual(len(cards), len(load('certifications')))
        for attrs, cert in zip(cards, load('certifications')):
            url = cert.get('url') or ''
            self.assertEqual(attrs.get('href'), url if url.startswith('https://') else None)
