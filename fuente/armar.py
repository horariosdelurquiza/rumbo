"""Arma index.html (la página de Rumbo) desde esta carpeta.

Uso:  python fuente/armar.py
Pega los horarios del tren Urquiza (horarios-urquiza.json) y de las demás líneas de tren
(horarios-trenes.json, que arma herramientas/leer_trenes.py desde los PDF oficiales) dentro de
fuente.html, le pone la cabecera de una página común y escribe index.html en la carpeta de arriba.
No hay que editar index.html a mano: se cambia fuente.html y se vuelve a armar.
"""
import json, os, re
aca = os.path.dirname(os.path.abspath(__file__))
datos = json.load(open(os.path.join(aca, 'horarios-urquiza.json'), encoding='utf-8'))
src = open(os.path.join(aca, 'fuente.html'), encoding='utf-8').read()
trenes = json.load(open(os.path.join(aca, 'horarios-trenes.json'), encoding='utf-8'))
# La huella de la contraseña de entrada (ver herramientas/codigo_acceso.py). Sin acceso.json, la página queda abierta.
ruta_acceso = os.path.join(aca, 'acceso.json')
acceso = json.load(open(ruta_acceso, encoding='utf-8')).get('hash', '') if os.path.exists(ruta_acceso) else ''
assert re.fullmatch(r'[0-9a-z]*', acceso), 'acceso.json: la huella tiene que ser solo letras minúsculas y números'
assert '__HORARIOS__' in src and '__TRENES__' in src and '__ACCESO__' in src
src = src.replace('__ACCESO__', acceso)
src = src.replace('__HORARIOS__', json.dumps(datos, separators=(',', ':')))
src = src.replace('__TRENES__', json.dumps(trenes, ensure_ascii=False, separators=(',', ':')))
src = src.replace('<meta name="claude:viewport-fit-sides" content="cover">\n', '')
i = src.index('</style>') + len('</style>')
cabecera, cuerpo = src[:i], src[i:]
# La marca (la aguja de la brújula) como ícono de la pestaña.
ICONO = ("%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%230c0e12'/%3E"
         "%3Cg transform='rotate(45 16 16)'%3E%3Cpath d='M16 5.5l4 10.5h-8z' fill='%23ff5224'/%3E%3Cpath d='M12 16h8l-4 10.5z' fill='%23fff'/%3E%3C/g%3E%3C/svg%3E")
DESC = 'Maqueta de una app para moverse por Buenos Aires: tren, subte, colectivo, avión, barco y turismo.'
# Lo que se ve al mandar el link por WhatsApp o Facebook. La imagen (og.png, en la carpeta de arriba)
# es una foto de imagen-link/armar.html a 1200 x 630.
LINK_TITULO = 'Rumbo, una app para moverse por Buenos Aires'
LINK_TEXTO = 'Ya tiene los horarios oficiales de todos los trenes y del subte. Colectivo, avión, barco y turismo, próximamente.'
LINK_IMAGEN = 'https://horariosdelurquiza.github.io/rumbo/og.png'
pagina = (
    '<!doctype html>\n<html lang="es-AR">\n<head>\n<meta charset="utf-8">\n'
    '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
    '<meta name="robots" content="noindex">\n'
    '<meta name="theme-color" content="#f3f4f6" media="(prefers-color-scheme: light)">\n'
    '<meta name="theme-color" content="#0b0d10" media="(prefers-color-scheme: dark)">\n'
    '<link rel="icon" href="data:image/svg+xml,' + ICONO + '">\n'
    '<meta name="color-scheme" content="light dark">\n'
    '<meta name="description" content="' + DESC + '">\n'
    '<meta property="og:title" content="' + LINK_TITULO + '">\n<meta property="og:description" content="' + LINK_TEXTO + '">\n'
    '<meta property="og:type" content="website">\n<meta property="og:locale" content="es_AR">\n'
    '<meta property="og:image" content="' + LINK_IMAGEN + '">\n'
    '<meta property="og:image:type" content="image/png">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
    '<meta property="og:image:alt" content="Rumbo en el celular: el inicio y el próximo tren de Retiro a Tigre">\n'
    '<meta name="twitter:card" content="summary_large_image">\n'
    '<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}[hidden]{display:none!important}</style>\n'
    + cabecera + '\n</head>\n<body>\n' + cuerpo.lstrip() + '\n</body>\n</html>\n')
open(os.path.join(os.path.dirname(aca), 'index.html'), 'w', encoding='utf-8').write(pagina)
print('index.html', len(pagina.encode('utf-8')), 'bytes')
