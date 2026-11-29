# Sondeos del Congreso del 29N

## Las cinco publicaciones incluidas

La selección fija de `data/polls.json` recoge cinco encuestas publicadas hasta el 23 de noviembre. Cada fila enlaza la publicación original. El tamaño de muestra, las fechas de campo y los porcentajes corresponden a esa edición. La web puede comparar únicamente las candidaturas que el estudio desglosa de forma compatible con el escrutinio.

| Publicación | Encargó el estudio | Instituto | Muestra |
| --- | --- | --- | ---: |
| 23 nov | EL PAÍS / Cadena SER | [40dB.](https://ep00.epimg.net/infografias/encuestas40db/2026/11-preelectoral2/PE2-cbe680f8658575bfec9654dda53767bbd334f392/2026_11_preelectoral2_voto.pdf) | 7.500 |
| 23 nov | 20minutos | [Instituto DYM](https://www.20minutos.es/nacional/psoe-sube-28-pero-sigue-lejos-pp-que-suma-mayoria-absoluta-con-vox_7063769_0.html) | 1.010 |
| 22 nov | ABC | [GAD3](https://www.gad3.com/barometro-abc-i-estimacion-de-voto-nacional-noviembre-2026-ii/) | 1.501 |
| 12 nov | CIS | [CIS, estudio 3584](https://www.cis.es/documents/d/guest/3584_estimacion-pdf) · [copia del informe de estimación](https://www.tercerainformacion.es/wp-content/uploads/2026/11/3584_Estimacion.pdf) | 45.074 |
| 9 nov | EL PAÍS / Cadena SER | [40dB.](https://ep00.epimg.net/infografias/encuestas40db/2026/11-preelectoral/2026_11_preelectoral_informe.pdf) | 2.000 |

La estimación de 40dB. del día 23 incluye 2.000 entrevistas del preelectoral y 5.500 de su seguimiento diario. En su ola del día 9, el gráfico agrupa varias listas bajo Frente Amplio. El desglose que aparece en las notas del propio gráfico permite distinguirlas. GAD3 incluye UPN-PP en el total del PP. El CIS conserva el nombre ERC-Podemos utilizado en su estudio para una campaña conjunta. Las horquillas reproducen los extremos publicados por el instituto. Los escaños puntuales solo se muestran cuando el instituto los facilita. La ausencia de estimación se guarda omitiendo la clave correspondiente.

Las personas del catálogo, la circunscripción y el puesto en la lista se han contrastado con la [proclamación de candidaturas](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-23103). Se emplea el nombre público de cada persona. Para Adelante Andalucía, José Ignacio García aparece con el cargo de portavoz. En el [BOE](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-23103) figura Ada Colau al frente de Comuns–Front Ampli en Barcelona.

## Qué se actualiza durante la jornada

`python3 scripts/polls.py` valida el archivo de sondeos previos y genera `data/polls-extra.json`. Antes de las **21:00 del 29 de noviembre de 2026, hora de Madrid**, deja ese segundo archivo vacío. El artículo 69.7 de la LOREG regula los cinco días previos a la votación. La apertura de los sondeos adicionales a las 21:00 es una decisión editorial de este proyecto que incluye el cierre canario. [LOREG, art. 69](https://www.boe.es/buscar/act.php?id=BOE-A-1985-11672#a69)

- **Australia.** Tras esa hora se intenta importar la quinta y última ola de GESOP para The Adelaide Review. El importador lee los párrafos atribuidos a PP, PSOE, Vox y Frente Amplio en la crónica del 28 de noviembre y extrae porcentajes y horquillas. La ficha de campo corresponde al 25–27 de noviembre, con 900 entrevistas. Los partidos y sus cifras se comprueban juntos para distinguir la última ola de las comparaciones con el día anterior. La actualización requiere que la crónica siga accesible y conserve esa estructura. [Crónica publicada](https://www.libertaddigital.com/espana/2026-11-28/ultimo-sondeo-australiano-bajan-pp-y-psoe-mientras-suben-vox-y-frente-amplio-7499005/) · [Ficha del seguimiento](https://en.wikipedia.org/wiki/Opinion_polling_for_the_2026_Spanish_general_election)
- **Sondeos de cierre y a pie de urna.** RTVE anuncia un sondeo de Sigma Dos para RTVE y FORTA a las 20:00. Su nota facilita la hora de emisión, sin publicar la tabla del sondeo ni una dirección JSON. Para incorporar sus datos automáticamente hace falta un proveedor que los entregue en el formato descrito abajo. Si se entrega una encuesta de cierre realizada en días anteriores, se identifica como `closing`. `exit` queda reservado para una encuesta presencial a la salida de los colegios ese día. [Anuncio de RTVE](https://www.rtve.es/rtve/20261127/gran-decision-29n-rtve-programacion-informativa-mas-completa-jornada-electoral/17333844.shtml)
- **Otras ediciones internacionales.** El mismo importador admite estudios sobre el Congreso publicados en medios andorranos, australianos u otros, siempre que el proveedor editorial facilite la ficha y el enlace al estudio. El archivo adicional comienza vacío.

## Configurar un proveedor editorial

En **Settings → Secrets and variables → Actions**, crea `POLL_FEED_URL` con la URL HTTPS final del proveedor. Si requiere autenticación Bearer, guarda `POLL_FEED_TOKEN` como secreto. El token se envía únicamente a esa URL. El importador rechaza las redirecciones y evita publicar el cuerpo recibido y las credenciales en el log.

El proveedor devuelve un objeto con `electionId` igual a `ES-G-2026-11-29` y una lista `polls` que representa **la selección completa vigente de ese proveedor**. Una lista vacía retira todas sus fichas. Se puede usar un JSON mantenido por una redacción o un servicio de datos autorizado. Cada elemento tiene estos campos.

| Campo | Contenido |
| --- | --- |
| `id` | Identificador estable con letras minúsculas sin acentos, cifras, puntos o guiones. Debe distinguirse de los identificadores de las cinco fichas previas y de `gesop-adelaide-20261128`. |
| `kind` | `exit`, `closing` o `international`. |
| `pollster`, `publisher`, `sourceUrl` | Instituto, medio y enlace HTTPS público a la publicación. |
| `publishedAt` | Hora real de publicación en ISO 8601 con zona, por ejemplo `2026-11-29T20:05:00+01:00`. Para una ola internacional de un día previo se acepta solo la fecha. Las filas futuras permanecen fuera de la web hasta su hora. |
| `fieldStart`, `fieldEnd` | Fechas ISO del trabajo de campo. Para `exit`, ambas deben corresponder al día de la votación. |
| `sample`, `method` | Número entero positivo de entrevistas y descripción del método publicado. |
| `margin`, `confidence`, `note` | Opcionales. Margen y confianza numéricos, más una nota sobre ámbito o alianzas. |
| `voteShare`, `seatPoint`, `seats` | Diccionarios por ID de `data/parties.json`. Admiten, respectivamente, porcentajes de voto, escaños enteros y pares de enteros mínimo/máximo. Al menos uno debe contener datos. |
| `nonComparable` | Lista de IDs cuya estimación agrupa candidaturas de modo distinto al escrutinio. |

Una descarga fallida conserva el último sondeo adicional válido de su fuente. Al quitar la URL se retiran las fichas editoriales en la siguiente ejecución. El importador escribe el JSON de una sola vez y evita cambios en el fichero cuando los datos son idénticos. La comprobación manual se puede hacer después de la jornada ejecutando el workflow de actualización desde Actions. Las seis pruebas de calendario, corrección, formato y seguridad se ejecutan con `python3 scripts/polls_test.py`.
