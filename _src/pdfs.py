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
.bx.em{padding:26px 30px;max-width:520px}
.bx.em h3{margin:0 0 6px;font-size:24px;letter-spacing:-.025em;line-height:1.2}
.bx.em p{margin:0 0 18px;font-size:17px;line-height:1.45;color:var(--ink-muted)}
.bx.em .list{gap:10px;margin:0;padding-top:16px;border-top:1px solid var(--line-2)}
.bx.em .list li{font-size:17.5px;padding-left:22px;color:var(--ink-2)}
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
/* proyectos */
.pjk{margin:0 0 16px;font-size:17px;font-weight:500;color:var(--sig-soft)}
.pjn{margin:0;font-size:52px;line-height:1.04;letter-spacing:-.035em;font-weight:600;text-wrap:balance}
.pju{margin:22px 0 0;font-size:15.5px;line-height:1.45;color:var(--ink-subtle);max-width:30em}
.pjf{margin:auto 0}
.pjx{display:grid;gap:24px;align-items:start}
.pjx.n2{grid-template-columns:repeat(2,minmax(0,1fr))}
.pjx.n3{grid-template-columns:769px 343px}
.pjx.n3 > :first-child{grid-row:span 2}
/* piezas */
.m4{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:48px;flex:1;align-content:center}
.m4 .piece{gap:20px;justify-items:stretch}
.m4 .piece-dev{max-width:none}
.m4 b{font-size:22px;font-weight:500;letter-spacing:-.02em;line-height:1}
.pg > .ex{font-size:13px}
.pzp{display:grid;grid-template-columns:minmax(0,9fr) minmax(0,11fr);gap:64px;align-items:center;flex:1;min-height:0}
.pzp > div > p{margin:26px 0 0;font-size:22px;line-height:1.45;color:var(--ink-muted)}
.pzp .list{margin:28px 0 0;gap:13px}
.pzp .list li{font-size:19px;line-height:1.4;padding-left:26px;color:var(--ink)}
.pzp .list li::before{top:.5em}
.pzp .shelf{background:var(--canvas-deep)}
.pzp.w .shelf{aspect-ratio:16/11}
.pzp .ex{font-size:13px}
.cmn{flex:1;display:flex;flex-direction:column;justify-content:space-between}
.stt{margin:0;font-size:42px;line-height:1.18;letter-spacing:-.03em;font-weight:500;max-width:23em;text-wrap:balance}
.pg .plain{margin-top:0;gap:0 36px;grid-template-columns:repeat(3,minmax(0,1fr))}
.pg .plain.p-4{grid-template-columns:repeat(4,minmax(0,1fr))}
.pg .plain article{padding-top:26px;gap:12px}
.pg .plain svg{width:28px;height:28px}
.pg .plain h3{font-size:24px;line-height:1.2;letter-spacing:-.02em}
.pg .plain p{font-size:18.5px;line-height:1.45;max-width:none}
.pg .plain.big h3{font-size:28px}
.pg .plain.big p{font-size:20px}
.pg .shots{gap:24px}
.pg .shots figcaption{font-size:16px}
.pg .shots-ex{margin:18px 0 0;font-size:13px}
/* un sector: portada con foto y camino en cinco pasos */
.pg.dark.foto .cv{max-width:610px}
.cv-ph{position:absolute;right:72px;top:191px;width:450px;height:338px;margin:0}
.cv-ph img{display:block;width:100%;height:auto;aspect-ratio:4/3;object-fit:cover;border-radius:var(--r-4);border:1px solid var(--line-2)}
.cv-ph figcaption{position:absolute;left:0;top:100%;margin-top:10px;font-size:12px;line-height:1.3;color:var(--ink-subtle);white-space:nowrap}
.w5{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:28px;flex:1;align-content:center;list-style:none;margin:0;padding:0}
.w5 li{display:grid;gap:14px;align-content:start;justify-items:start;padding-top:22px;border-top:2px solid var(--line-3)}
.w5 li.ok{border-top-color:var(--sig)}
.w5 i{font:400 15px/1 var(--m);color:var(--ink-subtle);font-style:normal}
.w5 li.ok i{color:var(--sig-soft)}
.w5 b{font-size:23px;font-weight:500;line-height:1.22;letter-spacing:-.02em;min-height:4.9em}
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
        foot = '' if kind.startswith('dark') else '<div class="pf"><span class="pf-l">%s<em>%s</em></span><span>%02d</span></div>' % (B.LOGO, e(self.section), n)
        self.pages.append('<section class="pg %s">%s%s</section>' % (kind, body, foot))

    def cover(self, kicker, title, lead, note, photo=None):
        art = ART if not photo else ('<figure class="cv-ph"><img src="/img/sec/%s.webp" width="640" height="480" alt="">'
                                     '<figcaption>Foto de referencia, de Unsplash</figcaption></figure>' % photo)
        self.add('%s<div class="cv"><p class="cv-k">%s</p><h1%s>%s<span class="dot"></span></h1><p class="lead">%s</p></div>'
                 '<div class="cv-b">%s</div>%s'
                 % (B.LOGO, e(kicker), ' class="long"' if len(title) > (30 if photo else 38) else '', e(title), e(lead), e(note), art),
                 'dark foto' if photo else 'dark')

    def contact(self, title='Hablemos de tu negocio', lead='Cuéntanos qué quieres digitalizar y te respondemos con una propuesta.'):
        self.add('%s<div class="cv"><h1>%s<span class="dot"></span></h1><p class="lead">%s</p>'
                 '<div class="ct"><div><span>WhatsApp</span>%s</div><div><span>Correo</span>%s</div><div><span>Web</span>faventsolutions.com</div></div></div><div></div>'
                 % (B.LOGO, e(title), e(lead), B.WA_TXT, B.MAIL), 'dark')

    def html(self):
        body = ''.join(self.pages).replace(' loading="lazy"', '')
        for name in sorted(set(re.findall(r'/img/((?:cap/|sec/)?[a-z0-9-]+)\.webp', body))):
            jpg = os.path.join(TMP, 'img', *(name + '.jpg').split('/'))
            if not os.path.exists(jpg):
                os.makedirs(os.path.dirname(jpg), exist_ok=True)
                Image.open(os.path.join(B.ROOT, 'img', *(name + '.webp').split('/'))).convert('RGB').save(jpg, 'JPEG', quality=86, optimize=True)
            body = body.replace('/img/%s.webp' % name, '/_src/_print/img/%s.jpg' % name)
        return ('<!doctype html><html lang="es"><head><meta charset="utf-8"><title>%s</title>'
                '<link rel="stylesheet" href="/assets/site.css"><style>%s</style></head><body>%s</body></html>'
                % (e(self.section + ' | Favent Solutions'), CSS, body))


