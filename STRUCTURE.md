# Estructura

- `constitucion/`, `codigos/<año>/codigo-*/`, `leyes/2021/ley-del-proceso-penal/`: textos de la Gaceta Oficial con historial de versiones; el año es el de la ley que aprobó cada código (`codigos/1987/codigo-civil/`, Ley No. 59/1987).
- `leyes/`, `decretos-leyes/`, `decretos/`, `resoluciones/`, `acuerdos/`, `reglamentos/`, `codigos/`: `<año>/<número>-<objeto>/` con `art-001.md`... (o `texto.md`) y `README.md`; copia secundaria de FAOLEX; un commit por norma, a mediodía (America/Havana) del día de entrada en vigor.
- No más de 1.000 entradas por carpeta.
- `data/paths.json`: cada carpeta que cambió de lugar (su nombre de antes, el id de la norma) y su carpeta actual; `tools/on.py` lee una norma por cualquiera de los dos nombres (`python tools/on.py 2020-01-01 codigo-de-trabajo art-001`).

## Cambios de estructura

El 17 de diciembre de 2026 las seis carpetas que estaban en la raíz pasaron a su tipo, con el mismo nombre: los cinco códigos a la nueva `codigos/<año>/` (`codigos/1987/codigo-civil/`, `codigos/2013/codigo-de-trabajo/`, `codigos/2021/codigo-de-procesos/`, `codigos/2022/codigo-de-las-familias/`, `codigos/2022/codigo-penal/`) y la Ley del Proceso Penal (Ley No. 143/2021) a `leyes/2021/ley-del-proceso-penal/`. El traslado es un commit de solo renombres (`Kind: documentation`); los commits anteriores tienen estas normas en su ruta antigua.
