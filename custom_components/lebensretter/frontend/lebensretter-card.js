// Lebensretter-Karte: zeigt rot pulsierend, dass ein Einsatz läuft.
// Kommt aus der Adresse, unter der die Karte geladen wurde (?v=<Version>-<Hash>), damit erkennt die Karte, dass der
// Browser eine alte Version geladen hat. Der Notfallwert muss zu FRONTEND_VERSION in const.py passen (ein Test prüft das).
const CARD_VERSION = (() => {
  try { return new URL(import.meta.url).searchParams.get("v").split("-")[0]; } catch (e) { return "0.3.0"; }
})();

// Nach einem Update behält eine offene Seite (etwa ein Wandtablet) die alte Karte. Nach jeder (Wieder-)Verbindung
// wird die Version der Integration abgefragt. Ist sie neuer, lädt die Seite einmal neu, sobald es niemanden stört.
const RELOAD_KEY = "lebensretter-reloaded-for";
const dashboards = new Set(); // Dashboards, auf denen die Karte vorkommt (auch unsichtbar)
let watched = null;
let versionTimer = null;
let reloadTimer = null;
let lastInput = 0;
for (const ev of ["pointerdown", "keydown"]) window.addEventListener(ev, () => { lastInput = Date.now(); }, { capture: true, passive: true });

const panel = () => location.pathname.split("/")[1];
const isNewer = (a, b) => {
  const [x, y] = [a, b].map((v) => String(v || "").split(".").map((n) => parseInt(n, 10) || 0));
  for (let i = 0; i < Math.max(x.length, y.length); i++) if ((x[i] || 0) !== (y[i] || 0)) return (x[i] || 0) > (y[i] || 0);
  return false;
};
// Schon einmal für diese Version neu geladen? Ohne Speicher lieber nie, sonst droht eine Endlosschleife.
const reloadTried = (version) => {
  try { return sessionStorage.getItem(RELOAD_KEY) === version; } catch (e) { return true; }
};
// Offene Formulare anderer Karten (etwa Garage oder Task Board melden sie selbst) und offene Dialoge.
const hasOpenForm = (root) => [...root.querySelectorAll("*")].some((el) =>
  (typeof el.hasUnsavedInput === "function" && el.hasUnsavedInput()) ||
  (el.localName === "dialog" && el.open) ||
  (!!el.shadowRoot && hasOpenForm(el.shadowRoot)));
