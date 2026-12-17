"""Convierte los KML de raw/ a GeoJSON en data/ y escribe data/species.json.
Uso: python3 scripts/build_data.py   (desde la raíz del repo)
Para agregar una especie: deja su KML en raw/ y agrega una entrada en SPECIES."""
import json, os, re, html, sys, xml.etree.ElementTree as ET
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW, OUT = os.path.join(ROOT, 'raw'), os.path.join(ROOT, 'data')
# rce: CR/EN/VU/NT/LC/DD, 'NC' (no clasificada en RCE) o None (= por verificar).
# Fuente: "Aves de Chile 2.0" (ROC), columnas "clasificación RCE" y "proceso RCE".
# rce_src: proceso RCE y, cuando se conoce, el decreto que lo oficializa.
# orden: "Sequence" de AviList v2025b (10 jun 2026, archivo extended); la app ordena la lista por este campo.
# grupo: encabezado de la lista (familia o grupo de familias); la app agrupa según el orden AviList.
# rce_lat: categoría por colonia según latitud del centroide, para especies con categoría regional.
#   lista de (latitud_mínima, categoría): se usa la primera cuya latitud_mínima <= latitud de la colonia.
SPECIES = [
 dict(kml='S. lorata.kml', grupo='Gaviotines',       comun='Gaviotín chico',              cientifico='Sternula lorata', orden=4454,          rce='EN', rce_src='1er proceso RCE', color='#e4572e'),
 dict(kml='H. markhami.kml', grupo='Golondrinas de mar',     comun='Golondrina de mar negra',     cientifico='Hydrobates markhami', orden=4794,      rce='EN', rce_src='14º proceso RCE (DS 79/2018 MMA)', color='#1b1b1b'),
 dict(kml='H. hornbyi.kml', grupo='Golondrinas de mar',      comun='Golondrina de mar de collar', cientifico='Hydrobates hornbyi', orden=4799,       rce='VU', rce_src='16º proceso RCE (DS 16/2020 MMA)', color='#d81b60'),
 dict(kml='H. tethys.kml', grupo='Golondrinas de mar',       comun='Golondrina de mar peruana',   cientifico='Hydrobates tethys', orden=4796,        rce='VU', rce_src='16º proceso RCE (DS 16/2020 MMA)', color='#f2a900'),
 dict(kml='O. gracilis.kml', grupo='Golondrinas de mar',     comun='Golondrina de mar chica',     cientifico='Oceanites gracilis', orden=4756,       rce='DD', rce_src='14º proceso RCE (DS 79/2018 MMA)', color='#2e9e44'),
 dict(kml='S. humboldti.kml', grupo='Pingüinos',    comun='Pingüino de Humboldt',        cientifico='Spheniscus humboldti', orden=4701,     rce='VU', rce_src='2º proceso RCE', color='#1f6fd1'),
 dict(kml='E. chrysocome.kml', grupo='Pingüinos',   comun='Pingüino de penacho amarillo',cientifico='Eudyptes chrysocome', orden=4711,      rce='LC', rce_src='18º proceso RCE', color='#c9a400'),
 dict(kml='E. chrysolophus.kml', grupo='Pingüinos', comun='Pingüino macaroni',           cientifico='Eudyptes chrysolophus', orden=4709,    rce='VU', rce_src='18º proceso RCE', color='#ff7f0e'),
 dict(kml='A. patagonicus.kml', grupo='Pingüinos',  comun='Pingüino rey',                cientifico='Aptenodytes patagonicus', orden=4681,  rce='EN', rce_src='18º proceso RCE', color='#7b3fbf'),
 dict(kml='M. giganteus.kml', grupo='Petreles',    comun='Petrel gigante antártico',    cientifico='Macronectes giganteus', orden=4822,    rce='VU', rce_src='15º proceso RCE', color='#6d4c41'),
 dict(kml='T. chrysostoma.kml', grupo='Albatros',  comun='Albatros de cabeza gris',     cientifico='Thalassarche chrysostoma', orden=4737, rce='VU', rce_src='15º proceso RCE', color='#455a64'),
 dict(kml='S. hirundinacea.kml', grupo='Gaviotines', comun='Gaviotín sudamericano',       cientifico='Sterna hirundinacea', orden=4507,      rce='NC', rce_src='No clasificada en el RCE', color='#00acc1'),
 # EN en Atacama y Coquimbo (III-IV); VU en el resto. Límite sur de Coquimbo ~32,3°S.
 dict(kml='C. patagonus.kml', grupo='Loros',    comun='Loro tricahue (loreras)',     cientifico='Cyanoliseus patagonus', orden=11670,    rce='EN', rce_src='1er proceso RCE: EN en regiones III-IV; VU en XV-II y V-XII',
      rce_lat=[(-32.3, 'EN'), (-90, 'VU')], color='#7cb342'),
]
NS = '{http://www.opengis.net/kml/2.2}'
def coords(t):
    out = []
    for c in t.split():
        p = c.split(',')
        if len(p) >= 2: out.append([round(float(p[0]), 6), round(float(p[1]), 6)])
    return out
def attrs(desc):
    if not desc: return {}
    rows = re.findall(r'<tr[^>]*>\s*<td>([^<]*)</td>\s*<td>([^<]*)</td>\s*</tr>', desc)
    return {html.unescape(k).strip(): html.unescape(v).strip() for k, v in rows if v.strip() not in ('', '-')}