def head(title, right=''):
    return '<div class="ph"><h2>%s<span class="dot"></span></h2>%s</div>' % (e(title), right)


def legend(key, has_ok):
    ok_txt = 'Hecho en el software de USA Auto Drivers' if key == 'vehiculos' else 'Hecho en la app de Favent'
    return '<ul class="lg">%s<li>%s%s</li></ul>' % (
        '<li>%s%s</li>' % (B.tag('Ya funciona', True), ok_txt) if has_ok else '', B.tag('A medida'), 'Lo construimos para tu negocio')


def sector(key, short, para, fname, s=None, photo=None):
    """El PDF de un sector: portada, lo que pasa hoy y por dónde empezar, índice, un producto por página, packs y contacto.
    Los cuatro primeros salen de catalogo.json; los demás, de _src/sectores/<sector>.json (s) y llevan su foto en la portada."""
    s = s or B.CAT['sectores'][key]
    d = Doc(fname, short)
    prods = s['productos']
    has_ok = any(p['estado'] == 'Ya funciona' for p in prods)
    d.cover(short, s['titular'], s['subtitulo'], B.counts(s).capitalize(), photo=photo)
    if photo:  # sin pantalla de ejemplo: al lado va el primer pack, que es por donde se empieza
        pk = s['packs'][0]
        ejemplo = '<div class="bx em"><h3>%s</h3><p>%s</p><ul class="list">%s</ul></div>' % (
            e(pk['nombre']), e(pk['texto']), ''.join('<li>%s</li>' % e(x) for x in pk['incluye']))
    else:
        ejemplo = B.EXAMPLE[key]
    # lo que pasa hoy + por dónde empezar
    d.add(head('Lo que pasa hoy y por dónde empezar') + '<div class="two"><div class="hoy">%s</div><div><p class="k">Por dónde empezar</p><p class="st">%s</p>%s</div></div>' % (
        ''.join('<article><h3>%s</h3><p>%s</p></article>' % (e(x['titulo']), e(x['texto'])) for x in s['problemas']),
        e(s['por_donde_empezar']), ejemplo))
    # índice
    d.add(head('%d productos para %s' % (len(prods), para), legend(key, has_ok)) + '<div class="ix%s">%s</div>' % (' c3' if len(prods) <= 9 else '', ''.join(
        '<div%s><i>%02d</i><b>%s</b><span>%s</span></div>' % (' class="ok"' if p['estado'] == 'Ya funciona' else '', p['n'], e(p['nombre']), e(p['mejora'])) for p in prods)))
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


