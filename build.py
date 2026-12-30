"""Generador del porfolio. Solo requiere la biblioteca estándar."""
import json
import posixpath
import re
from html import escape as esc
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
SRC = ROOT / 'src'
MARK = '<!-- Generado por build.py -->'
NAV = {'index': 'Inicio', 'proyectos': 'Proyectos', 'certificaciones': 'Certificaciones', 'eventos': 'Eventos'}
ROUTES = {key: 'index.html' if key == 'index' else f'src/paginas/{key}.html' for key in NAV}
ICONS = {
    'arrow': 'M4 12h16m-7-7 7 7-7 7',
    'external': 'M5 19 19 5M6 5h13v13',
    'cloud': 'M6 19a5 5 0 0 1-.9-9.92A7 7 0 0 1 18.8 10 4.5 4.5 0 0 1 18 19Z',
    'devops': 'M12 12C9 8 8 7 6 7a5 5 0 0 0 0 10c4 0 8-10 12-10a5 5 0 0 1 0 10c-2 0-3-1-6-5Z',
    'layers': 'M2 7 12 2 22 7 12 12Z M2 12l10 5 10-5 M2 17l10 5 10-5',
    'mic': 'M9 5a3 3 0 1 1 6 0v7a3 3 0 1 1-6 0ZM5 10v2a7 7 0 0 0 14 0v-2M12 19v3',
}


def icon(key):
    return f'<svg aria-hidden="true" class="icon" viewBox="0 0 24 24"><path d="{ICONS[key]}"/></svg>'


def load(key):
    data = json.loads((SRC / 'datos' / f'{key}.json').read_text(encoding='utf8'))
    fields = {
        'proyectos': ('id nombre resumen sector responsabilidad detalle', 'tamano ambito clasificacion tecnologias'),
        'certificaciones': ('nombre entidad imagen', 'fecha estado caducidad url'),
        'eventos': ('nombre sesion', 'fecha lugar papel con url'),
    }
    if key in fields:
        required, optional = fields[key]
        if not isinstance(data, list):
            raise ValueError(f'{key}: se esperaba una lista')
        for n, item in enumerate(data, 1):
            unknown = set(item) - set(required.split() + optional.split() + ['ejemplo'])
            if unknown or not all(item.get(k) for k in required.split()):
                raise ValueError(f'{key} #{n}: revisa los campos obligatorios y desconocidos {unknown}')
            if not isinstance(item.get('tecnologias', []), list):
                raise ValueError(f'{key} #{n}: tecnologias debe ser una lista')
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
                   f'{esc(name) if labels else ""}</a>' for name, url in profile['redes'].items())


def page(section, title, description, body, profile, base, filename):
    folder = posixpath.dirname(filename)
    prefix = posixpath.relpath('src', folder) + '/'
    home_url = posixpath.relpath(ROUTES['index'], folder)
    name = esc(profile['nombre'] + ' ' + profile['apellidos'])
    title = f'{name} · {title}' if section == 'index' else f'{title} · {name}'
    nav = ''
    for key, label in NAV.items():
        current = ' aria-current="page"' if filename == ROUTES[key] else (' aria-current="location"' if section == key else '')
        href = posixpath.relpath(ROUTES[key], folder)
        nav += f'<a href="{href}"{current}>{label}</a>'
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
</head>
<body>
  <a class="skip" href="#contenido">Saltar al contenido</a>
  <header><div class="wrap bar">
    <a class="logo" href="{home_url}" aria-label="{name}, inicio">{name[0]}{esc(profile['apellidos'][0])}<span>.</span></a>
    <nav aria-label="Principal">{nav}</nav>
    <a class="button outline" href="#contacto">Contacto {icon('external')}</a>
  </div></header>
  <main class="wrap" id="contenido">{body}</main>
  <footer class="wrap" id="contacto" tabindex="-1">
    <h2>Contacto<span>.</span></h2><div class="social">{social(profile, True, prefix)}</div>
  </footer>
