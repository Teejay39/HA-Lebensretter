# Lebensretter

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="custom_components/lebensretter/brand/dark_logo.png">
  <img alt="Lebensretter" src="custom_components/lebensretter/brand/logo.png">
</picture>

Macht aus den Benachrichtigungen der Ersthelfer-App **Region der Lebensretter** Entitäten, Ereignisse und eine Dashboard-Karte.
Wirst du zu einer Reanimation alarmiert, kann dein Zuhause reagieren: Musik pausieren, Licht einschalten, die Familie informieren und ein Logbuch führen.

<p align="center">
  <img src="docs/images/karte-dunkel.gif" alt="Die rot blinkende Lebensretter-Karte, dunkel" width="360">
  <img src="docs/images/karte.gif" alt="Die rot blinkende Lebensretter-Karte, hell" width="360">
</p>

<sub>Alle Bilder zeigen erfundene Beispieldaten.</sub>

> [!IMPORTANT]
> Dies ist ein **inoffizielles** Projekt. Es stammt nicht vom Region der Lebensretter e.V., wird von ihm nicht unterstützt und spricht nicht mit dessen Servern.
> Es **ersetzt niemals den Alarm der App**, sondern steuert nur dein Zuhause. Lass die App so eingerichtet, wie der Verein es beschreibt.

## Funktionen

- **Alarm, Status und Einsatz-Ereignis** als Auslöser für Automationen. Nur echte Alarme zählen, News der App werden ignoriert
- **Erkennt deine Heimkehr** und beendet dann den Einsatz
- **Benachrichtigung mit Buttons** auf deinem Handy und eine **Erinnerung** nach 15 Minuten
- **Dashboard-Karte**, die rot pulsiert, solange ein Einsatz läuft
- **Nachrichten an Angehörige** und **Einsatzlogbuch** im Kalender, ohne Ort und Patientendaten
- **Probealarme** zählen nicht, **Anzahl** und **letzter Alarm** werden gemerkt
- **Warnung unter Reparaturen**, wenn der Benachrichtigungssensor fehlt
- Komplett über die Oberfläche einzurichten, alles ist optional

## Installation

Du brauchst ein **Android**-Handy mit der Home Assistant Companion App (iOS bietet keine Benachrichtigungssensoren).

### Marketplace

So heißt HACS seit Home Assistant 2026.11. Lebensretter steht dort nicht in der Liste, du fügst es als **benutzerdefiniertes Repository** hinzu:

1. Auf den Button klicken und bestätigen, dass du das Repository hinzufügen möchtest
2. **Installieren** wählen
3. Home Assistant neu starten

