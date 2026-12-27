# Arcana Elite · Piloto de noviembre de 2026

[Archivo oficial de Lichess](https://database.lichess.org/#standard_games) · [SHA-256 de origen](https://database.lichess.org/standard/sha256sums.txt) · [CC0](https://creativecommons.org/publicdomain/zero/1.0/)

Se procesaron 95.146.393 partidas de los 30 días. El archivo de entrada ocupó 30.885.485.643 bytes, con 220.060.653.116 bytes al descomprimirlo en flujo. El procesamiento local con descarga por bloques duró 9.136,53 segundos desde el inicio del programa, sin contar el arranque previo de los cuatro primeros bloques ni la auditoría posterior. El intento de GitHub Actions se canceló por la velocidad de transferencia.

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

La auditoría local confirmó 302.822 identificadores distintos, comparó todos los PGN con SQLite y reprodujo de nuevo una muestra de 1.000 partidas. Las consultas de blancas, negras, ECO y fecha usaron sus índices. La prueba no incluye integración con la interfaz de Arcana Studio. El catálogo y las descargas públicas permanecen sin cambios.

## Reproducir localmente

Con las dependencias del proyecto instaladas y unos 35 GB libres, ejecutar desde la raíz del repositorio en una carpeta de salida dedicada.

```sh
python3 -m scripts.elite_local dist/elite
python3 -m scripts.verify_elite dist/elite
```

El programa reutiliza los bloques completos que pasan las sumas del archivo torrent oficial. La transferencia usa HTTPS. Al reanudar, la lectura del PGN vuelve a empezar. La comprobación SHA-256 final y el recuento exacto son obligatorios antes de entregar los resultados. Una vez verificado el informe, se puede liberar el espacio de los bloques temporales en la subcarpeta `trabajo`. Eliminar esos bloques supone volver a descargar el origen si se repite el proceso.
