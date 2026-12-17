"""
Bayerisches Schnupftabak-Katapult ("Schmalzler-Schleuder")
Parametrisches CAD-Modell -> STL-Dateien.  Alle Maße in mm.
Benötigt: pip install manifold3d shapely matplotlib trimesh numpy
"""
import math, os, sys
import numpy as np
from manifold3d import Manifold, CrossSection
from shapely.geometry import Polygon, box, Point
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
from shapely import affinity
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties

SEG = 96  # Rundungsauflösung

# ---------------------------------------------------------------- Parameter
T          = 8.0      # Dicke Grundbrettl
RAUTE_H    = 1.0      # Höhe der Rauten-Relief (Farbwechsel bei Z = T)
AX_X       = 70.0     # Lage der Achse (X)
AX_H       = 22.0     # Achshöhe über Brettl-Oberkante
PIN_D      = 5.0      # Achsstift-Durchmesser
HOLE_BOCK  = 5.2      # Bohrung Lagerbock (Gleitsitz)
HOLE_ARM   = 5.7      # Bohrung Wurfarm (Spiel, damit's leicht dreht)
ARM_W      = 14.0     # Breite Wurfarm
ARM_H      = 10.0     # Höhe Wurfarm
GAP        = 0.8      # Luft Arm <-> Lagerbock je Seite
BOCK_T     = 6.0      # Wandstärke Lagerbock
L_SPOON    = 55.0     # Achse -> Löffelmitte
L_HIT      = 40.0     # Achse -> Herz-Schlagplatte (Mitte)

FONT = FontProperties(fname="/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf")

# ---------------------------------------------------------------- 2D-Helfer
def cs_from_shapely(geom):
    """shapely (Multi)Polygon -> manifold CrossSection"""
    polys = [geom] if geom.geom_type == "Polygon" else list(geom.geoms)
    contours = []
    for p in polys:
        p = orient(p, 1.0)
        contours.append(np.array(p.exterior.coords[:-1]))
        for r in p.interiors:
            contours.append(np.array(r.coords[:-1]))
    return CrossSection(contours)