[![Öffne dein Home Assistant und zeige das Repository im Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=Teejay39&repository=HA-Lebensretter&category=integration)

Ohne den Button: im Marketplace **Über Link hinzufügen** wählen und `https://github.com/Teejay39/HA-Lebensretter` eingeben.
Vor Home Assistant 2026.11: HACS → drei Punkte (oben rechts) → **Benutzerdefinierte Repositories**, dieselbe Adresse, Kategorie **Integration**.

### Manuell

1. `custom_components/lebensretter` nach `/config/custom_components/lebensretter` kopieren
2. Home Assistant neu starten

## Einrichtung

1. In der Companion App: **Einstellungen → Companion App → Sensoren verwalten → Letzte Benachrichtigung**. Aktivieren und die Zulassungsliste auf die Lebensretter-App setzen.
2. **Einstellungen → Geräte & Dienste → Integration hinzufügen → Lebensretter**
3. Den Benachrichtigungssensor wählen. Alles Weitere ist optional und steht unter [Einstellungen](#einstellungen).
4. Dashboard bearbeiten → **Karte hinzufügen → Lebensretter**

Die Karte lädt sich selbst, du musst keine Dashboard-Ressource eintragen. Nach einem Update zeigt sie auf offenen Seiten (etwa einem Wandtablet) **Neue Version verfügbar** mit dem Knopf **Neu laden**, auch wenn sie ohne Einsatz sonst unsichtbar ist. Einmal tippen lädt die Seite neu und aktualisiert alle Karten.

## Design

Zum Vergrößern anklicken. Die Karte folgt dem hellen oder dunklen Design deines Home Assistant.

### Einsatz

Roter, pulsierender Rahmen mit Status, Einsatzdauer und Alarmzeit.

<p align="center">
  <a href="https://github.com/Teejay39/HA-Lebensretter/blob/main/docs/images/karte-dunkel.png"><img src="docs/images/karte-dunkel.png" alt="Die Karte bei einem Einsatz, dunkel" width="300"></a>
  <a href="https://github.com/Teejay39/HA-Lebensretter/blob/main/docs/images/karte-hell.png"><img src="docs/images/karte-hell.png" alt="Die Karte bei einem Einsatz, hell" width="300"></a>
</p>

### Für Angehörige

Alle außer der alarmierten Person sehen dieselbe Karte ohne Buttons und können nichts drücken. Das passiert von selbst, sobald in den Einstellungen deine `person` gewählt ist und sie mit deinem Benutzer verknüpft ist.

<p align="center">
  <a href="https://github.com/Teejay39/HA-Lebensretter/blob/main/docs/images/karte-angehoerige-dunkel.png"><img src="docs/images/karte-angehoerige-dunkel.png" alt="Die Karte für Angehörige, ohne Buttons, dunkel" width="300"></a>
  <a href="https://github.com/Teejay39/HA-Lebensretter/blob/main/docs/images/karte-angehoerige.png"><img src="docs/images/karte-angehoerige.png" alt="Die Karte für Angehörige, ohne Buttons, hell" width="300"></a>
</p>

### Probealarm

Dieselbe Karte in Orange, damit man einen Test sofort erkennt.

<p align="center">
  <a href="https://github.com/Teejay39/HA-Lebensretter/blob/main/docs/images/karte-probealarm-dunkel.png"><img src="docs/images/karte-probealarm-dunkel.png" alt="Die Karte bei einem Probealarm, dunkel" width="300"></a>
  <a href="https://github.com/Teejay39/HA-Lebensretter/blob/main/docs/images/karte-probealarm.png"><img src="docs/images/karte-probealarm.png" alt="Die Karte bei einem Probealarm, hell" width="300"></a>
</p>

### Ruhe

Nur sichtbar, wenn `show_idle` eingeschaltet ist.

<p align="center">
  <a href="https://github.com/Teejay39/HA-Lebensretter/blob/main/docs/images/karte-ruhe-dunkel.png"><img src="docs/images/karte-ruhe-dunkel.png" alt="Die Karte ohne Einsatz, dunkel" width="300"></a>
  <a href="https://github.com/Teejay39/HA-Lebensretter/blob/main/docs/images/karte-ruhe.png"><img src="docs/images/karte-ruhe.png" alt="Die Karte ohne Einsatz, hell" width="300"></a>
</p>

## Kartenoptionen

| Option | Standard | Bedeutung |
| --- | --- | --- |
| `entity` | automatisch | Alarm-Sensor |
| `show_idle` | `false` | Auch ohne Einsatz anzeigen |
| `show_buttons` | `true` | Buttons für die alarmierte Person |

## Einstellungen

**Einstellungen → Geräte & Dienste → Lebensretter → Konfigurieren** öffnet ein Menü mit vier Kategorien. **OK** speichert eine Kategorie und bringt dich zurück ins Menü, **Fertig** schließt es.

### Allgemein

| Einstellung | Standard | Bedeutung |
| --- | --- | --- |
| Person (für Heimkehr-Erkennung) | keine | Erkennt, wann du wieder zu Hause bist |
| Name in Nachrichten | Name der Person | Zum Beispiel dein Vorname |

### Benachrichtigungen

| Einstellung | Standard | Bedeutung |
| --- | --- | --- |
| Mein Handy (Benachrichtigung mit Buttons) | keines | Leise Benachrichtigung an dich beim Alarm |
| Angehörige benachrichtigen | keine | Handys deiner Angehörigen (`notify.mobile_app_*`), mehrere möglich |
| Nachricht beim Alarm | aus | Informiert sie, wenn du alarmiert wirst |
| Nachricht bei Heimkehr | an | Informiert sie, wenn du zurück bist |

### Alarm-Erkennung

| Einstellung | Standard | Bedeutung |
| --- | --- | --- |
| Benachrichtigungssensor | aus der Einrichtung | Sensor „Letzte Benachrichtigung“ deines Handys, zum Beispiel nach einem Handywechsel ändern |
| App-Paketname (optional) | leer | Kann leer bleiben. Sonst zählen nur Benachrichtigungen der Android-App mit dieser internen Kennung |

### Einsatz

| Einstellung | Standard | Bedeutung |
| --- | --- | --- |
| Einsatz endet automatisch nach | 60 min | Bist du dann noch unterwegs, spätestens nach 4 Stunden |
| Kalender für das Einsatzlogbuch | keiner | Ein Eintrag pro echtem Alarm |

## Mehr

- [Benutzung](https://github.com/Teejay39/HA-Lebensretter/blob/main/docs/nutzung.md): Buttons, Erinnerung, Einsatzende, Nachrichten, Logbuch
- [Karte](https://github.com/Teejay39/HA-Lebensretter/blob/main/docs/karte.md): YAML, Sichtbarkeit, breite Darstellung
- [Entitäten, Ereignisse und Automationen](https://github.com/Teejay39/HA-Lebensretter/blob/main/docs/referenz.md)
- [Fehlersuche](https://github.com/Teejay39/HA-Lebensretter/blob/main/docs/fehlersuche.md)

## Mitmachen

Siehe [CONTRIBUTING](https://github.com/Teejay39/HA-Lebensretter/blob/main/CONTRIBUTING.md). Ideen und Fehlermeldungen sind willkommen.

## Lizenz

[MIT](https://github.com/Teejay39/HA-Lebensretter/blob/main/LICENSE)

---

*Diese Integration wurde mit Hilfe von [Claude](https://claude.ai) von Anthropic gebaut.*
