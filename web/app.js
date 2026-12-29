const TRANSLATIONS = {
  "es": {
    "elite_info": "Ambos jugadores tienen al menos 2400 en Lichess. Mínimo de 3 minutos estimados por jugador y 20 medias jugadas. Se excluyen bots.",
    "masters_tag": "Partidas mensuales de Lichess",
    "masters_intro": "Elige por rating o por título. Las colecciones pueden compartir partidas. La selección para estudio ya está incluida en Masters de todos los ritmos.",
    "masters_all": "Todos los ritmos",
    "masters_all_info": "Dos titulados FIDE o nacionales, sin mínimo de rating. Incluye bullet y ultrabullet con resultado y al menos una jugada legal.",
    "masters_study": "Selección para estudio",
    "masters_study_info": "Dos titulados sin mínimo de rating. Al menos 3 minutos estimados por jugador y 20 medias jugadas.",
    "masters_source": "Origen y licencia CC0",
    "api_sub": "Cada archivo JSON indica qué paquetes están disponibles, dónde descargarlos y cómo comprobar su integridad con SHA-256.",
    "api_tag": "INTEGRACIÓN",
    "api_title": "Catálogos para aplicaciones",
    "badge_doc": "🔬 Dr. en Investigación para la Educación",
    "badge_eng": "💻 Ing. en Sistemas de Información",
    "badge_fm": "FM • FIDE Master",
    "badge_ft": "FT • FIDE Trainer",
    "badge_nm": "NM • National Master",
    "badge_ped": "🎓 Mtro. en Pedagogía y Práctica Docente",
    "broadcast_credit": "Arcana selecciona partidas estándar con resultado, comprueba la línea principal y elimina comentarios y variantes. Los archivos PGN y SQLite adaptados conservan la licencia CC BY-SA 4.0 de Lichess Broadcasts.",
    "broadcast_description": "Lichess publica un archivo de retransmisiones por mes desde enero de 2020. Arcana revisa el índice a diario e incorpora cada mes cerrado y sus correcciones. La fecha del archivo puede diferir de la fecha del torneo.",
    "master_title": "Base maestra de Lichess Broadcasts",
    "master_download": "Descargar SQLite",
    "monthly_updates": "Actualizaciones mensuales",
    "monthly_help": "Si ya tienes la base, puedes incorporar solo los meses nuevos o corregidos con la herramienta de sincronización. También puedes descargar cada mes por separado.",
    "assemble_guide": "Cómo actualizar tu base SQLite ↗",
    "broadcast_manifest": "Catálogo y sumas SHA-256",
    "broadcast_month": "Mes de publicación",
    "card1_btn": "Descargar SQLite",
    "card1_desc": "Histórico de TWIC con índices para buscar por jugador, fecha y código de apertura ECO. Descomprime el archivo con Zstandard.",
    "card1_tag": "CONSULTAS",
    "card1_title": "Base SQLite",
    "card2_btn": "Descargar PGN",
    "card2_desc": "Las partidas de la colección en un solo PGN. Extrae el ZIP e importa el archivo en tu programa de ajedrez.",
    "card2_tag": "IMPORTACIÓN",
    "card2_title": "Histórico PGN",
    "card3_btn": "Descargar edición",
    "card3_desc": "Si ya tienes el histórico al día hasta la semana anterior, descarga únicamente las partidas de esta edición.",
    "card3_tag": "NOVEDADES",
    "card3_title": "Última edición",
    "card3_usage_lbl": "Formato",
    "card3_usage_val": "PGN en ZIP",
    "dl_sub": "Descarga PGN para abrir las partidas en tu programa de ajedrez o SQLite para hacer consultas por jugador, fecha y apertura. Cada colección se actualiza por separado.",
    "dl_tag": "BIBLIOTECA DE PARTIDAS",
    "dl_title": "Elige tu colección",
    "footer_for": "Diseñado para",
    "footer_license": "Biblioteca de datos · Código MIT. Cada colección conserva su licencia. Arcana UCI Engine para Mac · GPLv3.",
    "footer_sub": "Biblioteca de partidas para jugadores, entrenadores y desarrolladores.",
    "hero_btn": "Explorar colecciones ↓",
    "hero_desc": "Descarga partidas de torneo para preparar tu próximo encuentro. Estudia cómo juega tu rival, compara aperturas y analiza posiciones sin conexión.",
    "hero_status": "ARCANA CHESS DATA",
    "hero_title": "Bases de datos para <span>Arcana Chess Studio</span>",
    "manifesto_author": "Orlando Sosa (Arcana Chess Studio)",
    "manifesto_badge": "EL PROYECTO",
    "manifesto_heading": "¿Por qué nació <span>Arcana Chess Data</span>?",
    "manifesto_p1": "Preparar una partida suele empezar con otra tarea. Hay que localizar los torneos del rival, reunir archivos y comprobar qué semanas faltan. Como jugador y entrenador, quería dedicar ese tiempo al tablero.",
    "manifesto_p2": "Creamos esta biblioteca para alimentar Arcana Chess Studio y facilitar el estudio en otros programas. Separamos las fuentes para que puedas elegir qué guardar, saber de dónde viene cada partida y actualizar solo lo que te interesa.",
    "monthly": "Archivos mensuales",
    "nav_api": "Datos",
    "nav_downloads": "Colecciones",
    "nav_manifesto": "El proyecto",
    "page_meta": "Descarga los archivos mensuales de Lichess Broadcasts y consulta la colección semanal de TWIC en PGN y SQLite.",
    "page_title": "Arcana Chess Data | Catálogos de ajedrez",
    "preset_carlsen": "Magnus Carlsen con Negras (C88)",
    "preset_kasparov": "Garry Kasparov en TWIC",
    "preset_openings": "Aperturas frecuentes",
    "promo_close": "Cerrar",
    "promo_next": "Siguiente",
    "promo_of": "de",
    "promo_prev": "Anterior",
    "promo_zoom": "Ampliar captura",
    "support": "Apoyar a Mark y consultar su colección ↗",
    "term_presets_lbl": "Ejemplos",
    "term_sub": "Explora tres consultas de ejemplo sobre el esquema de TWIC. Los resultados son ilustrativos y se muestran sin consultar la base real.",
    "term_tag": "EJEMPLOS PARA DESARROLLADORES",
    "term_title": "Consultas en SQLite",
    "twic_credit": "Desde 1994, Mark Crowther reúne cada semana partidas, resultados y crónicas de torneos de todo el mundo. Para quienes preparamos una partida, su trabajo nos permite ver qué jugó ayer un rival y cómo ha cambiado su repertorio con los años. Gracias, Mark, por mantener vivo este archivo.",
    "by_mark": "Fundado y editado por Mark Crowther",
    "why_issue": "¿Por qué empezamos en la edición #920?",
    "issue_reason": "En el archivo de TWIC, la edición #920 del 25 de junio de 2012 marca el inicio de la serie de enlaces semanales en formato PGN que usamos para construir esta colección. Arcana organiza esas partidas e incluye el número de edición para que puedas volver a la fuente.",
    "older": "Ediciones #1 a #919 · 1994–2012",
    "older_detail": "Estas ediciones quedan fuera de Arcana. Si buscas las primeras partidas o la colección completa, Mark ofrece su propia base a quienes apoyan TWIC mediante una donación. En su sitio encontrarás las instrucciones y podrás leer la revista semanal.",
    "archive": "Archivo oficial por edición ↗",
    "history": "La historia de TWIC en palabras de Mark ↗",
    "terms": "Mark indica que la revista es solo para uso personal y se reserva todos los derechos. Arcana es un proyecto independiente. La autorización para redistribuir la colección de TWIC sigue pendiente.",
    "twic_intro": "Para seguir la actualidad de los torneos semana a semana. La colección empieza con la edición #920 de TWIC, publicada en junio de 2012. Puedes descargar el histórico o solo la última edición.",
    "unavailable": "No pudimos cargar el catálogo. Vuelve a intentarlo más tarde.",
    "weekly": "Archivo semanal"
  },
  "en": {
    "elite_info": "Both players are rated at least 2400 on Lichess. At least 3 estimated minutes per player and 20 plies. Bots excluded.",
    "masters_tag": "Monthly Lichess games",
    "masters_intro": "Choose by rating or title. Collections can overlap. Masters for study is already included in the all-time-controls edition.",
    "masters_all": "All time controls",
    "masters_all_info": "Two players with FIDE or national titles, with no rating minimum. Includes bullet and ultrabullet games with a result and at least one legal move.",
    "masters_study": "Study selection",
    "masters_study_info": "Two titled players with no rating minimum. At least 3 estimated minutes per player and 20 plies.",
    "masters_source": "Source and CC0 license",
    "api_sub": "Each JSON file lists available packages, download links and SHA-256 checksums for verifying file integrity.",
    "api_tag": "INTEGRATION",
    "api_title": "Catalogs for apps",
    "badge_doc": "🔬 Ph.D. in Educational Research",
    "badge_eng": "💻 Information Systems Engineer",
    "badge_fm": "FM • FIDE Master",
    "badge_ft": "FT • FIDE Trainer",
    "badge_nm": "NM • National Master",
    "badge_ped": "🎓 M.Ed. in Pedagogy & Teaching Practice",
    "broadcast_credit": "Arcana selects standard games with results, checks the main line and removes comments and variations. The adapted PGN and SQLite files retain the Lichess Broadcasts CC BY-SA 4.0 license.",
    "broadcast_description": "Lichess publishes monthly broadcast archives dating back to January 2020. Arcana checks the index daily and imports each completed month and any corrections. Tournament dates may differ from the archive month.",
    "master_title": "Lichess Broadcasts master database",
    "master_download": "Download SQLite",
    "monthly_updates": "Monthly updates",
    "monthly_help": "Already have the database? Use the sync tool to import only new or corrected months. You can also download each month separately.",
    "assemble_guide": "How to update your SQLite database ↗",
    "broadcast_manifest": "Catalog and SHA-256 checksums",
    "broadcast_month": "Publication month",
    "card1_btn": "Download SQLite",
    "card1_desc": "TWIC archive indexed by player, date and ECO opening code. Decompress with Zstandard.",
    "card1_tag": "QUERIES",
    "card1_title": "SQLite database",
    "card2_btn": "Download PGN",
    "card2_desc": "The collection in one PGN file. Unzip it and import the games into your chess software.",
    "card2_tag": "IMPORT",
    "card2_title": "PGN archive",
    "card3_btn": "Download issue",
    "card3_desc": "If your archive is current through last week, download just the games from this issue.",
    "card3_tag": "LATEST GAMES",
    "card3_title": "Latest issue",
    "card3_usage_lbl": "Format",
    "card3_usage_val": "Zipped PGN",
    "dl_sub": "Download PGN to open games in your chess software or SQLite to query players, dates and openings. Each collection updates independently.",
    "dl_tag": "GAME LIBRARY",
    "dl_title": "Choose a collection",
    "footer_for": "Engineered for",
    "footer_license": "Data library · MIT code. Each collection retains its own license. Arcana UCI Engine for Mac · GPLv3.",
    "footer_sub": "A game library for players, coaches and developers.",
    "hero_btn": "Explore collections ↓",
    "hero_desc": "Download tournament games to prepare for your next match. Study your opponent’s play, compare openings and analyze positions offline.",
    "hero_status": "ARCANA CHESS DATA",
    "hero_title": "Game databases for <span>Arcana Chess Studio</span>",
    "manifesto_author": "Orlando Sosa (Arcana Chess Studio)",
    "manifesto_badge": "ABOUT THE PROJECT",
    "manifesto_heading": "Why we built <span>Arcana Chess Data</span>",
    "manifesto_p1": "Preparing for a game often starts with tracking down your opponent’s tournaments, gathering files and checking for missing weeks. As a player and coach, I wanted to spend that time at the board.",
    "manifesto_p2": "We built this library to supply Arcana Chess Studio with games and make them easier to study in other software. Separate collections let you choose what to keep, trace each game to its source and update only what you need.",
    "monthly": "Monthly archives",
    "nav_api": "Data",
    "nav_downloads": "Collections",
    "nav_manifesto": "About",
    "page_meta": "Download monthly Lichess Broadcasts archives and explore the weekly TWIC collection in PGN and SQLite.",
    "page_title": "Arcana Chess Data | Chess game catalogs",
    "preset_carlsen": "Magnus Carlsen with Black (C88)",
    "preset_kasparov": "Garry Kasparov in TWIC",
    "preset_openings": "Common openings",
    "promo_close": "Close",
    "promo_next": "Next",
    "promo_of": "of",
    "promo_prev": "Previous",
    "promo_zoom": "Enlarge screenshot",
    "support": "Support Mark and explore his collection ↗",
    "term_presets_lbl": "Examples",
    "term_sub": "Explore three sample queries using the TWIC schema. The results are illustrative and do not query the live database.",
    "term_tag": "DEVELOPER EXAMPLES",
    "term_title": "SQLite queries",
    "twic_credit": "Since 1994, Mark Crowther has brought together games, results and reports from tournaments around the world every week. His work lets us see what an opponent played yesterday and how their repertoire has evolved over the years. Thank you, Mark, for keeping this archive alive.",
    "by_mark": "Founded and edited by Mark Crowther",
    "why_issue": "Why start with issue #920?",
    "issue_reason": "In the TWIC archive, issue #920 of June 25, 2012 marks the start of the weekly PGN links we use to build this collection. Arcana indexes the games and keeps the issue number so you can trace each game to its source.",
    "older": "Issues #1–919 · 1994–2012",
    "older_detail": "Arcana excludes these issues. If you are looking for the earliest games or the complete collection, Mark offers his own database to readers who support TWIC with a donation. Visit his site for details and the weekly magazine.",
    "archive": "Official issue archive ↗",
    "history": "The story of TWIC in Mark’s own words ↗",
    "terms": "Mark states that the magazine is for personal use only and reserves all rights. Arcana is an independent project. Permission to redistribute the TWIC collection is still pending.",
    "twic_intro": "Follow tournament play week by week. This collection starts with TWIC issue #920 from June 2012. Download the archive or just the latest issue.",
    "unavailable": "We couldn’t load the catalog. Please try again later.",
    "weekly": "Weekly archive"
  }
};

