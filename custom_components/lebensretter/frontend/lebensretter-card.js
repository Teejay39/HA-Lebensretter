// Lebensretter-Karte: zeigt rot pulsierend, dass ein Einsatz läuft.
// Die Version kommt aus der Adresse, unter der die Karte geladen wurde (?v=<Version>-<Hash>). Damit erkennt sie, dass der
// Browser eine alte Version geladen hat. Der Notfallwert gilt nur, wenn die Adresse keine Version trägt; er muss zu
// FRONTEND_VERSION in const.py passen (ein Test prüft das).
const FALLBACK_VERSION = "0.5.2";
const CARD_VERSION = new URL(import.meta.url).searchParams.get("v")?.match(/^\d+\.\d+\.\d+/)?.[0] || FALLBACK_VERSION;

// Eine offene Seite (etwa ein Wandtablet) behält nach einem Update die alte Karte. Nach jeder (Wieder-)Verbindung wird
// die Version der Integration abgefragt. Ist sie neuer, zeigt jede Karte „Neu laden“. Neu geladen wird nur auf Tippen.
const cards = new Set(); // Alle Karten, auch ausgeblendete: Die nimmt Home Assistant aus der Seite, daher schwach gemerkt
let updateReady = false;
let watched = null;
let versionTimer = null;

const isNewer = (a, b) => {
  const [x, y] = [a, b].map((v) => String(v || "").split(".").map((n) => parseInt(n, 10) || 0));
  for (let i = 0; i < Math.max(x.length, y.length); i++) if ((x[i] || 0) !== (y[i] || 0)) return (x[i] || 0) > (y[i] || 0);
  return false;
};
const showUpdate = () => {
  updateReady = true;
  for (const ref of cards) {
    const card = ref.deref();
    if (card) card.showUpdate();
    else cards.delete(ref);
  }
};
// Startet Home Assistant noch, kennt es den Befehl noch nicht: dann alle 5 s noch einmal fragen, bis es klappt.
let versionAttempt = 0;
const checkVersion = async (connection) => {
  clearTimeout(versionTimer);
  const current = ++versionAttempt;
  try {
    const { version } = await connection.sendMessagePromise({ type: "lebensretter/version" });
    if (isNewer(version, CARD_VERSION)) showUpdate();
  } catch (e) {
    // Nur die neueste Anfrage fragt weiter, sonst liefen nach mehreren Verbindungen mehrere Ketten nebeneinander.
    if (current === versionAttempt) versionTimer = setTimeout(() => checkVersion(connection), 5000);
  }
};
const watchVersion = (connection) => {
  if (!connection || watched === connection) return;
  watched = connection;
  connection.addEventListener("ready", () => checkVersion(connection));
  checkVersion(connection);
};