def circle(cx, cy, r, seg=SEG):
    return Point(cx, cy).buffer(r, quad_segs=max(4, seg // 4))

def heart(cx, cy, width, point_dir="down", n=160):
    """Bayerisches Herzerl; width = Gesamtbreite."""
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    hx = 16 * np.sin(t) ** 3
    hy = 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)
    s = width / 32.0
    hx, hy = hx * s, hy * s
    hy = hy - (hy.max() + hy.min()) / 2          # zentrieren
    if point_dir == "down":
        pts = np.c_[hx, hy]
    elif point_dir == "left":                    # Spitze zeigt nach -x
        pts = np.c_[hy, -hx]
    elif point_dir == "up":
        pts = np.c_[hx, -hy]
    return Polygon(pts + [cx, cy]).buffer(0)

def teardrop(cx, cy, d, tip_scale=1.2):
    """Tropfenbohrung (Spitze nach +v) -> druckt sauber ohne Stütze."""
    r = d / 2
    c = circle(cx, cy, r)
    tri = Polygon([(cx - r * math.cos(math.radians(45)), cy + r * math.sin(math.radians(45))),
                   (cx + r * math.cos(math.radians(45)), cy + r * math.sin(math.radians(45))),
                   (cx, cy + r * math.sqrt(2))])
    td = c.union(tri)
    return td.intersection(box(cx - r - 1, cy - r - 1, cx + r + 1, cy + r * tip_scale))

def text_poly(txt, height, cx=0, cy=0, mirror=False):
    """Text -> shapely Geometrie, Versalhöhe ~ height, zentriert."""
    tp = TextPath((0, 0), txt, size=10, prop=FONT)
    geom = None
    for poly in tp.to_polygons():
        if len(poly) < 3:
            continue
        p = Polygon(poly).buffer(0)
        geom = p if geom is None else geom.symmetric_difference(p)
    # Höhe normieren auf Versalhöhe "H"
    capH = 7.29   # DejaVu Serif Bold, size 10
    s = height / capH
    geom = affinity.scale(geom, s, s, origin=(0, 0))
    minx, miny, maxx, maxy = geom.bounds
    geom = affinity.translate(geom, cx - (minx + maxx) / 2, cy - height / 2)
    if mirror:
        geom = affinity.scale(geom, -1, 1, origin=(cx, cy))
    return geom.buffer(0)

def text_width(txt, height):
    g = text_poly(txt, height)
    return g.bounds[2] - g.bounds[0]

# ---------------------------------------------------------------- 3D-Helfer
def extrude(geom, z0, z1):
    return cs_from_shapely(geom).extrude(z1 - z0).translate([0, 0, z0])

def prism_xz(geom, y0, y1):
    """Profil in der XZ-Ebene (u=x, v=z), extrudiert von y0 bis y1."""
    return cs_from_shapely(geom).extrude(y1 - y0).rotate([90, 0, 0]).translate([0, y1, 0])

def sphere(c, r):
    return Manifold.sphere(r, SEG).translate(c)

def cyl(c, r, h, r2=None):
    return Manifold.cylinder(h, r, r if r2 is None else r2, SEG).translate(c)

# =================================================================== TEIL 1
def make_sockel():
    # --- Brotzeitbrettl-Umriss mit Griff
    body = box(8, -20, 110, 20).buffer(8, quad_segs=24)            # x 0..118, y -28..28
    neck = box(110, -9, 136, 9)
    knob = circle(141, 0, 14)
    outline = unary_union([body, neck, knob])
    outline = outline.buffer(4, quad_segs=16).buffer(-4, quad_segs=16)   # Hohlkehlen
    base = extrude(outline, 0, T)

    # --- weiß-blaue Rauten (erhaben, Schachbrett)
    field = box(5, -23, 113, 23)
    w, h, shear = 13.0, 8.5, 0.35
    rauten = []
    for i in range(-20, 21):
        for j in range(-20, 21):
            if (i + j) % 2:
                continue
            sq = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            pts = []
            for s, t in sq:
                x = (s + t) * w / 2
                y = (t - s) * h / 2
                pts.append((x + shear * y + 59, y))
            rauten.append(Polygon(pts).buffer(-0.35, join_style=2))
    rauten = unary_union(rauten).intersection(field)
    rauten = unary_union([g for g in getattr(rauten, "geoms", [rauten]) if g.area > 2.0])
    rim_inner = field.buffer(-0.0)
    base = base + extrude(rauten, T - 0.01, T + RAUTE_H)
    # schmaler Zierrahmen ums Rautenfeld
    frame = field.buffer(1.6, join_style=2).difference(field.buffer(0.6, join_style=2))
    base = base + extrude(frame, T - 0.01, T + RAUTE_H)

    # --- Lagerböcke mit Herzerl-Ausschnitt
    v_ax = T + AX_H
    prof = unary_union([
        Polygon([(-14, T - 0.5), (14, T - 0.5), (8, v_ax), (-8, v_ax)]),
        circle(0, v_ax, 8),
    ])
    prof = prof.difference(teardrop(0, v_ax, HOLE_BOCK))
    prof = prof.difference(heart(0, T + 9.0, 10.5, "down"))
    prof = affinity.translate(prof, AX_X, 0)
    y_in = ARM_W / 2 + GAP
    for sgn in (+1, -1):
        y0, y1 = sorted([sgn * y_in, sgn * (y_in + BOCK_T)])
        base = base + prism_xz(prof, y0, y1)

    # --- Tabakmulde im Griff
    base = base - sphere([141, 0, T + 14 - 5.0], 14)

    # --- Schriftzüge an den Längsseiten (0,7 mm graviert)
    front = text_poly("Griaß di!", 4.2, cx=59, cy=T / 2)
    base = base - prism_xz(front, -28 - 1, -28 + 0.7)
    back = text_poly("A Prise gfällig?", 4.2, cx=59, cy=T / 2, mirror=True)
    base = base - prism_xz(back, 28 - 0.7, 28 + 1)
    return base

# =================================================================== TEIL 2
def make_wurfarm():
    z0, z1 = -ARM_H / 2, ARM_H / 2          # Druckbett bei z0
    yw = ARM_W / 2
    # Balken
    bar = box(-L_SPOON, -yw, L_HIT, yw)
    arm = extrude(bar, z0, z1)
    # Nabe (oben rund, unten flach)
    hub = circle(0, 0, 8).intersection(box(-9, z0, 9, 9))
    arm = arm + prism_xz(hub, -yw, yw)
    # Löffel-Scheibe
    arm = arm + cyl([-L_SPOON, 0, z0], 11, ARM_H + 1.0)
    # Herz-Schlagplatte (Spitze zur Achse)
    hz = heart(L_HIT, 0, 30, "left")
    arm = arm + extrude(hz, z0, z1)
    # Löffelmulde
    arm = arm - sphere([-L_SPOON, 0, z1 + 1.0 + 10 - 4.5], 10)
    # Achsbohrung (Tropfen nach oben)
    arm = arm - prism_xz(teardrop(0, 0, HOLE_ARM, 1.15), -yw - 1, yw + 1)
    # Zier-Herzerl-Rille in der Schlagplatte
    ring = heart(L_HIT + 1.0, 0, 21, "left").difference(heart(L_HIT + 1.5, 0, 18.5, "left"))
    arm = arm - extrude(ring, z1 - 0.8, z1 + 1)
    # Schriftzug "Gsundheit!" auf der Oberseite
    tx = text_poly("Gsundheit!", 6.0, cx=-(L_SPOON - 11 + 9) / 2 - 1, cy=0)
    maxw = (L_SPOON - 11) - 9 - 3
    tw = tx.bounds[2] - tx.bounds[0]
    if tw > maxw:
        tx = affinity.scale(tx, maxw / tw, maxw / tw)
    arm = arm - extrude(tx, z1 - 0.6, z1 + 1)
    return arm

# =================================================================== TEIL 3/4
PIN_SHAFT = 2 * (ARM_W / 2 + GAP + BOCK_T) + 3.5

def make_achsstift():
    head = cyl([0, 0, 0], 5.0, 1.6) + cyl([0, 0, 1.6], 5.0, 1.0, 4.0)
    shaft = cyl([0, 0, 2.5], PIN_D / 2, PIN_SHAFT - 0.6) + \
        cyl([0, 0, 2.5 + PIN_SHAFT - 0.6], PIN_D / 2, 0.6, PIN_D / 2 - 0.5)
    return head + shaft

def make_achskappe():
    cap = cyl([0, 0, 0], 5.0, 4.0) + cyl([0, 0, 4.0], 5.0, 1.0, 4.0)
    hole = cyl([0, 0, 1.5], 4.85 / 2, 4.0) + cyl([0, 0, 4.4], 4.85 / 2, 0.61, 4.85 / 2 + 0.6)
    return cap - hole   # Öffnung oben -> Kappe mit flacher Seite aufs Bett

# =================================================================== TEIL 5/6
DOSE_D, DOSE_H, WALL = 44.0, 22.0, 2.0

def make_doserl():
    outer = cyl([0, 0, 0], DOSE_D / 2 - 0.8, 0.8, DOSE_D / 2) + cyl([0, 0, 0.8], DOSE_D / 2, DOSE_H - 0.8)
    inner = cyl([0, 0, WALL], DOSE_D / 2 - WALL, DOSE_H)
    d = outer - inner
    # Zierrillen
    for zz in (6.0, 8.0):
        ring = cyl([0, 0, zz], DOSE_D / 2 + 1, 0.8) - cyl([0, 0, zz - 1], DOSE_D / 2 - 0.5, 3)
        d = d - ring
    return d

def make_deckel():
    top = cyl([0, 0, 0], DOSE_D / 2 - 0.6, 0.6, DOSE_D / 2) + cyl([0, 0, 0.6], DOSE_D / 2, 2.4)
    plug_r = DOSE_D / 2 - WALL - 0.2
    plug = cyl([0, 0, 3.0], plug_r, 4.4) + cyl([0, 0, 7.4], plug_r, 0.6, plug_r - 0.6)
    plug = plug - cyl([0, 0, 3.0], plug_r - 1.6, 6)
    lid = top + plug
    # Herzerl + Ring auf der Oberseite (liegt beim Druck auf dem Bett)
    hz = affinity.scale(heart(0, 0, 18, "down"), -1, 1)   # gespiegelt, da Oberseite unten
    lid = lid - extrude(hz, -1, 0.6)
    ring = circle(0, 0, 18).difference(circle(0, 0, 17))
    lid = lid - extrude(ring, -1, 0.6)
    return lid

# ---------------------------------------------------------------- Export
def to_trimesh(m):
    import trimesh
    mesh = m.to_mesh()
    v = np.asarray(mesh.vert_properties)[:, :3]
    f = np.asarray(mesh.tri_verts)
    return trimesh.Trimesh(v, f, process=True)

PARTS = {
    "01_Sockel_Brotzeitbrettl": make_sockel,
    "02_Wurfarm_mit_Loeffel": make_wurfarm,
    "03_Achsstift": make_achsstift,
    "04_Achskappe": make_achskappe,
    "05_Schnupfdoserl": make_doserl,
    "06_Doserl_Deckel": make_deckel,
}

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "stl"
    os.makedirs(out, exist_ok=True)
    for name, fn in PARTS.items():
        m = fn()
        tm = to_trimesh(m)
        # aufs Druckbett legen
        tm.apply_translation([0, 0, -tm.bounds[0][2]])
        path = os.path.join(out, name + ".stl")
        tm.export(path)
        ext = tm.bounds[1] - tm.bounds[0]
        print(f"{name:28s} watertight={tm.is_watertight}  {ext[0]:.1f} x {ext[1]:.1f} x {ext[2]:.1f} mm  "
              f"V={tm.volume/1000:.1f} cm³  tris={len(tm.faces)}")
