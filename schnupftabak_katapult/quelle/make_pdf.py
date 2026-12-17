"""Erzeugt die Bauanleitung als PDF (reportlab)."""
import sys, os, json
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Image,
                                Table, TableStyle, PageBreak, KeepTogether)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from PIL import Image as PILImage

IMG, OUT = sys.argv[1], sys.argv[2]
F = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("Serif", F + "DejaVuSerif.ttf"))
pdfmetrics.registerFont(TTFont("Serif-B", F + "DejaVuSerif-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Sans", F + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("Sans-B", F + "DejaVuSans-Bold.ttf"))
from reportlab.pdfbase.pdfmetrics import registerFontFamily
registerFontFamily("Sans", normal="Sans", bold="Sans-B", italic="Sans", boldItalic="Sans-B")

BLAU = colors.HexColor("#0a6fc2"); DUNKEL = colors.HexColor("#123a5e")
CREME = colors.HexColor("#f7f3ea"); HOLZ = colors.HexColor("#8a5a2b")
W, H = A4
winkel = json.load(open(os.path.join(IMG, "winkel.json")))

def rauten_band(c, y, h, cols=None):
    """weiß-blaues Rautenband über die ganze Breite."""
    n = 26; w = W / n
    c.saveState()
    c.setFillColor(colors.white); c.rect(0, y, W, h, stroke=0, fill=1)
    p = c.beginPath()
    for i in range(-1, n + 2):
        for row in range(2):
            x0 = i * w + (w / 2 if row else 0); yy = y + row * h / 2
            p.moveTo(x0, yy + h / 4); p.lineTo(x0 + w / 2, yy); p.lineTo(x0 + w, yy + h / 4)
            p.lineTo(x0 + w / 2, yy + h / 2); p.close()
    c.clipPath(c.beginPath() if False else _rect_path(c, 0, y, W, h), stroke=0, fill=0)
    c.setFillColor(BLAU); c.drawPath(p, stroke=0, fill=1)
    c.restoreState()

def _rect_path(c, x, y, w, h):
    p = c.beginPath(); p.rect(x, y, w, h); return p

def on_page(c, doc):
    rauten_band(c, H - 14 * mm, 14 * mm)
    rauten_band(c, 0, 7 * mm)
    c.setFillColor(DUNKEL); c.setFont("Sans", 8)
    c.drawString(18 * mm, 10 * mm, "Schnupftabak-Katapult „Schmalzler-Schleuder“ · Bauanleitung")
    c.drawRightString(W - 18 * mm, 10 * mm, f"Seitn {doc.page}")

def on_title(c, doc):
    c.setFillColor(CREME); c.rect(0, 0, W, H, stroke=0, fill=1)
    rauten_band(c, H - 30 * mm, 30 * mm)
    rauten_band(c, 0, 18 * mm)

ss = {
 "title": ParagraphStyle("t", fontName="Serif-B", fontSize=34, leading=40, textColor=DUNKEL, alignment=TA_CENTER),
 "sub": ParagraphStyle("s", fontName="Serif", fontSize=15, leading=20, textColor=BLAU, alignment=TA_CENTER),
 "h1": ParagraphStyle("h1", fontName="Serif-B", fontSize=20, leading=25, textColor=DUNKEL, spaceBefore=4, spaceAfter=6),
 "h2": ParagraphStyle("h2", fontName="Serif-B", fontSize=13.5, leading=17, textColor=BLAU, spaceBefore=8, spaceAfter=3),
 "p": ParagraphStyle("p", fontName="Sans", fontSize=9.6, leading=13.6, spaceAfter=4),
 "small": ParagraphStyle("sm", fontName="Sans", fontSize=8.3, leading=11, textColor=colors.HexColor("#444444")),
 "cap": ParagraphStyle("cap", fontName="Sans", fontSize=8.3, leading=11, textColor=colors.HexColor("#555555"), alignment=TA_CENTER),
 "cell": ParagraphStyle("c", fontName="Sans", fontSize=8.6, leading=11),
 "cellb": ParagraphStyle("cb", fontName="Sans-B", fontSize=8.6, leading=11, textColor=colors.white),
 "step": ParagraphStyle("st", fontName="Serif-B", fontSize=26, leading=28, textColor=colors.white, alignment=TA_CENTER),
 "center": ParagraphStyle("ce", fontName="Sans", fontSize=10, leading=14, alignment=TA_CENTER),
}
P = lambda t, s="p": Paragraph(t, ss[s])

def img(name, width_mm, max_h_mm=None):
    path = os.path.join(IMG, name); iw, ih = PILImage.open(path).size
    w = width_mm * mm; h = w * ih / iw
    if max_h_mm and h > max_h_mm * mm:
        h = max_h_mm * mm; w = h * iw / ih
    return Image(path, w, h)

def box(content, bg=CREME, border=BLAU, width=None):
    t = Table([[content]], colWidths=[width or (W - 36 * mm)])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), bg), ("BOX", (0, 0), (-1, -1), 1.2, border),
                           ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                           ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return t

