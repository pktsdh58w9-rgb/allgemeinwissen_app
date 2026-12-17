# Schnupftabak-Katapult „Schmalzler-Schleuder“

Ein Schnupftabak-Katapult für den 3D-Drucker im klassisch-bayerischen Stil: ein Brotzeitbrettl mit weiß-blauen Rauten, Lagerböcken mit Herzerl-Ausschnitt, einer Tabakmulde im Griff und einem passenden Schnupfdoserl.

- **Bauanleitung:** `Bauanleitung_Schnupftabak_Katapult.pdf`
- **Druckdateien:** `stl/`

| Nr | Datei | Stk. |
|---|---|---|
| 1 | `01_Sockel_Brotzeitbrettl.stl` | 1 |
| 2 | `02_Wurfarm_mit_Loeffel.stl` | 1 |
| 3 | `03_Achsstift.stl` | 1 (+1 Ersatz) |
| 4 | `04_Achskappe.stl` | 1 (+1 Ersatz) |
| 5 | `05_Schnupfdoserl.stl` | 1 |
| 6 | `06_Doserl_Deckel.stl` | 1 |

Alle Teile drucken ohne Stützmaterial. Für die weiß-blauen Rauten am Sockel wechselst du das Filament zweimal: vor der ersten Schicht über Z = 8,0 mm auf Blau und vor der ersten Schicht über Z = 9,0 mm zurück auf Weiß.

## Neu erzeugen / anpassen
```bash
pip install manifold3d shapely matplotlib trimesh numpy reportlab
python3 quelle/katapult_cad.py stl          # STL-Dateien
```
Die Maße und Toleranzen stehen oben in `quelle/katapult_cad.py`. Die Bilder für das PDF erzeugen `quelle/make_images.py` (Szenen) und `quelle/render.mjs` (three.js und Playwright), das PDF selbst `quelle/make_pdf.py`.
