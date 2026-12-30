import re
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin

from build import ROOT, MARK, build, load, render


class Document(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.tags = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


class Portfolio(unittest.TestCase):
    def test_generated_files(self):
        expected = render()
        self.assertTrue({'index.html', 'src/paginas/proyectos.html', 'src/paginas/certificaciones.html', 'src/paginas/eventos.html'} <= expected.keys())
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
            manual = root / 'src/paginas/proyectos/manual.html'
            manual.parent.mkdir(parents=True)
            manual.write_text('manual')
            for enabled in (True, False):
                build(root, enabled)
                listing = (root / 'src/paginas/proyectos.html').read_text()
                cards = [(t, a) for t, a in Document(listing).tags if 'data-sector' in a]
                self.assertEqual(len(cards), len(load('proyectos')))
                for (tag, attrs), item in zip(cards, load('proyectos')):
                    filename = f'proyectos/{item["id"]}.html'
                    self.assertEqual((root / 'src/paginas' / filename).exists(), enabled)
                    self.assertEqual(attrs.get('href'), filename if enabled else None)
                    self.assertEqual(tag, 'a' if enabled else 'article')
                self.assertEqual(manual.read_text(), 'manual')
                if not enabled:
                    self.assertNotIn('Ver proyecto', listing)

    def test_examples_and_credentials(self):
        pages = render()
        for key in ('proyectos', 'eventos', 'certificaciones'):
            text = pages[f'src/paginas/{key}.html']
            self.assertEqual(text.count('Ejemplo ficticio'), sum(i['ejemplo'] for i in load(key)))
        certs = Document(pages['src/paginas/certificaciones.html']).tags
        images = [a['src'] for t, a in certs if t == 'img' and a.get('class') == 'badge']
        self.assertEqual(images, ['../images/certificaciones/' + i['imagen'] for i in load('certificaciones')])
        cards = [a for _, a in certs if a.get('class') == 'card']
        self.assertEqual(len(cards), len(load('certificaciones')))
        for attrs, cert in zip(cards, load('certificaciones')):
            url = cert.get('url') or ''
            self.assertEqual(attrs.get('href'), url if url.startswith('https://') else None)