const STYLE = `
  :host { display: block; }
  :host([hidden]) { display: none; }
  ha-card { --c: var(--success-color, #43a047); container-type: inline-size; box-sizing: border-box; padding: 16px; }
  ha-card.aktiv { --c: #C9283E; border: 2px solid var(--c); animation: puls 1.6s ease-in-out infinite;
    background: color-mix(in srgb, var(--c) 9%, var(--card-background-color, #fff)); }
  ha-card.probe { --c: var(--warning-color, #e08600); }
  .body { display: grid; grid-template-columns: minmax(0, 1fr); gap: 12px; }
  .kopf { display: flex; align-items: flex-start; gap: 12px; }
  .kopf > ha-icon { flex: none; --mdc-icon-size: 32px; color: var(--secondary-text-color); }
  .aktiv .kopf > ha-icon { color: var(--c); }
  .kopftext { flex: 1; min-width: 0; }
  .titel { font-size: 1.15rem; font-weight: 600; color: var(--primary-text-color); }
  .meta { margin-top: 2px; font-size: .85rem; color: var(--secondary-text-color); }
  .pill { flex: none; padding: 4px 12px; border-radius: 16px; font-size: .8rem; font-weight: 500; white-space: nowrap;
          color: color-mix(in srgb, var(--c) 70%, var(--primary-text-color)); background: color-mix(in srgb, var(--c) 18%, transparent); }
  .zeile { display: flex; gap: 12px; padding: 12px; border-radius: 12px; border-left: 4px solid var(--c);
           background: color-mix(in srgb, var(--primary-text-color) 5%, transparent); }
  .zeile ha-icon { flex: none; --mdc-icon-size: 22px; color: var(--secondary-text-color); }
  .zeile > div { flex: 1; min-width: 0; }
  .linie { display: flex; justify-content: space-between; gap: 12px; font-size: .9rem; color: var(--primary-text-color); }
  .dauer { color: color-mix(in srgb, var(--c) 70%, var(--primary-text-color)); font-weight: 500; font-variant-numeric: tabular-nums; }
  .sub { margin-top: 3px; font-size: .78rem; color: var(--secondary-text-color); }
  .knoepfe { display: flex; flex-wrap: wrap; gap: 8px; }
  button { flex: 1 1 auto; display: inline-flex; align-items: center; justify-content: center; gap: 6px; padding: 10px 12px;
           border: 0; border-radius: 20px; background: var(--secondary-background-color); color: var(--primary-text-color);
           font: inherit; font-size: .85rem; cursor: pointer; }
  button:hover { filter: brightness(1.08); }
  button:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; }
  button ha-icon { --mdc-icon-size: 18px; }
  .upd { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 6px 10px; padding: 8px 10px;
         margin-bottom: 12px; border-radius: 8px; font-size: .875rem; color: var(--primary-text-color);
         background: color-mix(in srgb, var(--primary-color) 18%, transparent); }
  .upd button { flex: none; min-height: 32px; padding: 4px 14px; border-radius: 16px; font-size: inherit; font-weight: 500;
                background: var(--primary-color); color: var(--text-primary-color, #fff); }
  @container (min-width: 600px) {
    .body.lauf { grid-template-columns: repeat(2, minmax(0, 1fr)); align-items: center; gap: 14px; }
    .knoepfe { grid-column: 1 / -1; }
  }
  @keyframes puls { 0%, 100% { box-shadow: 0 0 0 0 color-mix(in srgb, var(--c) 60%, transparent); }
                    50% { box-shadow: 0 0 18px 4px color-mix(in srgb, var(--c) 70%, transparent); } }
  @media (prefers-reduced-motion: reduce) { ha-card.aktiv { animation: none; } }
`;

class LebensretterCard extends HTMLElement {
  constructor() {
    super();
    cards.add(new WeakRef(this));
  }

  static getStubConfig() { return { show_buttons: true }; }

  static getConfigForm() {
    const labels = { entity: "Alarm-Sensor (leer = automatisch)", show_idle: "Auch ohne Einsatz anzeigen", show_buttons: "Buttons anzeigen (nur für die alarmierte Person)" };
    return {
      schema: [
        { name: "entity", selector: { entity: { domain: "binary_sensor", integration: "lebensretter" } } },
        { name: "show_idle", selector: { boolean: {} } },
        { name: "show_buttons", default: true, selector: { boolean: {} } },
      ],
      computeLabel: (s) => labels[s.name],
    };
  }

  setConfig(config) {
    this._config = { show_idle: false, show_buttons: true, ...config };
    this._key = null;
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    watchVersion(hass.connection);
    this._render();
  }
  set preview(value) { this._preview = value; this._key = null; this._render(); }

  // Hinweis „Neue Version verfügbar“. Dafür erscheint die Karte auch ohne Einsatz.
  showUpdate() { this._render(); }

  connectedCallback() { this._timer = setInterval(() => this._time(), 1000); }
  disconnectedCallback() { clearInterval(this._timer); }

  getCardSize() { return 2; }
  getGridOptions() { return { columns: 12, min_columns: 6, rows: "auto" }; }

  _entity() {
    if (this._config.entity) return this._config.entity;
    const found = Object.values(this._hass.entities || {}).find(
      (e) => e.platform === "lebensretter" && e.entity_id.startsWith("binary_sensor."));
    return found && found.entity_id;
  }

  _button(key) {
    const sensor = (this._hass.entities || {})[this._entity()];
    const found = Object.values(this._hass.entities || {}).find(
      (e) => e.platform === "lebensretter" && e.translation_key === key && (!sensor || e.device_id === sensor.device_id));
    return found && found.entity_id;
  }