// Nicht in den Einstellungen, mitten in einer Eingabe, bei offenem Dialog oder beim Bearbeiten des Dashboards.
const reloadDisturbs = () => {
  if (!dashboards.has(panel()) || ["config", "developer-tools", "profile"].includes(panel())) return true;
  if (Date.now() - lastInput < 10000) return true;
  if (new URLSearchParams(location.search).has("edit") || (history.state && history.state.dialog)) return true;
  let el = document.activeElement;
  while (el && el.shadowRoot && el.shadowRoot.activeElement) el = el.shadowRoot.activeElement;
  if (el && (el.isContentEditable || ["INPUT", "TEXTAREA", "SELECT"].includes(el.tagName)) && el.type !== "checkbox") return true;
  return hasOpenForm(document);
};
const reloadWhenIdle = (version) => {
  clearTimeout(reloadTimer);
  if (reloadTried(version)) return;
  if (reloadDisturbs()) { reloadTimer = setTimeout(() => reloadWhenIdle(version), 3000); return; }
  try { sessionStorage.setItem(RELOAD_KEY, version); } catch (e) { return; }
  location.reload();
};
// Startet Home Assistant noch, kennt es den Befehl noch nicht: dann etwas später noch einmal fragen.
const checkVersion = async (connection, tries = 60) => {
  clearTimeout(versionTimer);
  try {
    const { version } = await connection.sendMessagePromise({ type: "lebensretter/version" });
    if (isNewer(version, CARD_VERSION)) reloadWhenIdle(version);
  } catch (e) {
    if (tries > 0) versionTimer = setTimeout(() => checkVersion(connection, tries - 1), 5000);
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
  ha-card { padding: 16px; display: flex; flex-direction: column; gap: 12px; }
  .kopf { display: flex; align-items: center; gap: 14px; }
  ha-icon { --mdc-icon-size: 36px; }
  .titel { font-size: 18px; font-weight: 600; }
  .info { font-size: 14px; opacity: .9; }
  .aktiv { background: #C9283E; color: #fff; animation: puls 1.6s ease-in-out infinite; }
  .probe { background: #B45309; }
  .knoepfe { display: flex; gap: 8px; }
  button { flex: 1; border: 1px solid rgba(255,255,255,.7); border-radius: 10px; background: transparent;
           color: inherit; font: inherit; padding: 10px; cursor: pointer; }
  @keyframes puls { 0%, 100% { filter: brightness(1); box-shadow: 0 0 0 0 rgba(201,40,62,.7); }
                    50% { filter: brightness(1.25); box-shadow: 0 0 18px 4px rgba(201,40,62,.7); } }
  @media (prefers-reduced-motion: reduce) { .aktiv { animation: none; } }
`;

class LebensretterCard extends HTMLElement {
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
    dashboards.add(panel());
    watchVersion(hass.connection);
    this._render();
  }
  set preview(value) { this._preview = value; this._key = null; this._render(); }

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
    const hide = !on && !this._config.show_idle && !this._preview;
    if (this.hidden !== hide) {
      this.hidden = hide;
      this.dispatchEvent(new CustomEvent("card-visibility-changed", { bubbles: true, composed: true }));
    }
    const a = (state && state.attributes) || {};
    const key = JSON.stringify([on, a.probealarm, a.vor_ort, a.unterwegs, a.name, a.seit, a.user_id, !!state]);
    if (key === this._key) return;
    // Buttons nur für die alarmierte Person, alle anderen lesen nur mit.
    const buttons = on && this._config.show_buttons && (!a.user_id || (this._hass.user || {}).id === a.user_id);
    this._key = key;
    if (!this.shadowRoot) this.attachShadow({ mode: "open" });
    let title = "Kein Einsatz", info = "Alles ruhig", css = "", icon = "mdi:heart-outline";
    if (!state) info = "Lebensretter-Integration nicht gefunden";
    if (on) {
      title = a.probealarm ? "Probealarm" : "Reanimation läuft";
      css = a.probealarm ? "aktiv probe" : "aktiv";
      icon = "mdi:heart-pulse";
      info = a.vor_ort ? "An der Einsatzstelle" : a.unterwegs ? "Unterwegs" : "Alarmiert";
    }
    this.shadowRoot.innerHTML = `<style>${STYLE}</style>
      <ha-card class="${css}">
        <div class="kopf"><ha-icon icon="${icon}"></ha-icon>
          <div><div class="titel">${title}</div><div class="info"></div></div></div>
        ${buttons ? `<div class="knoepfe">
          <button data-key="dismiss">Nicht angenommen</button><button data-key="end">Einsatz beenden</button></div>` : ""}
      </ha-card>`;
    this._info = on ? `${a.name ? a.name + " · " : ""}${info}` : info;
    this._since = on && a.seit ? new Date(a.seit) : null;
    this.shadowRoot.querySelectorAll("button").forEach((b) => b.addEventListener("click", () => {
      const entity_id = this._button(b.dataset.key);
      if (entity_id) this._hass.callService("button", "press", { entity_id });
    }));
    this._time();
  }

  _time() {
    const el = this.shadowRoot && this.shadowRoot.querySelector(".info");
    if (!el) return;
    let text = this._info;
    if (this._since) {
      const s = Math.max(0, Math.floor((Date.now() - this._since) / 1000));
      text += ` · seit ${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")} min`;
    }
    el.textContent = text;
  }
}

// Ist die Karte zusätzlich von Hand eingebunden, darf sie nicht zweimal registriert werden.
if (!customElements.get("lebensretter-card")) {
  customElements.define("lebensretter-card", LebensretterCard);
  window.customCards = window.customCards || [];
  window.customCards.push({ type: "lebensretter-card", name: "Lebensretter", description: "Pulsiert rot, solange ein Einsatz läuft" });
}