let currentLang = localStorage.getItem("arcana_lang") || (navigator.language?.startsWith("es") ? "es" : "en");

// Simulated SQLite Queries for Terminal Demo
const TERMINAL_PRESETS = {
  carlsen: {
    sql: "SELECT twic_issue, white, black, result, date, eco FROM games WHERE black = 'Carlsen, Magnus' AND eco = 'C88' LIMIT 3;",
    executionMs: "0.38 ms",
    headers: ["twic_issue", "white", "black", "result", "date", "eco"],
    rows: [
      ["1561", "Ding, Liren", "Carlsen, Magnus", "0-1", "2024.11.28", "C88"],
      ["1520", "Nepomniachtchi, Ian", "Carlsen, Magnus", "1/2-1/2", "2024.02.14", "C88"],
      ["1498", "Caruana, Fabiano", "Carlsen, Magnus", "0-1", "2023.09.05", "C88"]
    ]
  },
  kasparov: {
    sql: "SELECT twic_issue, white, black, result, date, event FROM games WHERE (white = 'Kasparov, Garry' OR black = 'Kasparov, Garry') AND white_elo > 2800 LIMIT 3;",
    executionMs: "0.52 ms",
    headers: ["twic_issue", "white", "black", "result", "date", "event"],
    rows: [
      ["261", "Kasparov, Garry", "Anand, Viswanathan", "1-0", "1999.11.12", "Wijk aan Zee SuperGM"],
      ["275", "Kramnik, Vladimir", "Kasparov, Garry", "1/2-1/2", "2000.02.18", "Linares Super Tournament"],
      ["320", "Kasparov, Garry", "Topalov, Veselin", "1-0", "2001.01.20", "Corus Chess Tournament"]
    ]
  },
  openings: {
    sql: "SELECT eco, count(*) as count FROM games GROUP BY eco ORDER BY count DESC LIMIT 5;",
    executionMs: "1.14 ms",
    headers: ["eco", "count"],
    rows: [
      ["B90", "134,812"],
      ["C88", "98,420"],
      ["E60", "84,310"],
      ["B33", "79,640"],
      ["D37", "72,190"]
    ]
  }
};

