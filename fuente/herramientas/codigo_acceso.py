"""Calcula la huella de la contraseña de entrada de Rumbo.

Uso:  python fuente/herramientas/codigo_acceso.py CONTRASEÑA
Escribe fuente/acceso.json con la huella (no guarda la contraseña en sí: el repositorio es público).
Para sacar la contraseña: dejar la huella vacía ({"hash": ""}) o borrar fuente/acceso.json, y volver a armar.

Ojo: esto es un cartel, no una cerradura. La página es estática (GitHub Pages) y la comprobación se hace en el
navegador, así que alguien que sepa mirar el código de la página puede saltearla. Sirve para que no entre
cualquiera por casualidad.

La cuenta es la misma que hace la página (cyrb53 en 53 bits, con el prefijo «rumbo:»).
"""
import json, os, sys

M = 0xFFFFFFFF


def a_base36(n):
    d = '0123456789abcdefghijklmnopqrstuvwxyz'
    if n == 0:
        return '0'
    s = ''
    while n:
        n, r = divmod(n, 36)
        s = d[r] + s
    return s


def huella(codigo):
    texto = 'rumbo:' + ''.join(codigo.split())
    h1, h2 = 0xdeadbeef, 0x41c6ce57
    for ch in texto:
        c = ord(ch)
        h1 = ((h1 ^ c) * 2654435761) & M
        h2 = ((h2 ^ c) * 1597334677) & M
    h1 = ((h1 ^ (h1 >> 16)) * 2246822507) & M
    h1 ^= ((h2 ^ (h2 >> 13)) * 3266489909) & M
    h2 = ((h2 ^ (h2 >> 16)) * 2246822507) & M
    h2 ^= ((h1 ^ (h1 >> 13)) * 3266489909) & M
    return a_base36(4294967296 * (h2 & 2097151) + h1)


if __name__ == '__main__':
    if len(sys.argv) != 2 or not sys.argv[1].strip():
        sys.exit('Uso: python fuente/herramientas/codigo_acceso.py CONTRASEÑA')
    destino = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'acceso.json')
    json.dump({'hash': huella(sys.argv[1])}, open(destino, 'w', encoding='utf-8'), indent=2)
    print('Listo: se guardó la huella en', destino)
