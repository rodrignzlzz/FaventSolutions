# -*- coding: utf-8 -*-
"""Genera las páginas de faventsolutions.com a partir de _src/catalogo.json y _src/partes/.

Uso (desde la raíz del repositorio):  python _src/build.py

Los textos del catálogo no se reescriben aquí: salen de catalogo.json.
Estilos y script: assets/site.css y assets/site.js (se enlazan con un sello de versión).
"""
import urllib.parse
import datetime, hashlib, html, io, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, '_src')
SITE = 'https://www.faventsolutions.com'
WA = 'https://wa.me/34633952154'
WA_TXT = '+34 633 952 154'
MAIL = 'info@favent.es'
ZRES = 'https://zafiro-reservas.vercel.app/?lang=es'  # la web de reservas de Zafiro Boat (proyecto real)

# Datos de la empresa para el aviso legal y la privacidad. Mientras falte alguno, las páginas legales no se
# generan ni se enlazan (no se publica un aviso legal con huecos). Los da el dueño.
LEGAL = {'titular': '', 'nif': '', 'domicilio': '', 'registro': ''}  # registro: datos registrales (opcional)
LEGAL_OK = all(LEGAL[k] for k in ('titular', 'nif', 'domicilio'))
# Analítica sin cookies con GoatCounter: el código de la cuenta (p. ej. 'faventsolutions' para
# faventsolutions.goatcounter.com). Vacío = sin analítica.
GOATCOUNTER = ''
# IndexNow (Bing, Yandex, Seznam, Naver): la clave es pública y está en /<clave>.txt. Tras publicar páginas nuevas:
# python _src/indexnow.py
INDEXNOW = 'ae03d6ab97dfce58d71c0a6ef14f42f3'
# Google Search Console: el código de la etiqueta «google-site-verification» (solo el content). Vacío = sin etiqueta.
GSC = ''


def read(*p):
    return io.open(os.path.join(*p), encoding='utf-8').read()


CAMBIADAS = set()  # los archivos que esta pasada ha dejado distintos de como estaban (para la fecha del sitemap)


def write(rel, text):
    path = os.path.join(ROOT, *rel.split('/'))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    try:
        antes = io.open(path, encoding='utf-8', newline='').read().replace('\r\n', '\n')
    except (IOError, OSError):
        antes = None
    if antes != text:
        CAMBIADAS.add(rel)
    io.open(path, 'w', encoding='utf-8', newline='\n').write(text)


def e(s):
    return html.escape(s, quote=True)


def ver(rel):
    return hashlib.sha1(io.open(os.path.join(ROOT, *rel.split('/')), 'rb').read()).hexdigest()[:8]


def slug(s):
    s = s.lower()
    for a, b in zip('áéíóúñü', 'aeiounu'):
        s = s.replace(a, b)
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


CAT = json.loads(read(SRC, 'catalogo.json'))
# Sectores retirados de la web por el dueño (6 dic 2026): poco informatizados, o llevados por empresas más grandes
# con programas del sector ya asentados. Sus textos siguen en catalogo.json y en _src/sectores/ por si vuelven:
# para recuperar uno, quitarlo de aquí (y, si es alojamientos o vehiculos, volver a ponerlo en SECT).
RETIRADOS = {'alojamientos', 'vehiculos', 'ciclismo', 'rent-a-car-y-alquiler-de-motos', 'puertos-deportivos-y-varaderos',
             'gestoras-de-alquiler-vacacional', 'golf', 'clinicas-dentales-fisio-y-psicologia', 'veterinarias', 'inmobiliarias',
             'coworkings-y-salas',
             # segunda criba (6 dic 2026); kayaks pasa a «Excursiones y actividades» y buceo, vela y surf se divide en dos
             'bodegas-almazaras-y-agroturismos', 'fincas-de-bodas-y-eventos', 'autoescuelas', 'guias-turisticos-y-free-tours',
             'lavanderias-y-tintorerias', 'alquiler-de-kayaks-paddle-y-material-de-playa', 'escuelas-de-buceo-vela-y-surf'}
_n = len(CAT['sectores']) + len(CAT['mas_sectores'])
CAT['sectores'] = {k: v for k, v in CAT['sectores'].items() if k not in RETIRADOS}
CAT['mas_sectores'] = [m for m in CAT['mas_sectores'] if slug(m['sector']) not in RETIRADOS]
assert len(CAT['sectores']) + len(CAT['mas_sectores']) == _n - len(RETIRADOS) == 18, 'algún sector retirado no se ha encontrado'
# Catálogo completo (problemas, productos y packs) de los sectores de «más sectores»: _src/sectores/<sector>.json,
# con el mismo esquema que CAT['sectores']. Lo comprueba _src/valida_sectores.py. El sector que aún no lo tenga
# sale con su camino en cinco pasos.
FULL = {}
for _m in CAT['mas_sectores']:
    _p = os.path.join(SRC, 'sectores', slug(_m['sector']) + '.json')
    if os.path.exists(_p):
        FULL[slug(_m['sector'])] = json.loads(read(_p))
PART = {n[:-5]: read(SRC, 'partes', n) for n in os.listdir(os.path.join(SRC, 'partes')) if n.endswith('.html')}

# ---------------------------------------------------------------- iconos
I_GO = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 8h10M9 4l4 4-4 4"/></svg>'
I_PLUS = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><path d="M8 2.5v11M2.5 8h11"/></svg>'
I_EYE = '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M1.8 10S4.8 4.5 10 4.5 18.2 10 18.2 10 15.2 15.5 10 15.5 1.8 10 1.8 10Z"/><circle cx="10" cy="10" r="2.4"/></svg>'
I_DOWN = '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 3v10M5.5 9 10 13.5 14.5 9M4 16.5h12"/></svg>'
I_WA = '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 2.8a7.2 7.2 0 0 0-6.2 10.9L3 17l3.4-.8A7.2 7.2 0 1 0 10 2.8z"/></svg>'
I_NFC = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" aria-hidden="true"><path d="M7 8.5a5 5 0 0 1 0 7"/><path d="M11 6a8.5 8.5 0 0 1 0 12"/><path d="M15 3.5a12 12 0 0 1 0 17"/></svg>'
# Símbolo «la pieza en su marco» (elegido por el dueño el 7 dic 2026): un marco de esquinas redondeadas y una pieza en latón
MARK = ('<svg class="sl-mark" viewBox="0 0 32 32" aria-hidden="true">'
        '<rect x="3" y="3" width="26" height="26" rx="7" fill="none" stroke="#C9A76B" stroke-width="3"/>'
        '<rect class="pc" x="15" y="15" width="9" height="9" rx="2.2" fill="#C9A76B"/></svg>')
# Vitrina del inicio (pedida por el dueño el 7 dic 2026): las piezas pasan de una a otra con el scroll.
# (tipo, material, dibujo). Los QR los rellena site.js; son decorativos.
_Q = '<svg class="vq" viewBox="0 0 25 25" shape-rendering="crispEdges"></svg>'
_STAR = '<svg viewBox="0 0 24 24"><use href="#star"/></svg>'
VITRINA = [
    ('QR grabado', 'Lámina de acero cepillado',
     '<div class="o-plate"><i class="scr"></i><i class="scr"></i><i class="scr"></i><i class="scr"></i>'
     '<span class="o-brand">tu marca</span>' + _Q + '<span class="o-cta">Escanea y reserva</span><i class="vp-sheen"></i></div>'),
    ('QR y NFC', 'Bloque de madera',
     '<div class="o-block"><i class="bt"></i><div class="bf"><span class="o-brand">tu marca</span>' + _Q +
     '<span class="o-cta">' + I_NFC + 'Acerca el móvil</span></div></div>'),
    ('QR en mármol', 'Mármol con base de hierro',
     '<div class="o-marble"><div class="ms"><span class="o-brand">tu marca</span>' + _Q + '<span class="o-cta">La carta, aquí</span></div>'
     '<div class="mb"></div></div>'),
    ('Tarjeta NFC', 'PVC negro, con QR detrás',
     '<div class="o-cards"><div class="cb">' + _Q + '<span>tumarca.com</span></div>'
     '<div class="cf"><span class="o-brand">tu marca</span>' + I_NFC + '<span class="cn">Nombre Apellido</span></div></div>'),
    ('Placa de reseñas', 'Aluminio, con NFC y QR',
     '<div class="o-review"><span class="rs">' + _STAR * 5 + '</span><span class="rt">¿Te ha gustado?</span>' + _Q +
     '<span class="o-cta">' + I_NFC + 'Déjanos tu reseña</span><i class="vp-sheen"></i></div>'),
]