  _render() {
    if (!this._hass || !this._config) return;
    const state = this._hass.states[this._entity()];
    const on = state && state.state === "on";
    const hide = !on && !this._config.show_idle && !this._preview && !updateReady;
    if (this.hidden !== hide) {
      this.hidden = hide;
      this.dispatchEvent(new CustomEvent("card-visibility-changed", { bubbles: true, composed: true }));
    }
    const a = (state && state.attributes) || {};
    const key = JSON.stringify([on, a.probealarm, a.vor_ort, a.unterwegs, a.name, a.seit, a.user_id, !!state, updateReady]);
    if (key === this._key) return;
    // Buttons nur für die alarmierte Person, alle anderen lesen nur mit.
    const buttons = on && this._config.show_buttons && (!a.user_id || (this._hass.user || {}).id === a.user_id);
    this._key = key;
    if (!this.shadowRoot) this.attachShadow({ mode: "open" });
    let title = "Kein Einsatz", meta = "Alles ruhig", pill = state ? "Ruhe" : "", css = "", icon = "mdi:heart-outline";
    if (!state) meta = "Lebensretter-Integration nicht gefunden";
    if (on) {
      title = a.probealarm ? "Probealarm" : "Reanimation läuft";
      css = a.probealarm ? "aktiv probe" : "aktiv";
      icon = "mdi:heart-pulse";
      pill = a.vor_ort ? "Vor Ort" : a.unterwegs ? "Unterwegs" : "Alarmiert";
      meta = a.name || "";
    }
    this._since = on && a.seit ? new Date(a.seit) : null;
    this.shadowRoot.innerHTML = `<style>${STYLE}</style>
      <ha-card class="${css}">
        ${updateReady ? `<div class="upd" role="status"><span>Neue Version verfügbar</span><button type="button" data-reload>Neu laden</button></div>` : ""}
        <div class="body ${this._since ? "lauf" : ""}">
        <div class="kopf"><ha-icon icon="${icon}"></ha-icon>
          <div class="kopftext"><div class="titel">${title}</div><div class="meta"></div></div>
          ${pill ? `<span class="pill">${pill}</span>` : ""}</div>
        ${this._since ? `<div class="zeile"><ha-icon icon="mdi:timer-outline"></ha-icon><div>
          <div class="linie"><span>Einsatz läuft seit</span><span class="dauer"></span></div>
          <div class="sub">Alarmiert um ${this._since.toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" })} Uhr</div></div></div>` : ""}
        ${buttons ? `<div class="knoepfe">
          <button data-key="dismiss"><ha-icon icon="mdi:close"></ha-icon>Nicht angenommen</button>
          <button data-key="end"><ha-icon icon="mdi:check"></ha-icon>Einsatz beenden</button></div>` : ""}
      </div></ha-card>`;
    this.shadowRoot.querySelector(".meta").textContent = meta; // Name kommt vom Nutzer, nie als HTML
    this.shadowRoot.querySelector("[data-reload]")?.addEventListener("click", () => location.reload());
    this.shadowRoot.querySelectorAll("[data-key]").forEach((b) => b.addEventListener("click", () => {
      const entity_id = this._button(b.dataset.key);
      if (entity_id) this._hass.callService("button", "press", { entity_id });
    }));
    this._time();
  }

  _time() {
    const el = this.shadowRoot && this.shadowRoot.querySelector(".dauer");
    if (!el || !this._since) return;
    const s = Math.max(0, Math.floor((Date.now() - this._since) / 1000));
    el.textContent = `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")} min`;
  }
}

// Erst anmelden, wenn die Oberfläche von Home Assistant steht: Sie ersetzt beim Start window.customElements durch ein
// eigenes Verzeichnis. War diese Datei schneller, ging die Anmeldung verloren und das Dashboard zeigte "Konfigurationsfehler".
const register = () => {
  // Ist die Karte zusätzlich von Hand eingebunden, darf sie nicht zweimal registriert werden.
  if (customElements.get("lebensretter-card")) return;
  customElements.define("lebensretter-card", LebensretterCard);
  window.customCards = window.customCards || [];
  window.customCards.push({ type: "lebensretter-card", name: "Lebensretter", description: "Pulsiert rot, solange ein Einsatz läuft" });
};
// Ohne <home-assistant> (z. B. Cast) gibt es nichts abzuwarten.
if (document.querySelector("home-assistant")) customElements.whenDefined("home-assistant").then(register);
else register();