function formatNumber(num) {
  return new Intl.NumberFormat('en-US').format(num);
}

function setLanguage(lang) {
  currentLang = lang;
  localStorage.setItem("arcana_lang", lang);
  document.documentElement.lang = lang;

  const dict = TRANSLATIONS[lang] || TRANSLATIONS.es;

  // Update Page Title and Meta
  if (dict.page_title) document.title = dict.page_title;
  const metaEl = document.querySelector('meta[name="description"]');
  if (metaEl && dict.page_meta) metaEl.setAttribute("content", dict.page_meta);

  // Update all elements with data-i18n
  document.querySelectorAll("[data-i18n]").forEach(el => {
    const key = el.getAttribute("data-i18n");
    if (dict[key]) {
      el.innerHTML = dict[key];
    }
  });

  document.dispatchEvent(new Event("studio-language"));

  // Update Language Switcher Buttons
  const btnEs = document.getElementById("btn-lang-es");
  const btnEn = document.getElementById("btn-lang-en");
  if (btnEs && btnEn) {
    if (lang === "es") {
      btnEs.classList.add("active");
      btnEn.classList.remove("active");
    } else {
      btnEn.classList.add("active");
      btnEs.classList.remove("active");
    }
  }
}


async function loadManifest() {
  const response = await fetch('manifest.json', {cache: 'no-cache'});
  if (!response.ok) throw new Error('Missing TWIC catalog');
  const m = await response.json();
  for (const [id, asset] of [['db',m.master_database],['pgn',m.master_pgn],['delta',m.weekly_delta]]) {
    if (!asset.download_url.startsWith('https://github.com/orlsm87/arcana-chess-data/releases/download/')) {
      throw new Error('Unexpected download host');
    }
    document.getElementById('btn-download-'+id).href = asset.download_url;
    if (id !== 'delta') {
      document.getElementById('dl-'+id+'-size').textContent = asset.size_mb+' MiB';
      const sha = document.getElementById('sha-'+id);
      sha.title = sha.textContent = asset.sha256;
    }
  }
  function render() {
    const unit = currentLang === 'es' ? ' partidas' : ' games';
    document.getElementById('twic-tally').textContent =
      formatNumber(m.total_games) + unit + ' · #920 – #' + m.latest_issue;
    document.getElementById('dl-delta-name').textContent = 'TWIC #'+m.weekly_delta.issue;
    document.getElementById('dl-delta-games').textContent = formatNumber(m.weekly_delta.games_count)+unit;
  }
  render();
  document.addEventListener('studio-language',render);
  document.getElementById('twic-files').hidden = false;
}