def vitrina():
    n = len(VITRINA)
    pz = ''.join('<div class="vp%s" data-k="%d"><i class="vp-sh"></i><div class="vp-o">%s</div></div>' % (' on' if k == 0 else '', k, o)
                 for k, (_, _, o) in enumerate(VITRINA))
    names = ''.join('<li class="vn%s"><b>%s</b><span>%s</span></li>' % (' on' if k == 0 else '', e(t), e(m)) for k, (t, m, _) in enumerate(VITRINA))
    dots = ''.join('<button type="button" aria-label="%s, %s"%s><i></i></button>' % (e(t), e(m), ' aria-current="true"' if k == 0 else '')
                   for k, (t, m, _) in enumerate(VITRINA))
    return '''            <div class="vit-stage" aria-hidden="true">%s</div>
            <div class="vit-cap">
              <span class="vit-i"><b>01</b> / %02d</span>
              <ol class="vit-names" aria-live="polite">%s</ol>
              <div class="vit-dots" role="group" aria-label="Piezas">%s</div>
              <button class="motion-btn" type="button" aria-label="Pausar" aria-pressed="false"><svg class="i-pause" viewBox="0 0 14 14" fill="currentColor" aria-hidden="true"><rect x="2.5" y="2" width="3" height="10" rx="1"/><rect x="8.5" y="2" width="3" height="10" rx="1"/></svg><svg class="i-play" viewBox="0 0 14 14" fill="currentColor" aria-hidden="true"><path d="M4 2.2v9.6a.6.6 0 0 0 .9.5l7.4-4.8a.6.6 0 0 0 0-1L4.9 1.7a.6.6 0 0 0-.9.5z"/></svg></button>
            </div>
            <span class="ex">Ilustraciones de ejemplo</span>''' % (pz, n, names, dots)


LOGO = '<span class="sl" translate="no">' + MARK + '<span class="sl-w">favent<i></i><b>solutions</b></span></span>'
NEW_TAB = '<span class="sr"> (se abre en otra pestaña)</span>'

# ---------------------------------------------------------------- sectores
SECT = [  # clave del catálogo, ruta, nombre corto, «para …», PDF
    ('nautica', 'nautica', 'Náutica', 'náutica', 'Favent-Solutions-Nautica.pdf'),
    ('restaurantes', 'restaurantes', 'Restaurantes', 'restaurantes', 'Favent-Solutions-Restaurantes.pdf'),
]  # alojamientos y transporte de vehículos, retirados (ver RETIRADOS)

# Los PDF de pdf/ los genera _src/pdfs.py con este mismo catálogo.
PDF_WEBS = ('Favent-Solutions-Webs.pdf', 'Webs: las nueve piezas, con capturas de proyectos reales')
PDF_MAS = ('Favent-Solutions-Mas-sectores.pdf', 'Resumen: %d sectores, cada uno en cinco pasos' % len(CAT['mas_sectores']))
PDF_PROJ = ('Favent-Solutions-Proyectos.pdf', 'Proyectos: cuatro webs publicadas y un software a medida, con sus capturas')
PDF_PIEZAS = ('Favent-Solutions-Piezas.pdf', 'Piezas: tarjetas NFC, placas de reseñas y cartas con QR')
PDFS_SECT = [(pdf, '%s: un producto por página' % short) for _, _, short, _, pdf in SECT] + [PDF_MAS]
PDFS = [PDF_WEBS] + PDFS_SECT + [PDF_PROJ, PDF_PIEZAS]

NAV = [('webs', '/webs/', 'Webs'), ('sectores', '/sectores/', 'Sectores'), ('proyectos', '/proyectos/', 'Proyectos'), ('piezas', '/piezas/', 'Piezas')]


def cur(k, current):
    return ' aria-current="page"' if k == current else ''


def wa_link(where=''):
    txt = 'Hola, vengo de la web de Favent Solutions%s y quiero información.' % ((' (%s)' % where) if where else '')
    return WA + '?text=' + urllib.parse.quote(txt)


ORG = {'@context': 'https://schema.org', '@type': 'ProfessionalService', 'name': 'Favent Solutions', 'url': SITE + '/',
       'logo': SITE + '/img/icon-512.png', 'image': SITE + '/img/og-image.jpg',
       'description': 'Digitalizamos tu empresa: webs con reservas, software por sector y piezas con QR y NFC en madera, metal, aluminio y PVC.',
       'email': MAIL, 'telephone': '+34633952154', 'areaServed': {'@type': 'Place', 'name': 'Mallorca'},
       'sameAs': ['https://www.favent.app']}


WEBSITE = {'@context': 'https://schema.org', '@type': 'WebSite', 'name': 'Favent Solutions', 'alternateName': 'faventsolutions.com',
           'url': SITE + '/', 'inLanguage': 'es'}


def breadcrumb(body, url):
    """Las migas de pan de la página (`.crumb`), como datos estructurados para Google."""
    m = re.search(r'<nav class="crumb"[^>]*>(.*?)</nav>', body, re.S)
    if not m:
        return None
    items = [(a or c, b) for b, a, c in re.findall(r'<a href="([^"]*)">([^<]*)</a>|<span>([^<]*)</span>', m.group(1))]
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': k + 1, 'name': html.unescape(n), 'item': (SITE + h) if h else url} for k, (n, h) in enumerate(items)]}


def page(rel, title, desc, current, body, home=False, ld=None, noindex=False, wa_from=None):
    css, js = ver('assets/site.css'), ver('assets/site.js')
    if title.endswith(' | Favent Solutions') and len(title) > 62:  # Google corta hacia los 60: sin la marca, se lee entero
        title = title[:-19]
    url = SITE + '/' + (rel[:-10] if rel.endswith('index.html') else rel)
    lds = [ld] if isinstance(ld, dict) else list(ld or [])
    if not noindex and breadcrumb(body, url):
        lds.append(breadcrumb(body, url))
    contact = '#contacto' if home else '/#contacto'
    top = '#top' if home else '/'
    nav = ''.join('    <a href="%s"%s>%s</a>\n' % (h, cur(k, current), t) for k, h, t in NAV)
    mt = ''.join('  <a href="%s"%s>%s</a>\n' % (h, cur(k, current), t) for k, h, t in NAV[:3])
    sect_links = ''.join('<li><a href="/%s/">%s</a></li>' % (s[1], s[2]) for s in SECT)
    out = '''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#0F1114">
<meta name="color-scheme" content="dark">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="es_ES">
<meta property="og:site_name" content="Favent Solutions">
<meta property="og:image" content="{site}/img/og-image.jpg?v=2">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Favent Solutions: digitalizamos tu empresa">
<meta name="twitter:card" content="summary_large_image">
{robots}<link rel="icon" type="image/svg+xml" href="/favicon.svg?v=4">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png?v=2">
<link rel="manifest" href="/site.webmanifest?v=2">{ld}
<link rel="preload" href="/fonts/funnel-display-latin.woff2?v=1" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/michroma-latin.woff2?v=1" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v={css}">
<script>if(!matchMedia('(prefers-reduced-motion: reduce)').matches)document.documentElement.classList.add('js-anim')</script>
</head>
<body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true">
  <symbol id="star" viewBox="0 0 24 24"><path fill="currentColor" d="M12 2.6 14.9 8.5l6.5.9-4.7 4.6 1.1 6.5L12 17.4l-5.8 3.1 1.1-6.5-4.7-4.6 6.5-.9z"/></symbol>
</svg>
<a class="skip" href="#main">Saltar al contenido</a>

<header class="topnav" id="top">
  <a class="logo" href="{top}" aria-label="Favent Solutions, inicio">{logo}</a>
  <nav class="nav-links" aria-label="Páginas">
    <span class="nl-hl" aria-hidden="true"></span>
{nav}  </nav>
  <div class="nav-end">
    <a class="btn btn-sm btn-light" href="{contact}">Hablemos</a>
  </div>
</header>

<main id="main">
{body}
</main>

<footer>
  <div class="wrap">
    <div class="ft">
      <div class="ft-brand">
        <a class="logo" href="{top}" aria-label="Favent Solutions, {toplabel}">{logo}</a>
        <p>Digitalizamos tu empresa. Webs, software y piezas con QR y NFC en madera, metal, aluminio y PVC.</p>
      </div>
      <div>
        <h2 class="ft-h">Webs</h2>
        <ul><li><a href="/webs/">Landings</a></li><li><a href="/webs/#reservas">Webs con reservas</a></li><li><a href="/proyectos/">Proyectos reales</a></li><li><a href="/pdf/">Catálogos en PDF</a></li></ul>
      </div>
      <div>
        <h2 class="ft-h">Sectores</h2>
        <ul>{sect_links}<li><a href="/sectores/">Todos los sectores</a></li></ul>
      </div>
      <div>
        <h2 class="ft-h">Empresa</h2>
        <ul><li><a href="/piezas/">Piezas NFC y QR</a></li><li><a href="https://www.favent.app" target="_blank" rel="noopener" translate="no">Favent<span class="sr" translate="yes"> (se abre en otra pestaña)</span></a></li><li><a href="{contact}">Contacto</a></li><li><a href="{wa}" target="_blank" rel="noopener">WhatsApp {wa_txt}{new_tab}</a></li><li><a href="mailto:{mail}">{mail}</a></li></ul>
      </div>
    </div>
    <div class="ft-bot"><span>© <span id="yr">2026</span> Favent Solutions</span>{legal}<span>Hecho en casa, como todo lo que hacemos.</span></div>
  </div>
</footer>

<nav class="mtab{mtoff}" aria-label="Páginas">
  <span class="mtab-t" aria-hidden="true"></span>
{mt}  <a href="{contact}">Contacto</a>
</nav>

<script src="/assets/site.js?v={js}"></script>{gc}
</body>
</html>
'''.format(title=e(title), desc=e(desc), url=url, css=css, js=js, logo=LOGO, nav=nav, mt=mt, body=body.rstrip('\n'),
           contact=contact, top=top, toplabel='volver arriba' if home else 'inicio', sect_links=sect_links,
           wa=WA, wa_txt=WA_TXT, new_tab=NEW_TAB, mail=MAIL, mtoff=' off' if home else '', site=SITE,
           gc=('\n<script data-goatcounter="https://%s.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>' % GOATCOUNTER) if GOATCOUNTER else '',
           legal='<span class="ft-legal"><a href="/aviso-legal/">Aviso legal</a><a href="/privacidad/">Privacidad y cookies</a></span>' if LEGAL_OK else '',
           robots=('<meta name="robots" content="noindex">\n' if noindex else '<link rel="canonical" href="%s">\n' % url)
           + ('<meta name="google-site-verification" content="%s">\n' % GSC if GSC and home else ''),
           ld=''.join('\n<script type="application/ld+json">%s</script>' % json.dumps(x, ensure_ascii=False) for x in lds))
    # WhatsApp con el mensaje ya escrito, que dice desde qué página escribe el cliente
    out = out.replace('href="%s"' % WA, 'href="%s"' % wa_link(wa_from if wa_from is not None else title.split(' | ')[0]))
    write(rel, out)
    return url


