# Änderungen

## 0.5.2

- **Geändert:** Offene Seiten laden nach einem Update nicht mehr von selbst neu. Die Karte zeigt stattdessen **Neue Version verfügbar** mit dem Knopf **Neu laden**, auch wenn sie ohne Einsatz sonst unsichtbar ist. Den Knopf siehst du ab dem nächsten Update: Seiten mit 0.5.1 laden noch ein letztes Mal selbst neu.
- **Behoben:** Ließ sich eine Nachricht nicht erstellen oder senden, konnte das den Ablauf des Einsatzes stören. Jetzt entfällt nur diese eine Nachricht und der Fehler steht im Protokoll.
- **Geändert:** Die Anleitung beschreibt die Installation über den Marketplace, wie HACS seit Home Assistant 2026.11 heißt, mit einem Button, der Lebensretter direkt öffnet.

## 0.5.1

- **Neu: zurück ins Menü.** Nach **OK** in einer Kategorie kommst du wieder ins Einstellungsmenü und kannst gleich die nächste öffnen, ohne den Dialog neu zu öffnen. Jede Kategorie ist sofort gespeichert. **Fertig** schließt den Dialog.

## 0.5.0

- **Geändert: neues Einstellungsmenü, in allen meinen Integrationen gleich.** Task Board, Garage, Valve Watch und Lebensretter haben jetzt denselben Aufbau. Wer eine kennt, kennt alle. Du findest es unter **Einstellungen → Geräte & Dienste → Lebensretter → Konfigurieren**.
- **Geändert:** Das Menü beginnt immer mit **Allgemein** und **Benachrichtigungen**. Danach kommen die Kategorien, die nur Lebensretter hat: **Alarm-Erkennung** und **Einsatz**. Jede Kategorie wird für sich gespeichert.
- **Geändert:** Auch die Einrichtung läuft überall nach demselben Muster: Sie fragt nur das Nötigste ab, alles andere kannst du später ändern. Alle vorhandenen Einstellungen bleiben erhalten.
- **Geändert:** Den Benachrichtigungssensor wechselst du jetzt unter **Konfigurieren → Alarm-Erkennung**, etwa nach einem Handywechsel. Der Punkt **Neu konfigurieren** entfällt.

## 0.4.1

- **Behoben:** Manchmal zeigte das Dashboard statt der Karte „Konfigurationsfehler“, bis du neu geladen hast. Die Karte wartet jetzt, bis die Oberfläche von Home Assistant bereit ist.
- **Behoben:** Wurde das Dashboard geöffnet, während Home Assistant noch startete, blieb die Karte auch danach im Konfigurationsfehler. Sie versucht es jetzt selbst weiter, bis die Integration da ist.
- **Neu:** Kam ein Alarm, während Home Assistant neu gestartet ist, wird er danach nachgeholt, wenn die Meldung höchstens 5 Minuten alt ist. Ältere und schon erledigte Meldungen lösen nichts aus.
- **Behoben:** Bist du während eines Neustarts heimgekommen, endet der Einsatz jetzt trotzdem. Bisher lief er bis zum Zeitablauf weiter.
- **Behoben:** Ein vorher angekündigter Probealarm bleibt auch über einen Neustart ein Probealarm.
- **Behoben:** Brauchte die Integration nach einem Neustart länger als fünf Minuten, bemerkte eine offene Seite ein Update nicht mehr.

## 0.4.0

- **Geändert:** Die Karte sieht jetzt aus wie die der anderen Integrationen: großer Titel, Statusschild, Einsatzdauer mit Alarmzeit und runde Knöpfe. Während eines Einsatzes pulsiert weiterhin ein roter Rahmen.
- **Neu:** Auf breiten Karten stehen Titel und Einsatzdauer nebeneinander.
- **Geändert:** Die Anleitung ist kürzer. Details stehen auf eigenen Seiten.

## 0.3.0

