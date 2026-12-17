# Contexto para Claude Code

Proyecto: visor web piloto "Colonias de Aves de Chile" de la ROC (aves marinas y otras, p. ej. loro tricahue) (Red de Observadores de Aves y Vida Silvestre de Chile) para GitHub Pages. Dueño: Erik Sandvig (investigador principal ROC). Usuarios objetivo: empresas/consultoras que evalúan sitios antes del SEIA. UI en español; conversación con Erik en inglés, respuestas concisas y técnicas.

## Estado (17 dic 2026)
- Publicado en GitHub Pages: repo `ROC-Chile/colonias-aves` (público), sitio https://roc-chile.github.io/colonias-aves/ (renombrado desde colonias-aves-marinas el 17 dic 2026; el enlace antiguo ya no funciona). Erik decidió publicar las ubicaciones exactas (datos ya públicos, sin generalizar).
- Repo git propio en esta carpeta (el ~ también es repo: no usar el de ~).
- `index.html` funcional y probado (Playwright/Chromium): 13 capas cargan, filtro RCE, subir KML/KMZ/GeoJSON/SHP.zip o dibujar polígono, buffer, tabla de distancias, CSV.
- Librerías por CDN, versiones fijas: Leaflet 1.9.4, leaflet.draw 1.0.4, @turf/turf 7.2.0 (necesario por `pointToPolygonDistance`; 7.1.0 no lo tiene), @tmcw/togeojson 5.8.1, JSZip 3.10.1, shpjs 4.0.4.
- Datos: `raw/*.kml` (13 especies; Erik actualiza los KML en `Información espacial/` y hay que copiarlos a `raw/` y reconstruir) -> `scripts/build_data.py` -> `data/`. Atributos en ExtendedData/SchemaData: Año→`anio`, Fuente→`fuente`, URL→`url` (a veces varias), Area→`area_ha` (hectáreas; solo golondrinas y gaviotín chico), Nombre (nombre en las copias sin `name`). Latitud/Longitud se omiten. Ningún KML trae n° de parejas. La app muestra año/fuente/enlace/superficie en la ficha, Año en la tabla y todo en el CSV. Los KML de golondrinas y gaviotín chico traen copias duplicadas sin nombre ("refactored.*"); el script deduplica por geometría.
- Lista de especies agrupada por familia (campo `grupo` en `build_data.py`: Gaviotines, Pingüinos, Albatros, Golondrinas de mar, Petreles, Loros; casilla por grupo, al desmarcarla el grupo se pliega) y ordenada según AviList v2025b (campo `orden` = "Sequence" de AviList, en `build_data.py`). Copia local: `~/Documents/R-Claude/state_of_chiles_birds/data_raw/AviList-v2025b-10Jun2026-extended.xlsx`.
- Descarga de datos (sección «Descargar datos» + botón ⤓ por especie): todas / marcadas / una especie; GeoJSON, KML (carpeta y estilo por especie) o CSV (centroide lat/lon + WKT); un archivo o ZIP por especie con LEEME.txt. Exporta todas las colonias sin filtro RCE. Isla Ildefonso movida a -55,8333/-69,3333 a propósito (Erik, 17 dic 2026).
- Distancia proyecto–colonia: 0 si se intersectan; si no, mínimo de distancias vértice→polígono en ambos sentidos (exacto para polígonos disjuntos).

## Categorías RCE (fuente: "Aves de Chile 2.0-2.xlsx", cols. M "clasificación RCE" y N "proceso RCE"; aplicado 17 dic 2026)
- EN: S. lorata (1º), H. markhami (14º, DS 79/2018), A. patagonicus (18º).
- VU: H. hornbyi y H. tethys (16º, DS 16/2020), S. humboldti (2º), E. chrysolophus (18º), M. giganteus (15º), T. chrysostoma (15º).
- LC: E. chrysocome (18º). DD: O. gracilis (14º, DS 79/2018).
- C. patagonus (1º): regional, EN en III-IV y VU en el resto. El script asigna `_rce` por colonia según latitud (>= -32,3 → EN): 8 loreras de Coquimbo EN, 12 de O'Higgins/Maule VU. La app filtra y reporta por colonia.
- S. hirundinacea: sin RCE → código `NC` ("No clasificada"), distinto de `NA` ("por verificar").
- Solo se citan decretos ya confirmados (14º y 16º); el resto lleva solo el n° de proceso. Pendiente: n° de DS del 1º, 2º, 15º y 18º.
- S. humboldti: el 20º proceso propone EN (ficha PAC 2025); actualizar cuando se oficialice el decreto. Antes CLAUDE.md citaba "DS 11/2025" para S. lorata: es el plan RECOGE, no la clasificación.

## Pendientes / ideas
- Falta n° de parejas por colonia (no está en los KML): obtener de las fuentes o del equipo. Faltan años en H. tethys 3/4 colonias, H. hornbyi 4/12, O. gracilis 2/8, E. chrysocome 4/17, T. chrysostoma 1/2.
- Hay datos adicionales en el shared drive del Programa de Aves Marinas (Google Drive): ~3.800 nidos puntuales de golondrinas de mar (2025, con hallazgo/año/fuente), gaviota garuma, yunco, fardela blanca, fardela de Juan Fernández. Aún no integrados; decidir con el equipo.
- Posibles: exportar informe PDF de la evaluación, versión inglés, enlace por hash a una especie.
- Probar: `python3 -m http.server` + abrir en navegador (o el preview `mapa-colonias` en `KBA/.claude/launch.json`).
- `Aves de Chile 2.0-2.xlsx` está en la carpeta del sitio: no publicarlo en Pages (está en `.gitignore`).
