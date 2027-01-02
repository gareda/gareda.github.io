"""Generador del porfolio. Solo requiere la biblioteca estándar."""
import json
import posixpath
import re
from html import escape as esc
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'src'
MARK = '<!-- Generado por build.py -->'
NAV = {'index': 'Inicio', 'projects': 'Proyectos', 'certifications': 'Certificaciones', 'events': 'Eventos'}
ROUTES = {key: 'index.html' if key == 'index' else f'src/pages/{key}.html' for key in NAV}
ICONS = {
    'arrow': 'M4 12h16m-7-7 7 7-7 7',
    'down': 'M12 5v14m-7-7 7 7 7-7',
    'external': 'M5 19 19 5M6 5h13v13',
    'cloud': 'M6 19a5 5 0 0 1-.9-9.92A7 7 0 0 1 18.8 10 4.5 4.5 0 0 1 18 19Z',
    'devops': 'M12 12C9 8 8 7 6 7a5 5 0 0 0 0 10c4 0 8-10 12-10a5 5 0 0 1 0 10c-2 0-3-1-6-5Z',
    'layers': 'M2 7 12 2 22 7 12 12Z M2 12l10 5 10-5 M2 17l10 5 10-5',
    'mic': 'M9 5a3 3 0 1 1 6 0v7a3 3 0 1 1-6 0ZM5 10v2a7 7 0 0 0 14 0v-2M12 19v3',
}


def icon(key):
    return f'<svg aria-hidden="true" class="icon" viewBox="0 0 24 24"><path d="{ICONS[key]}"/></svg>'


def load(key):
    data = json.loads((SRC / 'data' / f'{key}.json').read_text(encoding='utf8'))
    fields = {
        'projects': ('id name summary sector responsibility details', 'size scope classification technologies'),
        'certifications': ('name issuer image', 'date status expirationDate url'),
        'events': ('name session', 'date location role with url'),
    }
    if key in fields:
        required, optional = fields[key]
        if not isinstance(data, list):
            raise ValueError(f'{key}: se esperaba una lista')
        for n, item in enumerate(data, 1):
            unknown = set(item) - set(required.split() + optional.split() + ['isExample'])
            if unknown or not all(item.get(k) for k in required.split()):
                raise ValueError(f'{key} #{n}: revisa los campos obligatorios y desconocidos {unknown}')
            if not isinstance(item.get('technologies', []), list):
                raise ValueError(f'{key} #{n}: technologies must be a list')
    return data


def link(value):
    parsed = urlsplit(value)
    if parsed.scheme != 'https' or not parsed.hostname or re.search(r'\s|[\[\]]', value):
        raise ValueError(f'URL no válida: {value}')
    return esc(value)


def social(profile, labels=False, prefix='src/'):
    images = {'LinkedIn': 'linkedin', 'GitHub': 'github-light'}
    return ''.join(f'<a href="{link(url)}" aria-label="{esc(name)}">'
                   f'<img src="{prefix}images/icons/{images[name]}.svg" width="22" height="22" alt="">'
                   f'{esc(name) if labels else ""}</a>' for name, url in profile['socialLinks'].items())


def page(section, title, description, body, profile, base, filename):
    folder = posixpath.dirname(filename)
    prefix = posixpath.relpath('src', folder) + '/'
    home_url = posixpath.relpath(ROUTES['index'], folder)
    experience_href = '#experiencia' if filename == ROUTES['index'] else f'{home_url}#experiencia'
    section_hrefs = {
        'projects': '#proyectos' if filename == ROUTES['index'] else f'{home_url}#proyectos',
        'certifications': '#certificaciones' if filename == ROUTES['index'] else f'{home_url}#certificaciones',
        'events': '#eventos' if filename == ROUTES['index'] else f'{home_url}#eventos',
    }
    home_href = '#inicio' if filename == ROUTES['index'] else home_url
    header_id = ' id="inicio"' if filename == ROUTES['index'] else ''
    name = esc(profile['firstName'] + ' ' + profile['lastName'])
    title = f'{name} · {title}' if section == 'index' else f'{title} · {name}'
    nav = ''
    for key, label in NAV.items():
        current = ' aria-current="page"' if filename == ROUTES[key] else (' aria-current="location"' if section == key else '')
        href = section_hrefs.get(key, '#inicio' if filename == ROUTES['index'] else posixpath.relpath(ROUTES[key], folder))
        nav += f'<a href="{href}"{current}>{label}</a>'
        if key == 'index':
            nav += f'<a href="{experience_href}">Experiencia</a>'
    scroll_script = f'  <script defer src="{prefix}scroll.js"></script>\n' if section == 'index' else ''
    return f'''<!doctype html>
{MARK}
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{description}">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{description}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{base}/{filename}">
  <meta property="og:image" content="{base}/src/images/photo.jpg">
  <meta property="og:image:alt" content="{name}">
  <meta name="twitter:card" content="summary">
  <link rel="icon" href="{prefix}images/photo.jpg">
  <link rel="stylesheet" href="{prefix}css/main.css">
{scroll_script}  </head>
<body>
  <a class="skip" href="#contenido">Saltar al contenido</a>
  <header{header_id}><div class="wrap bar">
    <a class="logo" href="{home_href}" aria-label="{name}, inicio">{name[0]}{esc(profile['lastName'][0])}<span>.</span></a>
    <nav aria-label="Principal">{nav}</nav>
    <a class="button outline" href="#contacto">Contacto {icon('external')}</a>
  </div></header>
  <main class="wrap" id="contenido">{body}</main>
  <footer class="wrap" id="contacto" tabindex="-1">
    <h2>Contacto</h2><div class="social">{social(profile, True, prefix)}</div>
  </footer>
</body>
</html>
'''


