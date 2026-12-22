# Mitmachen

Danke, dass du bei Lebensretter helfen willst! Fehlermeldungen, Ideen und Code sind willkommen.

**Poste niemals echte Einsatzdaten** (Orte, Zeiten, Patienten) in Issues oder Screenshots.

## Geänderte App-Texte

Die Texte, nach denen die Integration sucht, stehen in `custom_components/lebensretter/const.py`.

## Neues Release

Die Version wird **immer an allen diesen Stellen gemeinsam** erhöht:

1. `custom_components/lebensretter/manifest.json` (`version`)
2. `custom_components/lebensretter/const.py` (`FRONTEND_VERSION`)
3. `custom_components/lebensretter/frontend/lebensretter-card.js` (Notfallwert in `CARD_VERSION`)
4. neuer Abschnitt oben in `CHANGELOG.md`

Ein Test schlägt fehl, wenn die ersten drei nicht übereinstimmen.

## Tests

```bash
pip install -r requirements_test.txt
pytest
```
