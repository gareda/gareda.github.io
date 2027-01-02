import re
import posixpath
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urldefrag, urljoin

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
        self.assertIn('<p class="job-description">Primera línea<br>Segunda línea &lt;segura&gt;</p>', home(profile))
        self.assertIn('<p class="organization">Organización</p><h3>Puesto</h3>', home(profile))

    def test_professional_trajectory_has_no_introductory_description(self):
        profile = load('profile')
        page = home(profile)
        self.assertIn('<section class="block" id="experiencia"><h2>Experiencia</h2><div class="timeline"><article', page)
        for filename, document in render().items():
            nav = document.split('<nav aria-label="Principal">', 1)[1].split('</nav>', 1)[0]
            if filename == 'index.html':
                self.assertRegex(nav, r'href="#inicio"[^>]*>Inicio</a>')
                self.assertIn('id="inicio"', document)
                self.assertIn('href="#inicio" aria-label=', document)
            else:
                self.assertIn('>Inicio</a>', nav)
            experience_href = '#experiencia' if filename == 'index.html' else f'{posixpath.relpath("index.html", posixpath.dirname(filename))}#experiencia'
            experience_link = f'href="{experience_href}">Experiencia</a>'
            self.assertLess(nav.index('>Inicio</a>'), nav.index(experience_link), filename)
            self.assertLess(nav.index(experience_link), nav.index('>Proyectos</a>'), filename)
        self.assertNotIn('Desplázate para continuar', page)
        self.assertEqual(page.count('class="job"'), len(profile['experience']))
        self.assertEqual(page.count('data-current="true"'), sum('Actualmente' in job['period'] for job in profile['experience']))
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
                    path, fragment = urldefrag(url)
                    if not path:
                        self.assertIn(fragment, [a.get('id') for _, a in tags])
                    elif path.endswith('.html'):
                        self.assertIn(urljoin(name, path), pages)
                    else:
                        self.assertTrue((ROOT / urljoin(name, path)).is_file(), url)
        css = ROOT / 'src/css/main.css'
        for font in re.findall(r"url\('([^']+)'\)", css.read_text()):
            self.assertTrue((css.parent / font).is_file(), font)

    def test_projects_have_no_filter(self):
        for enabled in (True, False):
            for name, text in render(enabled).items():
                self.assertNotIn('filters.js', text, name)
                self.assertNotIn('data-sector', text, name)
                if name == 'index.html':
                    self.assertNotIn('<select', text)
                    self.assertNotIn('<output', text)
                    project_section = text.split('<section class="block" id="proyectos">', 1)[1].split('</section>', 1)[0]
                    cards = [attrs for tag, attrs in Document(project_section).tags if attrs.get('class') == 'card']
                    self.assertEqual(len(cards), len(load('projects')))

    def test_details_switch(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            manual = root / 'src/pages/projects/manual.html'
            manual.parent.mkdir(parents=True)
            manual.write_text('manual')
            for enabled in (True, False):
                build(root, enabled)
                home = (root / 'index.html').read_text()
                listing = (root / 'src/pages/projects.html').read_text()
                project_section = home.split('<section class="block" id="proyectos">', 1)[1].split('</section>', 1)[0]
                cards = [(t, a) for t, a in Document(project_section).tags if a.get('class') == 'card']
                self.assertEqual(len(cards), len(load('projects')))
                self.assertNotIn('data-sector', listing)
                self.assertIn('../../index.html#proyectos', listing)
                for (tag, attrs), item in zip(cards, load('projects')):
                    filename = f'projects/{item["id"]}.html'
                    self.assertEqual((root / 'src/pages' / filename).exists(), enabled)
                    self.assertEqual(attrs.get('href'), f'src/pages/{filename}' if enabled else None)
                    self.assertEqual(tag, 'a' if enabled else 'article')
                self.assertEqual(manual.read_text(), 'manual')
                if not enabled:
                    self.assertNotIn('class="action">Ver proyecto', home)

    def test_examples_and_credentials(self):
        pages = render()
        text = pages['index.html']
        self.assertEqual(text.count('Ejemplo ficticio'), sum(
            i['isExample'] for key in ('projects', 'events', 'certifications') for i in load(key)
        ))
        cert_section = text.split('<section class="block" id="certificaciones">', 1)[1].split('</section>', 1)[0]
        self.assertIn('<div class="grid">', cert_section)
        certs = Document(cert_section).tags
        images = [a['src'] for t, a in certs if t == 'img' and a.get('class') == 'badge']
        self.assertEqual(images, ['src/images/certifications/' + i['image'] for i in load('certifications')])
        cards = [a for _, a in certs if a.get('class') == 'card']
        self.assertEqual(len(cards), len(load('certifications')))
        for attrs, cert in zip(cards, load('certifications')):
            url = cert.get('url') or ''
            self.assertEqual(attrs.get('href'), url if url.startswith('https://') else None)