# ---------------------------------------------------------------- piezas comunes
def tag(text, ok=False):
    return '<span class="tag%s">%s</span>' % (' tag-ok' if ok else '', e(text))


def label(ejemplo):
    """«Proyecto real · sextantecapital.com» -> etiqueta + dato."""
    a, _, b = ejemplo.partition(' · ')
    a = a.replace('Conceptos de diseño', 'Concepto de diseño')
    b = b.replace('negocios ficticios', 'negocio ficticio')
    return tag(a, a.startswith('Proyecto real')) + ('<span class="u">%s</span>' % e(b) if b else '')


ALT = {
    'sextante-d': 'Portada de la web de Sextante Capital: «Estructuramos el capital que necesita tu próxima etapa»',
    'sextante-m': 'Portada de Sextante Capital en el móvil',
    'sextante-que-hacemos': 'Sección «Qué hacemos» de Sextante Capital, con cuatro servicios de financiación',
    'sextante-calculadora': 'Calculadora de financiación de la web de Sextante Capital',
    'northlux-d': 'Portada de North Luxury Transfers: «Tu chófer privado en Mallorca», con botones de reservar y de WhatsApp',
    'northlux-m': 'Portada de North Luxury Transfers en el móvil',
    'northlux-servicios': 'Sección de servicios de North Luxury Transfers',
    'northlux-destinos': 'Sección de destinos de North Luxury Transfers, con el precio de cada trayecto',
    'northlux-vehiculo': 'Sección del vehículo en la web de North Luxury Transfers',
    'northlux-ruta-d': 'Página de un trayecto de North Luxury Transfers: del aeropuerto de Palma a Alcúdia',
    'northlux-ruta-m': 'Página de un trayecto de North Luxury Transfers en el móvil',
    'zafiro-d': 'Portada de Zafiro Boat, con los botones «Reservar» y «Ver excursiones»',
    'zafiro-m': 'Portada de Zafiro Boat en el móvil',
    'zafiro-barco-d': 'Página del barco en la web de Zafiro Boat',
    'zafiro-barco-m': 'Página del barco de Zafiro Boat en el móvil',
    'zafiro-sec-barco': 'Sección del barco en la web de Zafiro Boat, con eslora y capacidad',
    'zafiro-sec-excursiones': 'Sección «Elija su excursión» de Zafiro Boat, con tres excursiones',
    'zafiro-sunset-d': 'Página de la excursión Sunset de Zafiro Boat, con duración, capacidad y precio',
    'zafiro-sunset-m': 'Página de la excursión Sunset de Zafiro Boat en el móvil',
    'favent-d': 'Portada de favent.app: «Connecting businesses»',
    'favent-m': 'Portada de favent.app en el móvil',
    'favent-producto': 'Pantallas del producto en la web de favent.app',
    'favent-funciona': 'Sección «Del acuerdo al cobro, en cuatro pasos» de favent.app',
    'favent-planes': 'Sección de planes de favent.app',
    'zres-dia-d': 'Web de reservas de Zafiro Boat: calendario con los días libres y los horarios del día elegido, cada uno con su precio y su señal',
    'zres-horarios-m': 'Web de reservas de Zafiro Boat en el móvil: horarios libres, con el precio y la señal de cada uno',
    'zres-pago-d': 'Web de reservas de Zafiro Boat: datos del cliente, condiciones de cancelación y el botón «Pagar 450 € y reservar»',
    'zres-pago-m': 'Web de reservas de Zafiro Boat en el móvil: resumen con el precio total, lo que se paga a bordo y la señal del 50 %',
    'usad-d': 'Software de USA Auto Drivers: lista de servicios de transporte con cliente, estado, ruta, conductor y precio',
    'usad-m': 'App del conductor de USA Auto Drivers: coche en tránsito con la hora de llegada y los botones de la entrega',
    'usad-detalle': 'Software de USA Auto Drivers: un traslado de Madrid a Valencia en el mapa, con sus tramos, contactos y precio',
    'usad-factura': 'Software de USA Auto Drivers: factura generada con los traslados del periodo, extras e IVA',
    'usad-conductor': 'App del conductor de USA Auto Drivers: coche en tránsito, fotos de recogida y firma de entrega',
}


def img(name, lazy=True):
    w, h = (520, 1125) if name.endswith('-m') else (1200, 750)
    return '<img src="/img/cap/%s.webp" width="%d" height="%d" alt="%s"%s decoding="async">' % (name, w, h, e(ALT[name]), ' loading="lazy"' if lazy else '')


def win(name, lazy=True):
    return '<div class="cap-d"><div class="cap-bar" aria-hidden="true"><i></i><i></i><i></i></div>%s</div>' % img(name, lazy)


def mob(name, lazy=True):
    return '<div class="cap-m">%s</div>' % img(name, lazy)


def duo(d, m, caption, lazy=True):
    return '<figure class="cap"><div class="duo">%s%s</div><figcaption>%s</figcaption></figure>' % (win(d, lazy), mob(m, lazy), caption)


def cta_band(title='Hablemos de tu negocio', text='Elige lo que necesitas y te respondemos con una propuesta.', sector=''):
    return '''
  <section class="band" aria-labelledby="h-cta">
    <div class="wrap cta-in">
      <h2 class="h2" id="h-cta">%s<span class="dot"></span></h2>
      <p class="lead">%s</p>
      <div class="hero-cta">
        <a class="btn btn-sig" href="/%s#contacto">Pedir propuesta</a>
        <a class="btn btn-ghost" href="%s" target="_blank" rel="noopener">%sEscribir por WhatsApp%s</a>
      </div>
    </div>
  </section>
''' % (e(title), e(text), ('?sector=' + sector) if sector else '', WA, I_WA, NEW_TAB)


def phero(crumbs, h1, lead, extra=''):
    c = ''
    if crumbs:
        c = '<nav class="crumb" aria-label="Estás en"><a href="/">Inicio</a>' + ''.join(
            '<span aria-hidden="true">/</span>' + ('<a href="%s">%s</a>' % (h, e(t)) if h else '<span>%s</span>' % e(t)) for t, h in crumbs) + '</nav>'
    return '''
  <section class="phero" aria-labelledby="h-page">
    <div class="wrap">
      %s
      <h1 class="h1-p" id="h-page">%s<span class="dot"></span></h1>
      <p class="lead">%s</p>%s
    </div>
  </section>
''' % (c, e(h1), e(lead), extra)


def tcv(p, vertical=False):
    return ('<dl class="tcv%s"><div><dt>Tiempo</dt><dd>%s</dd></div><div><dt>Control</dt><dd>%s</dd></div><div><dt>Ventas</dt><dd>%s</dd></div></dl>'
            % (' tcv-v' if vertical else '', e(p['tiempo']), e(p['control']), e(p['ventas'])))


def pdf_info(fname):
    with open(os.path.join(ROOT, 'pdf', fname), 'rb') as f:
        b = f.read()
    return len(re.findall(rb'/Type\s*/Page[^s]', b)), len(b) / 1048576.0


def pdf_row(fname, name):
    pages, mb = pdf_info(fname)
    return ('<li><div class="dl-n"><b>%s</b><span>PDF, %d páginas, %s MB</span></div>'
            '<a class="btn btn-ghost btn-sm" href="/pdf/%s" target="_blank" rel="noopener">Ver<span class="sr"> el PDF «%s» (se abre en otra pestaña)</span></a>'
            '<a class="btn btn-ghost btn-sm" href="/pdf/%s" download>%sDescargar<span class="sr"> el PDF «%s»</span></a></li>'
            % (e(name), pages, ('%.1f' % mb).replace('.', ','), fname, e(name), fname, I_DOWN, e(name)))


