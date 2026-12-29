# ♟️ Arcana Chess Data

Una biblioteca de partidas para Arcana Chess Studio y otros programas de ajedrez. Nació para facilitar la preparación de rivales y el estudio de aperturas sin tener que reunir archivos de torneo uno por uno.

| Colección | Cobertura | Descargas |
|---|---|---|
| [The Week in Chess](https://orlsm87.github.io/arcana-chess-data/#twic) | Archivo desde la edición 920 y actualización semanal | Histórico SQLite o PGN y última edición |
| [Lichess Broadcasts](https://orlsm87.github.io/arcana-chess-data/#broadcasts) | Desde enero de 2020 con actualización mensual | [SQLite consolidado y actualizaciones](BROADCASTS.md#actualización) o PGN por mes |
| [Arcana Elite 2400+](https://orlsm87.github.io/arcana-chess-data/#masters) | Ambos jugadores con rating Lichess de 2400 o más | [Proceso mensual y formatos](ELITE.md) |
| [Arcana Elite Masters](https://orlsm87.github.io/arcana-chess-data/#masters) | Dos titulados sin mínimo de rating, todos los ritmos o selección de estudio | [SQLite y PGN](https://orlsm87.github.io/arcana-chess-data/#masters) |

### Arcana Chess Studio y Arcana UCI Engine

Arcana Chess Data prepara colecciones de partidas. La licencia [MIT](LICENSE) cubre el código de este proyecto. Cada colección conserva las condiciones de su fuente.

En Mac, Arcana Chess Studio 1.0 (build 25) utiliza [Arcana UCI Engine 1.1](https://github.com/orlsm87/arcana-uci-engine/tree/v1.1-build.25), un programa independiente basado en [Stockfish](https://stockfishchess.org/about/) bajo GPLv3. El código fuente del motor se puede guardar desde **Acerca de → Licencias de software** en esa compilación. El motor y la interfaz se mantienen en repositorios separados de esta biblioteca.

[Procedencia de Lichess Broadcasts, licencia y uso local](BROADCASTS.md)

Cada colección se distribuye por separado. La licencia MIT del código no otorga derechos sobre las partidas de terceros.

---

## El trabajo de Mark Crowther

Desde 1994, Mark Crowther reúne partidas, resultados y crónicas de torneos en [The Week in Chess](https://theweekinchess.com/twic). Elegimos la edición #920 del 25 de junio de 2012 porque ahí comienza la serie de enlaces PGN semanales en el [archivo por edición](https://theweekinchess.com/twic-archive-2). Las ediciones #1 a #919 quedan fuera de Arcana. Mark ofrece su propia recopilación a quienes apoyan su trabajo. Puedes [consultar las instrucciones para donar](https://theweekinchess.com/twic) y [leer la historia del proyecto en sus palabras](https://theweekinchess.com/chessnews/general/25-years-of-the-week-in-chess).

## Catálogos y sincronización v2

Cada proveedor tiene su propio archivo SQLite, origen, licencia y secuencia de lotes. Los identificadores de partida son locales a su fuente. Lichess Broadcasts se actualiza por meses. Lichess Online todavía no se importa. La automatización semanal de TWIC es independiente y su permiso de redistribución sigue pendiente.

Para consultar dos bases ya instaladas o generar una copia local opcional, desde la raíz del repositorio se puede ejecutar este código en Python.

```python
from src.database.catalog import TWIC, BROADCASTS, library, snapshot

with library("data", [TWIC, BROADCASTS]) as db:
    print(db.execute("SELECT source, count(*) FROM all_games GROUP BY source").fetchall())
    print(db.execute("SELECT * FROM all_games WHERE source=? LIMIT 5", (TWIC.key,)).fetchall())

snapshot("data", [TWIC, BROADCASTS], "data/combined.db")
```

La vista unificada solo lee las bases. La copia física conserva las fuentes en la tabla `sources` y permite filtrar `games.source`. Requiere espacio adicional, refleja el momento de la exportación y no sustituye al maestro de la app. Se conservan las coincidencias entre proveedores para mantener la procedencia. El proceso semanal no publica esta copia.

La primera actualización semanal v2 usa la edición 1662 como punto de partida. Reconstruye los paquetes posteriores desde las filas ya guardadas y descarga del proveedor solo las ediciones faltantes. Cada ZIP lleva el PGN depurado y las mismas filas en `games.json`. El manifiesto conserva `weekly_delta` por compatibilidad e incorpora la lista ordenada `deltas` con conteos y SHA-256. La aplicación v2 vuelve a comprobar los lotes sin recibo previo. Los archivos de ediciones antiguas referenciados en la lista deben conservarse.

## 🏛️ Arquitectura del Pipeline ($0/mes)

El ecosistema aprovecha al 100% las capas gratuitas de GitHub (Actions, Releases y Pages):

```
                       [ theweekinchess.com/zips/twic{N}g.zip ]
                                          │
                                          ▼ (Cron: Lunes 22:00 UTC - consulta del índice y descarga de ediciones pendientes)
                       [ GitHub Actions: twic_weekly_sync.yml ]
                                          │
                 ┌────────────────────────┴────────────────────────┐
                 ▼                                                 ▼
     [ twic_downloader.py ]                              [ fide_normalizer.py ]
     - Descarga respetuosa (rate limit)                  - Normalización FIDE (Carlsen, M. -> Magnus)
     - Cacheo local de zips                              - Limpieza y estandarización ELO
                 │                                                 │
                 └────────────────────────┬────────────────────────┘
                                          ▼
                                 [ pgn_cleaner.py ]
                                 - Validación de sintaxis PGN y tags estándar
                                 - Filtro de partidas truncadas y sin jugadas
                                 - Huella de deduplicación SHA-256
                                          │
                                          ▼
                               [ master_builder.py ]
                                 - SQLite 3 con WAL & inserción masiva
                                 - Índices: Blancas, Negras, ECO, Fecha, TWIC
                                 - Exportación Master PGN
                                 - Compresión Zstandard (.zst)
                                          │
                 ┌────────────────────────┴────────────────────────┐
                 ▼                                                 ▼
      [ GitHub Releases (CDN) ]                         [ generate_manifest.py ]
     - arcana_twic_master.db.zst                        - manifest.json con checksums SHA-256
     - arcana_twic_master.pgn.zip                       - Métricas en vivo y URLs CDN
     - twic_{issue}.zip (delta semanal)                            │
                                                                   ▼
                                                       [ GitHub Pages / Web ]
                                                       - Landing Cyberpunk (#0b0e14 / #00e5ff)
                                                       - Métricas en vivo desde manifest.json
                                                       - Atribución legal a Mark Crowther (TWIC)
                                                       - Banner Arcana Chess Studio
```

---

## 🗄️ Esquema SQLite Optimizado

```sql
CREATE TABLE IF NOT EXISTS games (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    twic_issue INTEGER NOT NULL,
    event TEXT,
    site TEXT,
    date TEXT,
    round TEXT,
    white TEXT NOT NULL,
    black TEXT NOT NULL,
    result TEXT NOT NULL,
    white_elo INTEGER,
    black_elo INTEGER,
    eco TEXT,
    pgn TEXT NOT NULL
);

-- Índices B-Tree para búsquedas en submilisegundos
CREATE INDEX IF NOT EXISTS idx_white ON games(white);
CREATE INDEX IF NOT EXISTS idx_black ON games(black);
CREATE INDEX IF NOT EXISTS idx_eco ON games(eco);
CREATE INDEX IF NOT EXISTS idx_date ON games(date);
CREATE INDEX IF NOT EXISTS idx_twic ON games(twic_issue);
```

---

## 🚀 Guía de Puesta en Marcha (Administrador)

### 1. Clonar y subir a GitHub
Crea un nuevo repositorio público en tu cuenta de GitHub (ejemplo: `arcana-chess-data`):

```bash
cd arcana-chess-data
git init
git add .
git commit -m "feat: initial Arcana Chess Data Cloud infrastructure"
git branch -M main
git remote add origin https://github.com/TU-USUARIO/arcana-chess-data.git
git push -u origin main
```

### 2. Habilitar GitHub Pages
1. En GitHub, ve a tu repositorio $\to$ **Settings** $\to$ **Pages**.
2. En **Build and deployment**, selecciona **Source: GitHub Actions**.
3. ¡Listo! Cada vez que el pipeline se ejecute los lunes, actualizará la web pública automáticamente.

### 3. Ejecución y Sincronización Automática
* **Automática:** Todos los lunes a las 22:00 UTC (cron de GitHub Actions).
* **Manual:** Puedes ir a **Actions** $\to$ **Arcana TWIC Weekly Sync & Release** $\to$ **Run workflow** para forzar la actualización en cualquier momento.

---

## 💻 Uso Local y Herramientas

### Requisitos
* Python 3.9 o superior (cero dependencias obligatorias; utiliza la biblioteca estándar).
* Opcional: `pip install -r requirements.txt` para aceleración con librería nativa `zstandard`.

### Bootstrap Histórico (Compilar base inicial)
```bash
# Ingesta desde una carpeta local con zips descargados:
python3 scripts/bootstrap_historical.py --local-dir /ruta/a/mis_zips/ --compress

# O descarga respetuosa desde la web (ejemplo: ediciones 1650 a 1662):
python3 scripts/bootstrap_historical.py --start 1650 --end 1662 --delay 1.5 --compress
```

### Verificación de Calidad e Integridad
```bash
python3 scripts/verify_integrity.py --db data/arcana_twic_master.db --manifest manifest.json
```

---

## 📡 Especificación de la API (`manifest.json`)

Los clientes de escritorio como **Arcana Chess Studio** consultan este endpoint estático con latencia ultra-baja:

```json
{
  "service": "Arcana Chess Data Cloud",
  "version": "1.0",
  "updated_at": "2026-09-14T22:30:00Z",
  "latest_issue": 1662,
  "latest_issue_date": "2026-09-14",
  "total_games": 4918250,
  "master_database": {
    "version_issue": 1662,
    "size_mb": 422.4,
    "format": "sqlite3+zstd",
    "download_url": "https://github.com/<owner>/arcana-chess-data/releases/download/v1662/arcana_twic_master.db.zst",
    "sha256": "abcdef123456..."
  },
  "master_pgn": {
    "version_issue": 1662,
    "size_mb": 512.8,
    "format": "pgn+zip",
    "download_url": "https://github.com/<owner>/arcana-chess-data/releases/download/v1662/arcana_twic_master.pgn.zip",
    "sha256": "fedcba654321..."
  },
  "weekly_delta": {
    "issue": 1662,
    "games_count": 3680,
    "download_url": "https://github.com/<owner>/arcana-chess-data/releases/download/v1662/twic_1662.zip"
  }
}
```

---

## 🤝 Reconocimiento y Atribución a TWIC

Este proyecto es una iniciativa comunitaria de código abierto. Reconocemos explícitamente y agradecemos de corazón a **Mark Crowther**, creador y editor de [The Week in Chess (TWIC)](https://theweekinchess.com), por haber dedicado más de 30 años ininterrumpidos a recopilar las partidas magistrales de todo el mundo.

Por favor, considera apoyar a Mark Crowther suscribiéndote o donando en [theweekinchess.com/twic](https://theweekinchess.com/twic).

---

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Consulta el archivo [LICENSE](LICENSE) para más detalles.
