// Lebensretter-Karte: zeigt rot pulsierend, dass ein Einsatz läuft.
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

  set hass(hass) { this._hass = hass; this._render(); }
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

customElements.define("lebensretter-card", LebensretterCard);
window.customCards = window.customCards || [];
window.customCards.push({ type: "lebensretter-card", name: "Lebensretter", description: "Pulsiert rot, solange ein Einsatz läuft" });
