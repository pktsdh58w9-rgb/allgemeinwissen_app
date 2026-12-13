# Kalorien- & Nährwert-Tracking mit Claude

- `goals.json`: Tagesziele (kcal, Protein, Kohlenhydrate, Fett, Ballaststoffe, Zucker)
- `days/YYYY-MM-DD.json`: Mahlzeiten und Summen pro Tag (Claude pflegt das)
- `track.py`: Hilfsskript zum Eintragen (`add`, `remove`, `show`)
- `widget/KalorienWidget.js`: Widget-Skript für die iOS-App **Scriptable**

## Widget einrichten (iPhone)
1. Die App **Scriptable** (kostenlos) aus dem App Store laden.
2. In Scriptable auf **+** tippen, den Inhalt von `widget/KalorienWidget.js` einfügen, Skript „Kalorien“ nennen.
   Einmal ▶︎ antippen, um die Vorschau zu sehen.
3. Homescreen lange drücken → **+** → Scriptable → Größe wählen (klein / mittel / groß) → Widget hinzufügen.
4. Widget lange drücken → **Widget bearbeiten** → Script: „Kalorien“, *When Interacting*: **Open URL**
   (die URL ist im Skript hinterlegt und führt zurück in den Claude-Chat).

Das Widget aktualisiert sich etwa alle 15 Minuten (iOS entscheidet den genauen Zeitpunkt).
