"""Genera departamentos-data.js con los límites departamentales simplificados.

Uso: python3 scripts/generar_departamentos.py departamentos-argentina.json
Límites: IGN, vía https://github.com/mgaitan/departamentos_argentina
Las tildes se agregan con la tabla TILDES.
Requiere: shapely>=2.1
"""
import json, re, sys, unicodedata, warnings
from pathlib import Path
import shapely
from shapely.geometry import shape, box
from shapely.affinity import affine_transform
warnings.filterwarnings('ignore')
PROV = {'CIUDAD AUTONOMA DE BUENOS AIRES': 'CABA', 'CORDOBA': 'Córdoba', 'ENTRE RIOS': 'Entre Ríos', 'NEUQUEN': 'Neuquén',
        'RIO NEGRO': 'Río Negro', 'TUCUMAN': 'Tucumán', 'SANTIAGO DEL ESTERO': 'Santiago del Estero', 'TIERRA DEL FUEGO': 'Tierra del Fuego'}
def norm(s): return re.sub(r'[^A-Z0-9]+', ' ', unicodedata.normalize('NFD', s.upper()).encode('ascii', 'ignore').decode()).strip()
def poligonos(g): return [q for h in g.geoms for q in poligonos(h)] if hasattr(g, 'geoms') else [g]
def titulo(s):
    s = ' '.join(w if re.fullmatch(r'\d+', w) else w[:1].upper() + w[1:].lower() for w in s.split())
    return re.sub(r'(?<=\s)(De|Del|La|Las|Los|El|Y)(?=\s)', lambda m: m[1].lower(), s)
TILDES = {norm(w): w for w in """Andalgalá Belén Esquiú Paclín Pomán María Fernández Tapenagá Futaleufú Mártires Río Berón Concepción Curuzú Cuatiá Itatí Ituzaingó Mburucuyá Tomé Colón Ischilín Juárez Sáenz Unión Federación Gualeguaychú Nogoyá Paraná Laishí Pilagás Pirané Ramón Palpalá Bárbara Catriló Chapaleufú Curacó Guatraché Loventué Maracó Puelén Realicó Utracán Ángel Guaymallén Junín Luján Maipú Martín Tunuyán Apóstoles Cainguás Guaraní Iguazú Oberá Aluminé Catán Collón Curá Lácar Loncopué Ñorquín Picún Leufú José Metán Orán Albardón Jáchal Lucía Fértil Pueyrredón Constitución López Cristóbal Jerónimo Guasayán Jiménez Silípica Atlántico Burruyacú Famaillá Tafí Bahía Bolívar Capitán Chascomús Suárez Echeverría Exaltación Rodríguez Guaminí Hipólito Lanús Lobería Morón Olavarría Pehuajó Perón Puán Pérez Salliqueló Andrés Nicolás Tapalqué Zárate Capayán""".split()}
def tildar(s): return ' '.join(TILDES.get(norm(w), w) for w in s.split())
FIJOS = {'Islas del Atlantico Sur': 'Islas Malvinas y del Atlántico Sur', 'O\'higgins': 'O\'Higgins', 'General la Madrid': 'General La Madrid', 'General las Heras': 'General Las Heras', 'General Juan F.quiroga': 'General Juan F. Quiroga', 'Doctor Manuel Belgrano': 'Dr. Manuel Belgrano', 'Coronel de Marina Leonardo Rosales': 'Coronel Rosales'}
fs = json.load(open(sys.argv[1], encoding='utf-8'))['features']
geo = [shapely.make_valid(shape(f['geometry'])) for f in fs]
geo = [shapely.union_all(poligonos(g)) if g.geom_type == 'GeometryCollection' else g for g in geo]
geo = [affine_transform(g.intersection(box(-75, -55.7, -53, -21)), [17, 0, 0, -17, 1283, -349]) for g in geo]  # misma proyección que map-data.js
out = {}
for i, f in enumerate(fs):
    p = f['properties']['provincia']; prov = PROV.get(p, titulo(p)); out.setdefault(prov, []).append(i)
res = {}
for prov, idx in sorted(out.items()):
    gs = [geo[i] for i in idx]
    ext = shapely.total_bounds(shapely.GeometryCollection(gs)); tol = max(ext[2]-ext[0], ext[3]-ext[1]) / 450
    simp = shapely.coverage_simplify(gs, tol)
    dec = 3 if tol < .01 else 2
    filas = []
    for i, g in zip(idx, simp):
        n = fs[i]['properties']['departamento']; t = titulo(n); t = tildar(FIJOS.get(t, t))
        partes = [q for q in poligonos(g) if q.geom_type == 'Polygon' and q.area > 0]
        partes = [q for q in partes if q.area > tol*tol*4] or partes[:1]
        if not partes: continue
        d = ''.join('M' + 'L'.join(f'{round(x,dec):g},{round(y,dec):g}' for x, y in r.coords[:-1]) + 'Z' for q in partes for r in [q.exterior, *q.interiors])
        c = max(partes, key=lambda q: q.area).representative_point()
        filas.append([t, d, round(c.x, 2), round(c.y, 2)])
    res[prov] = sorted(filas, key=lambda r: norm(r[0]))
js = '/* Límites departamentales: IGN, vía github.com/mgaitan/departamentos_argentina (edición anterior; no incluye Lezama ni Tolhuin). Simplificados para visualización. */\nconst departmentShapes=' + json.dumps(res, ensure_ascii=False, separators=(',', ':')) + ';\n'
Path(__file__).resolve().parent.parent.joinpath('departamentos-data.js').write_text(js, encoding='utf-8')
print(len(js)//1024, 'KB', {k: len(v) for k, v in res.items()})