def proyectos(fname):
    w = {p['n']: p for p in B.CAT['webs']}
    d = Doc(fname, 'Proyectos')
    d.cover('Proyectos', 'Proyectos reales', 'Cuatro webs publicadas y un software a medida. Las capturas son de los proyectos reales, no de maquetas.',
            'Sextante Capital, North Luxury Transfers, Zafiro Boat, favent.app y USA Auto Drivers')
    for p in B.PROJ:
        u = [w[n]['nombre'][0].lower() + w[n]['nombre'][1:] for n in p['piezas']]
        if u:
            uses = 'Piezas de web que usa: ' + (u[0] if len(u) == 1 else ', '.join(u[:-1]) + ' y ' + u[-1])
        else:
            uses = 'Lo que hace, producto a producto: software para ' + p['sector'][1]
        lab = B.label('Proyecto real' + (' · ' + p['dominio'] if p['dominio'] else ''))
        s = p['shots']
        d.add('<div class="pr web"><div><p class="pjk">%s</p><h2 class="pjn" translate="no">%s</h2><p class="pw">%s</p>'
              '<p class="pju">%s.</p></div><div>%s</div></div>'
              % (e(p['tipo']), e(p['nombre']), e(p['texto']), e(uses), B.duo(s[0], s[1], lab)))
        x = s[2:]
        d.add('<figure class="cap pjf"><div class="pjx n%d">%s</div><figcaption>%s<span translate="no">%s</span></figcaption></figure>'
              % (len(x), ''.join(B.win(n) for n in x), B.tag('Proyecto real', True), e(p['nombre'])))
    d.contact('¿El siguiente es el tuyo?', 'Cuéntanos tu negocio y te decimos por dónde empezaríamos.')
    return d


STAR = '<path fill="currentColor" d="M12 2.6 14.9 8.5l6.5.9-4.7 4.6 1.1 6.5L12 17.4l-5.8 3.1 1.1-6.5-4.7-4.6 6.5-.9z"/>'


def _rnd(seed):
    """El mismo generador que assets/site.js, para que los QR dibujados sean los de la web."""
    s = [seed]
    def nxt():
        s[0] = (s[0] * 9301 + 49297) % 233280
        return s[0] / 233280.0
    return nxt


def qr(seed):
    """QR decorativo de las piezas (función qr de assets/site.js)."""
    n, rnd, out = 25, _rnd(seed), ''
    for y in range(n):
        for x in range(n):
            if (x < 8 and y < 8) or (x > n - 9 and y < 8) or (x < 8 and y > n - 9):
                continue
            if rnd() > .52:
                out += '<rect x="%d" y="%d" width="1" height="1"/>' % (x, y)
    def finder(x, y):
        return ('<rect x="%d" y="%d" width="7" height="7" fill="#1E2226"/><rect x="%d" y="%d" width="5" height="5" fill="#fff"/>'
                '<rect x="%d" y="%d" width="3" height="3" fill="#1E2226"/>' % (x, y, x + 1, y + 1, x + 2, y + 2))
    return ('<rect width="25" height="25" fill="#fff"/><g fill="#1E2226">' + out + '</g>' + finder(0, 0) + finder(n - 7, 0) + finder(0, n - 7)
            + '<rect x="16" y="16" width="5" height="5" fill="#1E2226"/><rect x="17" y="17" width="3" height="3" fill="#fff"/>'
              '<rect x="18" y="18" width="1" height="1" fill="#1E2226"/>')


