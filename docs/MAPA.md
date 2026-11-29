# El mapa de las 52 circunscripciones

`data/map.json` contiene el mapa completo. Las divisiones corresponden a las 50 provincias y las dos ciudades autónomas. El número de diputados procede del [anexo del Real Decreto 806/2026, de 5 de octubre](https://www.boe.es/eli/es/rd/2026/10/05/806). La suma de las 52 asignaciones es 350.

La silueta de cada provincia se ha rasterizado sobre una cuadrícula común y después se ha trazado su perímetro. Los números de las provincias representan los diputados que elige cada circunscripción. El tamaño de sus píxeles representa superficie aproximada. Baleares conserva su posición relativa al litoral. Los recuadros acercan Canarias y amplían Ceuta y Melilla.

Cada registro identifica la circunscripción por su código provincial INE de dos dígitos (`id`), abreviatura (`code`), nombre (`name`), diputados (`seats`), perímetro SVG (`path`) y punto interior de rotulación (`x`, `y`). El atributo `viewBox` de la raíz establece la escala. El array `insets` sitúa los recuadros de las ampliaciones.

## Cartografía y licencia

Adaptación en píxeles de *Provinces of Spain*, de Emilio Gómez Fernández y Javi C. S., con modificaciones de Joost-Wim Boekesteijn. La geometría adaptada conserva la licencia [Creative Commons Atribución-CompartirIgual 4.0](https://creativecommons.org/licenses/by-sa/4.0/). La atribución y las direcciones de las fuentes también figuran en el propio JSON. [Mapa de origen](https://github.com/jboekesteijn/provinces-of-spain/blob/master/Provinces_of_Spain.svg)

## Reproducir la geometría

Para regenerar el mapa, descarga el SVG de origen y ejecuta estos comandos desde la raíz del proyecto. El generador requiere Python, NumPy y Pillow. La web sirve directamente el JSON incluido.

```bash
python -m pip install numpy pillow
curl -fL https://raw.githubusercontent.com/jboekesteijn/provinces-of-spain/master/Provinces_of_Spain.svg -o /tmp/provincias.svg
python scripts/mapa.py /tmp/provincias.svg
```