# Atributos de ExtendedData/SchemaData de los KML -> nombre de propiedad en el GeoJSON.
# Latitud/Longitud se omiten (se derivan de la geometría). Area viene en hectáreas.
SIMPLE = {'Año': 'anio', 'Fuente': 'fuente', 'URL': 'url', 'Area': 'area_ha'}
def simple(pm):
    out = {}
    for sd in pm.iter(NS+'SimpleData'):
        k, v = sd.get('name'), ' '.join((sd.text or '').split())
        if not v or v == '-': continue
        if k == 'Nombre': out['_nombre'] = v
        elif k in SIMPLE: out[SIMPLE[k]] = v
    if 'anio' in out and re.fullmatch(r'\d{4}', out['anio']): out['anio'] = int(out['anio'])
    if 'area_ha' in out:
        try: out['area_ha'] = round(float(out['area_ha'].replace(',', '.')), 1)
        except ValueError: pass
    return out
def geom(pm):
    g = [{'type': 'Point', 'coordinates': coords(p.find(NS+'coordinates').text)[0]} for p in pm.iter(NS+'Point')]
    for poly in pm.iter(NS+'Polygon'):
        rings = [coords(poly.find(f'{NS}outerBoundaryIs/{NS}LinearRing/{NS}coordinates').text)]
        rings += [coords(c.text) for c in poly.findall(f'{NS}innerBoundaryIs/{NS}LinearRing/{NS}coordinates')]
        g.append({'type': 'Polygon', 'coordinates': rings})
    if len(g) == 1: return g[0]
    if g and all(x['type'] == 'Polygon' for x in g): return {'type': 'MultiPolygon', 'coordinates': [x['coordinates'] for x in g]}
    if g and all(x['type'] == 'Point' for x in g): return {'type': 'MultiPoint', 'coordinates': [x['coordinates'] for x in g]}
    return {'type': 'GeometryCollection', 'geometries': g}
def read_kml(path):
    txt = open(path, encoding='utf-8').read()
    for pre in set(re.findall(r'<([A-Za-z]+):[A-Za-z]', txt) + re.findall(r'\s([A-Za-z]+):[A-Za-z]+=', txt)):
        if pre != 'xmlns' and f'xmlns:{pre}=' not in txt[:3000]:
            txt = re.sub(r'<kml\b', f'<kml xmlns:{pre}="urn:x-{pre}"', txt, count=1)
    feats = []
    for pm in ET.fromstring(txt.encode('utf-8')).iter(NS+'Placemark'):
        n, d = pm.find(NS+'name'), pm.find(NS+'description')
        props = {'nombre': (n.text or '').strip() if n is not None else ''}
        props.update(attrs(d.text if d is not None else ''))
        props.update(simple(pm))
        if not props['nombre']: props['nombre'] = props.get('_nombre', '')
        props.pop('_nombre', None)
        g = geom(pm)
        if g.get('coordinates') or g.get('geometries'): feats.append({'type': 'Feature', 'properties': props, 'geometry': g})
    # Algunos KML traen copias sin nombre de la misma geometría: se conserva una, preferentemente con nombre.
    feats.sort(key=lambda f: not f['properties']['nombre'])
    # Si la copia descartada trae atributos que faltan en la conservada, se completan.
    seen, out = {}, []
    for f in feats:
        k = json.dumps(f['geometry'], sort_keys=True)
        if k not in seen: seen[k] = f; out.append(f)
        else:
            for a, v in f['properties'].items(): seen[k]['properties'].setdefault(a, v)
    return out
def centroid_lat(g):
    def pts(g):
        t = g['type']
        if t == 'Point': return [g['coordinates']]
        if t == 'MultiPoint': return g['coordinates']
        if t == 'Polygon': return g['coordinates'][0]
        if t == 'MultiPolygon': return [c for p in g['coordinates'] for c in p[0]]
        return [c for x in g['geometries'] for c in pts(x)]
    p = pts(g); return sum(c[1] for c in p) / len(p)
os.makedirs(OUT, exist_ok=True)
meta = []
for s in SPECIES:
    sid = s['cientifico'].lower().replace(' ', '_')
    feats = read_kml(os.path.join(RAW, s['kml']))
    if s.get('rce_lat'):
        for f in feats:
            lat = centroid_lat(f['geometry'])
            f['properties']['_rce'] = next(c for lo, c in s['rce_lat'] if lat >= lo)
    cats = sorted({f['properties'].get('_rce', s['rce']) for f in feats}, key=lambda c: 'CR EN VU NT LC DD NC'.split().index(c) if c else 99)
    json.dump({'type': 'FeatureCollection', 'features': feats}, open(os.path.join(OUT, sid + '.geojson'), 'w'), ensure_ascii=False, separators=(',', ':'))
    types = {f['geometry']['type'] for f in feats}
    meta.append(dict(id=sid, grupo=s['grupo'], orden=s['orden'], comun=s['comun'], cientifico=s['cientifico'], rce=s['rce'], rce_all=cats, rce_src=s['rce_src'], color=s['color'],
                     file=f'data/{sid}.geojson', n=len(feats), geom='punto' if types <= {'Point', 'MultiPoint'} else 'poligono'))
    print(f"{sid:28s} {len(feats):4d} {sorted(types)}")
meta.sort(key=lambda m: m['orden'])
json.dump({'especies': meta}, open(os.path.join(OUT, 'species.json'), 'w'), ensure_ascii=False, indent=1)
