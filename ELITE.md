# Arcana Elite y Elite Masters

[Descargas](https://orlsm87.github.io/arcana-chess-data/#masters) · [Catálogo mensual](web/elite.json) · [Último Masters](web/masters.json)

Desde noviembre de 2026, las tres ediciones se preparan juntas. Cada mes ofrece SQLite Zstandard y PGN ZIP. Para evitar duplicados, elige un formato por edición. Masters de estudio es un subconjunto de Masters completo. Algunas partidas de titulados también aparecen en Elite 2400+.

- **Elite 2400+** exige a ambos jugadores un rating Lichess de al menos 2400, sin bots, al menos 180 segundos estimados por jugador y 20 medias jugadas.
- **Masters** acepta dos títulos registrados en el archivo (GM, IM, FM, CM, WGM, WIM, WFM, WCM, NM o WNM), cualquier rating y ritmo, resultado definitivo y al menos una media jugada legal.
- **Masters de estudio** aplica también los límites de tiempo y duración de Elite. El tiempo estimado equivale al inicial más 40 incrementos.

## Actualización automática

1. [Extracción](.github/workflows/elite_monthly.yml) revisa el índice de sumas de Lichess a las 07:37 UTC los días 2, 5, 9, 15 y 22. Elige el primer mes cerrado pendiente desde noviembre de 2026. Si ya está al día, termina sin descargar PGN. Las revisiones posteriores de meses publicados requieren intervención.
2. El proceso pide intervalos disjuntos por HTTPS con hasta cuatro conexiones y ocho bloques de 32 MiB en espera. Reintenta bloques fallidos. Descomprime en orden una sola vez, separa candidatos y verifica tamaño, SHA-256 y número de partidas contra Lichess. GitHub conserva las selecciones por siete días. Si se interrumpe antes de guardarlas, el próximo intento comienza desde cero.
3. [Publicación](.github/workflows/elite_publish.yml) valida la procedencia del trabajo, comprueba las jugadas, compara cada PGN con SQLite y reproduce hasta 1.000 partidas por edición. Verifica las sumas de los seis archivos en el borrador antes de publicarlo sin cambiar la versión destacada de TWIC. Actualiza ambos catálogos y GitHub Pages.
4. Si falla la publicación, la próxima extracción busca el artefacto vigente de un intento exitoso del mismo mes y origen para evitar otra descarga. Para adelantar la recuperación, vuelve a ejecutar el flujo de publicación con el identificador de extracción en `run_id` mientras siga disponible el artefacto. Si el mes ya figura en el catálogo, no se reemplaza. El sitio conserva el acceso al piloto de Masters hasta que se publique el primer mes completo.

## Piloto de noviembre de 2026


[Archivo oficial de Lichess](https://database.lichess.org/#standard_games) · [SHA-256 de origen](https://database.lichess.org/standard/sha256sums.txt) · [CC0](https://creativecommons.org/publicdomain/zero/1.0/)

Se procesaron 95.146.393 partidas de los 30 días. El archivo de entrada ocupó 30.885.485.643 bytes, con 220.060.653.116 bytes al descomprimirlo en flujo. El procesamiento local con descarga por bloques duró 9.136,53 segundos desde el inicio del programa, sin contar el arranque previo de los cuatro primeros bloques ni la auditoría posterior. El primer intento de GitHub Actions con una sola conexión se canceló por la velocidad de transferencia.

Ambos jugadores tenían al menos 2400 de rating Lichess. Se excluyeron las cuentas marcadas como BOT, partidas sin resultado definitivo y ritmos por debajo de 180 segundos de tiempo inicial más 40 incrementos. Se comprobaron las líneas principales de las 305.280 candidatas y se descartaron 2.458 por tener menos de 20 medias jugadas. No se exige título ni Elo FIDE.

| Ritmo según tiempo estimado | Partidas |
|---|---:|
| Blitz de 180 a 479 segundos | 294.405 |
| Rápidas de 480 a 1.499 segundos | 8.374 |
| Clásicas desde 1.500 segundos | 43 |
| Total | 302.822 |

| Formato | Bytes comprimidos | Bytes sin comprimir |
|---|---:|---:|
| SQLite con Zstandard | 84.698.973 | 390.463.488 |
| PGN con ZIP | 80.737.223 | 277.226.847 |

La auditoría local confirmó 302.822 identificadores distintos, comparó todos los PGN con SQLite y reprodujo de nuevo una muestra de 1.000 partidas. Las consultas de blancas, negras, ECO y fecha usaron sus índices. La prueba no incluye integración con la interfaz de Arcana Studio.

## Reproducir localmente

Con las dependencias del proyecto instaladas y unos 35 GB libres, ejecutar desde la raíz del repositorio en una carpeta de salida dedicada.

```sh
python3 -m scripts.elite_local dist/elite
python3 -m scripts.verify_elite dist/elite
```

El programa reutiliza los bloques completos que pasan las sumas del archivo torrent oficial. La transferencia usa HTTPS. Al reanudar, la lectura del PGN vuelve a empezar. La comprobación SHA-256 final y el recuento exacto son obligatorios antes de entregar los resultados. Una vez verificado el informe, se puede liberar el espacio de los bloques temporales en la subcarpeta `trabajo`. Eliminar esos bloques supone volver a descargar el origen si se repite el proceso.
