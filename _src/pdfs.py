# -*- coding: utf-8 -*-
"""Genera los PDF de pdf/ a partir de _src/catalogo.json, con la identidad de la web.

Uso:  python _src/pdfs.py            (y después  python _src/build.py  para actualizar los tamaños)

Cada PDF es una serie de diapositivas de 1280 x 720 px (16:9, como los PDF del encargo).
Las páginas se escriben en HTML con los estilos de la web (assets/site.css) y se imprimen con
Chrome sin ventana. Hacen falta Chrome y Pillow (pip install pillow); si no está en la ruta habitual, indicarla
en la variable de entorno CHROME.
"""
import functools, http.server, os, re, shutil, socket, subprocess, sys, threading

from PIL import Image  # pip install pillow

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B  # noqa: E402

e = B.e
TMP = os.path.join(B.SRC, '_print')
CHROME = os.environ.get('CHROME') or next((p for p in (
    r'C:\Program Files\Google\Chrome\Application\chrome.exe',
    r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
    r'C:\Program Files\Microsoft\Edge\Application\msedge.exe',
    r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/usr/bin/google-chrome', '/usr/bin/chromium') if os.path.exists(p)), None)

CSS = '''
@page{size:1280px 720px;margin:0}
html,body{margin:0;padding:0;background:#090A0C;-webkit-print-color-adjust:exact;print-color-adjust:exact;overflow:visible}
.pg{position:relative;width:1280px;height:720px;overflow:hidden;break-after:page;break-inside:avoid;background:var(--canvas);color:var(--ink);padding:64px 72px 84px;display:flex;flex-direction:column}
.pg:last-child{break-after:auto}
.pf{position:absolute;left:72px;right:72px;bottom:30px;display:flex;justify-content:space-between;align-items:center;font:400 12px/1 var(--m);color:var(--ink-dim)}
.pf .sl-mark{width:18px;height:18px}.pf .sl{gap:8px}.pf .sl-w{font-size:11px}
.pf-l{display:flex;align-items:center;gap:18px}
.pf-l em{font-style:normal;color:var(--ink-subtle)}
/* portada y contacto */
.pg.dark{background:var(--canvas-deep);padding:64px 72px 72px;justify-content:space-between}
.pg.dark .sl-mark{width:38px;height:38px}.pg.dark .sl-w{font-size:20px}.pg.dark .sl{gap:14px}
.cv{max-width:760px;position:relative;z-index:1}
.cv-k{font-size:19px;font-weight:500;color:var(--sig-soft);margin:0 0 18px}
.cv h1{font-size:68px;line-height:1.02;letter-spacing:-.04em;font-weight:600;margin:0;text-wrap:balance}
.cv h1.long{font-size:54px}
.cv p.lead{font-size:22px;line-height:1.45;max-width:36em;margin:22px 0 0;color:var(--ink-muted)}
.cv-b{font:400 14px/1.5 var(--m);color:var(--ink-subtle);position:relative;z-index:1;max-width:760px}
.cv-art{position:absolute;right:-56px;bottom:-56px;width:440px;height:440px}
.ct{display:grid;gap:18px;margin-top:36px;max-width:700px;font:400 30px/1.2 var(--m);letter-spacing:-.02em}
.ct div{display:grid;grid-template-columns:150px 1fr;align-items:baseline;gap:20px;padding-top:18px;border-top:1px solid var(--line-2)}
.ct span{font:500 15px/1.2 var(--f);letter-spacing:0;color:var(--sig-soft)}
/* cabecera de página */
.ph{display:flex;justify-content:space-between;align-items:flex-end;gap:40px;margin-bottom:34px}
.ph h2{font-size:42px;line-height:1.05;letter-spacing:-.035em;font-weight:600;margin:0;max-width:18em;text-wrap:balance}
.ph p{margin:0;font-size:17px;line-height:1.45;color:var(--ink-muted);max-width:26em}
.lg{list-style:none;margin:0;padding:0;display:grid;gap:8px;font-size:15px;color:var(--ink-muted)}
.lg li{display:flex;align-items:center;gap:10px;white-space:nowrap}
/* lo que pasa hoy + por dónde empezar */
.two{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:64px;flex:1;min-height:0}
.hoy{display:grid;align-content:start}
.hoy article{padding:20px 0;border-top:1px solid var(--line-2);display:grid;grid-template-columns:150px 1fr;gap:20px;align-items:baseline}
.hoy h3{margin:0;font-size:19px;font-weight:500;letter-spacing:-.01em}
.hoy p{margin:0;font-size:18px;line-height:1.45;color:var(--ink-muted)}
.k{margin:0 0 14px;font-size:16px;font-weight:500;color:var(--sig-soft)}
.st{font-size:25px;line-height:1.25;letter-spacing:-.025em;font-weight:500;margin:0 0 22px;text-wrap:balance}
.two .cap{gap:10px;max-width:400px}.two .cap figcaption{font-size:13px}
/* índice */
.ix{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0 28px;align-content:start}
.ix.c3{grid-template-columns:repeat(3,minmax(0,1fr))}.ix.c3 div{padding:24px 0 26px}.ix.c3 b{font-size:22px}.ix.c3 span{font-size:17px}
.ix div{display:grid;grid-template-columns:34px 1fr;gap:4px 0;padding:14px 0 16px;border-top:1px solid var(--line-2);align-content:start}
.ix i{font:400 13px/1.8 var(--m);color:var(--ink-subtle);font-style:normal;grid-row:span 2}
.ix b{font-size:19px;font-weight:500;line-height:1.25;letter-spacing:-.01em;display:flex;align-items:baseline;gap:8px}
.ix b::after{content:"";flex:none;width:7px;height:7px;border-radius:2px;box-shadow:inset 0 0 0 1px var(--ink-subtle);transform:translateY(-1px)}
.ix .ok b::after{background:var(--sig);box-shadow:none}
.ix.plain-b b::after{display:none}
.ix span{font-size:15.5px;line-height:1.4;color:var(--ink-muted)}
/* producto y pieza de web */
.pr{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:72px;align-items:center;flex:1;min-height:0}
.pr.web{grid-template-columns:minmax(0,9fr) minmax(0,11fr);gap:56px}
.pnm{display:flex;align-items:center;gap:14px;margin:0 0 32px;font-size:21px;font-weight:500;color:var(--ink-2)}
.pnm i{font:400 14px/1 var(--m);color:var(--sig-soft);font-style:normal}
.pr .ba{gap:14px 20px}
.pr .ba dt{font-size:15px}
.pr .ba .was{font-size:21px;line-height:1.35}
.pr .ba .now{font-size:52px;line-height:1.06;letter-spacing:-.035em;font-weight:600}
.pr.web .ba .now{font-size:42px}
.pw{margin:28px 0 0;font-size:22px;line-height:1.45;color:var(--ink-muted);max-width:27em}
.pr.web .pw{font-size:20px}.pr.web .tcv{margin-top:30px}.pr.web .tcv dd{font-size:15.5px}.pr.web .tcv dt{font-size:14px}
.bx{border:1px solid var(--line-2);border-radius:var(--r-4);background:var(--card);padding:34px 36px}
.bx .k{margin-bottom:18px;font-size:17px}
.bx .list{gap:13px;margin:0 0 30px}
.bx .list li{font-size:20px;line-height:1.4;padding-left:26px;color:var(--ink)}
.bx .list li::before{top:.5em}
.bx .tcv-v div{grid-template-columns:86px minmax(0,1fr);padding:14px 0}
.bx .tcv-v div:first-child{padding-top:14px;border-top:1px solid var(--line-2)}
.bx .tcv dt{font-size:15px}.bx .tcv dd{font-size:18.5px;line-height:1.4}
.pr .cap{gap:12px}
/* packs */
.pk{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:24px;align-items:start}
.pk .bx{padding:28px 30px}
.pk h3{margin:0 0 8px;font-size:30px;letter-spacing:-.03em;line-height:1.15}
.pk p{margin:0 0 22px;font-size:17.5px;line-height:1.45;color:var(--ink-muted);min-height:2.9em}
.pk .list{gap:11px;margin:0;padding-top:18px;border-top:1px solid var(--line-2)}
.pk .list li{font-size:17.5px;padding-left:22px;color:var(--ink-2)}
/* más sectores */
.ms{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:40px;flex:1;align-content:center}
.ms h3{margin:0 0 10px;font-size:28px;line-height:1.15;letter-spacing:-.03em;font-weight:600;min-height:2.3em;text-wrap:balance}
.ms p{margin:0 0 24px;font-size:17.5px;line-height:1.45;color:var(--ink-muted);min-height:2.9em}
.ms ol{list-style:none;margin:0;padding:0}
.ms li{display:grid;grid-template-columns:26px 1fr auto;gap:0 8px;align-items:baseline;padding:15px 0;border-top:1px solid var(--line-2);font-size:17.5px;line-height:1.35;color:var(--ink-2)}
.ms li i{font:400 12px/1 var(--m);color:var(--ink-subtle);font-style:normal}
.ms li.ok{color:var(--ink)}
.ms li em{font-style:normal;font-size:13px;font-weight:500;color:var(--sig-soft);white-space:nowrap}
'''

ART = ('<svg class="cv-art" viewBox="0 0 560 560" fill="none" aria-hidden="true">'
       '<rect x="70" y="370" width="120" height="120" rx="26" fill="#C9A76B"/>'
       '<path d="M70 268a222 222 0 0 1 222 222" stroke="#EEEBE5" stroke-opacity=".5" stroke-width="30" stroke-linecap="round"/>'
       '<path d="M70 156a334 334 0 0 1 334 334" stroke="#EEEBE5" stroke-opacity=".22" stroke-width="30" stroke-linecap="round"/>'
       '<path d="M70 44a446 446 0 0 1 446 446" stroke="#EEEBE5" stroke-opacity=".09" stroke-width="30" stroke-linecap="round"/></svg>')


class Doc:
    def __init__(self, fname, section):
        self.fname, self.section, self.pages = fname, section, []

    def add(self, body, kind=''):
        n = len(self.pages) + 1
        foot = '' if kind == 'dark' else '<div class="pf"><span class="pf-l">%s<em>%s</em></span><span>%02d</span></div>' % (B.LOGO, e(self.section), n)
        self.pages.append('<section class="pg %s">%s%s</section>' % (kind, body, foot))

    def cover(self, kicker, title, lead, note):
        self.add('%s<div class="cv"><p class="cv-k">%s</p><h1%s>%s<span class="dot"></span></h1><p class="lead">%s</p></div>'
                 '<div class="cv-b">%s</div>%s'
                 % (B.LOGO, e(kicker), ' class="long"' if len(title) > 38 else '', e(title), e(lead), e(note), ART), 'dark')

    def contact(self, title='Hablemos de tu negocio', lead='Cuéntanos qué quieres digitalizar y te respondemos con una propuesta.'):
        self.add('%s<div class="cv"><h1>%s<span class="dot"></span></h1><p class="lead">%s</p>'
                 '<div class="ct"><div><span>WhatsApp</span>%s</div><div><span>Correo</span>%s</div><div><span>Web</span>faventsolutions.com</div></div></div><div></div>'
                 % (B.LOGO, e(title), e(lead), B.WA_TXT, B.MAIL), 'dark')

    def html(self):
        body = ''.join(self.pages).replace(' loading="lazy"', '')
        for name in sorted(set(re.findall(r'/img/cap/([a-z0-9-]+)\.webp', body))):
            jpg = os.path.join(TMP, 'cap', name + '.jpg')
            if not os.path.exists(jpg):
                os.makedirs(os.path.dirname(jpg), exist_ok=True)
                Image.open(os.path.join(B.ROOT, 'img', 'cap', name + '.webp')).convert('RGB').save(jpg, 'JPEG', quality=86, optimize=True)
            body = body.replace('/img/cap/%s.webp' % name, '/_src/_print/cap/%s.jpg' % name)
        return ('<!doctype html><html lang="es"><head><meta charset="utf-8"><title>%s</title>'
                '<link rel="stylesheet" href="/assets/site.css"><style>%s</style></head><body>%s</body></html>'
                % (e(self.section + ' | Favent Solutions'), CSS, body))


def head(title, right=''):
    return '<div class="ph"><h2>%s<span class="dot"></span></h2>%s</div>' % (e(title), right)


def legend(key, has_ok):
    ok_txt = 'Hecho en un proyecto real de transporte de vehículos' if key == 'vehiculos' else 'Hecho en la app de Favent'
    return '<ul class="lg">%s<li>%s%s</li></ul>' % (
        '<li>%s%s</li>' % (B.tag('Ya funciona', True), ok_txt) if has_ok else '', B.tag('A medida'), 'Lo construimos para tu negocio')


def sector(key, short, para, fname):
    s = B.CAT['sectores'][key]
    d = Doc(fname, short)
    prods = s['productos']
    has_ok = any(p['estado'] == 'Ya funciona' for p in prods)
    d.cover(short, s['titular'], s['subtitulo'], B.counts(s).capitalize())
    # lo que pasa hoy + por dónde empezar
    d.add(head('Lo que pasa hoy y por dónde empezar') + '<div class="two"><div class="hoy">%s</div><div><p class="k">Por dónde empezar</p><p class="st">%s</p>%s</div></div>' % (
        ''.join('<article><h3>%s</h3><p>%s</p></article>' % (e(x['titulo']), e(x['texto'])) for x in s['problemas']),
        e(s['por_donde_empezar']), B.EXAMPLE[key]))
    # índice
    d.add(head('%d productos para %s' % (len(prods), para), legend(key, has_ok)) + '<div class="ix">%s</div>' % ''.join(
        '<div%s><i>%02d</i><b>%s</b><span>%s</span></div>' % (' class="ok"' if p['estado'] == 'Ya funciona' else '', p['n'], e(p['nombre']), e(p['mejora'])) for p in prods))
    # un producto por página
    for p in prods:
        d.add('<div class="pr"><div><p class="pnm"><i>%02d</i>%s%s</p>'
              '<dl class="ba"><dt>Antes</dt><dd class="was">%s</dd><dt class="now-l">Ahora</dt><dd class="now">%s</dd></dl><p class="pw">%s</p></div>'
              '<div class="bx"><p class="k">Qué incluye</p><ul class="list">%s</ul>%s</div></div>'
              % (p['n'], e(p['nombre']), B.tag(p['estado'], p['estado'] == 'Ya funciona'), e(p['antes']), e(p['mejora']), e(p['que_cambia']),
                 ''.join('<li>%s</li>' % e(x) for x in p['detalle']), B.tcv(p, True)))
    # packs
    d.add(head('Tres formas de empezar', '<p>Los productos se suman por pasos. Empieza por el primero y añade el resto cuando lo necesites.</p>')
          + '<div class="pk">%s</div>' % ''.join(
        '<div class="bx"><h3>%s</h3><p>%s</p><ul class="list">%s</ul></div>' % (e(pk['nombre']), e(pk['texto']), ''.join('<li>%s</li>' % e(x) for x in pk['incluye']))
        for pk in s['packs']))
    d.contact()
    return d


def webs(fname):
    w = B.CAT['webs']
    d = Doc(fname, 'Webs')
    d.cover('Webs', 'Nueve piezas para tu web',
            'De la landing esencial a la web que reserva, cobra la señal y llena tu agenda. Cada pieza resuelve un problema concreto y se suma a las anteriores.',
            'Con capturas de proyectos reales')
    d.add(head('De la landing a la agenda', '<p>Las cinco primeras son landings. Las cuatro últimas convierten la web en un sistema de reservas.</p>')
          + '<div class="ix c3 plain-b">%s</div>' % ''.join('<div><i>%02d</i><b>%s</b><span>%s</span></div>' % (p['n'], e(p['nombre']), e(p['mejora'])) for p in w))
    fig = {
        1: B.duo('sextante-d', 'sextante-m', B.label(w[0]['ejemplo'])),
        2: B.duo('northlux-d', 'northlux-m', B.label(w[1]['ejemplo'])),
        3: B.duo('northlux-ruta-d', 'northlux-ruta-m', B.label(w[2]['ejemplo'])),
        4: B.duo('favent-d', 'favent-m', B.label(w[3]['ejemplo'])),
        5: B.duo('zafiro-d', 'zafiro-m', B.label(w[4]['ejemplo'])),
        6: B.duo('zafiro-sec-excursiones', 'zafiro-sunset-m', B.label(w[5]['ejemplo'])),
        7: B.duo('zres-dia-d', 'zres-horarios-m', B.label(w[6]['ejemplo'])),
        8: B.duo('zres-pago-d', 'zres-pago-m', B.label(w[7]['ejemplo'])),
        9: B.AGENDA,
    }
    for p in w:
        d.add('<div class="pr web"><div><p class="pnm"><i>%02d</i>%s</p>'
              '<dl class="ba"><dt>Antes</dt><dd class="was">%s</dd><dt class="now-l">Ahora</dt><dd class="now">%s</dd></dl><p class="pw">%s</p>%s</div>'
              '<div>%s</div></div>' % (p['n'], e(p['nombre']), e(p['antes']), e(p['mejora']), e(p['que_cambia']), B.tcv(p), fig[p['n']]))
    d.contact('Hablemos de tu web', 'Cuéntanos qué tienes hoy y qué te gustaría que hiciera tu web. Te respondemos con una propuesta.')
    return d


def mas(fname):
    m = B.CAT['mas_sectores']
    d = Doc(fname, 'Más sectores')
    d.cover('Más sectores', 'Tu sector, paso a paso',
            'Todo negocio con clientes, reservas o equipo se puede digitalizar. %d sectores, cada uno con su camino en cinco pasos, de la landing a todo el negocio en el móvil.' % len(m),
            '«Ya funciona» marca los pasos que ya están hechos en la app de Favent.')
    for i in range(0, len(m), 3):
        cols = ''
        for x in m[i:i + 3]:
            steps = ''.join('<li%s><i>%d</i>%s%s</li>' % (' class="ok"' if p['ya_funciona'] else '', k + 1, e(p['nombre']), '<em>Ya funciona</em>' if p['ya_funciona'] else '<span></span>')
                            for k, p in enumerate(x['pasos']))
            cols += '<div><h3>%s</h3><p>%s</p><ol>%s</ol></div>' % (e(x['sector']), e(x['problema']), steps)
        d.add('<div class="ms">%s</div>' % cols)
    d.contact('¿No ves tu sector?', 'Escríbenos igualmente: casi siempre se parte de una landing con reservas y una agenda.')
    return d


DOCS = [  # (clave, documento)
    ('webs', lambda: webs('Favent-Solutions-Webs.pdf')),
    ('nautica', lambda: sector('nautica', 'Náutica', 'náutica', 'Favent-Solutions-Nautica.pdf')),
    ('restaurantes', lambda: sector('restaurantes', 'Restaurantes', 'restaurantes', 'Favent-Solutions-Restaurantes.pdf')),
    ('alojamientos', lambda: sector('alojamientos', 'Alojamientos', 'alojamientos', 'Favent-Solutions-Alojamientos.pdf')),
    ('vehiculos', lambda: sector('vehiculos', 'Transporte de vehículos', 'transporte de vehículos', 'Favent-Solutions-Transporte-de-vehiculos.pdf')),
    ('mas', lambda: mas('Favent-Solutions-Mas-sectores.pdf')),
]


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    if not CHROME:
        sys.exit('No encuentro Chrome. Indica su ruta en la variable de entorno CHROME.')
    only = set(sys.argv[1:])
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    os.makedirs(os.path.join(B.ROOT, 'pdf'), exist_ok=True)
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    handler = functools.partial(Quiet, directory=B.ROOT)
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        port = s.getsockname()[1]
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', port), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        for key, make in DOCS:
            if only and key not in only:
                continue
            d = make()
            with open(os.path.join(TMP, key + '.html'), 'w', encoding='utf-8', newline='\n') as f:
                f.write(d.html())
            out = os.path.join(B.ROOT, 'pdf', d.fname)
            subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--no-first-run', '--no-pdf-header-footer', '--hide-scrollbars',
                            '--user-data-dir=' + os.path.join(TMP, 'perfil'), '--virtual-time-budget=6000',
                            '--print-to-pdf=' + out, 'http://127.0.0.1:%d/_src/_print/%s.html' % (port, key)],
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
            print('ok: %s, %d páginas, %.1f MB' % (d.fname, len(d.pages), os.path.getsize(out) / 1048576.0))
    finally:
        srv.shutdown()
        if '--keep' not in os.environ.get('PDFS_FLAGS', ''):
            shutil.rmtree(TMP, ignore_errors=True)


if __name__ == '__main__':
    main()
