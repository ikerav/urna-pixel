# El directo del Congreso

La convocatoria es el domingo 29 de noviembre de 2026. Las dos horas de referencia para la participación son las 14:00 y las 18:00, hora peninsular. Interior anuncia la difusión del escrutinio provisional a partir de las 21:00. Un 100 % escrutado en la noche electoral sigue siendo provisional y puede cambiar con el escrutinio general.

[Convocatoria en el BOE](https://www.boe.es/buscar/doc.php?id=BOE-A-2026-20742) · [Horarios de Interior](https://www.interior.gob.es/opencms/es/detalle/articulo/Logistica-informativa-para-las-Elecciones-Generales-del-29N/) · [Portal público de resultados](https://resultados.29neleccionesgenerales.es/)

## Activación en GitHub

1. Sube el contenido del proyecto, incluida la carpeta oculta `.github`, a la raíz de la rama predeterminada de tu repositorio. En **Settings → Pages → Build and deployment → Source**, elige **GitHub Actions**.
2. En **Actions → Actualizar datos electorales → Run workflow**, inicia una ejecución para comprobarlo hoy. El trabajo escribe el JSON en la rama predeterminada con `contents: write`. Si la organización o una regla de protección impide ese permiso, compruébalo en **Settings → Actions → General** y en las reglas de la rama. En un fork, GitHub puede pedirte que habilites los flujos programados.
3. Durante el 29 y el 30 de noviembre UTC se programa una consulta cada cinco minutos, desde el minuto dos de cada hora. Del 1 al 10 de diciembre se comprueban novedades dos veces al día. El horario depende de la cola de GitHub y del despliegue posterior de Pages. El operador puede iniciar otra ejecución desde **Actions**.

El acceso público predeterminado funciona sin claves. El primer ensayo puede terminar en **Sin cambios: waiting** mientras el proveedor indique que el recuento no está disponible.

[Eventos programados y límites de GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)

## Fuente pública

29N Responde publica un [JSON de resultados](https://datos.29nresponde.es/resultados-29n.json), enlazado desde [su página de resultados](https://29nresponde.es/es/resultados/). Su sección de [datos abiertos](https://29nresponde.es/es/datos/) permite la reutilización con atribución. La fuente de las cifras es el Ministerio del Interior. La entidad que distribuye el archivo es un proyecto independiente.

En la comprobación anterior a la apertura el fichero contenía `{"disponible":false}`. La integración comprueba cada envío nuevo. El proveedor aún no había expuesto aquí un envío de producción con porcentajes, partidos o provincias. Los campos admitidos y su validación se encuentran en `scripts/live.py`. El botón de ensayo del sitio del proveedor muestra datos de 2023. La aplicación descarta ensayos y nunca copia resultados históricos al archivo de directo.

Si una descarga falla, cambia el formato o aparecen valores incompatibles, la acción conserva el JSON válido previo, con su fecha original. La página del proveedor ofrece además un [directo incrustable](https://29nresponde.es/es/incrustar/resultados/) que se refresca aproximadamente cada quince segundos y funciona por separado de GitHub Actions. Los detalles del fallo están en **Actions → Actualizar datos electorales → Descargar resultados y participación**.

## Alternativa con un contrato de datos documentado

El servicio **Elecciones Generales 29N**, de Color Vivo, documenta un manifiesto, sus fases, los avances y los ficheros por circunscripción. Si ya tienes su clave o quieres solicitarla para este proyecto, sigue los pasos y condiciones del [proveedor](https://generales29n.com/datos/api/). Los medios y proyectos informativos pueden solicitar acceso gratuito. La concesión y los plazos dependen de Color Vivo.

- Crea un *repository secret* en **Settings → Secrets and variables → Actions → New repository secret** con el nombre `GENERALES29N_API_KEY`. Su presencia selecciona este proveedor. Lanza el flujo manual para comprobar las credenciales.
- El proceso lee el manifiesto con `X-Api-Key`. Cuando cambia la publicación, descarga la cifra nacional y las 52 circunscripciones del mismo envío. Un fallo de red, autenticación o validación conserva el último envío bueno. El número de envío puede retroceder si el proveedor retira un dato.
- Mantén la mención del Ministerio del Interior y los enlaces a Elecciones Generales 29N, Color Vivo y noticias.madrid que exige el proveedor. Los escaños de cálculo propio incluyen la etiqueta del proveedor cuando corresponde. El archivo de la interfaz es una caché derivada para presentar los gráficos. El acuerdo del proveedor excluye la reventa y la redistribución del servicio como API.
- Puedes eliminar el secreto para volver al proveedor público. La credencial solo se usa durante la ejecución en GitHub. Los resultados de otras cámaras, las pruebas y los datos históricos quedan fuera del adaptador.

[API y condiciones](https://generales29n.com/datos/api/) · [Color Vivo](https://colorvivo.com/) · [Noticias Madrid](https://noticias.madrid/)

## Archivo que lee la interfaz

`data/live.json` contiene `electionId`, `phase`, `updatedAt`, `source`, `national` y `provinces`. Los códigos provinciales van del `01` al `52`. Cada ámbito puede contener `counted`, `turnout`, `advances` y `parties`. Todos los porcentajes están en escala 0–100. `null` indica que aún falta la cifra. Un porcentaje cero solo representa un cero comunicado. Las filas de participación distinguen ambos avances por su hora, aunque una de las dos cifras falte.

La fase `complete` indica el cierre del recuento que publica la fuente. La naturaleza definitiva depende de la fase del proveedor y del escrutinio general. `updatedAt` lleva la fecha del envío cuando el proveedor la comunica con zona horaria. Si únicamente se conoce la hora de incorporación, se señala con `timestampKind: "received"` y solo cambia cuando se modifica el contenido. `providerStale` y `seatsLabel` conservan avisos del proveedor cuando proceden.

Para ejecutar una comprobación local con Python 3.11 o posterior:

```sh
python3 scripts/live.py --output /tmp/urna-directo.json
python3 scripts/live_test.py
```

El archivo de pruebas utiliza entradas sintéticas que se mantienen fuera de la web. Cubre las fases de espera y participación, el embargo, la publicación atómica, los 52 códigos provinciales, los valores fuera de rango, los duplicados de publicación y la conservación del último dato válido. La descarga de sondeos se ejecuta en otro paso del mismo flujo. Un error de esos sondeos permite seguir actualizando el escrutinio.