def table(rows, widths, head=True):
    data = [[P(c, "cellb") for c in rows[0]]] + [[P(c, "cell") for c in r] for r in rows[1:]]
    t = Table(data, colWidths=[w * mm for w in widths], repeatRows=1)
    st = [("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#b9c7d6")), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
          ("BACKGROUND", (0, 0), (-1, 0), BLAU), ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    for i in range(1, len(data)):
        if i % 2 == 0: st.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#eef4fa")))
    t.setStyle(TableStyle(st)); return t

def step(n, title, text, image, img_w=95):
    num = Table([[P(str(n), "step")]], colWidths=[14 * mm], rowHeights=[14 * mm])
    num.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), BLAU), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    left = [Table([[num, P(title, "h2")]], colWidths=[17 * mm, 58 * mm],
                  style=[("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 0)])]
    left += [P(t) for t in text]
    right = img(image, img_w, 50) if image else ""
    t = Table([[left, right]], colWidths=[77 * mm, 97 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LINEBELOW", (0, 0), (-1, -1), 0.6, colors.HexColor("#b9c7d6")),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 6)]))
    return KeepTogether(t)

def use_steps():
    items = [("1", "Laden", "A kleine Prise (Messerspitze!) aus dem Doserl oder der Tabakmulde in den Löffel geben. Lieber z’ wenig als z’ vui."),
             ("2", "Zielen", "Katapult auf an festen Tisch stellen, Löffel-Seite zu dir. Mit der Nase ca. <b>10–15 cm über den Löffel</b> gehen – a bisserl Richtung Achse versetzt, denn der Tabak fliegt leicht schräg nach oben."),
             ("3", "Auslösen", "Mit der flachen Faust oder zwei Fingern <b>kurz und kräftig aufs Herzerl</b> schlagen. Je fester, desto höher. Anfänger probieren’s erst sanft. Dann: „<b>Gsundheit!</b>“")]
    cells = []
    for n, t, txt in items:
        num = Table([[P(n, "step")]], colWidths=[12 * mm], rowHeights=[12 * mm],
                    style=[("BACKGROUND", (0, 0), (-1, -1), BLAU), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")])
        head = Table([[num, P(t, "h2")]], colWidths=[15 * mm, 38 * mm],
                     style=[("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 0)])
        cells.append([head, P(txt)])
    return Table([cells], colWidths=[58 * mm] * 3, style=[("VALIGN", (0, 0), (-1, -1), "TOP"),
                 ("LINEAFTER", (0, 0), (1, 0), 0.6, colors.HexColor("#b9c7d6"))])

story = []
# ------------------------------------------------------------------ Titel
story += [Spacer(1, 24 * mm), P("Schnupftabak-Katapult", "title"), Spacer(1, 3 * mm),
          P("„Schmalzler-Schleuder“ im klassisch-boarischen Stil", "sub"), Spacer(1, 2 * mm),
          P("Bauanleitung für den 3D-Drucker · 6 Druckteile · ganz ohne Stützmaterial", "center"),
          Spacer(1, 8 * mm), img("gesamt.png", 170), Spacer(1, 8 * mm),
          box(P("<b>Griaß di!</b> Mit dera Schleuder kimmt die Prise ganz von alloa in d’ Nasn: Schmalzler "
                "in den Löffel, mit der Faust aufs Herzerl hauen – und schon fliagt da Schnupftabak "
                "nauf. Gebaut is’ des Ganze wie a echts <b>Brotzeitbrettl</b> mit <b>weiß-blauen Rauten</b>, "
                "<b>Herzerl-Ausschnitten</b> wie bei de oidn Bauernstühl’ und am Griff a "
                "<b>Tabakmulde</b> für die nächste Prise. Dazua gibt’s a passends <b>Schnupfdoserl</b>.")),
          PageBreak()]

# ------------------------------------------------------------------ Stückliste
story += [P("1 · Was ma braucht – Stückliste", "h1"),
          table([["Nr.", "STL-Datei", "Stk.", "Maße (L×B×H)", "Farbe (Vorschlag)", "Lage beim Druck"],
                 ["1", "01_Sockel_Brotzeitbrettl.stl", "1", "155 × 56 × 38 mm", "weiß + blau (Farbwechsel)", "flach, Unterseite aufs Bett"],
                 ["2", "02_Wurfarm_mit_Loeffel.stl", "1", "120 × 30 × 13 mm", "holzfarben / braun", "flach, Löffelmulde nach oben"],
                 ["3", "03_Achsstift.stl", "1 (+1 Ersatz)", "Ø 10 × 34 mm", "beliebig, gern grau", "stehend, Kopf aufs Bett"],
                 ["4", "04_Achskappe.stl", "1 (+1 Ersatz)", "Ø 10 × 5 mm", "wie Achsstift", "flache Seite aufs Bett"],
                 ["5", "05_Schnupfdoserl.stl", "1", "Ø 44 × 22 mm", "blau", "Boden aufs Bett"],
                 ["6", "06_Doserl_Deckel.stl", "1", "Ø 44 × 8 mm", "weiß", "Herzerl-Seite aufs Bett, Zapfen nach oben"]],
                [9, 52, 16, 29, 33, 35]),
          Spacer(1, 3 * mm),
          P("<b>Zusätzlich (optional):</b> 4 kleine Filz- oder Gummifüße (Ø ≈ 10 mm) gegen Verrutschen · "
            "a Tropfen Sekundenkleber für die Achskappe · <i>Alternativ zum Druck-Achsstift:</i> "
            "Schraube <b>M5 × 35</b> mit Stoppmutter (passt in die Bohrungen)."),
          P("<b>Werkzeug:</b> Cutter oder Entgratwerkzeug, evtl. Bohrer Ø 5,2 / 5,7 mm zum Nacharbeiten, Schleifpapier (K240)."),

          P("2 · Druckeinstellungen", "h1"),
          table([["Einstellung", "Empfehlung", "Warum"],
                 ["Material", "PLA oder PETG", "PETG verzeiht die Schläge aufs Herzerl a bisserl besser"],
                 ["Schichthöhe", "0,2 mm (Wurfarm/Doserl auch 0,16 mm)", "Rauten-Relief = 1,0 mm → genau 5 Schichten"],
                 ["Wände / Perimeter", "3–4", "Lagerböcke und Achsstift brauchen Festigkeit"],
                 ["Füllung", "20–25 % (Achsstift + Kappe: 100 %)", "Stift wird auf Biegung belastet"],
                 ["Stützmaterial", "<b>keins</b>", "Alle Bohrungen sind tropfenförmig („Teardrop“) und drucken frei"],
                 ["Haftung", "Brim 3–5 mm nur beim Achsstift", "schlanker, hoher Stift"],
                 ["Materialbedarf", "ca. 75 g insgesamt (Schätzung)", "massives Volumen aller Teile ≈ 100 cm³"]],
                [38, 62, 74]),
          Spacer(1, 2 * mm),
          box([P("<b>Weiß-blaue Rauten mit nur einer Düse – zwei Farbwechsel:</b>", "p"),
               P("Sockel in <b>weiß</b> starten. Im Slicer einen Filamentwechsel / Pause (M600) setzen "
                 "<b>vor der ersten Schicht über Z = 8,0 mm</b> (bei 0,2 mm: Schicht 41, im Slicer als „8,2 mm“ angezeigt) → <b>blau</b> einlegen. "
                 "Zweiten Wechsel <b>vor der ersten Schicht über Z = 9,0 mm</b> (Schicht 46, „9,2 mm“) → wieder <b>weiß</b>. "
                 "So werden Rauten und Zierrahmen blau, die Lagerböcke bleiben weiß bis auf an schmalen blauen „Sockelstreifen“. "
                 "Wer an Mehrfarb-Drucker hat, kann die Rauten natürlich direkt zuweisen.", "p")]),
          PageBreak()]

# ------------------------------------------------------------------ Einzelteile
def part_cell(name, title, txt, wmm):
    return [img(name, wmm, 55), P(f"<b>{title}</b>", "cap"), P(txt, "cap")]
story += [P("3 · De Teile im Überblick", "h1"),
          Table([[part_cell("teil1.png", "① Sockel „Brotzeitbrettl“",
                            "Rautenfeld, zwei Lagerböcke mit Herzerl, Tabakmulde im Griff, Schriftzüge „Griaß di!“ und „A Prise gfällig?“", 82),
                  part_cell("teil2.png", "② Wurfarm",
                            "Schnupflöffel (Mulde 4,5 mm tief), Achsnabe, Herz-Schlagplatte, Gravur „Gsundheit!“", 82)]],
                colWidths=[87 * mm, 87 * mm], style=[("VALIGN", (0, 0), (-1, -1), "BOTTOM")]),
          Spacer(1, 4 * mm),
          Table([[part_cell("teil34.png", "③ Achsstift + ④ Achskappe", "Ø 5 mm Stift, Kappe mit Presssitz (Ø 4,85 mm)", 40),
                  part_cell("teil56.png", "⑤ Schnupfdoserl + ⑥ Deckel", "Steckdeckel mit Herzerl-Gravur und federndem Zapfen", 80)]],
                colWidths=[70 * mm, 104 * mm], style=[("VALIGN", (0, 0), (-1, -1), "BOTTOM")]),
          Spacer(1, 5 * mm),
          P("Nach dem Druck", "h2"),
          P("• Bohrungen kontrollieren: Der Achsstift soll sich in den <b>Lagerböcken</b> (Ø 5,2 mm) "
            "stramm, im <b>Wurfarm</b> (Ø 5,7 mm) aber ganz leicht drehen. Notfalls mit Bohrer von Hand aufreiben."),
          P("• Die kleine Spitze oben in den Tropfenbohrungen ist gewollt – die stört nicht."),
          P("• Löffelmulde und Tabakmulde mit feinem Schleifpapier glätten, dann bleibt der Schmalzler nicht hängen."),
          P("• Kanten der Herz-Schlagplatte leicht brechen – die haust du ja mit der Faust."),
          PageBreak()]

# ------------------------------------------------------------------ Zusammenbau
story += [P("4 · Zammbau", "h1"),
          P("Dauer: ca. 5 Minuten. Es braucht keinen Kleber (höchstens für die Achskappe)."),
          step(1, "Teile vorbereiten",
               ["Alle Teile entgraten, Brim vom Achsstift entfernen.",
                "Probieren, ob der Stift durch beide Lagerböcke geht – bei Bedarf nacharbeiten.",
                "Optional: Filzfüße unter den Sockel kleben."], "teil1.png", 80),
          step(2, "Wurfarm einsetzen",
               ["Den Wurfarm von oben zwischen die zwei Lagerböcke setzen.",
                "<b>Löffel zeigt zur Brettl-Seite ohne Griff</b>, das Herzerl zum Griff hin.",
                "Die Gravur „Gsundheit!“ ist oben."], "schritt2.png"),
          step(3, "Achse durchstecken & sichern",
               ["Achsstift von vorn („Griaß di!“-Seite) durch Lagerbock, Wurfarm und zweiten Lagerbock schieben.",
                "Achskappe hinten auf das Stiftende drücken, bis sie am Lagerbock anliegt. Sitzt sie zu locker: a Tropfen Sekundenkleber – "
                "aber <b>nur in die Kappe</b>, nie an den Arm!"], "schritt3.png"),
          step(4, "Funktionsprobe",
               [f"Der Arm muss frei pendeln. In Ruhe liegt der Löffel auf den Rauten auf (≈ {winkel['rest']:.0f}° Neigung).",
                f"Drückst du aufs Herzerl, schwenkt der Löffel bis ≈ {abs(winkel['strike']):.0f}° nach oben – "
                "dann schlägt das Herzerl aufs Brettl und der Arm stoppt schlagartig. "
                "Genau dieser Anschlag schleudert den Tabak heraus."], "schritt4.png"),
          PageBreak()]

# ------------------------------------------------------------------ Gebrauch
story += [P("5 · So wird g’schnupft – Gebrauchsanweisung", "h1"),
          Table([[[img("ruhe.png", 82), P("Ruhestellung: Löffel unten, Herzerl oben", "cap")],
                  [img("schuss.png", 82), P("Nach dem Schlag: Herzerl am Brettl, Löffel oben – d’ Prise fliagt", "cap")]]],
                colWidths=[87 * mm, 87 * mm]),
          Spacer(1, 3 * mm),
          use_steps(),
          Spacer(1, 3 * mm),
          P("Tipps & Fehlerbehebung", "h2"),
          table([["Problem", "Lösung"],
                 ["Tabak fliegt nicht hoch genug", "Fester schlagen; Achse auf Leichtgängigkeit prüfen; feineren (trockenen) Schnupftabak nehmen."],
                 ["Tabak fliegt nach hinten weg", "Nase weiter Richtung Achse halten – die Flugbahn ist ca. 70° steil."],
                 ["Arm klemmt", "Bohrung im Wurfarm auf 5,8 mm aufreiben; Kappe nicht zu fest aufdrücken."],
                 ["Katapult hüpft beim Schlag", "Filz-/Gummifüße ankleben, auf stabilen Tisch stellen, beim Schlag den Griff festhalten."],
                 ["Achskappe hält nicht", "Tropfen Sekundenkleber in die Kappe, oder M5-Schraube mit Stoppmutter verwenden."]],
                [52, 122]),
          Spacer(1, 4 * mm),
          box([P("<b>Wichtige Hinweise</b>", "p"),
               P("• Schnupftabak enthält <b>Nikotin</b> und macht abhängig. Nur für Erwachsene (ab 18), "
                 "Katapult und Tabak <b>von Kindern fernhalten</b>.", "small"),
               P("• <b>Nie auf Augen zielen</b> – weder auf die eigenen noch auf die von andere Leit. "
                 "Kein Einsatz gegen Personen oder Tiere.", "small"),
               P("• Keine Lebensmittel im Löffel oder Doserl: PLA/PETG aus dem Drucker ist nicht lebensmittelecht.", "small"),
               P("• Bei Unverträglichkeit, Nasenbluten o. Ä. sofort aufhören. Das Katapult ist a Gaudi-Gerät, kein Medizinprodukt.", "small")],
              bg=colors.HexColor("#fff6e8"), border=HOLZ),
          Spacer(1, 4 * mm),
          P("Pfiat di – und vui Gaudi beim Schnupfa!", "sub")]

# ------------------------------------------------------------------ Parameter-Anhang
story += [PageBreak(), P("Anhang · Maße & Anpassen", "h1"),
          P("Das Modell ist parametrisch in Python aufgebaut (Ordner <b>quelle/</b>). Wichtige Werte in "
            "<b>katapult_cad.py</b>, nach Änderung einfach <i>python3 quelle/katapult_cad.py stl</i> ausführen:"),
          table([["Parameter", "Wert", "Bedeutung"],
                 ["T", "8,0 mm", "Dicke des Brettls"], ["RAUTE_H", "1,0 mm", "Höhe der Rauten (Farbwechsel bei T und T + RAUTE_H)"],
                 ["AX_H", "22,0 mm", "Achshöhe über dem Brettl – höher = größerer Schwenkwinkel"],
                 ["PIN_D / HOLE_BOCK / HOLE_ARM", "5,0 / 5,2 / 5,7 mm", "Achse, Lagerbohrung, Armbohrung (Toleranzen hier anpassen)"],
                 ["L_SPOON / L_HIT", "55 / 40 mm", "Hebelarme: Achse–Löffel und Achse–Herzerl"],
                 ["ARM_W / ARM_H", "14 / 10 mm", "Querschnitt Wurfarm"],
                 ["DOSE_D / DOSE_H", "44 / 22 mm", "Größe Schnupfdoserl"]],
                [52, 32, 90]),
          Spacer(1, 4 * mm),
          P("<b>Hebelverhältnis:</b> Der Löffel sitzt 55 mm, das Herzerl 40 mm von der Achse. Der Löffel ist also rund "
            "1,4-mal schneller als deine Faust – und durch den harten Anschlag am Brettl löst sich die Prise sauber aus der Mulde."),
         ]

doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=20 * mm, bottomMargin=16 * mm,
                      title="Schnupftabak-Katapult – Bauanleitung", author="Bauanleitung")
fr = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")
frt = Frame(doc.leftMargin, 22 * mm, doc.width, H - 56 * mm, id="ft")
doc.addPageTemplates([PageTemplate("title", [frt], onPage=on_title, autoNextPageTemplate="normal"),
                      PageTemplate("normal", [fr], onPage=on_page)])
doc.build(story)
print("PDF:", OUT)
