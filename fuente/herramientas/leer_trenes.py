"""Lee los PDF oficiales de horarios de trenes y arma fuente/horarios-trenes.json para Rumbo.

Uso:  python -I fuente/herramientas/leer_trenes.py CARPETA_CON_LOS_PDF
Necesita pypdf (pip install pypdf). Los PDF no se guardan en el repositorio: se bajan de las
páginas oficiales (ver FUENTES abajo) y se dejan en una carpeta aparte, con el nombre de cada entrada.

Cómo lee: con pypdf toma cada texto de la página con su posición. Las filas de trenes vienen
enteras ("3005 04:24 ---- 04:31 ...") y los encabezados ("Lunes a viernes", "Trenes a Tigre")
están arriba de cada tabla, así que cada fila toma el día y el sentido del encabezado más cercano.
Los nombres de estación de los PDF salen girados y abreviados, por eso acá están escritos a mano.

Cada tren se guarda como "estación_inicial|minuto|saltos": un carácter por estación siguiente,
en el sentido del viaje: los minutos desde la parada anterior en base 36, o "." si no para.
"""
import json, os, re, sys, unicodedata
from pypdf import PdfReader
from pypdf.generic import TextStringObject, ByteStringObject

B = 'https://www.argentina.gob.ar/sites/default/files/'
AV = 'Avellaneda (Santillán y Kosteki)'
PDFS = [
    dict(pdf='mitre-tigre', linea='Mitre', ida='Tigre', url=B + 'retiro_-_tigre_2026-03-12_-_web.pdf',
         est=['Retiro', 'Lisandro de la Torre', 'Belgrano C', 'Núñez', 'Rivadavia', 'Vicente López', 'Olivos', 'La Lucila',
              'Martínez', 'Acassuso', 'San Isidro', 'Beccar', 'Victoria', 'Virreyes', 'San Fernando', 'Carupá', 'Tigre'],
         ramales=[dict(id='mitre-tigre', corto='Tigre', nombre='Retiro a Tigre')]),
    dict(pdf='mitre-zarate', linea='Mitre', ida='Zárate', url=B + 'vf_10926_villa_ballester_-_zarate_2026-09-14_-_web_2.pdf',
         est=['Villa Ballester', 'Bancalari', 'Pacheco', 'Benavídez', 'Maschwitz', 'Escobar', 'Río Luján', 'Otamendi',
              'Campana', 'Km 83', 'Zárate'],
         ramales=[dict(id='mitre-zarate', corto='Zárate', nombre='Villa Ballester a Zárate')]),
    dict(pdf='mitre-capilla', linea='Mitre', ida='Matheu', url=B + 'victoria_-_capilla_del_senor_2025-12-22_-_web.pdf',
         nota='Horario especial por obras: los trenes llegan hasta Matheu o Los Cardales, no a Capilla del Señor.',
         est=['Victoria', 'Schweitzer', 'El Talar', 'López Camelo', 'Garín', 'Maquinista Savio', 'Matheu', 'Zelaya',
              'Los Cardales', 'Capilla del Señor'],
         ramales=[dict(id='mitre-capilla', corto='Los Cardales', nombre='Victoria a Los Cardales')]),
    dict(pdf='sarmiento-moreno', linea='Sarmiento', ida='Moreno', url=B + 'once_-_moreno_-_horarios_2026-03-09_-_web.pdf',
         est=['Once', 'Caballito', 'Flores', 'Floresta', 'Villa Luro', 'Liniers', 'Ciudadela', 'Ramos Mejía', 'Haedo',
              'Morón', 'Castelar', 'Ituzaingó', 'San Antonio de Padua', 'Merlo', 'Paso del Rey', 'Moreno'],
         ramales=[dict(id='sarmiento-moreno', corto='Moreno', nombre='Once a Moreno')]),
    dict(pdf='sarmiento-mercedes', linea='Sarmiento', ida='Mercedes', url=B + 'horario_moreno_-_mercedes_2026-05-11_-_web.pdf',
         nota='Horario especial por obras.',
         est=['Moreno', 'La Reja', 'Francisco Álvarez', 'Ingeniero Pablo Marín', 'Las Malvinas', 'General Rodríguez',
              'La Fraternidad', 'Lezica y Torrezuri', 'Universidad de Luján', 'Luján', 'Jáuregui', 'Olivera', 'Gowland', 'Mercedes'],
         ramales=[dict(id='sarmiento-mercedes', corto='Mercedes', nombre='Moreno a Mercedes')]),
    dict(pdf='sarmiento-lobos', linea='Sarmiento', ida='Marcos Paz', url=B + 'horario_merlo_-_lobos_2026-05-11_-_web.pdf',
         nota='Horario especial por obras: los trenes llegan hasta Marcos Paz o Las Heras, no a Lobos.',
         est=['Merlo', 'Km 34,5', 'Agustín Ferrari', 'Mariano Acosta', 'Maquinista Ricardo Cal', 'Marcos Paz', 'Zamudio',
              'Hornos', 'Las Heras', 'Speratti', 'Zapiola', 'Empalme Lobos', 'Lobos'],
         ramales=[dict(id='sarmiento-lobos', corto='Las Heras', nombre='Merlo a Las Heras')]),
    dict(pdf='roca-laplata', linea='Roca', ida='La Plata',
         url=B + 'nweb_frec_horario_plaza_constitucion_-_la_plata_26_10_2026_h_5_05_vs0.pdf',
         est=['Constitución', AV, 'Sarandí', 'Villa Domínico', 'Wilde', 'Don Bosco', 'Bernal', 'Quilmes', 'Ezpeleta',
              'Berazategui', 'Plátanos', 'Hudson', 'Pereyra', 'Villa Elisa', 'City Bell', 'Gonnet', 'Ringuelet', 'Tolosa', 'La Plata'],
         ramales=[dict(id='roca-laplata', corto='La Plata', nombre='Constitución a La Plata')]),
    dict(pdf='roca-glew', linea='Roca', ida='Glew',
         url=B + 'nweb_frec_horario_plaza_constitucion_-_glew_-_korn_26_10_2026_h_5_07_vs0.pdf',
         est=['Constitución', 'Hipólito Yrigoyen', AV, 'Gerli', 'Lanús', 'Remedios de Escalada', 'Banfield',
              'Lomas de Zamora', 'Temperley', 'Adrogué', 'Burzaco', 'Longchamps', 'Glew', 'Guernica', 'Alejandro Korn'],
         ramales=[dict(id='roca-korn', corto='Glew y Korn', nombre='Constitución a Alejandro Korn')]),
    dict(pdf='roca-ezeiza', linea='Roca', ida='Ezeiza',
         url=B + 'nweb_frec_horario_plaza_constitucion_-_ezeiza_-_canuelas_26_10_2026_h_5_07_vs_0.pdf',
         est=['Constitución', 'Hipólito Yrigoyen', AV, 'Gerli', 'Lanús', 'Remedios de Escalada', 'Banfield',
              'Lomas de Zamora', 'Temperley', 'Turdera', 'Llavallol', 'Luis Guillón', 'Monte Grande', 'El Jagüel', 'Ezeiza',
              'Hospital Ezeiza', 'Unión Ferroviaria', 'Tristán Suárez', 'Carlos Spegazzini', 'Máximo Paz', 'Vicente Casares',
              'Alejandro Petión', 'Kloosterman', 'Ricardo Levene', 'Hospital Cuenca Alta', 'Cañuelas'],
         # dos tablas por fila: Constitución a Ezeiza y Ezeiza a Cañuelas
         segs={'i': [list(range(0, 15)), list(range(14, 26))], 'v': [list(range(25, 13, -1)), list(range(14, -1, -1))]},
         # casi no hay trenes directos: se combina en Ezeiza, así que van como dos ramales
         ramales=[dict(id='roca-ezeiza', corto='Ezeiza', nombre='Constitución a Ezeiza', cols=list(range(0, 15))),
                  dict(id='roca-canuelas', corto='Cañuelas', nombre='Ezeiza a Cañuelas', cols=list(range(14, 26)))]),
    dict(pdf='roca-temperley-haedo', linea='Roca', ida='Haedo', url=B + 'nweb_horario_temperley_haedo_04_02_2026_h_5_05_5041_vs_0.pdf',
         est=['Temperley', 'Hospital Español', 'Santa Catalina', 'Juan XXIII', 'Km 34', 'P. P. Turner', 'De Elía', 'Tablada',
              'San Justo', 'Ingeniero Brian', 'Haedo'],
         ramales=[dict(id='roca-haedo', corto='Temperley a Haedo', nombre='Temperley a Haedo')]),
    dict(pdf='sanmartin-cabred', linea='San Martín', ida='Pilar', url=B + 'retiro_-_dr_cabred_-_horarios_2026-06-22_web.pdf',
         est=['Retiro', 'Palermo', 'Villa Crespo', 'La Paternal', 'Villa del Parque', 'Devoto', 'Sáenz Peña', 'Santos Lugares',
              'Caseros', 'El Palomar', 'Hurlingham', 'William C. Morris', 'Bella Vista', 'Muñiz', 'San Miguel', 'José C. Paz',
              'Sol y Verde', 'Presidente Derqui', 'Villa Astolfi', 'Pilar', 'Manzanares', 'Dr. Cabred'],
         # errata del PDF: en la página 3, el tren 3817 dice 06:27 en Sáenz Peña y los de al lado tardan 5 min desde Devoto
         errata={('3817', '06:27'): '06:37'},
         ramales=[dict(id='sanmartin', corto='Dr. Cabred', nombre='Retiro a Dr. Cabred')]),
    dict(pdf='belgranonorte', linea='Belgrano Norte', ida='VILLA ROSA', modo='celdas', fuente='Ferrovías',
         url='https://ferrovias.com.ar/wp-content/uploads/2026/06/Mural-H21-web-completo.pdf',
         est=['Retiro', 'Saldías', 'Ciudad Universitaria', 'Aristóbulo del Valle', 'Padilla', 'Florida', 'Munro', 'Carapachay',
              'Villa Adelina', 'Boulogne', 'Vicealmirante Montes', 'Don Torcuato', 'Sourdeaux', 'Villa de Mayo', 'Los Polvorines',
              'Ingeniero Pablo Nogués', 'Grand Bourg', 'Tierras Altas', 'Tortuguitas', 'Manuel Alberti', 'Del Viso',
              'Cecilia Grierson', 'Villa Rosa'],
         ramales=[dict(id='belgranonorte', corto='Villa Rosa', nombre='Retiro a Villa Rosa')]),
    dict(pdf='belgranosur', linea='Belgrano Sur', ida='Catán', url=B + 'dr_saenz_-_g_catan_-_tapiales_-_marinos_-_horarios_2026-05-25_-_web.pdf',
         nota='Horario especial por obras.',
         est=['Sáenz', 'Villa Soldati', 'Presidente Illia', 'Villa Lugano', 'Villa Madero', 'Marinos del Fournier', 'Tapiales',
              'Ingeniero Castello', 'Querandí', 'Laferrere', 'María Eva Duarte', 'Independencia', 'González Catán',
              'Aldo Bonzi', 'Sánchez de Mendeville', 'José Ingenieros', 'Justo Villegas', 'Isidro Casanova', 'Rafael Castillo',
              'Merlo Gómez', 'Libertad', 'Marinos del Crucero General Belgrano'],
         ramales=[dict(id='belgranosur-catan', corto='González Catán', nombre='Sáenz a González Catán', cols=list(range(0, 13))),
                  dict(id='belgranosur-marinos', corto='Marinos', nombre='Tapiales a Marinos del Crucero', cols=[6] + list(range(13, 22)))]),
    dict(pdf='costa', linea='Tren de la Costa', ida='Delta', url=B + 'tren_de_la_costa_-_horarios_2026-01-02_-_web.pdf',
         est=['Avenida Maipú', 'Borges', 'Libertador', 'Anchorena', 'Las Barrancas', 'San Isidro R', 'Punta Chica',
              'Marina Nueva', 'San Fernando R', 'Canal San Fernando', 'Delta'],
         ramales=[dict(id='costa', corto='Delta', nombre='Avenida Maipú a Delta')]),
]

