# UrnaPixel

Panel interactivo del Congreso de los Diputados para las elecciones generales del domingo 29 de noviembre de 2026. La web es estática y funciona en GitHub Pages, también en una ruta como `usuario.github.io/mi-repo/`. No requiere npm, base de datos ni API de IA.

## Publicar y activar la actualización

1. Descomprime el ZIP. Copia **su contenido**, incluida la carpeta oculta `.github/workflows/`, en la raíz de la rama predeterminada de tu repositorio. En Fedora, **Ctrl + H** muestra las carpetas ocultas en el gestor de archivos. Si acabas de crear un repositorio vacío, sube los archivos con Git.
2. En **Settings → Pages → Build and deployment → Source**, selecciona **GitHub Actions**. Si tu repositorio es un fork, habilita sus workflows en la pestaña **Actions**.
3. En **Actions → Publicar UrnaPixel → Run workflow**, elige la rama predeterminada y ejecútalo. El paso **Publicar** devuelve la dirección de la web. También se publica con cada push a esa rama.
4. Ejecuta **Actions → Actualizar datos electorales → Run workflow** una vez. Una ejecución en espera es válida antes del primer avance. La programación del 29 y 30 de noviembre continúa incluso con el navegador cerrado. Cuando cambian los datos, el mismo workflow guarda el envío y publica el sitio. Si el repositorio protege la rama frente a escrituras de Actions, revisa sus reglas y el registro de la ejecución.
5. En la web, comprueba **La jornada en directo** y **Fuentes y metodología**. El botón **Abrir el directo** ofrece un visor independiente del ciclo de publicación de Pages. El pie de cada resultado identifica la fuente y la hora del último envío cuando existe.

El proveedor público predeterminado es **29N Responde**, que redistribuye los datos de Interior. Funciona sin clave. Antes del inicio solo se pudo verificar su estado de espera. Los gráficos propios necesitan un envío con un formato reconocido por el adaptador. Como alternativa, el proyecto admite el proveedor documentado **Color Vivo** mediante el secreto opcional `GENERALES29N_API_KEY`.

El horario previsto incluye avances de participación a las 14:00 y 18:00 y resultados provisionales desde las 21:00, hora peninsular. GitHub programa una consulta cada cinco minutos durante la jornada y la pestaña abierta comprueba la copia de Pages cada minuto. Las colas de GitHub, la publicación de Pages y el proveedor pueden añadir demora.

[Convocatoria oficial](https://www.boe.es/eli/es/rd/2026/10/05/806) · [Portal de resultados de Interior](https://resultados.29neleccionesgenerales.es/) · [Resultados de 29N Responde](https://29nresponde.es/es/resultados/) · [Documentación de GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)

## Explorar el panel

- **Panel.** El mapa inicial muestra el cupo de diputados de cada circunscripción. El ranking presenta una encuesta identificada hasta que hay resultados. Puedes cambiar las fuentes y consultar el detalle nacional desde el ranking de recuento o del 23J.
- **Atlas.** Selecciona una provincia para abrir su ficha. Compara participación, escrutinio, porcentaje por candidatura o ventaja entre las dos primeras. Los botones del mapa y el selector de elección del ranking controlan sus respectivas vistas.
- **Encuestas.** Cinco estudios preelectorales, publicados por cuatro encuestadoras, con fecha, muestra, metodología y fuente. Hay gráficos de comparación, horquillas y diferencias respecto al escrutinio. Desde las 21:00 el actualizador intenta importar la última ola australiana de GESOP. Un proveedor editorial opcional permite añadir sondeos de cierre y a pie de urna mediante `POLL_FEED_URL`. El anuncio del sondeo de RTVE no aporta un feed estructurado. Un cierre de campaña y una encuesta a la salida del colegio pueden utilizar metodologías diferentes.
- **Pactómetro.** Elige el recuento, el Congreso de 2023 o un sondeo con reparto completo. Activa cualquier combinación y observa sus escaños sobre un hemiciclo de 350. Los 176 escaños representan la mayoría absoluta.
- **Personajes.** Dieciséis retratos en píxeles, con el papel y la circunscripción de cada representante. La interfaz admite teclado, tema oscuro y la preferencia del sistema para reducir movimiento.

## Probar en tu equipo

Desde la carpeta que contiene `index.html`, inicia el servidor:

```bash
python3 -m http.server 8000
```

Abre [localhost:8000](http://localhost:8000). El servidor sirve las copias guardadas en `data/`. Para consultar la fuente y reproducir la actualización localmente usa Python 3.11 o posterior:

```bash
python3 scripts/live.py
python3 scripts/polls.py
```

## Datos y créditos

El cierre provisional de la noche electoral puede diferir del resultado definitivo. Las cifras desconocidas se representan con un guion. Las fuentes publican sobre calendarios distintos y algunos sondeos agrupan candidaturas de otra manera.

- [Directo, proveedores, pruebas y configuración](docs/DATOS.md)
- [Encuestas, importación internacional y contrato del feed opcional](docs/ENCUESTAS.md)
- [Histórico definitivo de 2023](docs/HISTORICO.md)
- [Mapa, atribución y licencia cartográfica CC BY-SA 4.0](docs/MAPA.md)

Las ilustraciones se generan con los scripts de sprites y paisaje incluidos. Los JSON de datos conservan sus fuentes y las fichas enlazan con los originales.