def pdf_btn(pdf):
    return '<a class="btn btn-ghost" href="/pdf/%s" target="_blank" rel="noopener">Ver el PDF%s</a>' % (pdf[0], NEW_TAB)


def downloads(rows, hid='h-dl', title='Para llevar', more=True):
    return '''
  <section class="band" id="pdf" aria-labelledby="%s">
    <div class="wrap">
      <div class="head">
        <h2 class="h2" id="%s">%s<span class="dot"></span></h2>
        <p class="lead">El mismo contenido en PDF, para enseñarlo en una visita o enviarlo después. Se puede ver en el navegador o descargar.</p>
      </div>
      <ul class="dls">%s</ul>%s
    </div>
  </section>
''' % (hid, hid, e(title), ''.join(pdf_row(f, n) for f, n in rows),
       '\n      <a class="more" href="/pdf/">Ver todos los PDF</a>' if more else '')


def counts(s):
    n = len(s['productos'])
    ok = sum(1 for p in s['productos'] if p['estado'] == 'Ya funciona')
    if ok == 0:
        return '%d productos, todos a medida' % n
    return '%d productos: %d ya funcionan y %d a medida' % (n, ok, n - ok)


def scard(name, sl, pdf, pg=None, anchor=False, sub=''):
    """Tarjeta de sector a todo el ancho: foto, nombre, para quién es y su PDF (ver o descargar), siempre a la vista."""
    n = e(name)
    return ('<li class="scard"%s><img src="/img/sec/%s.webp" width="640" height="480" alt="" loading="lazy" decoding="async">'
            '<div class="scard-b"><h3>%s</h3>%s%s</div><div class="scard-act">'
            '<a class="btn btn-light btn-sm" href="/pdf/%s" target="_blank" rel="noopener">%sVer el PDF<span class="sr"> de %s (se abre en otra pestaña)</span></a>'
            '<a class="btn btn-ghost btn-sm" href="/pdf/%s" download>%sDescargar<span class="sr"> el PDF de %s</span></a></div></li>\n'
            % (' id="%s"' % sl if anchor else '', sl, n, '<p>%s</p>' % e(sub) if sub else '',
               '<a class="scard-pg" href="%s">Ver la página<span class="sr"> de %s</span></a>' % (pg, n) if pg else '',
               pdf, I_EYE, n, pdf, I_DOWN, n))


FOTOS_SEC = '<p class="ex" style="margin-top:14px">Fotos de referencia, de Unsplash.</p>'


def mas_card(m):
    sl = slug(m['sector'])
    return scard(m['sector'], sl, 'sectores/Favent-Solutions-%s.pdf' % sl, '/sectores/%s/' % sl, anchor=True,
                 sub=FULL[sl]['subtitulo'] if sl in FULL else '')


def sector_cards():
    """Las cuatro del inicio: los sectores de SECT y, hasta cuatro, los primeros de los demás."""
    return '<ul class="scards">\n' + ''.join(scard(short, path, pdf, '/%s/' % path, sub=CAT['sectores'][k]['subtitulo']) for k, path, short, _, pdf in SECT) + ''.join(
        mas_card(m).replace(' id="%s"' % slug(m['sector']), '') for m in CAT['mas_sectores'][:max(0, 4 - len(SECT))]) + '</ul>'


def all_cards():
    """Todos los sectores en una sola rejilla, al mismo nivel: los de SECT arriba y después el resto."""
    return '<ul class="scards">\n' + ''.join(scard(short, path, pdf, '/%s/' % path, sub=CAT['sectores'][k]['subtitulo']) for k, path, short, _, pdf in SECT) + ''.join(
        mas_card(m) for m in CAT['mas_sectores']) + '</ul>'


# ---------------------------------------------------------------- pantallas dibujadas (ejemplos de sector)
def phone(brand, tabs, items, btn):
    t = ''.join('<i%s>%s</i>' % (' class="on"' if i == 0 else '', e(x)) for i, x in enumerate(tabs))
    it = ''.join('<div class="ca-it"><b>%s</b><em>%s</em><span>%s</span></div>' % (e(a), e(b).replace(' €', '&nbsp;€'), e(c)) for a, b, c in items)
    return ('<div class="dev" aria-hidden="true"><div class="pho"><div class="pho-scr"><span class="pho-isl"></span>'
            '<div class="ca-top"><b translate="no">%s</b><span class="ca-lang"><i class="on">ES</i><i>EN</i><i>DE</i></span></div>'
            '<div class="ca-tabs">%s</div><div class="ca-list">%s</div><div class="ca-btn">%s</div></div></div></div>' % (e(brand), t, it, e(btn)))


def panel(url, title, date, kpis, rows):
    k = ''.join('<div><span>%s</span><b>%s</b></div>' % (e(a), e(b)) for a, b in kpis)
    r = ''.join('<div class="pn-r%s"><em>%s</em><b>%s</b><span>%s</span><u>%s</u></div>' % (' pn-new' if new else '', e(a), e(b), e(c), e(d)) for a, b, c, d, new in rows)
    return ('<div class="dev" aria-hidden="true"><div class="brw"><div class="brw-bar"><i></i><i></i><i></i><span>%s</span></div>'
            '<div class="pn"><div class="pn-side"><s></s><i class="on"></i><i></i><i></i><i></i></div><div class="pn-main">'
            '<div class="pn-h"><b>%s</b><span>%s</span></div><div class="pn-k">%s</div><div class="pn-l">%s</div></div></div></div></div>' % (e(url), e(title), e(date), k, r))


def drawn(panel_html, phone_html, what):
    return ('<figure class="cap"><div class="exs">%s%s</div><figcaption>%s<span class="u">%s</span></figcaption></figure>'
            % (panel_html, phone_html, tag('Vista de ejemplo'), e(what)))


ZRES_LINK = '<a class="more" style="margin:0" href="%s" target="_blank" rel="noopener">Abrir la web de reservas%s</a>' % (ZRES, NEW_TAB)

AGENDA = drawn(
    panel('panel.tumarca.com', 'Agenda de hoy', 'Sáb 17', [('Salidas', '3'), ('Personas', '14'), ('De la web', '2')],
          [('10:00', 'Medio día', '6 personas', 'Pagada', False), ('15:00', 'Medio día', '4 personas', 'A mano', False),
           ('19:30', 'Sunset', '4 personas', 'Nueva', True)]),
    re.sub(r'<span class="ca-lang">.*?</span>', '', phone('Tu agenda', ['Hoy', 'Mañana', 'Semana'],
          [('10:00 · Medio día', '450 €', '6 personas, señal pagada en la web'), ('15:00 · Medio día', '—', '4 personas, apuntada a mano'),
           ('19:30 · Sunset', '400 €', '4 personas, acaba de entrar por la web')], 'Añadir reserva')),
    'la agenda de un negocio ficticio')

EXAMPLE = {
    'nautica': duo('zres-dia-d', 'zres-pago-m', label('Proyecto real · zafiroboat.com') + ZRES_LINK),
    'restaurantes': drawn(
        panel('panel.tumarca.com', 'Reservas de hoy', 'Sáb 13', [('Reservas', '18'), ('Comensales', '64'), ('Carta vista', '212')],
              [('13:00', 'Marta R.', '2, mesa 3', 'Confirmada', False), ('13:30', 'Jon A.', '5, mesa 9', 'Confirmada', False),
               ('14:30', 'Lucía P.', '6, mesa 12', 'Confirmada', False), ('14:00', 'Irene S.', '4, mesa 7', 'Nueva', True)]),
        phone('Cala Serena', ['Arroces', 'Entrantes', 'Postres'],
              [('Arroz de gamba roja', '24,00 €', 'Para dos personas'), ('Arroz negro con alioli', '19,50 €', 'Sepia y calamar'),
               ('Paella de verduras', '16,00 €', 'De temporada'), ('Fideuá de marisco', '21,00 €', 'Con alioli suave')], 'Reservar mesa'),
        'un restaurante ficticio'),
}  # los ejemplos de alojamientos y de transporte de vehículos se quitaron con sus sectores (están en el historial de git)


# ================================================================ INICIO
# ---------------------------------------------------------------- formulario de contacto
# El desplegable de sectores y lo que se puede pedir en cada uno sale del catálogo (sectores y mas_sectores)
# y de los pasos de los PDF por nicho (_src/pdf_nichos.json). Se mete en la portada como JSON.
NICHOS_PDF = json.loads(read(SRC, 'pdf_nichos.json'))
F_START = [('Servicio completo', 'La web, el software y las piezas de tu sector, por fases.'),
           ('Digitalizar lo que hoy haces a mano', 'Libretas, Excel y WhatsApp, pasados a un sistema.')]
