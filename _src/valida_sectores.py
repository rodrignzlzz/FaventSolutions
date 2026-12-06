# -*- coding: utf-8 -*-
"""Comprueba los catálogos de sector de _src/sectores/<sector>.json (los de los 30 sectores de «más sectores»).

Uso:  python _src/valida_sectores.py            (todos los que haya)
      python _src/valida_sectores.py golf veterinarias
"""
import io, json, os, re, sys

SRC = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(SRC, 'sectores')


def slug(s):
    s = s.lower()
    for a, b in zip('áéíóúñü', 'aeiounu'):
        s = s.replace(a, b)
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


CAT = json.load(io.open(os.path.join(SRC, 'catalogo.json'), encoding='utf-8'))
NICHOS = json.load(io.open(os.path.join(SRC, 'pdf_nichos.json'), encoding='utf-8'))
MAS = {slug(m['sector']): m for m in CAT['mas_sectores']}
PROHIBIDO = re.compile(r'comisionista|prescriptor|proveedor|metacrilato|l[áa]ser|ya funciona|[%€$—–·]|\bIA\b|inteligencia artificial', re.I)
MAXLEN = {'titular': 44, 'subtitulo': 110, 'para': 60, 'por_donde_empezar': 175}
PMAX = {'nombre': 42, 'antes': 48, 'mejora': 48, 'que_cambia': 95, 'tiempo': 62, 'control': 62, 'ventas': 62}


def pasos(sl):
    m = MAS[sl]
    return [(x['nombre'], x['ya_funciona']) for x in NICHOS.get(m['sector']) or m['pasos']]


def check(sl):
    err = []
    path = os.path.join(DIR, sl + '.json')
    if sl not in MAS:
        return ['no es un sector de «más sectores»']
    try:
        s = json.load(io.open(path, encoding='utf-8'))
    except Exception as ex:
        return ['no se puede leer: %s' % ex]
    if s.get('sector') != MAS[sl]['sector']:
        err.append('«sector» debe ser exactamente «%s»' % MAS[sl]['sector'])
    for k in ('titular', 'subtitulo', 'para', 'por_donde_empezar', 'problemas', 'productos', 'packs'):
        if k not in s:
            err.append('falta «%s»' % k)
    if err:
        return err
    for k, n in MAXLEN.items():
        if not isinstance(s[k], str) or not s[k].strip():
            err.append('«%s» vacío' % k)
        elif len(s[k]) > n:
            err.append('«%s» tiene %d caracteres (máx. %d)' % (k, len(s[k]), n))
    if not s['subtitulo'].startswith('Para '):
        err.append('«subtitulo» debe empezar por «Para »')
    if not s['subtitulo'].endswith('.') or s['titular'].endswith('.'):
        err.append('el subtítulo acaba en punto y el titular no')
    if s['para'][:1] != s['para'][:1].lower():
        err.append('«para» va en minúscula')
    pr = s['problemas']
    if len(pr) != 4:
        err.append('hacen falta 4 problemas (hay %d)' % len(pr))
    for x in pr:
        if len(x.get('titulo', '')) > 16 or not x.get('titulo'):
            err.append('problema: título vacío o largo (máx. 16): %r' % x.get('titulo'))
        if len(x.get('texto', '')) > 62 or not x.get('texto'):
            err.append('problema: texto vacío o largo (máx. 62): %r' % x.get('texto'))
    ps = s['productos']
    if not 8 <= len(ps) <= 12:
        err.append('entre 8 y 12 productos (hay %d)' % len(ps))
    names = [p.get('nombre', '') for p in ps]
    if len(set(n.lower() for n in names)) != len(names):
        err.append('nombres de producto repetidos')
    req = pasos(sl)
    flag = {n: ok for n, ok in req}
    for n, _ok in req:
        if n not in names:
            err.append('falta el producto del catálogo «%s» (con ese nombre exacto)' % n)
    order = [names.index(n) for n, _ in req if n in names]
    if order != sorted(order):
        err.append('los productos del catálogo deben conservar su orden')
    for i, p in enumerate(ps):
        nm = p.get('nombre', '?')
        if p.get('n') != i + 1:
            err.append('%s: «n» debe ser %d' % (nm, i + 1))
        want = 'Ya funciona' if flag.get(nm) else 'A medida'
        if p.get('estado') != want:
            err.append('%s: «estado» debe ser «%s»' % (nm, want))
        for k, n in PMAX.items():
            v = p.get(k)
            if not isinstance(v, str) or not v.strip():
                err.append('%s: falta «%s»' % (nm, k))
            elif len(v) > n and not (k == 'nombre' and nm in flag):
                err.append('%s: «%s» tiene %d caracteres (máx. %d)' % (nm, k, len(v), n))
        for k in ('que_cambia', 'tiempo', 'control', 'ventas'):
            if isinstance(p.get(k), str) and not p[k].endswith('.'):
                err.append('%s: «%s» acaba en punto' % (nm, k))
        for k in ('antes', 'mejora'):
            if isinstance(p.get(k), str) and p[k].endswith('.'):
                err.append('%s: «%s» va sin punto final' % (nm, k))
        d = p.get('detalle')
        if not isinstance(d, list) or len(d) != 3:
            err.append('%s: «detalle» son 3 puntos' % nm)
        else:
            for x in d:
                if len(x) > 54 or x.endswith('.'):
                    err.append('%s: detalle largo (máx. 54) o con punto final: %r' % (nm, x))
    pk = s['packs']
    if len(pk) != 3:
        err.append('hacen falta 3 packs')
    used = [n for k in pk for n in k.get('incluye', [])]
    if sorted(used) != sorted(names):
        err.append('los packs deben repartir todos los productos, cada uno una vez (sobran o faltan: %s)'
                   % sorted(set(used) ^ set(names)))
    for k in pk:
        if len(k.get('nombre', '')) > 30 or not k.get('nombre'):
            err.append('pack: nombre vacío o largo (máx. 30): %r' % k.get('nombre'))
        if len(k.get('texto', '')) > 48 or not k.get('texto', '').endswith('.'):
            err.append('pack: texto largo (máx. 48) o sin punto final: %r' % k.get('texto'))
    # vocabulario: se mira todo el texto menos los nombres que vienen del catálogo
    txt = json.dumps({k: v for k, v in s.items() if k not in ('packs', 'productos')}, ensure_ascii=False)
    txt += json.dumps([{k: v for k, v in p.items() if k != 'estado'} for p in ps], ensure_ascii=False)  # «estado» sí dice «Ya funciona»
    for n in flag:
        txt = txt.replace(json.dumps(n, ensure_ascii=False), '""')
    for m in PROHIBIDO.finditer(txt):
        err.append('palabra o signo que no se usa: «%s» en «…%s…»' % (m.group(0), txt[max(0, m.start() - 30):m.end() + 20]))
    return err


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    want = sys.argv[1:] or sorted(f[:-5] for f in os.listdir(DIR) if f.endswith('.json')) if os.path.isdir(DIR) else sys.argv[1:]
    bad = 0
    for sl in want:
        err = check(sl)
        bad += bool(err)
        print('%s: %s' % (sl, 'ok' if not err else '%d problemas' % len(err)))
        for x in err:
            print('   - ' + x)
    print('%d de %d bien' % (len(want) - bad, len(want)))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