def home(p, projects=None, certifications=None, events=None, details=True):
    if projects is None:
        projects = load('projects')
    if certifications is None:
        certifications = load('certifications')
    if events is None:
        events = load('events')
    roles = ''.join(f'<b>{esc(item["role"])}</b>' for item in p['specialties'])
    jobs = []
    for job in p['experience']:
        text = esc(job['description']).replace('\r\n', '\n').replace('\r', '\n').replace('\n', '<br>')
        description = f'<p class="job-description">{text}</p>' if text else ''
        current = ' data-current="true"' if 'Actualmente' in job['period'] else ''
        jobs.append(f'''<article class="job"{current}><strong>{esc(job['period'])}</strong><div>
      <p class="organization">{esc(job['organization'])}</p><h3>{esc(job['position'])}</h3>{description}</div></article>''')
    project_cards = ''.join(
        project(item, f'src/pages/projects/{item["id"]}.html' if details else '')
        for item in projects
    )
    sectors = sorted({item['sector'] for item in projects})
    options = ''.join(f'<option>{esc(sector)}</option>' for sector in sectors)
    project_filters = f'''<label hidden>Sector <select><option value="">Todos los sectores</option>{options}</select></label>
      <output aria-live="polite"></output><script defer src="src/filters.js"></script>''' if sectors else ''
    certification_cards = ''.join(credential_or_event(item, True, 'src/') for item in certifications)
    event_cards = ''.join(credential_or_event(item, False, 'src/') for item in events)
    return f'''
    <section class="hero">
      <div>
        <p class="intro">Hola, soy</p>
        <h1>{esc(p['firstName'])}<br>{esc(p['lastName'])}</h1>
        <p class="roles">{roles}</p>
        <p class="lead">{esc(p['introduction'])}</p>
        <div class="actions"><a class="button" href="#proyectos">Ver proyectos {icon('arrow')}</a>
          <div class="social">{social(p)}</div></div>
      </div>
      <div class="portrait">
        <img src="src/images/photo.jpg" alt="Retrato de {esc(p['firstName'])} {esc(p['lastName'])}">
        <svg aria-hidden="true" viewBox="0 0 400 400">
          <g transform="rotate(-24 200 200)">
            <path d="M-10 186A255 77 0 1 0 400 186" fill="none" stroke="currentColor" stroke-width="1.6"/>
            <circle cx="-19" cy="274" r="10"/><circle cx="416" cy="270" r="7"/>
          </g>
          <path d="M343 40l12-34m6 48 32-24m-20 45 32-4" stroke="currentColor" stroke-width="6" stroke-linecap="round"/>
        </svg>
      </div>
    </section>
    <section class="block" id="experiencia"><h2>Experiencia</h2><div class="timeline">{''.join(jobs)}</div></section>
    <section class="block" id="proyectos"><h2>Proyectos</h2>{project_filters}<div class="grid two-column">{project_cards}</div></section>
    <section class="block" id="certificaciones"><h2>Certificaciones</h2><div class="grid">{certification_cards}</div></section>
    <section class="block" id="eventos"><h2>Eventos</h2><div class="grid two-column">{event_cards}</div></section>
    '''


def example(item):
    if type(item['isExample']) is not bool:
        raise ValueError('isExample must be true or false')
    return '<strong class="example">Ejemplo ficticio</strong>' if item['isExample'] else ''


def card(item, content, url='', attributes=''):
    tag = 'a' if url else 'article'
    dest = f' href="{url}"' if url else ''
    return f'<{tag} class="card"{dest}{attributes}>{example(item)}{content}</{tag}>'