F_WEB = ['Landing esencial', 'Landing profesional', 'Web con reservas', 'Pago de la señal online', 'Páginas para Google', 'Diseño a medida']
F_PIEZAS = ['Tarjetas de visita NFC', 'Placa de reseñas', 'Carta o cartel con QR']
F_OTRO = ['Software a medida', 'App']


def form_data():
    def soft(items):
        seen, out = set(), []
        for n, ok in items:
            if n.lower().startswith('landing') or n.lower() in seen:
                continue
            seen.add(n.lower())
            out.append([n, 0])  # sin marca de «ya funciona»: el dueño no la quiere en la web (6 dic 2026)
        return out
    sec = []
    for key, path, short, _para, _pdf in SECT:
        s = CAT['sectores'][key]
        sec.append({'id': path, 'n': short, 'g': 0,
                    'start': [[F_START[0][0], F_START[0][1]]] + [[pk['nombre'], '%s %d productos.' % (pk['texto'], len(pk['incluye']))] for pk in s['packs']],
                    'soft': soft((p['nombre'], p['estado'] == 'Ya funciona') for p in s['productos'])})
    mas = []
    for m in CAT['mas_sectores']:
        # Si hay PDF del nicho, sus pasos (más completos) sustituyen a los de mas_sectores
        f = FULL.get(slug(m['sector']))
        if f:
            mas.append({'id': slug(m['sector']), 'n': m['sector'], 'g': 1,
                        'start': [[F_START[0][0], F_START[0][1]]] + [[pk['nombre'], '%s %d productos.' % (pk['texto'], len(pk['incluye']))] for pk in f['packs']],
                        'soft': soft((p['nombre'], False) for p in f['productos'])})
            continue
        items = [(x['nombre'], x['ya_funciona']) for x in NICHOS_PDF.get(m['sector']) or m['pasos']]
        mas.append({'id': slug(m['sector']), 'n': m['sector'], 'g': 1, 'soft': soft(items)})
    mas.sort(key=lambda x: slug(x['n']))
    data = {'sectores': sec + mas + [{'id': 'otro', 'n': 'Otro sector', 'g': 2, 'soft': [[n, 0] for n in F_OTRO]}],
            'start': [list(x) for x in F_START], 'web': F_WEB, 'piezas': F_PIEZAS}
    ids = [x['id'] for x in data['sectores']]
    assert len(ids) == len(set(ids)), 'id de sector repetido'
    return data


def form_select(data):
    def opts(g):
        return ''.join('<option value="%s">%s</option>' % (x['id'], e(x['n'])) for x in data['sectores'] if x['g'] == g)
    return '<option value="" disabled selected>Elige tu sector…</option>' + opts(0) + opts(1) + opts(2)  # sin grupos: todos al mismo nivel