function renderTerminalPreset(presetKey) {
  const preset = TERMINAL_PRESETS[presetKey];
  if (!preset) return;

  const queryEl = document.getElementById("terminal-query-text");
  const outputEl = document.getElementById("terminal-output");
  if (!queryEl || !outputEl) return;

  queryEl.textContent = preset.sql;

  let tableHtml = '<table class="sql-table"><thead><tr>';
  preset.headers.forEach(h => {
    tableHtml += `<th>${h}</th>`;
  });
  tableHtml += '</tr></thead><tbody>';

  preset.rows.forEach(r => {
    tableHtml += '<tr>';
    r.forEach(val => {
      tableHtml += `<td>${val}</td>`;
    });
    tableHtml += '</tr>';
  });
  tableHtml += '</tbody></table>';

  outputEl.innerHTML = tableHtml;
}

function setupTerminal() {
  const buttons = document.querySelectorAll(".preset-btn");
  buttons.forEach(btn => {
    btn.addEventListener("click", () => {
      buttons.forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      const key = btn.getAttribute("data-query");
      renderTerminalPreset(key);
    });
  });

  renderTerminalPreset("carlsen");
}

function setupLanguageSwitcher() {
  const btnEs = document.getElementById("btn-lang-es");
  const btnEn = document.getElementById("btn-lang-en");

  if (btnEs) {
    btnEs.addEventListener("click", () => {
      setLanguage("es");

    });
  }

  if (btnEn) {
    btnEn.addEventListener("click", () => {
      setLanguage("en");

    });
  }
}

