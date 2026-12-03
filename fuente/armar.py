"""Arma index.html (la página de Rumbo) desde esta carpeta.

Uso:  python fuente/armar.py
Pega los horarios reales del tren Urquiza (horarios-urquiza.json) dentro de fuente.html,
le pone la cabecera de una página común y escribe index.html en la carpeta de arriba.
No hay que editar index.html a mano: se cambia fuente.html y se vuelve a armar.
"""
import json, os
aca = os.path.dirname(os.path.abspath(__file__))
datos = json.load(open(os.path.join(aca, 'horarios-urquiza.json'), encoding='utf-8'))
src = open(os.path.join(aca, 'fuente.html'), encoding='utf-8').read()
assert '__HORARIOS__' in src
src = src.replace('__HORARIOS__', json.dumps(datos, separators=(',', ':')))
src = src.replace('<meta name="claude:viewport-fit-sides" content="cover">\n', '')
i = src.index('</style>') + len('</style>')
cabecera, cuerpo = src[:i], src[i:]
DESC = 'Maqueta de una app para moverse por Buenos Aires: tren, subte, colectivo, avión, barco y turismo.'
pagina = (
    '<!doctype html>\n<html lang="es-AR">\n<head>\n<meta charset="utf-8">\n'
    '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
    '<meta name="robots" content="noindex">\n'
    '<meta name="theme-color" content="#0f3a5c">\n'
    '<meta name="color-scheme" content="light dark">\n'
    '<meta name="description" content="' + DESC + '">\n'
    '<meta property="og:title" content="Rumbo">\n<meta property="og:description" content="' + DESC + '">\n'
    '<meta property="og:type" content="website">\n<meta property="og:locale" content="es_AR">\n'
    '<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}[hidden]{display:none!important}</style>\n'
    + cabecera + '\n</head>\n<body>\n' + cuerpo.lstrip() + '\n</body>\n</html>\n')
open(os.path.join(os.path.dirname(aca), 'index.html'), 'w', encoding='utf-8').write(pagina)
print('index.html', len(pagina.encode('utf-8')), 'bytes')