def plaque_qr():
    """QR decorativo de la placa del inicio (assets/site.js)."""
    n, rnd, o = 25, _rnd(41), []
    def cell(x, y):
        o.append('<rect x="%d" y="%d" width="1.03" height="1.03"/>' % (x, y))
    for y in range(n):
        for x in range(n):
            if (x < 8 and y < 8) or (x > n - 9 and y < 8) or (x < 8 and y > n - 9):
                continue
            if 14 < x < 22 and 14 < y < 22:
                if 15 < x < 21 and 15 < y < 21 and (x in (16, 20) or y in (16, 20) or (x == 18 and y == 18)):
                    cell(x, y)
                continue
            if rnd() > .52:
                cell(x, y)
    for fx, fy in ((0, 0), (n - 7, 0), (0, n - 7)):
        for y in range(7):
            for x in range(7):
                if x in (0, 6) or y in (0, 6) or (1 < x < 5 and 1 < y < 5):
                    cell(fx + x, fy + y)
    return ''.join(o)


def piezas(fname):
    pz = B.PART['piezas'].replace('src="img/', 'src="/img/').replace('<use href="#star"/>', STAR)
    empty = '<svg class="qr-svg" viewBox="0 0 25 25" shape-rendering="crispEdges"></svg>'
    for i in range(pz.count(empty)):  # mismas semillas que en la web: 7, 38, 69, 100
        pz = pz.replace(empty, empty[:-6] + qr(7 + i * 31) + '</svg>', 1)
    figs = re.findall(r'<div class="pz-fig">.*?<span class="ex">Ilustración de ejemplo</span>\s*</div>', pz, re.S)
    txts = re.findall(r'<h3>(.*?)</h3>\s*<p>(.*?)</p>', pz, re.S)
    lst = re.search(r'<ul class="list">.*?</ul>', pz, re.S).group(0)
    shots = re.search(r'<ul class="shots">.*?</ul>', pz, re.S).group(0)
    common = re.search(r'<div class="plain p-4">.*?</div>', pz, re.S).group(0)
    assert len(figs) == 3 and len(txts) == 7, (len(figs), len(txts))
    dg = B.PART['digitalizacion']
    dg_t = re.search(r'<h2[^>]*>(.*?)<span', dg, re.S).group(1)
    dg_l = re.search(r'<p class="lead">(.*?)</p>', dg, re.S).group(1)
    dg_b = re.search(r'<div class="plain">.*?</div>', dg, re.S).group(0).replace('class="plain"', 'class="plain big"')
    stt = re.search(r'<p class="sr">(.*?)</p>', B.PART['statement'], re.S).group(1)

    d = Doc(fname, 'Piezas')
    d.cover('Piezas', 'Piezas físicas con acabado premium',
            'Es lo primero que tu cliente ve y toca de tu negocio digital. Por eso diseñamos cada pieza como parte de tu marca y la fabricamos en madera, metal, aluminio o PVC.',
            'Tarjetas NFC, placas de reseñas y cartas con QR')
    # la placa, en los cuatro materiales
    plaque = ('<div class="piece" data-mat="%s"><div class="piece-dev"><div class="pq"><span class="pq-brand">tu marca</span>'
              '<svg class="pq-qr" viewBox="0 0 25 25" shape-rendering="crispEdges">' + plaque_qr() + '</svg>'
              '<span class="pq-cta">' + B.I_NFC + 'Acerca el móvil o escanea</span></div><div class="pq-base"></div></div><b>%s</b></div>')
    d.add(head('La misma pieza, en cuatro materiales', '<p>Madera, metal, aluminio o PVC, con tu logotipo, tus colores y tu tipografía. Ves el diseño antes de que fabriquemos nada.</p>')
          + '<div class="m4">%s</div><span class="ex">Ilustración de ejemplo</span>'
          % ''.join(plaque % m for m in (('madera', 'Madera'), ('metal', 'Metal'), ('aluminio', 'Aluminio'), ('pvc', 'PVC'))))
    # una pieza por página
    for i, (t, p) in enumerate(txts[:3]):
        d.add('<div class="pzp%s"><div><h2 class="pjn">%s<span class="dot"></span></h2><p>%s</p>%s</div>%s</div>'
              % (' w' if i == 0 else '', t, p, lst if i == 0 else '', figs[i]))
    # lo que tienen en común
    d.add('<div class="cmn"><p class="stt">%s</p>%s</div>' % (stt, common))
    # fotos de referencia
    d.add(head('Fotos de referencia', '<p>Cuatro fotos de banco de imágenes, para hacerse una idea del acabado. Las tuyas llevarán tu marca.</p>')
          + shots + '<p class="ex shots-ex">Fotos de referencia, de Pexels y Unsplash.</p>')
    # digitalizar
    d.add(head(dg_t, '<p>%s</p>' % dg_l) + dg_b)
    d.contact('Hablemos de tus piezas', 'Dinos qué negocio tienes y dónde irían las piezas. Te respondemos con una propuesta.')
    return d