def build_home():
    c = CAT
    piezas = PART['piezas']
    shots = piezas[piezas.index('<ul class="shots">'):piezas.index('</p>', piezas.index('shots-ex')) + 4].replace('src="img/', 'src="/img/')
    contacto = PART['contacto']
    old = '<p class="contact-alt">¿Prefieres escribirnos directamente? <a href="mailto:info@favent.es" id="f-mailto">info@favent.es</a></p>'
    assert old in contacto
    fdata = form_data()
    contacto = contacto.replace('<!--F_SECTORES-->', form_select(fdata)).replace(
        '<!--F_DATA-->', '<script type="application/json" id="f-data">%s</script>' % json.dumps(fdata, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
    contacto = contacto.replace(old, '<p class="contact-alt">¿Prefieres escribirnos directamente? <a href="%s" target="_blank" rel="noopener">WhatsApp %s%s</a> o <a href="mailto:%s" id="f-mailto">%s</a></p>' % (WA, WA_TXT, NEW_TAB, MAIL, MAIL))

    def cap(name, title, ejemplo, href):
        return '<figure class="cap"><a href="%s" aria-label="%s">%s</a><figcaption><b style="font-weight:500;color:var(--ink)">%s</b>%s</figcaption></figure>' % (href, e(title), win(name), e(title), label(ejemplo))

    w = c['webs']
    body = '''
  <section class="hero hero-v" aria-labelledby="h-hero">
    <div class="wrap hero-grid" id="vit">
      <div class="hero-in">
        <h1 class="h1" id="h-hero" data-split>Digitalizamos tu empresa<span class="dot"></span></h1>
        <p class="lead">QR y NFC en madera, metal, mármol, aluminio y PVC, conectados a tu web, a tus reservas y a tu software.</p>
        <div class="hero-cta">
          <a class="btn btn-sig" href="#contacto">Cuéntanos tu proyecto</a>
          <a class="btn btn-ghost" href="/webs/">Ver webs</a>
        </div>
      </div>
      <div class="vit">
''' + vitrina() + '''
      </div>
    </div>
  </section>

  <section class="band" id="webs" aria-labelledby="h-webs">
    <div class="wrap">
      <div class="head">
        <h2 class="h2" id="h-webs">Webs que reservan, cobran y llenan tu agenda<span class="dot"></span></h2>
        <p class="lead">Desde una landing esencial hasta una web con reservas y pago de la señal. Nueve piezas que se suman según lo que necesite tu negocio.</p>
      </div>
      <div class="caps-3">
        ''' + cap('sextante-d', w[0]['nombre'], w[0]['ejemplo'], '/webs/#pieza-1') + '''
        ''' + cap('northlux-d', w[1]['nombre'], w[1]['ejemplo'], '/webs/#pieza-2') + '''
        ''' + cap('zres-dia-d', w[6]['nombre'], w[6]['ejemplo'], '/webs/#pieza-7') + '''
      </div>
      <div class="row-cta">
        <a class="btn btn-light" href="/webs/">Ver las nueve piezas</a>
        <a class="btn btn-ghost" href="/webs/#reservas">Ver una web de reservas real</a>
        ''' + pdf_btn(PDF_WEBS) + '''
      </div>
    </div>
  </section>

  <section class="band" id="sectores" aria-labelledby="h-sect">
    <div class="wrap">
      <div class="head">
        <h2 class="h2" id="h-sect">Software para tu sector<span class="dot"></span></h2>
        <p class="lead">Cada sector tiene sus problemas de siempre. Para cada uno, el producto que lo resuelve y lo que cambia en tiempo, control y ventas.</p>
      </div>
      ''' + sector_cards() + '''
      ''' + FOTOS_SEC + '''
      <div class="mores"><a class="more" href="/sectores/">Ver los ''' + str(len(SECT) + len(c['mas_sectores'])) + ''' sectores</a><a class="more" href="/pdf/">Ver todos los catálogos en PDF</a></div>
    </div>
  </section>


  <section class="band" id="piezas" aria-labelledby="h-piezas">
    <div class="wrap">
      <div class="head">
        <h2 class="h2" id="h-piezas">Piezas físicas con acabado premium<span class="dot"></span></h2>
        <p class="lead">Tarjetas, placas y cartas con QR y NFC, diseñadas con tu marca y fabricadas en madera, metal, aluminio o PVC. Es lo primero que tu cliente ve y toca de tu negocio digital.</p>
      </div>
      ''' + shots.replace('class="ex shots-ex"', 'class="ex shots-ex" style="margin-bottom:0"') + '''
      <div class="row-cta"><a class="btn btn-light" href="/piezas/">Ver las piezas</a>''' + pdf_btn(PDF_PIEZAS) + '''</div>
    </div>
  </section>

''' + PART['favent'] + '\n' + PART['proceso'] + '\n' + PART['faq'] + '\n' + contacto
    return page('index.html', 'Favent Solutions | Webs, software y tarjetas NFC en Mallorca',
                'Digitalizamos tu empresa en Mallorca: webs con reservas, software por sector y tarjetas y placas con QR y NFC en madera, metal, aluminio y PVC.',
                'inicio', body, home=True, ld=[ORG, WEBSITE], wa_from='')


# ================================================================ WEBS
def build_webs():
    w = CAT['webs']
    shots = {
        1: [duo('sextante-d', 'sextante-m', label(w[0]['ejemplo']), lazy=False)],
        2: [duo('northlux-d', 'northlux-m', label(w[1]['ejemplo']))],
        3: [duo('northlux-ruta-d', 'northlux-ruta-m', label(w[2]['ejemplo']))],
        4: [duo('favent-d', 'favent-m', label(w[3]['ejemplo']))],
        5: [duo('zafiro-d', 'zafiro-m', label(w[4]['ejemplo']))],
        6: [duo('zafiro-sec-excursiones', 'zafiro-sunset-m', label(w[5]['ejemplo']))],
        7: [duo('zres-dia-d', 'zres-horarios-m', label(w[6]['ejemplo']) + ZRES_LINK)],
        8: [duo('zres-pago-d', 'zres-pago-m', label(w[7]['ejemplo']))],
        9: [AGENDA],
    }

    def piece(p):
        return '''
      <article class="wp" id="pieza-%d">
        <div class="wp-copy">
          <h3 class="wp-name"><span class="wp-n" aria-hidden="true">%02d</span>%s</h3>
          <dl class="ba"><dt>Antes</dt><dd class="was">%s</dd><dt class="now-l">Ahora</dt><dd class="now">%s</dd></dl>
          <p class="wp-what">%s</p>
          %s
        </div>
        <div style="display:grid;gap:32px;min-width:0">%s</div>
      </article>''' % (p['n'], p['n'], e(p['nombre']), e(p['antes']), e(p['mejora']), e(p['que_cambia']), tcv(p), ''.join(shots[p['n']]))

    real = '''      <div class="demo-row">
        <div><h3>Una web de reservas real, funcionando</h3><p>La de <span translate="no">Zafiro Boat</span>, un barco de excursiones en Port de Pollença. El cliente ve los días libres, elige horario y paga la señal del 50 % con tarjeta, en español, inglés o alemán. Es la web de un cliente: una reserva pagada ahí es una reserva de verdad.</p></div>
        <a class="btn btn-sig" href="''' + ZRES + '''" target="_blank" rel="noopener">Abrir la web de reservas''' + NEW_TAB + '''</a>
      </div>'''
    body = phero([('Webs', None)], 'Nueve piezas para tu web',
                 'De la landing esencial a la web que reserva, cobra la señal y llena tu agenda. Cada pieza resuelve un problema concreto y se suma a las anteriores.',
                 '\n      <div class="row-cta"><a class="btn btn-sig" href="#reservas">Ver una web de reservas real</a><a class="btn btn-ghost" href="/proyectos/">Ver proyectos reales</a></div>')
    body += '''
  <section class="band first" aria-labelledby="h-land">
    <div class="wrap">
      <h2 class="sub" id="h-land">Landings</h2>
      <div style="margin-top:24px">%s
      </div>
    </div>
  </section>

  <section class="band" id="reservas" aria-labelledby="h-res">
    <div class="wrap">
      <div class="head">
        <h2 class="h2" id="h-res">Webs con reservas<span class="dot"></span></h2>
        <p class="lead">La web deja de ser un folleto: enseña lo que está libre, cobra la señal y apunta cada reserva en tu agenda.</p>
      </div>
%s%s
    </div>
  </section>
''' % (''.join(piece(p) for p in w[:5]), real, ''.join(piece(p) for p in w[5:]))
    body += downloads([PDF_WEBS])
    body += cta_band('Hablemos de tu web', 'Cuéntanos qué tienes hoy y qué te gustaría que hiciera tu web. Te respondemos con una propuesta.')
    return page('webs/index.html', 'Webs y landings con reservas | Favent Solutions',
                'Nueve piezas para tu web: de la landing esencial a la web con reservas, pago de la señal y agenda. Con proyectos reales.',
                'webs', body)


# ================================================================ SECTORES
def product(p):
    # Sin etiqueta «Ya funciona» / «A medida»: el dueño no las quiere en la web (sí en los PDF).
    return '''
          <details class="prod" id="%s">
            <summary><span class="prod-n">%s</span><span class="prod-m">%s</span>%s</summary>
            <div class="prod-b">
              <div><p class="was-l"><b>Antes</b>%s</p><p>%s</p><ul class="list">%s</ul></div>
              %s
            </div>
          </details>''' % (slug(p['nombre']), e(p['nombre']), e(p['mejora']), I_PLUS, e(p['antes']), e(p['que_cambia']),
                           ''.join('<li>%s</li>' % e(d) for d in p['detalle']), tcv(p, True))


def build_sector(key, path, short, para, pdf, s=None, example=None, tail=''):
    s = s or CAT['sectores'][key]
    by = {p['nombre']: p for p in s['productos']}
    used = set()
    packs = ''
    for pk in s['packs']:
        used.update(pk['incluye'])
        packs += '''
      <div class="pack">
        <div class="pack-h"><h3>%s</h3><p>%s</p></div>
        <div class="prods">%s
        </div>
      </div>''' % (e(pk['nombre']), e(pk['texto']), ''.join(product(by[n]) for n in pk['incluye']))
    assert used == set(by), (key, set(by) - used)
    extra = '\n      <div class="row-cta"><a class="btn btn-sig" href="%s" target="_blank" rel="noopener">%sEscribir por WhatsApp%s</a>%s</div>' % (
        WA, I_WA, NEW_TAB, '<a class="btn btn-ghost" href="/pdf/%s" target="_blank" rel="noopener">Ver el PDF%s</a>' % (pdf, NEW_TAB) if pdf else '')
    body = phero([('Sectores', '/sectores/'), (short, None)], s['titular'], s['subtitulo'], extra)
    body += '''
  <section class="band first" aria-labelledby="h-hoy">
    <div class="wrap">
      <h2 class="sub" id="h-hoy">Lo que pasa hoy</h2>
      <div class="plain p-4" style="margin-top:24px">%s</div>
    </div>
  </section>

  <section class="band" aria-labelledby="h-start">
    <div class="wrap start">
      <div>
        <h2 class="sub" id="h-start">Por dónde empezar</h2>
        <p class="start-x">%s</p>
      </div>
      %s
    </div>
  </section>

  <section class="band" id="productos" aria-labelledby="h-prods">
    <div class="wrap">
      <div class="head">
        <h2 class="h2" id="h-prods">Productos para %s<span class="dot"></span></h2>
        <p class="lead">Toca un producto para ver qué cambia en tu tiempo, en tu control y en tus ventas.</p>
      </div>%s
    </div>
  </section>
''' % (''.join('<article><h3>%s</h3><p>%s</p></article>' % (e(x['titulo']), e(x['texto'])) for x in s['problemas']),
       e(s['por_donde_empezar']), example or EXAMPLE[key], e(para), packs.replace('<div class="pack">', '<div class="pack" style="margin-top:0">', 1))
    if pdf:
        body += downloads([(pdf, '%s: un producto por página' % short)])
    body += tail
    body += cta_band(sector=path.split('/')[-1])
    return page(path + '/index.html', 'Software para %s | Favent Solutions' % para,
                '%s. %s %d productos.' % (s['titular'], s['subtitulo'], len(s['productos'])), 'sectores', body)


def lower1(t):
    return t[:1].lower() + t[1:]


def build_mas(k):
    """La página de uno de los sectores de mas_sectores. Con catálogo completo (FULL), la misma plantilla que los de SECT;
    si aún no lo tiene, su camino en cinco pasos."""
    mas = CAT['mas_sectores']
    m = mas[k]
    name, sl = m['sector'], slug(m['sector'])
    pdf = 'sectores/Favent-Solutions-%s.pdf' % sl
    a, b = mas[k - 1], mas[(k + 1) % len(mas)]
    otros = '''
  <section class="band" aria-labelledby="h-otros">
    <div class="wrap">
      <h2 class="sub" id="h-otros">Otros sectores</h2>
      <div class="mores"><a class="more" href="/sectores/%s/">%s</a><a class="more" href="/sectores/%s/">%s</a><a class="more" href="/sectores/">Ver todos los sectores</a></div>
    </div>
  </section>
''' % (slug(a['sector']), e(a['sector']), slug(b['sector']), e(b['sector']))
    if sl in FULL:
        foto = ('<figure class="sfig"><img src="/img/sec/%s.webp" width="640" height="480" alt="%s, foto de referencia" decoding="async">'
                '<figcaption class="ex">Foto de referencia, de Unsplash.</figcaption></figure>') % (sl, e(name))
        return build_sector(sl, 'sectores/' + sl, name, FULL[sl]['para'], pdf, s=FULL[sl], example=foto, tail=otros)
    pasos = [x['nombre'] for x in m['pasos']]
    assert len(pasos) == 5, name
    extra = '\n      <div class="row-cta"><a class="btn btn-sig" href="%s" target="_blank" rel="noopener">%sEscribir por WhatsApp%s</a><a class="btn btn-ghost" href="/pdf/%s" target="_blank" rel="noopener">Ver el PDF%s</a></div>' % (
        WA, I_WA, NEW_TAB, pdf, NEW_TAB)
    body = phero([('Sectores', '/sectores/'), (name, None)], name,
                 '%s Así se digitaliza, en cinco pasos: de la landing a todo el negocio en el móvil.' % m['problema'], extra)
    body += '''
  <section class="band first" aria-labelledby="h-camino">
    <div class="wrap start">
      <figure class="sfig"><img src="/img/sec/%s.webp" width="640" height="480" alt="%s, foto de referencia" decoding="async"><figcaption class="ex">Foto de referencia, de Unsplash.</figcaption></figure>
      <div>
        <h2 class="sub" id="h-camino">Tu camino en cinco pasos</h2>
        <ol class="path5">%s</ol>
        <p class="note">Empieza por el primero y añade el resto cuando lo necesites.</p>
      </div>
    </div>
  </section>
''' % (sl, e(name), ''.join('<li><span class="step-n" aria-hidden="true">%02d</span><span>%s</span></li>' % (i + 1, e(n)) for i, n in enumerate(pasos)))
    # Los pasos del PDF del nicho que no están entre los cinco (los mismos que ofrece el formulario de contacto)
    have = set(n.lower() for n in pasos)
    more = [x['nombre'] for x in NICHOS_PDF.get(name) or [] if not x['nombre'].lower().startswith('landing') and x['nombre'].lower() not in have]
    if more:
        body += '''
  <section class="band" aria-labelledby="h-add">
    <div class="wrap">
      <h2 class="sub" id="h-add">Lo que se puede añadir después</h2>
      <ul class="adds">%s</ul>
    </div>
  </section>
''' % ''.join('<li>%s</li>' % e(n) for n in more)
    body += '''
  <section class="band" aria-labelledby="h-con">
    <div class="wrap">
      <h2 class="sub" id="h-con">Lo que va con el software</h2>
      <div class="plain" style="margin-top:24px">
        <article><h3>Tu web</h3><p>Nueve piezas: de la landing esencial a la web con reservas, pago de la señal y agenda.</p><a class="more" style="margin-top:0" href="/webs/">Ver las webs</a></article>
        <article><h3>Piezas con QR y NFC</h3><p>Tarjetas de visita NFC, placas de reseñas y cartas con QR, con tu marca, en madera, metal, aluminio o PVC.</p><a class="more" style="margin-top:0" href="/piezas/">Ver las piezas</a></article>
        <article><h3>Proyectos reales</h3><p>Webs publicadas y un software a medida, con sus capturas.</p><a class="more" style="margin-top:0" href="/proyectos/">Ver los proyectos</a></article>
      </div>
    </div>
  </section>
'''
    body += downloads([(pdf, '%s: su camino en cinco pasos' % name)])
    body += otros
    body += cta_band(sector=sl)
    desc = 'Software para %s. %s Cinco pasos: %s.' % (lower1(name), m['problema'], ', '.join(lower1(n) for n in pasos))
    if len(desc) > 165:  # Google corta la descripción hacia los 160 caracteres
        desc = 'Software para %s. %s Cinco pasos, de la landing a todo el negocio en el móvil.' % (lower1(name), m['problema'])
    return page('sectores/%s/index.html' % sl, 'Software para %s | Favent Solutions' % lower1(name), desc, 'sectores', body)


def build_sectores():
    total = len(SECT) + len(CAT['mas_sectores'])
    body = phero([('Sectores', None)], 'Tu sector, paso a paso',
                 '%d sectores, cada uno con su catálogo: lo que pasa hoy, por dónde empezar y sus productos. Cada tarjeta es su PDF: se puede ver o descargar.' % total)
    body += '''
  <section class="band first" id="mas" aria-label="Sectores">
    <div class="wrap">
      %s
      %s
      <p class="note" style="margin-top:24px">¿No ves tu sector? Escríbenos igualmente: casi siempre se parte de una landing con reservas y una agenda.</p>
    </div>
  </section>
''' % (all_cards(), FOTOS_SEC)
    body += downloads([PDF_MAS], title='En resumen')
    body += cta_band()
    return page('sectores/index.html', 'Software por sector | Favent Solutions',
                'Software para %d sectores: náutica, restaurantes, excursiones, buceo, vela y surf, beach clubs, peluquerías y más. Cada uno con su página y su PDF.' % total,
                'sectores', body)


# ================================================================ PROYECTOS
PROJ = [
    {'id': 'sextante-capital', 'nombre': 'Sextante Capital', 'url': 'https://sextantecapital.com', 'dominio': 'sextantecapital.com', 'tipo': 'Landing esencial',
     'texto': 'Landing para una firma de financiación y estructuración de capital. Una página clara, en español e inglés, con una calculadora que orienta al cliente antes de la primera llamada.',
     'piezas': [1], 'shots': ['sextante-d', 'sextante-m', 'sextante-que-hacemos', 'sextante-calculadora']},
    {'id': 'north-luxury-transfers', 'nombre': 'North Luxury Transfers', 'url': None, 'dominio': None, 'tipo': 'Landing profesional y páginas para Google',
     'texto': 'Web de un servicio de traslados privados en Mallorca. Vídeo en la portada, precio cerrado por destino, una página por trayecto y los botones de reservar y de WhatsApp siempre a mano. En español, inglés y alemán.',
     'piezas': [2, 3], 'shots': ['northlux-d', 'northlux-m', 'northlux-servicios', 'northlux-destinos', 'northlux-ruta-d']},
    {'id': 'zafiro-boat', 'nombre': 'Zafiro Boat', 'url': 'https://zafiroboat.com', 'dominio': 'zafiroboat.com', 'tipo': 'Web con reservas',
     'texto': 'Web de un barco de excursiones en Port de Pollença. Cada excursión tiene su página, con duración, capacidad y precio. La reserva es online: el cliente ve los días libres, elige horario y paga la señal del 50 % con tarjeta. En español, inglés y alemán.',
     'piezas': [6, 7, 8], 'shots': ['zafiro-d', 'zafiro-m', 'zafiro-sec-excursiones', 'zres-dia-d', 'zres-pago-d']},
    {'id': 'favent', 'nombre': 'favent.app', 'url': 'https://www.favent.app', 'dominio': 'favent.app', 'tipo': 'Landing de producto',
     'texto': 'La web de Favent, nuestro producto propio. Fondo en movimiento, pantallas del producto que se pueden tocar, planes claros y un formulario de solicitud conectado a la app.',
     'piezas': [4], 'shots': ['favent-d', 'favent-m', 'favent-producto', 'favent-funciona', 'favent-planes']},
    {'id': 'usa-auto-drivers', 'nombre': 'USA Auto Drivers', 'url': 'https://usaautodrivers.com', 'dominio': 'usaautodrivers.com', 'tipo': 'Software de transporte de vehículos',
     'texto': 'Software a medida para una empresa de transporte de vehículos. El cliente pide el traslado, la oficina lo asigna y lo sigue en el mapa, el conductor recoge y entrega el coche con fotos y firma desde su app, y la factura sale sola con los viajes del periodo. Las capturas llevan datos de prueba.',
     'piezas': [], 'uses': 'Software a medida, de la petición del cliente a la factura',
     'shots': ['usad-d', 'usad-m', 'usad-detalle', 'usad-conductor', 'usad-factura']},
]


def build_proyectos():
    w = {p['n']: p for p in CAT['webs']}
    arts = ''
    for i, p in enumerate(PROJ):
        link = '<a href="%s" target="_blank" rel="noopener">%s%s</a>' % (p['url'], p['dominio'], NEW_TAB) if p['url'] else ''
        u = ['<a href="/webs/#pieza-%d">%s</a>' % (n, e(w[n]['nombre'][0].lower() + w[n]['nombre'][1:])) for n in p['piezas']]
        if u:
            uses = 'Piezas de web que usa: ' + (u[0] if len(u) == 1 else ', '.join(u[:-1]) + ' y ' + u[-1])
        else:
            uses = e(p['uses'])
        s = p['shots']
        arts += '''
      <article class="proj" id="%s">
        <div class="proj-h">
          <div class="proj-id"><h2 translate="no">%s</h2>%s%s</div>
          <div class="proj-d"><p>%s</p><p class="uses">%s.</p></div>
        </div>
        <div class="proj-g">%s%s</div>
        <div class="proj-x">%s</div>
      </article>''' % (p['id'], e(p['nombre']), tag('Proyecto real', True), link, e(p['texto']), uses,
                       win(s[0], lazy=i > 0), mob(s[1], lazy=i > 0), ''.join(win(x) for x in s[2:]))
    body = phero([('Proyectos', None)], 'Proyectos reales', 'Cuatro webs publicadas y un software a medida. Las capturas son de los proyectos reales, no de maquetas.')
    body += '''
  <section class="band first" aria-label="Proyectos reales">
    <div class="wrap">%s
    </div>
  </section>

''' % arts.replace('<article class="proj"', '<article class="proj" style="border-top:0;padding-top:0"', 1)
    body += downloads([PDF_PROJ])
    body += cta_band('¿El siguiente es el tuyo?', 'Cuéntanos tu negocio y te decimos por dónde empezaríamos.')
    return page('proyectos/index.html', 'Proyectos reales | Favent Solutions',
                'Proyectos de Favent Solutions: las webs de Sextante Capital, North Luxury Transfers, Zafiro Boat y favent.app, y el software de USA Auto Drivers, con capturas reales.',
                'proyectos', body)


# ================================================================ PDF
def build_pdfs():
    body = phero([('PDF', None)], 'Catálogos en PDF',
                 'Todo el catálogo en %d PDF, para enseñarlo en una visita o enviarlo después. Se pueden ver en el navegador o descargar.' % len(PDFS))
    body += '''
  <section class="band first" aria-label="Catálogos en PDF">
    <div class="wrap">
      <ul class="dls">%s</ul>
      <a class="more" href="/sectores/">Ver el PDF de cada uno de los otros %d sectores</a>
    </div>
  </section>
''' % (''.join(pdf_row(f, n) for f, n in PDFS), len(CAT['mas_sectores']))
    body += cta_band()
    return page('pdf/index.html', 'Catálogos en PDF | Favent Solutions',
                'Los catálogos de Favent Solutions en PDF: webs, náutica, restaurantes, más sectores, proyectos y piezas, y uno por cada sector. Para ver o descargar.',
                '', body)


# ================================================================ PIEZAS
def build_piezas():
    pz = PART['piezas'].replace('src="img/', 'src="/img/')
    i, j = pz.index('<div class="head">'), pz.index('<ul class="shots">')
    pz = pz[:i] + pz[j:]
    pz = pz.replace('<section class="band" id="piezas" aria-labelledby="h-piezas">', '<section class="band first" id="piezas" aria-label="Las piezas">')
    body = phero([('Piezas', None)], 'Piezas físicas con acabado premium',
                 'Es lo primero que tu cliente ve y toca de tu negocio digital. Por eso diseñamos cada pieza como parte de tu marca y la fabricamos en madera, metal, aluminio o PVC, en lugar de pegar un QR genérico en la pared.')
    body += '\n' + pz + '\n' + PART['statement'] + '\n' + PART['digitalizacion']
    body += downloads([PDF_PIEZAS])
    body += cta_band('Hablemos de tus piezas', 'Dinos qué negocio tienes y dónde irían las piezas. Te respondemos con una propuesta.')
    return page('piezas/index.html', 'Piezas con QR y NFC | Favent Solutions',
                'Tarjetas de visita NFC, placas de reseñas y cartas con QR, diseñadas con tu marca y fabricadas en madera, metal, aluminio o PVC.',
                'piezas', body)


# ================================================================ SITEMAP
def legal_page(rel, title, h1, lead, sections):
    body = phero(None, h1, lead)
    body += '''
  <section class="band first" aria-label="%s">
    <div class="wrap legal">%s
      <p class="legal-upd">Última actualización: %s.</p>
    </div>
  </section>
''' % (e(h1), ''.join('\n      <h2>%s</h2>%s' % (e(t), ''.join('<p>%s</p>' % x for x in ps)) for t, ps in sections), HOY_TXT)
    return page(rel, title + ' | Favent Solutions', lead, '', body)


HOY_TXT = '6 de diciembre de 2026'


def build_legal():
    L = {k: e(v) for k, v in LEGAL.items()}
    who = '%s, con NIF %s y domicilio en %s%s' % (L['titular'], L['nif'], L['domicilio'], ('. ' + L['registro']) if L['registro'] else '')
    mail = '<a href="mailto:%s">%s</a>' % (MAIL, MAIL)
    u1 = legal_page('aviso-legal/index.html', 'Aviso legal', 'Aviso legal', 'Quién está detrás de esta web y las condiciones para usarla.', [
        ('Titular de la web', ['En cumplimiento de la Ley 34/2002, de servicios de la sociedad de la información y de comercio electrónico (LSSI), te informamos de que esta web, www.faventsolutions.com, pertenece a %s.' % who,
                               'Contacto: %s y WhatsApp %s.' % (mail, WA_TXT)]),
        ('Uso de la web', ['La web da información sobre nuestros servicios de digitalización: webs, software y piezas con QR y NFC. Usarla implica aceptar estas condiciones.',
                           'Las pantallas dibujadas y los datos que aparecen en ellas son de ejemplo y van marcados como tales. Las capturas de proyectos reales se enseñan con permiso de sus titulares.']),
        ('Propiedad intelectual', ['Los textos, el diseño, el logotipo y el código de esta web son de Favent Solutions o se usan con licencia. Las marcas y capturas de los proyectos pertenecen a sus titulares. Las fotos de referencia son de Pexels y Unsplash, con su licencia.',
                                   'No se permite copiar ni reutilizar el contenido sin autorización por escrito.']),
        ('Enlaces', ['Esta web enlaza con otras (por ejemplo, las de nuestros proyectos y WhatsApp). No somos responsables de su contenido ni de sus condiciones.']),
        ('Ley aplicable', ['Estas condiciones se rigen por la ley española.'])])
    u2 = legal_page('privacidad/index.html', 'Privacidad y cookies', 'Privacidad y cookies', 'Qué datos recogemos, para qué y cómo puedes ejercer tus derechos. Esta web no usa cookies.', [
        ('Responsable', ['El responsable del tratamiento de tus datos es %s. Puedes escribirnos a %s.' % (who, mail)]),
        ('Qué datos tratamos y para qué', ['Cuando nos envías el formulario de contacto tratamos tu nombre, tu email y, si los das, tu empresa, tu teléfono, tu sector, lo que te interesa y tu comentario. Los usamos solo para responderte y prepararte una propuesta.',
                                          'Si nos escribes por WhatsApp o por email, tratamos los datos que nos mandes, con la misma finalidad.']),
        ('Base legal', ['Tratamos estos datos porque nos los pides tú para recibir información o una propuesta (medidas precontractuales, art. 6.1.b del RGPD) y con tu consentimiento al enviarlos (art. 6.1.a).']),
        ('Cuánto tiempo los guardamos', ['Mientras dure la conversación y, si llegamos a trabajar juntos, durante la relación y los plazos que exija la ley. Si no, los borramos como máximo un año después del último contacto.']),
        ('Quién más los ve', ['No vendemos ni cedemos tus datos. El formulario se envía con Web3Forms, que nos lo hace llegar por email; la web está alojada en GitHub Pages. Ambos actúan como encargados del tratamiento.' + (' Para contar visitas usamos GoatCounter, que no usa cookies ni guarda datos que te identifiquen.' if GOATCOUNTER else ''),
                              'Algunos de estos servicios están fuera de la Unión Europea y trabajan con las garantías que prevé el RGPD.']),
        ('Tus derechos', ['Puedes pedir acceder a tus datos, corregirlos, borrarlos, limitar u oponerte a su uso y llevártelos, escribiendo a %s. Si crees que no los tratamos bien, puedes reclamar ante la Agencia Española de Protección de Datos (aepd.es).' % mail]),
        ('Cookies', ['Esta web no usa cookies: ni de publicidad, ni de análisis, ni propias. Por eso no te pedimos que las aceptes.' + (' Las visitas se cuentan con GoatCounter, sin cookies.' if GOATCOUNTER else '')])])
    return [u1, u2]


def build_404():
    body = phero(None, 'No encontramos esta página', 'Puede que la dirección haya cambiado. Desde aquí llegas a todo lo que hacemos.',
                 '\n      <div class="row-cta"><a class="btn btn-sig" href="/">Ir al inicio</a><a class="btn btn-ghost" href="/sectores/">Ver los sectores</a><a class="btn btn-ghost" href="/webs/">Ver las webs</a></div>')
    page('404.html', 'Página no encontrada | Favent Solutions', 'Esta página no existe o ha cambiado de dirección.', '', body, noindex=True)


MANIFEST = {'name': 'Favent Solutions', 'short_name': 'Favent Solutions', 'start_url': '/', 'display': 'browser',
            'background_color': '#0F1114', 'theme_color': '#0F1114', 'lang': 'es',
            'icons': [{'src': '/img/icon-192.png?v=2', 'sizes': '192x192', 'type': 'image/png'}, {'src': '/img/icon-512.png?v=2', 'sizes': '512x512', 'type': 'image/png'}]}


def fechas_sitemap():
    """Las fechas que ya tiene sitemap.xml, por dirección."""
    try:
        sm = io.open(os.path.join(ROOT, 'sitemap.xml'), encoding='utf-8').read()
    except (IOError, OSError):
        return {}
    return dict(re.findall(r'<loc>([^<]+)</loc>\s*<lastmod>([^<]+)</lastmod>', sm))


def fecha_de(url, fechas):
    """La fecha de una página en el sitemap: hoy si esta pasada la ha cambiado; si no, la que ya tenía. Sin
    sitemap se toma la de su último cambio en git. Así, generar dos veces deja el mismo sitemap."""
    rel = url[len(SITE) + 1:]
    rel = rel + 'index.html' if not rel or rel.endswith('/') else rel
    if rel not in CAMBIADAS:
        if url in fechas:
            return fechas[url]
        try:
            f = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', rel], cwd=ROOT, capture_output=True, text=True).stdout.strip()
            if re.match(r'^\d{4}-\d\d-\d\d$', f):
                return f
        except OSError:
            pass
    return datetime.date.today().isoformat()


def main():
    build_404()
    write('site.webmanifest', json.dumps(MANIFEST, ensure_ascii=False, indent=1) + '\n')
    urls = [build_home(), build_webs(), build_sectores()]
    urls += [build_sector(*s) for s in SECT]
    urls += [build_mas(k) for k in range(len(CAT['mas_sectores']))]
    urls += [build_proyectos(), build_piezas(), build_pdfs()]
    if LEGAL_OK:
        urls += build_legal()
    fechas = fechas_sitemap()
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(
        '  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>\n  </url>\n' % (u, fecha_de(u, fechas)) for u in urls) + '</urlset>\n'
    write('sitemap.xml', sm)
    write(INDEXNOW + '.txt', INDEXNOW + '\n')
    print('ok:', len(urls), 'páginas')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
