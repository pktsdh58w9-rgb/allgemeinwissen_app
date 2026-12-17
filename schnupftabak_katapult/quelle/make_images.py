"""Exportiert posierte Teile + Szenenliste für den three.js-Renderer."""
import sys, os, math, json
import numpy as np, trimesh
sys.path.insert(0, os.path.dirname(__file__))
import katapult_cad as K, render as R
web, imgdir = sys.argv[1], sys.argv[2]
os.makedirs(os.path.join(web, "scene"), exist_ok=True); os.makedirs(imgdir, exist_ok=True)
WHITE, BLUE, WOOD, GREY, DBLUE = "#f3f0e8", "#0a6fc2", "#c8955a", "#8d9096", "#0a6fc2"
_cnt = [0]
def ex(mesh):
    _cnt[0] += 1; f = f"scene/m{_cnt[0]}.stl"; mesh.export(os.path.join(web, f)); return f

sockel = K.to_trimesh(K.make_sockel())
cols = R.sockel_colors(sockel); isblue = cols[:, 0] < 0.5
sock_w = sockel.submesh([np.where(~isblue)[0]], append=True)
if isinstance(sock_w, list): sock_w = sock_w[0]
sock_b = sockel.submesh([np.where(isblue)[0]], append=True)
if isinstance(sock_b, list): sock_b = sock_b[0]
if isinstance(sock_w, list): sock_w = sock_w[0]
arm0 = R._ARM.copy(); arm0.apply_translation([0, 0, -arm0.bounds[0][2]])
pin = K.to_trimesh(K.make_achsstift()); cap = K.to_trimesh(K.make_achskappe())
dose = K.to_trimesh(K.make_doserl()); lid = K.to_trimesh(K.make_deckel())
REST = R.find_rest_angle(1); STRIKE = R.find_rest_angle(-1)
yo = K.ARM_W / 2 + K.GAP + K.BOCK_T
rot = trimesh.transformations.rotation_matrix
def pin_pose(e=0.0):
    p = pin.copy(); p.apply_transform(rot(math.radians(-90), [1, 0, 0]))
    p.apply_translation([K.AX_X, -yo - 2.5 - p.bounds[0][1] - e, K.T + K.AX_H]); return p
def cap_pose(e=0.0):
    c = cap.copy(); c.apply_transform(rot(math.radians(90), [1, 0, 0]))
    c.apply_translation([K.AX_X, yo + 0.3 - c.bounds[0][1] + e, K.T + K.AX_H]); return c
def place(m, dx, dy, dz=0):
    m = m.copy(); m.apply_translation([dx, dy, dz - m.bounds[0][2]]); return m
lid_flip = lid.copy(); lid_flip.apply_transform(rot(math.pi, [1, 0, 0]))
def S(m): return [{"file": ex(sock_w), "color": WHITE}, {"file": ex(sock_b), "color": BLUE}] if m else []

scenes = []
def scene(name, items, **kw):
    d = {"out": os.path.join(imgdir, name), "items": [{"file": ex(m), "color": c, **({"metal": 0.3} if c == GREY else {})} for m, c in items]}
    d.update(kw); scenes.append(d); return d

d = scene("teil1.png", [], elev=35, azim=-60, zoom=1.05); d["items"] = S(1)
scene("teil1_unten.png", [], elev=35, azim=-60)
scene("teil2.png", [(arm0, WOOD)], elev=45, azim=-65, zoom=1.0, h=700)
scene("teil34.png", [(place(pin, 0, 0), GREY), (place(cap, 18, 0), GREY)], elev=25, azim=-60, zoom=0.9, w=900, h=900)
scene("teil56.png", [(place(dose, 0, 0), BLUE), (place(lid, 54, 0), WHITE)], elev=38, azim=-75, zoom=1.0, h=800)
scenes.remove(scenes[1])
a_up = R.arm_pose(0); a_up.apply_translation([0, 0, 40])
d = scene("schritt2.png", [(a_up, WOOD)], elev=26, azim=-55); d["items"] = S(1) + d["items"]
d = scene("schritt3.png", [(R.arm_pose(0), WOOD), (pin_pose(28), GREY), (cap_pose(22), GREY)], elev=20, azim=-30, zoom=1.15)
d["items"] = S(1) + d["items"]
d = scene("schritt4.png", [(R.arm_pose(REST), WOOD), (pin_pose(), GREY), (cap_pose(), GREY)], elev=40, azim=-110, zoom=1.0)
d["items"] = S(1) + d["items"]
d = scene("gesamt.png", [(R.arm_pose(REST), WOOD), (pin_pose(), GREY), (cap_pose(), GREY),
                         (place(dose, 190, 30), BLUE), (place(lid_flip, 190, 30, 22.4), WHITE)],
          elev=28, azim=-62, zoom=1.0, w=1600, h=1000)
d["items"] = S(1) + d["items"]
d = scene("ruhe.png", [(R.arm_pose(REST), WOOD), (pin_pose(), GREY), (cap_pose(), GREY)], elev=0, azim=-90, zoom=1.0, h=600, ground=False)
d["items"] = S(1) + d["items"]
d = scene("schuss.png", [(R.arm_pose(STRIKE), WOOD), (pin_pose(), GREY), (cap_pose(), GREY)], elev=0, azim=-90, zoom=1.0, h=600, ground=False)
d["items"] = S(1) + d["items"]
scene("doserl.png", [(place(dose, 0, 0), BLUE), (place(lid_flip, 0, 0, 22.4), WHITE)], elev=30, azim=-65, zoom=1.0, w=900, h=900)
json.dump(scenes, open(os.path.join(web, "scenes.json"), "w"), indent=1)
json.dump({"rest": REST, "strike": STRIKE}, open(os.path.join(imgdir, "winkel.json"), "w"))
print(len(scenes), "scenes; rest", REST, "strike", STRIKE)