</body>
</html>
'''


def home(p):
    roles = ''.join(f'<b>{esc(item["rol"])}</b>' for item in p['especialidades'])
    skills = ''.join(f'''<article class="card"><div class="row"><i>{icon(item['icono'])}</i>
      <small>0{n}</small></div><h3>{esc(item['titulo'])}</h3><p>{esc(item['descripcion'])}</p></article>'''
                     for n, item in enumerate(p['especialidades'], 1))
    jobs = ''.join(f'''<article class="job"><strong>{esc(j['periodo'])}</strong><div>
      <h3>{esc(j['cargo'])} · {esc(j['organizacion'])}</h3><p>{esc(j['descripcion'])}</p></div></article>'''
                   for j in p['trayectoria'])
    return f'''
    <section class="hero">
      <div>
        <p class="intro">Hola, soy</p>
        <h1>{esc(p['nombre'])}<br>{esc(p['apellidos'])}<span>.</span></h1>
        <p class="roles">{roles}</p>
        <p class="lead">{esc(p['presentacion'])}</p>
        <div class="actions"><a class="button" href="{ROUTES['proyectos']}">Ver proyectos {icon('arrow')}</a>
          <div class="social">{social(p)}</div></div>
      </div>
      <div class="portrait">
        <img src="src/images/photo.jpg" alt="Retrato de {esc(p['nombre'])} {esc(p['apellidos'])}">
        <svg aria-hidden="true" viewBox="0 0 400 400">
          <g transform="rotate(-24 200 200)">
            <path d="M-10 186A255 77 0 1 0 400 186" fill="none" stroke="currentColor" stroke-width="1.6"/>
            <circle cx="-19" cy="274" r="10"/><circle cx="416" cy="270" r="7"/>
          </g>
          <path d="M343 40l12-34m6 48 32-24m-20 45 32-4" stroke="currentColor" stroke-width="6" stroke-linecap="round"/>
        </svg>
      </div>
    </section>
    <section class="block"><h2>Especialidades<span>.</span></h2><div class="grid">{skills}</div></section>
    <section class="block"><h2>Trayectoria profesional<span>.</span></h2><p>{esc(p['bio'])}</p>{jobs}</section>
    '''


def example(item):
    if type(item['ejemplo']) is not bool:
        raise ValueError('ejemplo debe ser true o false')
    return '<strong class="example">Ejemplo ficticio</strong>' if item['ejemplo'] else ''


def card(item, content, url='', attributes=''):
    tag = 'a' if url else 'article'
    dest = f' href="{url}"' if url else ''
    return f'<{tag} class="card"{dest}{attributes}>{example(item)}{content}</{tag}>'


def project(item, url='', detail=False):
    tags = ''.join(f'<li>{esc(item[k])}</li>' for k in ('sector', 'tamano', 'ambito', 'clasificacion') if item.get(k))
    tech = ' · '.join(map(esc, item.get('tecnologias', [])))
    title = esc(item['nombre'])
    summary = f'''<ul>{tags}</ul><p>{esc(item['resumen'])}</p>
      <p><b>Responsabilidad:</b> {esc(item['responsabilidad'])}</p><p>{tech}</p>'''
    if detail:
        return f'''<article class="detail"><a href="../proyectos.html">← Volver a proyectos</a>
          {example(item)}<h1>{title}<span>.</span></h1>{summary}<h2>El proyecto</h2><p>{esc(item['detalle'])}</p></article>'''
    action = f'<b class="action">Ver proyecto {icon("arrow")}</b>' if url else ''
    return card(item, f'<h2>{title}</h2>{summary}{action}', url, f' data-sector="{esc(item["sector"])}"')


def credential_or_event(item, cert):
    url = item.get('url')
    heading = f'<h2>{esc(item["nombre"])}</h2>'
    if cert:
        image = item['imagen']
        if not re.fullmatch(r'[\w-]+\.(png|svg|jpe?g|webp)', image) or not (SRC / 'images/certificaciones' / image).is_file():
            raise ValueError(f'Insignia no válida o ausente: {image}')
        visual = f'<img class="badge" src="../images/certificaciones/{image}" width="148" height="148" alt="">'
        keys = ('entidad', 'fecha', 'estado', 'caducidad')
        text = ''
        if not url or url == '[URL_DE_ACREDITACIÓN]':
            url = None
            text = '<p>[URL_DE_ACREDITACIÓN]</p>'
        label = 'Ver acreditación'
    else:
        visual = f'<i>{icon("mic")}</i>'
        keys = ('fecha', 'lugar', 'papel', 'con')
        text = f'<p>{esc(item["sesion"])}</p>'
        label = 'Ver evento'
    meta = ' · '.join(esc(item[k]) for k in keys if item.get(k))
    action = f'<b class="action">{label} {icon("external")}</b>' if url else ''
    content = f'{visual}{heading}<p>{meta}</p>{text}{action}'
    return card(item, content, link(url) if url else '')


def render(details=None):
    config, p = load('config'), load('perfil')
    if details is None:
        details = config['detalleProyectos']
    if type(details) is not bool:
        raise ValueError('detalleProyectos debe ser true o false')
    pages = {}

    def add(key, title, description, body, filename=None):
        filename = filename or ROUTES[key]
        pages[filename] = page(key, title, description, body, p, link(config['url']), filename)

    add('index', esc(p['especialidades'][0]['rol']), esc(p['presentacion']), home(p))
    projects = load('proyectos')
    ids = set()
    cards = ''
    for item in projects:
        slug = item['id']
        if slug in ids or not re.fullmatch('[a-z0-9]+(-[a-z0-9]+)*', slug):
            raise ValueError(f'Identificador inválido o repetido: {slug}')
        ids.add(slug)
        filename = f'src/paginas/proyectos/{slug}.html'
        if details:
            prefix = 'Ejemplo ficticio: ' if item['ejemplo'] else ''
            add('proyectos', prefix + esc(item['nombre']), prefix + esc(item['resumen']), project(item, detail=True), filename)
        cards += project(item, f'proyectos/{slug}.html' if details else '')
    sectors = sorted({i['sector'] for i in projects})
    options = ''.join(f'<option>{esc(s)}</option>' for s in sectors)
    filters = f'''<label hidden>Sector <select><option value="">Todos los sectores</option>{options}</select></label>
       <output aria-live="polite"></output><script defer src="../filtros.js"></script>''' if sectors else ''
    sections = [
        ('proyectos', 'Proyectos exitosos', 'Arquitectura cloud, DevOps e ingeniería de plataformas.', filters, cards),
        ('certificaciones', 'Certificaciones', 'Credenciales profesionales y enlaces de acreditación.', '', None),
        ('eventos', 'Eventos', 'Charlas y talleres como ponente.', '', None),
    ]
    for key, title, desc, controls, listing in sections:
        if listing is None:
            listing = ''.join(credential_or_event(i, key == 'certificaciones') for i in load(key))
        add(key, title, desc, f'''<section class="listing"><h1>{title}<span>.</span></h1>{controls}
        <div class="grid">{listing or '<p>Sin entradas publicadas.</p>'}</div></section>''')
    return pages


def build(root=ROOT, details=None):
    pages = render(details)
    for path in root.glob('src/paginas/proyectos/*.html'):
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