function setupGallery() {
  const studio = document.getElementById("studio");
  const dialog = document.getElementById("studio-dialog");
  const open = studio.querySelector(".studio-open");
  const close = dialog.querySelector(".studio-close");
  const devices = studio.querySelectorAll("[data-device]");
  let device = devices[0];
  let slides = device.dataset.slides.split(",");
  let index = 0;

  function render() {
    const t = TRANSLATIONS[currentLang];
    const count = slides.length;
    const number = slides[index];
    const src = `img/studio/${currentLang}/${device.dataset.device}-${String(number).padStart(2, "0")}.webp`;
    const label = `${device.textContent} · ${index + 1} ${t.promo_of} ${count}`;
    open.setAttribute("aria-label", t.promo_zoom + " — " + label);
    close.setAttribute("aria-label", t.promo_close);
    for (const view of [studio, dialog]) {
      const image = view.querySelector("img");
      image.alt = "Arcana Chess Studio — " + label;
      image.src = src;
      view.querySelector(".gallery-controls span").textContent = label;
      view.querySelector('[data-step="-1"]').setAttribute("aria-label", t.promo_prev);
      view.querySelector('[data-step="1"]').setAttribute("aria-label", t.promo_next);
    }
  }

  function step(delta) {
    const count = slides.length;
    index = (index + delta + count) % count;
    render();
  }

  devices.forEach(button => button.addEventListener("click", () => {
    device = button;
    slides = device.dataset.slides.split(",");
    index = 0;
    devices.forEach(item => item.setAttribute("aria-pressed", item === device));
    render();
  }));

  for (const view of [studio, dialog]) {
    view.querySelectorAll("[data-step]").forEach(button => {
      button.addEventListener("click", () => step(Number(button.dataset.step)));
    });
    view.addEventListener("keydown", e => {
      if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
        e.preventDefault();
        step(e.key === "ArrowLeft" ? -1 : 1);
      }
    });
  }
  open.addEventListener("click", () => dialog.showModal());
  close.addEventListener("click", () => dialog.close());
  dialog.addEventListener("click", e => {
    if (e.target === dialog) dialog.close();
  });
  document.addEventListener("studio-language", render);
  render();
}