- **Neu:** Läuft ein Einsatz nach 15 Minuten noch, bekommst du einmal eine **Erinnerung mit Buttons**, damit du ihn nicht vergisst. Vorher kommt bewusst nichts, was beim Navigieren stört.
- **Geändert:** Einen mit **Nicht angenommen** abgelehnten Alarm zählen **Anzahl Alarme** und **Letzter Alarm** nicht mehr mit. Beide werden erst gesetzt, wenn ein Einsatz normal endet.
- **Geändert:** Angehörige lesen dann „… hat den Einsatz nicht angenommen.“
- **Neu:** Fehlt der Benachrichtigungssensor deines Handys länger als 10 Minuten oder ist er deaktiviert, warnt dich Home Assistant unter **Reparaturen**. Bisher blieb ein Alarm dann unbemerkt aus.
- **Neu:** Sensor **Letzte erkannte Meldung** (Diagnose). Damit siehst du, ob eine Meldung der App wirklich angekommen ist.
- **Neu:** Nach einem Handywechsel kannst du den Sensor über **Neu konfigurieren** tauschen, ohne alles neu einzurichten.

## 0.2.3

- **Behoben:** Die Karte liest ihre Version jetzt aus der Adresse, unter der sie geladen wurde. Damit kann sie nicht mehr wegen einer vergessenen Zahl beim automatischen Aktualisieren aus dem Takt geraten.
- **Behoben:** Ist die Karte zusätzlich von Hand als Ressource eingebunden, gibt es keinen Fehler mehr durch doppeltes Laden.
- **Geändert:** Vor dem automatischen Neuladen werden auch offene Dialoge und offene Formulare anderer Karten beachtet.

## 0.2.2

- **Behoben:** Nach einem Update musst du die Karte nicht mehr von Hand neu laden. Home Assistant merkt sich im Browser seine Startseite, und die zeigte noch auf die alte Kartendatei. Jetzt zeigt sie auf einen kleinen Lader, der nie zwischengespeichert wird und immer die aktuelle Karte holt. Offene Dashboards, etwa auf einem Wandtablet, laden sich selbst neu, sobald Home Assistant wieder da ist, aber nicht mitten in einer Eingabe, bei offenem Dialog oder beim Bearbeiten. (Beim Update auf diese Version kann noch ein letztes Neuladen nötig sein.)

## 0.2.1

- **Geändert:** Die Buttons der Karte sieht nur noch die alarmierte Person. Alle anderen lesen nur mit.

## 0.2.0

- **Neu:** **Benachrichtigung mit Buttons** für die alarmierte Person: *Nicht angenommen*, *Einsatz beenden* und *App öffnen*. Die Buttons wirken nur in Home Assistant, nicht in der Lebensretter-App.
- **Neu:** **Dashboard-Karte**, die rot pulsiert, solange ein Einsatz läuft.
- **Neu:** Taste **Nicht angenommen**: kein Logbucheintrag, keine Heimkehr-Nachricht. Informierte Angehörige bekommen Entwarnung.

## 0.1.1

- **Neu:** Beispielbilder in der README.
- **Geändert:** Das Feld **App-Paketname** erklärt jetzt in der Einrichtung, wofür es da ist.

## 0.1.0

- **Neu:** Erste Version von Lebensretter (inoffiziell). Die Integration liest die Benachrichtigungen der App Region der Lebensretter über die Home Assistant Companion App (Android).
- **Neu:** Binärsensor **Alarm**, Sensor **Status** (Ruhe, alarmiert, vor Ort) und das Ereignis **Einsatz** für Automationen. News und andere Meldungen der App lösen nichts aus.
- **Neu:** Der Einsatz endet, wenn du nach Hause kommst, nach einer einstellbaren Zeit oder per Taste.
- **Neu:** Nachrichten an Angehörige bei Heimkehr und auf Wunsch beim Alarm.
- **Neu:** **Einsatzlogbuch** in einem Kalender, nur mit Zeiten. Dazu die Sensoren **Letzter Alarm** und **Anzahl Alarme**.
- **Neu:** **Probealarme** ankündigen oder ohne die App auslösen. Sie werden nicht gezählt und nicht protokolliert.
- **Neu:** Einrichtung komplett über die Oberfläche, deutsch und englisch.
- **Neu:** Icon und Logos.
