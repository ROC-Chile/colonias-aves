# Colonias de aves marinas de Chile — visor piloto (ROC)

Visor web estático (Leaflet) de colonias reproductivas conocidas, pensado para que titulares y consultoras revisen si un proyecto se superpone con colonias **antes** de entrar al SEIA.

**Estado:** piloto en revisión por el equipo ROC. Sitio: https://roc-chile.github.io/colonias-aves-marinas/

## Funciones
- Mapa base: calles (OSM), satélite (Esri World Imagery + etiquetas), topográfico (Esri).
- Panel de especies con encendido/apagado, conteo de colonias/sitios y zoom por especie.
- Filtro por categoría RCE (CR, EN, VU, NT, LC, DD, no clasificada). El loro tricahue tiene categoría regional (EN en Atacama–Coquimbo, VU en el resto) y se asigna por colonia.
- "Evaluar mi proyecto": subir GeoJSON / KML / KMZ / Shapefile (.zip) o dibujar un polígono; buffer de 0–20 km; tabla de colonias dentro o cerca, colonia más cercana por especie, exportar CSV. Todo se procesa en el navegador.

## Estructura
```
index.html               la app (un solo archivo, librerías por CDN)
data/species.json        metadatos de capas (nombre, categoría RCE, color, archivo)
data/*.geojson           una capa por especie (generadas, no editar a mano)
raw/*.kml                KML originales
scripts/build_data.py    raw/*.kml -> data/  (solo Python estándar)
```

## Actualizar datos
1. Copia/reemplaza el KML en `raw/`.
2. Si es una especie nueva o cambia su categoría, edita la lista `SPECIES` en `scripts/build_data.py`.
3. `python3 scripts/build_data.py`

## Ver localmente
```
python3 -m http.server 8000   # luego abrir http://localhost:8000
```
(No funciona abriendo index.html con doble clic: el navegador bloquea fetch() de archivos locales.)

## Publicar en GitHub Pages
1. Crear un repo (p. ej. `roc-chile/colonias-aves-marinas`), subir esta carpeta.
2. Settings → Pages → Deploy from branch → `main` / root.
3. Queda en `https://<org>.github.io/<repo>/`. Para mantenerlo privado durante el piloto se necesita GitHub Pro/Team/Enterprise (Pages con repo privado y visibilidad restringida); si no, el sitio es público aunque el repo no lo sea.

## Antes de publicar
- **Categorías RCE**: tomadas de "Aves de Chile 2.0" (ROC). Falta completar el n° de decreto de los procesos 1º, 2º, 15º y 18º, y revisar el pingüino de Humboldt cuando se oficialice el 20º proceso (propuesta EN).
- **Sensibilidad**: decidido (dic 2026) publicar la geometría tal cual; los datos ya son públicos y no se generalizan.
- **Licencia y cita** de los datos y fuentes por capa (hoy los KML solo traen el nombre de la colonia).
- Términos de uso de teselas Esri/OSM para uso institucional.