document.addEventListener("DOMContentLoaded", () => {
  setLanguage(currentLang);
  setupLanguageSwitcher();
  for (const [id, load] of [['twic',loadManifest],['broadcast',loadBroadcastCatalog],['masters',loadMasters]]) {
    load().catch(() => { document.getElementById(id+'-error').hidden = false; });
  }
  setupTerminal();
  setupGallery();
});

async function loadBroadcastCatalog() {
  const response = await fetch("broadcasts.json", {cache: "no-cache"});
  if (!response.ok) throw new Error("Missing catalog");
  const catalog = await response.json();
  if (catalog.source !== "lichess_broadcasts" || catalog.license !== "CC-BY-SA-4.0") throw new Error("Invalid catalog");
  loadBroadcastMaster(catalog).catch(() => {
    document.getElementById("broadcast-master").hidden = true;
  });
  const picker = document.getElementById("broadcast-month");
  const months = Object.keys(catalog.months).sort().reverse();
  if (!months.length) throw new Error("Empty catalog");
  function render() {
    const selected = picker.value || months[0];
    const date = new Intl.DateTimeFormat(currentLang, {month:"long", year:"numeric", timeZone:"UTC"});
    picker.replaceChildren(...months.map(m => new Option(date.format(new Date(m + "-01T00:00:00Z")), m)));
    picker.value = selected;
    const batch = catalog.months[selected];
    document.getElementById("broadcast-count").textContent =
      formatNumber(batch.games) + (currentLang === "es" ? " partidas" : " games");
    for (const [id, extension, title] of [["pgn",".pgn.zip","PGN ZIP"], ["db",".db.zst","SQLite ZST"]]) {
      const filename = "arcana_lichess_broadcasts_" + selected + extension;
      const asset = batch.files[filename];
      const link = document.getElementById("broadcast-" + id);
      if (!asset.download_url.startsWith("https://github.com/orlsm87/arcana-chess-data/releases/download/")) {
        throw new Error("Invalid catalog link");
      }
      link.href = asset.download_url;
      link.textContent = title + " · " + (asset.bytes / 1048576).toFixed(1) + " MiB";
    }
    document.querySelector(".broadcast-controls").hidden = false;
    const periods = currentLang === "es" ? ["mes disponible", "meses disponibles"] : ["month available", "months available"];
    const available = catalog.available_months;
    const coverage = available?.length ? available.filter(m => Object.hasOwn(catalog.months, m)).length : 0;
    const progress = available?.length
      ? (currentLang === "es" ? coverage + " de " + available.length + " meses publicados"
                             : coverage + " of " + available.length + " months published")
      : months.length + " " + periods[months.length === 1 ? 0 : 1];
    document.getElementById("broadcast-total").textContent = formatNumber(catalog.total_games) +
      (currentLang === "es" ? " partidas · " : " games · ") + progress;
  }
  render();
  picker.addEventListener("change", render);
  document.addEventListener("studio-language", render);
}