def uno(m):
    """El PDF de uno de los sectores de «más sectores»: portada con su foto, el camino en cinco pasos y contacto."""
    sl = B.slug(m['sector'])
    if sl in B.FULL:  # con catálogo completo: el mismo PDF que los cuatro primeros
        return sector(sl, m['sector'], B.FULL[sl]['para'], 'sectores/Favent-Solutions-%s.pdf' % sl, s=B.FULL[sl], photo=sl)
    d = Doc('sectores/Favent-Solutions-%s.pdf' % sl, m['sector'])
    d.cover('Sectores', m['sector'], '%s Así se digitaliza, en cinco pasos: de la landing a todo el negocio en el móvil.' % m['problema'],
            'Empieza por el primero y añade el resto cuando lo necesites.', photo=sl)
    has_ok = any(p['ya_funciona'] for p in m['pasos'])
    d.add(head('Tu camino en cinco pasos', legend('', has_ok)) + '<ol class="w5">%s</ol>' % ''.join(
        '<li%s><i>%02d</i><b>%s</b>%s</li>' % (' class="ok"' if p['ya_funciona'] else '', k + 1, e(p['nombre']),
                                              B.tag('Ya funciona', True) if p['ya_funciona'] else B.tag('A medida'))
        for k, p in enumerate(m['pasos'])))
    d.contact()
    return d


DOCS = [  # (clave, documento)
    ('webs', lambda: webs('Favent-Solutions-Webs.pdf')),
    ('nautica', lambda: sector('nautica', 'Náutica', 'náutica', 'Favent-Solutions-Nautica.pdf')),
    ('restaurantes', lambda: sector('restaurantes', 'Restaurantes', 'restaurantes', 'Favent-Solutions-Restaurantes.pdf')),
    ('alojamientos', lambda: sector('alojamientos', 'Alojamientos', 'alojamientos', 'Favent-Solutions-Alojamientos.pdf')),
    ('vehiculos', lambda: sector('vehiculos', 'Transporte de vehículos', 'transporte de vehículos', 'Favent-Solutions-Transporte-de-vehiculos.pdf')),
    ('mas', lambda: mas('Favent-Solutions-Mas-sectores.pdf')),
    ('proyectos', lambda: proyectos('Favent-Solutions-Proyectos.pdf')),
    ('piezas', lambda: piezas('Favent-Solutions-Piezas.pdf')),
] + [('sec-' + B.slug(m['sector']), lambda m=m: uno(m)) for m in B.CAT['mas_sectores']]  # «sectores» los elige todos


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
            if only and key not in only and not (key.startswith('sec-') and 'sectores' in only):
                continue
            d = make()
            with open(os.path.join(TMP, key + '.html'), 'w', encoding='utf-8', newline='\n') as f:
                f.write(d.html())
            out = os.path.join(B.ROOT, 'pdf', *d.fname.split('/'))
            os.makedirs(os.path.dirname(out), exist_ok=True)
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