HORA = re.compile(r'^(\d{1,2})[:.](\d{2})$')
CELDA = re.compile(r'^(\d{1,2}[:.]\d{2}|-{2,}|>{2,}|<{2,}|\*+)$')
NUM = re.compile(r'^\d{3,5}$')


def sin_tildes(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn').lower()


def textos(pagina):
    """Cada operador de texto de la página con su posición: (x, y, girado, texto)."""
    out = []
    def antes(op, args, cm, tm):
        if op not in (b'Tj', b'TJ', b"'"):
            return
        a, b, c, d, e, f = tm
        A, B_, C, D, E, F = cm
        x = e * A + f * C + E
        y = e * B_ + f * D + F
        girado = abs(b * A + a * B_) > abs(a * A + b * C)
        partes = args[0] if op == b'TJ' else [args[0]]
        s = ''
        for q in partes:
            if isinstance(q, str):
                s += q
            elif isinstance(q, (bytes, ByteStringObject)):
                s += bytes(q).decode('latin-1', 'replace')
        if not s.strip():
            return
        # dentro de un mismo bloque, los pedazos seguidos ("Trenes a" + "Tigre") llegan con la misma posición
        if out and abs(out[-1][0] - x) < 1 and abs(out[-1][1] - y) < 1 and out[-1][2] == girado:
            out[-1] = (x, y, girado, out[-1][3] + ' ' + s.strip())
        else:
            out.append((x, y, girado, s.strip()))
    pagina.extract_text(visitor_operand_before=antes)
    return out


def dias_de(t):
    """Qué tipos de día nombra un encabezado."""
    s = sin_tildes(t)
    if 'jueves' in s:
        return 'saltar'
    if 'todos los dias' in s:
        return ['habil', 'sabado', 'domingo']
    if 'lunes a viernes' in s:
        return ['habil']
    if 'lunes a sabado' in s:
        return ['habil', 'sabado']
    if 'sabados, domingos' in s or 'sabados domingos' in s:
        return ['sabado', 'domingo']
    if s.startswith('sabados') or ' sabados' in s or s == 'sabados':
        return ['sabado']
    if 'domingos' in s:
        return ['domingo']
    return None


def encabezados(ts):
    """Encabezados de día y de sentido con su posición."""
    dias, sentidos = [], []
    usados = set()
    for k, (x, y, g, t) in enumerate(ts):
        s = sin_tildes(t)
        # "Lunes a" y "sábados" en dos renglones
        if s in ('lunes a',):
            for j, (x2, y2, g2, t2) in enumerate(ts):
                s2 = sin_tildes(t2)
                if j != k and abs(x2 - x) < 20 and 0 < y - y2 < 30 and s2 in ('sabados', 'viernes'):
                    dias.append((x, y, ['habil', 'sabado'] if s2 == 'sabados' else ['habil']))
                    usados.add(j)
                    break
            continue
        if k in usados:
            continue
        d = dias_de(t)
        if d:
            dias.append((x, y, d))
        m = re.search(r'(?i)trenes (?:a|hacia) ?(.*)', t)
        if m:
            dest = m.group(1).strip()
            if not dest or dest.endswith('/'):
                # el destino sigue en otros textos del mismo renglón
                resto = sorted((x2, t2) for (x2, y2, g2, t2) in ts if abs(y2 - y) < 2 and x2 > x and 'renes' not in t2 and x2 - x < 220)
                dest = (dest + ' ' + ' '.join(t2 for _, t2 in resto)).strip()
            sentidos.append((x, y, dest))
    return dias, sentidos


def mas_cercano(lista, x, y):
    """El encabezado que está arriba de (x, y): el más cercano en altura y, si empatan, en ancho."""
    cand = [h for h in lista if h[1] > y + 1 and h[0] <= x + 260]
    if not cand:
        return None
    return min(cand, key=lambda h: (round(h[1] - y), abs(h[0] - x)))


def minutos(t):
    m = HORA.match(t)
    return int(m.group(1)) * 60 + int(m.group(2))


def leer_pdf(cfg, carpeta):
    r = PdfReader(os.path.join(carpeta, cfg['pdf'] + '.pdf'))
    n = len(cfg['est'])
    segs = cfg.get('segs') or {'i': [list(range(n))], 'v': [list(range(n - 1, -1, -1))]}
    tablas = {}   # (día, sentido) -> lista de trenes; cada tren: dict índice -> 'HH:MM'
    vig = ''
    avisos = []
    for p, pag in enumerate(r.pages):
        ts = textos(pag)
        for x, y, g, t in ts:
            m = re.search(r'(?i)vigente desde el (\d{2}/\d{2}/\d{2,4}|\d{1,2} de \w+ de \d{4})', t)
            if m and not vig:
                vig = m.group(1)
        dias, sentidos = encabezados(ts)
        filas = {}
        if cfg.get('modo') == 'celdas':
            # Belgrano Norte: cada hora es un texto suelto; la columna sale de la posición
            rot = [x for x, y, g, t in ts if g and re.sub(r'\s+', ' ', t).upper() in ('RETIRO', 'VILLA ROSA')]
            if len(rot) < 2:
                continue
            x0, x1 = min(rot), max(rot)
            paso = (x1 - x0) / (n - 1)
            nums = [(x, y, t) for x, y, g, t in ts if not g and NUM.match(t)]
            for xn, yn, num in nums:
                celdas = {}
                for x, y, g, t in ts:
                    if g or abs(y - yn) > 1.5 or not HORA.match(t):
                        continue
                    c = (x + 14.5 - x0) / paso
                    if abs(c - round(c)) > 0.3:
                        avisos.append('p%d tren %s: hora %s fuera de columna (%.2f)' % (p + 1, num, t, c))
                    celdas[int(round(c))] = t
                filas.setdefault((xn, yn), []).append((xn, [num] + ['@%d=%s' % kv for kv in sorted(celdas.items())]))
        else:
            for x, y, g, t in ts:
                tok = t.split()
                if g or len(tok) < 3:
                    continue
                if not (NUM.match(tok[0]) or CELDA.match(tok[0])):
                    continue
                if not all(CELDA.match(z) for z in tok[1:]):
                    raros = [z for z in tok[1:] if not CELDA.match(z)]
                    avisos.append('p%d fila con textos raros %s: %s' % (p + 1, raros, t[:90]))
                    # una marca suelta ("D", "BQ") ocupa su columna: se cuenta como que no para
                    tok = [tok[0]] + [z if CELDA.match(z) else '----' for z in tok[1:]]
                filas.setdefault(round(y, 0), []).append((x, tok))
        # arma los trenes de cada fila
        for clave, ops in filas.items():
            ops.sort()
            y = clave[1] if isinstance(clave, tuple) else clave
            grupos = {}
            for x, tok in ops:
                dh = mas_cercano(dias, x, y)
                sh = mas_cercano(sentidos, x, y)
                if not dh or not sh:
                    avisos.append('p%d fila sin encabezado: %s' % (p + 1, ' '.join(tok)[:80]))
                    continue
                if dh[2] == 'saltar':
                    continue
                sentido = 'i' if re.search(cfg['ida'], sh[2]) else 'v'
                grupos.setdefault((tuple(dh[2]), sentido), []).append((x, tok))
            for (dk, sentido), lista in grupos.items():
                trenes = tablas.setdefault((dk, sentido), [])
                actual = None
                sg = segs[sentido]
                for k, (x, tok) in enumerate(lista):
                    marca, celdas = tok[0], tok[1:]
                    if cfg.get('modo') == 'celdas':
                        actual = {'num': marca}
                        for z in celdas:
                            c, h = z[1:].split('=')
                            c = int(c)
                            idx = c if sentido == 'i' else n - 1 - c
                            actual[idx] = h
                        trenes.append(actual)
                        continue
                    # a qué tramo de estaciones corresponde este pedazo de fila
                    if len(lista) == len(sg):
                        cols = sg[k]
                    else:
                        cand = [s for s in sg if len(s) == len(celdas)]
                        cols = cand[0] if cand else sg[0]
                    if len(celdas) > len(cols):
                        avisos.append('p%d fila más larga que el tramo: %s' % (p + 1, ' '.join(tok)[:80]))
                    elif len(celdas) < len(cols):
                        # falta una celda vacía: si la fila empieza con horas, faltan al final;
                        # si termina con horas (un tren que sale de una estación intermedia), faltan al principio
                        if not HORA.match(celdas[0]) and HORA.match(celdas[-1]):
                            cols = cols[len(cols) - len(celdas):]
                            if any(HORA.match(z) for z in celdas[:len(celdas) // 2]) and '----' in celdas[len(celdas) // 2:]:
                                avisos.append('p%d fila corta dudosa: %s' % (p + 1, ' '.join(tok)[:90]))
                        elif not HORA.match(celdas[0]):
                            avisos.append('p%d fila corta dudosa: %s' % (p + 1, ' '.join(tok)[:90]))
                    if NUM.match(marca):
                        actual = {'num': marca}
                        trenes.append(actual)
                    elif marca.startswith('>'):
                        if actual is None:
                            avisos.append('p%d continuación sin tren: %s' % (p + 1, ' '.join(tok)[:60]))
                            actual = {'num': '?'}
                            trenes.append(actual)
                    else:
                        if any(HORA.match(z) for z in celdas):
                            actual = {'num': '?'}
                            trenes.append(actual)
                        else:
                            continue
                    for z, c in zip(celdas, cols):
                        if HORA.match(z):
                            z = cfg.get('errata', {}).get((actual['num'], z), z)
                            actual.setdefault(c, z)
    return tablas, vig, avisos


def a_minutos(tren, sentido, n):
    """Pasa las horas a minutos, en el orden del viaje, sumando 24 h al cruzar la medianoche."""
    orden = range(n) if sentido == 'i' else range(n - 1, -1, -1)
    out, prev = {}, None
    for i in orden:
        if i not in tren:
            continue
        m = minutos(tren[i])
        if prev is not None:
            while m < prev - 720:
                m += 1440
        out[i] = m
        prev = m
    return out


def codificar(t, sentido, n):
    idx = sorted(t) if sentido == 'i' else sorted(t, reverse=True)
    i0 = idx[0]
    s, prev = '', t[i0]
    paso = 1 if sentido == 'i' else -1
    i = i0
    while i != idx[-1]:
        i += paso
        if i in t:
            d = t[i] - prev
            if d < 0:
                raise ValueError('hora para atrás')
            s += '0123456789abcdefghijklmnopqrstuvwxyz'[d] if d < 36 else '(%d)' % d
            prev = t[i]
        else:
            s += '.'
    return '%d|%d|%s' % (i0, t[i0], s)


def main():
    carpeta = sys.argv[1]
    salida = []
    for cfg in PDFS:
        tablas, vig, avisos = leer_pdf(cfg, carpeta)
        n = len(cfg['est'])
        for a in avisos[:8]:
            print('  aviso', cfg['pdf'], a)
        if len(avisos) > 8:
            print('  aviso', cfg['pdf'], '... y %d más' % (len(avisos) - 8))
        for rm in cfg['ramales']:
            cols = rm.get('cols') or list(range(n))
            nr = len(cols)
            dias = {'habil': {'i': [], 'v': []}, 'sabado': {'i': [], 'v': []}, 'domingo': {'i': [], 'v': []}}
            usadas = set()
            raros = 0
            for (dk, sentido), trenes in tablas.items():
                previo = None
                for tr in trenes:
                    sub = {j: tr[c] for j, c in enumerate(cols) if c in tr}
                    if len(sub) < 2:
                        continue
                    t = a_minutos(sub, sentido, nr)
                    primero = t[min(t) if sentido == 'i' else max(t)]
                    # un tren de la madrugada al final de la tabla es de la noche de ese día
                    if previo is not None and primero < previo - 720:
                        t = {k: v + 1440 for k, v in t.items()}
                        primero += 1440
                    previo = primero
                    orden = sorted(t) if sentido == 'i' else sorted(t, reverse=True)
                    for a, b in zip(orden, orden[1:]):
                        if not 0 <= t[b] - t[a] <= 45:
                            raros += 1
                            print('  revisar', rm['id'], dk, sentido, 'tren', tr.get('num'), cfg['est'][cols[a]], '->', cfg['est'][cols[b]], t[b] - t[a], 'min')
                    usadas.update(t)
                    for d in dk:
                        dias[d][sentido].append(codificar(t, sentido, nr))
            # ordena por salida y saca repetidos
            for d in dias:
                for s in 'iv':
                    dias[d][s] = sorted(set(dias[d][s]), key=lambda z: (int(z.split('|')[1]), z))
            # las estaciones donde no para ningún tren (cerradas por obras) se sacan
            vacias = [j for j in range(nr) if j not in usadas]
            est = [cfg['est'][c] for c in cols]
            if vacias:
                print('  ', rm['id'], 'sin trenes en', [est[j] for j in vacias], '-> se sacan')
                dias = quitar(dias, vacias, nr)
                est = [e for j, e in enumerate(est) if j not in vacias]
            # días iguales: se guarda una referencia
            final = {}
            for d in ('habil', 'sabado', 'domingo'):
                igual = next((e for e in final if not isinstance(final[e], str) and final[e] == dias[d]), None)
                final[d] = igual if igual else dias[d]
            total = sum(len(dias[d][s]) for d in dias for s in 'iv')
            print('%-22s %-10s %2d estaciones  %4d trenes  hábil %d/%d  sábado %d/%d  domingo %d/%d' % (
                rm['id'], vig, len(est), total, len(dias['habil']['i']), len(dias['habil']['v']),
                len(dias['sabado']['i']), len(dias['sabado']['v']), len(dias['domingo']['i']), len(dias['domingo']['v'])))
            salida.append(dict(id=rm['id'], linea=cfg['linea'], corto=rm['corto'], nombre=rm['nombre'], vig=fecha(vig),
                               fuente=cfg.get('fuente', 'Trenes Argentinos'), nota=cfg.get('nota', ''), url=cfg['url'],
                               est=est, d=final))
    destino = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'horarios-trenes.json')
    txt = json.dumps(salida, ensure_ascii=False, separators=(',', ':'))
    open(destino, 'w', encoding='utf-8').write(txt)
    print('horarios-trenes.json', len(txt.encode('utf-8')), 'bytes')


MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']


def fecha(v):
    m = re.match(r'(\d{2})/(\d{2})/(\d{2,4})$', v)
    if m:
        a = m.group(3)
        return '%d de %s de %s' % (int(m.group(1)), MESES[int(m.group(2)) - 1], a if len(a) == 4 else '20' + a)
    return sin_tildes(v)


def quitar(dias, vacias, nr):
    """Vuelve a codificar los trenes sin las estaciones vacías."""
    nuevo_idx = {}
    j2 = 0
    for j in range(nr):
        if j not in vacias:
            nuevo_idx[j] = j2
            j2 += 1
    out = {}
    for d, ss in dias.items():
        out[d] = {}
        for s, lista in ss.items():
            out[d][s] = []
            for z in lista:
                t = decodificar(z, s)
                t2 = {nuevo_idx[k]: v for k, v in t.items()}
                out[d][s].append(codificar(t2, s, j2))
    return out


def decodificar(z, s):
    i0, m0, sal = z.split('|')
    i, cur = int(i0), int(m0)
    t = {i: cur}
    paso = 1 if s == 'i' else -1
    k = 0
    while k < len(sal):
        i += paso
        c = sal[k]
        if c == '.':
            k += 1
            continue
        if c == '(':
            e = sal.index(')', k)
            cur += int(sal[k + 1:e])
            k = e + 1
        else:
            cur += int(c, 36)
            k += 1
        t[i] = cur
    return t


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
