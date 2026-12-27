# Lichess Broadcasts en Arcana Chess Data

[Catálogo de archivos](https://orlsm87.github.io/arcana-chess-data/broadcasts.json) · [Descargas](https://orlsm87.github.io/arcana-chess-data/#broadcasts) · [Proceso automático](https://github.com/orlsm87/arcana-chess-data/actions/workflows/lichess_broadcasts.yml)

## Datos y atribución

Origen [Lichess Broadcasts](https://database.lichess.org/#broadcasts), bajo [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Arcana Chess Data selecciona registros de ajedrez estándar con nombres, resultado y línea principal reproducible desde la posición inicial. Elimina comentarios y variantes, normaliza PGN y crea índices SQLite. Los archivos adaptados se ofrecen bajo la misma licencia. Las licencias de código del proyecto no sustituyen la de este material. No se presupone patrocinio.

El mes identifica el archivo de publicación, que puede incluir eventos de fechas distintas. Una retransmisión tampoco garantiza que el torneo sea presencial. El contador corresponde a registros incluidos y puede haber coincidencias entre archivos. Se conservan los enlaces e identificadores FIDE cuando están disponibles. La deduplicación por enlace de partida opera dentro de cada mes.

## Actualización

A las 09:27 UTC de cada día GitHub Actions consulta las [sumas oficiales](https://database.lichess.org/broadcast/sha256sums.txt). Solo procesa meses cerrados ausentes o corregidos, hasta cuatro por ejecución, dando prioridad al más reciente. No se descargan de nuevo los meses que mantienen el mismo hash. Una corrección sustituye la referencia del mes, sin sumar dos veces sus partidas. La carga histórica parte de enero de 2020. Una ejecución manual o un cambio del flujo inicia nueve lotes consecutivos de hasta dos meses el primero y diez los siguientes. Cada lote vuelve a leer el catálogo, omite los meses ya verificados y publica su avance. La revisión diaria recoge también cualquier mes pendiente. El campo `available_months` registra los meses cerrados del índice oficial en el momento de la importación.

Cada mes genera un ZIP con PGN y créditos y una base SQLite comprimida con Zstandard. La clave heredada `twic_issue` contiene aquí el mes numérico AAAAMM por compatibilidad con la vista `all_games`. No procede de TWIC. Los metadatos contienen el proveedor, URL, licencia, crédito y hash de entrada. Los artefactos tienen etiquetas propias y no sustituyen la publicación semanal ni su manifiesto.

## Uso local

Desde la raíz de Arcana Chess Data, con Python 3.11 y zstd disponibles, instala las dependencias y ejecuta las pruebas.

```sh
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s tests
python3 -m src.broadcasts --limit 1
```

El último comando prepara un paquete local en `dist/lichess` sin publicar nada. Para construir una base local desde meses ya publicados, actualiza la copia del repositorio y elige meses presentes en `web/broadcasts.json`.

```sh
python3 -m src.assemble_broadcasts 2026-11 --directory data
```

Para reunir todos los meses publicados hasta el momento en una sola base SQLite, actualiza primero el catálogo con `git pull --ff-only` y ejecuta lo siguiente en la raíz del proyecto.

```sh
python3 -m src.assemble_broadcasts --all --directory data
```

Mientras se completa el histórico, `--all` incluye únicamente los meses ya publicados por Arcana. También puedes seleccionar varios meses separados por espacios. Comprueba cada SHA-256 y la procedencia antes de importar. Produce `arcana_lichess_broadcasts_master.db` sin sobrescribir una biblioteca existente. Para una versión nueva selecciona otro directorio. Los lotes conservan su mes y se consultan con [la biblioteca por proveedor](README.md).

## Ruta diaria en evaluación

[El listado oficial](https://raw.githubusercontent.com/lichess-org/api/master/doc/specs/tags/broadcasts/api-broadcasts-official.yaml) devuelve hasta cien torneos por consulta, con los activos al principio. No garantiza por sí solo una cobertura completa. [La exportación por ronda](https://raw.githubusercontent.com/lichess-org/api/master/doc/specs/tags/broadcasts/api-broadcast-round-broadcastRoundId-pgn.yaml) entrega PGN. Para partidas en directo Lichess aconseja usar el flujo de eventos en vez de sondear esa exportación repetidamente.

Propuesta pendiente de confirmar condiciones de redistribución con Lichess: guardar un registro provisional por torneo, ronda y partida, procesar cambios de rondas finalizadas, revisar correcciones y reconciliar cada partida con el archivo mensual. Mantener una petición simultánea como máximo y esperar al menos un minuto tras un HTTP 429 según las [instrucciones de la API](https://lichess.org/page/api-tips). Las [condiciones generales](https://lichess.org/terms-of-service) remiten a las licencias aplicables. Esta ruta no alimenta los paquetes publicados.