async function loadBroadcastMaster(catalog) {
  const response = await fetch("broadcast-master.json", {cache: "no-cache"});
  if (!response.ok) return;
  const snapshot = await response.json();
  const file = snapshot.files["arcana_lichess_broadcasts_master.db.zst"];
  const months = snapshot.months;
  if (snapshot.source !== catalog.source || snapshot.license !== catalog.license ||
      !months.length || !months.every(m => Object.hasOwn(catalog.months, m)) ||
      !file.download_url.startsWith("https://github.com/orlsm87/arcana-chess-data/releases/download/lichess-master-")) return;
  function render() {
    const es = currentLang === "es";
    const date = new Intl.DateTimeFormat(currentLang, {month:"short", year:"numeric", timeZone:"UTC"});
    const label = m => date.format(new Date(m + "-01T00:00:00Z"));
    const range = months.length === 1 ? label(months[0]) : label(months[0]) + " – " + label(months.at(-1));
    const total = catalog.available_months?.length;
    const coverage = total ? months.length + (es ? " de " : " of ") + total : months.length;
    document.getElementById("master-coverage").textContent = range + " · " +
      formatNumber(snapshot.games) + (es ? " partidas · " : " games · ") +
      coverage + (es ? " meses incluidos" : " months included");
    const link = document.getElementById("master-download");
    link.href = file.download_url;
    link.textContent = TRANSLATIONS[currentLang].master_download + " · " +
      (file.bytes / 1048576).toFixed(1) + " MiB (.zst)";
    document.getElementById("broadcast-master").hidden = false;
  }
  render();
  document.addEventListener("studio-language", render);
}


async function loadMasters() {
  const response = await fetch("elite.json", {cache: "no-cache"});
  if (!response.ok) throw new Error("Missing Elite catalog");
  const index = await response.json();
  if (index.source !== "lichess_elite") throw new Error("Invalid catalog");
  const legacy = !Object.keys(index.months).length;
  if (legacy) {
    const pilot = await (await fetch("masters.json", {cache: "no-cache"})).json();
    if (pilot.source !== "lichess_elite_masters") throw new Error("Invalid pilot");
    index.months[pilot.month] = pilot;
    document.getElementById("elite-index").href = "masters.json";
  }
  const months = Object.keys(index.months).sort().reverse();
  const picker = document.getElementById("elite-month");
  function render() {
    const month = picker.value || months[0];
    const entry = index.months[month];
    if (!/^\d{4}-(0[1-9]|1[012])$/.test(month) || entry.month !== month ||
        entry.license !== "CC0-1.0") throw new Error("Invalid month");
    const date = new Intl.DateTimeFormat(currentLang, {month:"long", year:"numeric", timeZone:"UTC"});
    picker.replaceChildren(...months.map(m => new Option(date.format(new Date(m + "-01T00:00:00Z")), m)));
    picker.value = month;
    const tag = (legacy ? "elite-masters-" : "elite-") + month;
    const prefix = "https://github.com/orlsm87/arcana-chess-data/releases/download/" + tag + "/";
    for (const key of legacy ? ["all","study"] : ["elite","all","study"]) {
      const panel = document.getElementById("masters-" + key);
      const edition = entry.editions[key];
      const name = key === "elite" ? "arcana_lichess_elite_" + month :
        "arcana_elite_masters_" + month + (key === "study" ? "_180s" : "");
      panel.querySelector(".tally").textContent = formatNumber(edition.included) +
        (currentLang === "es" ? " partidas" : " games");
      for (const [style,ext,label] of [["primary",".db.zst","SQLite ZST"],["secondary",".pgn.zip","PGN ZIP"]]) {
        const file = edition.files[name+ext];
        if (file.download_url !== prefix+name+ext) throw new Error("Wrong asset");
        const link = panel.querySelector(".btn-"+style);
        link.href = file.download_url;
        link.textContent = label + " · " + (file.bytes / 1048576).toFixed(1) + " MiB";
      }
      panel.hidden = false;
    }
    document.getElementById("elite-picker").hidden = false;
    document.querySelector(".masters-grid").hidden = false;
  }
  render();
  picker.addEventListener("change", render);
  document.addEventListener("studio-language", render);
}