def project(item, url='', detail=False):
    tags = ''.join(f'<li>{esc(item[k])}</li>' for k in ('sector', 'size', 'scope', 'classification') if item.get(k))
    tech = ' · '.join(map(esc, item.get('technologies', [])))
    title = esc(item['name'])
    summary = f'''<ul>{tags}</ul><p>{esc(item['summary'])}</p>
      <p><b>Responsabilidad:</b> {esc(item['responsibility'])}</p><p>{tech}</p>'''
    if detail:
        return f'''<article class="detail"><a href="../../../index.html#proyectos">← Volver a proyectos</a>
          {example(item)}<h1>{title}</h1>{summary}<h2>El proyecto</h2><p>{esc(item['details'])}</p></article>'''
    action = f'<b class="action">Ver proyecto {icon("arrow")}</b>' if url else ''
    return card(item, f'<h2>{title}</h2>{summary}{action}', url, f' data-sector="{esc(item["sector"])}"')


def credential_or_event(item, cert, prefix='../'):
    url = item.get('url')
    heading = f'<h2>{esc(item["name"])}</h2>'
    if cert:
        image = item['image']
        if not re.fullmatch(r'[\w-]+\.(png|svg|jpe?g|webp)', image) or not (SRC / 'images/certifications' / image).is_file():
            raise ValueError(f'Insignia no válida o ausente: {image}')
        visual = f'<img class="badge" src="{prefix}images/certifications/{image}" width="148" height="148" alt="">'
        keys = ('issuer', 'date', 'status', 'expirationDate')
        text = ''
        if not url or url == '[URL_DE_ACREDITACIÓN]':
            url = None
            text = '<p>[URL_DE_ACREDITACIÓN]</p>'
        label = 'Ver acreditación'
    else:
        visual = f'<i>{icon("mic")}</i>'
        keys = ('date', 'location', 'role', 'with')
        text = f'<p>{esc(item["session"])}</p>'
        label = 'Ver evento'
    meta = ' · '.join(esc(item[k]) for k in keys if item.get(k))
    action = f'<b class="action">{label} {icon("external")}</b>' if url else ''
    content = f'{visual}{heading}<p>{meta}</p>{text}{action}'
    return card(item, content, link(url) if url else '')


def render(details=None):
    config, p = load('config'), load('profile')
    if details is None:
        details = config['projectDetails']
    if type(details) is not bool:
        raise ValueError('projectDetails must be true or false')
    pages = {}

    def add(key, title, description, body, filename=None):
        filename = filename or ROUTES[key]
        pages[filename] = page(key, title, description, body, p, link(config['siteUrl']), filename)

    projects = load('projects')
    certifications, events = load('certifications'), load('events')
    add('index', esc(p['specialties'][0]['role']), esc(p['introduction']), home(p, projects, certifications, events, details))
    ids = set()
    for item in projects:
        slug = item['id']
        if slug in ids or not re.fullmatch('[a-z0-9]+(-[a-z0-9]+)*', slug):
            raise ValueError(f'Identificador inválido o repetido: {slug}')
        ids.add(slug)
        filename = f'src/pages/projects/{slug}.html'
        if details:
            prefix = 'Ejemplo ficticio: ' if item['isExample'] else ''
            add('projects', prefix + esc(item['name']), prefix + esc(item['summary']), project(item, detail=True), filename)
    sections = [
        ('projects', 'Proyectos', 'Los proyectos están ahora en la página principal.', '#proyectos'),
        ('certifications', 'Certificaciones', 'Las certificaciones están ahora en la página principal.', '#certificaciones'),
        ('events', 'Eventos', 'Los eventos están ahora en la página principal.', '#eventos'),
    ]
    for key, title, desc, fragment in sections:
        add(key, title, desc, f'''<section class="listing"><h1>{title}</h1><p>{desc}</p>
        <a class="button" href="../../index.html{fragment}">Ver {title.lower()}</a></section>''')
    return pages


def build(root=ROOT, details=None):
    pages = render(details)
    for path in root.glob('src/pages/projects/*.html'):
        relative = path.relative_to(root).as_posix()
        if MARK not in path.read_text(encoding='utf8').splitlines()[:2]:
            if relative in pages:
                raise ValueError(f'Archivo manual: {path}')
        elif relative not in pages:
            path.unlink()
    for filename, html in pages.items():
        (root / filename).parent.mkdir(parents=True, exist_ok=True)
        (root / filename).write_text(html, encoding='utf8')


if __name__ == '__main__':
    build()
