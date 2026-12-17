"""Renderings der Teile für die Anleitung (matplotlib, flat shading)."""
import sys, os, math
import numpy as np, trimesh
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
sys.path.insert(0, os.path.dirname(__file__))
import katapult_cad as K

WHITE = np.array([0.96, 0.95, 0.92]); BLUE = np.array([0.0, 0.45, 0.78])
WOOD = np.array([0.80, 0.62, 0.40]); GREY = np.array([0.55, 0.55, 0.58])

def shade(mesh, base, colfn=None, light=(0.4, -0.6, 0.9)):
    L = np.array(light); L = L / np.linalg.norm(L)
    n = mesh.face_normals
    inten = 0.45 + 0.55 * np.clip(n @ L, 0, 1)
    cols = np.tile(base, (len(n), 1)) if colfn is None else colfn(mesh)
    return np.clip(cols * inten[:, None], 0, 1)

def draw(items, path, elev=28, azim=-60, size=(6, 4.2), zoom=1.0, dpi=200, title=None):
    """items: list of (trimesh, color or colfn)"""
    fig = plt.figure(figsize=size, dpi=dpi)
    ax = fig.add_subplot(111, projection="3d")
    allv = []
    for mesh, col in items:
        fc = shade(mesh, col if not callable(col) else None, col if callable(col) else None)
        pc = Poly3DCollection(mesh.triangles, facecolors=fc, edgecolors="none", linewidths=0)
        ax.add_collection3d(pc); allv.append(mesh.vertices)
    V = np.vstack(allv); lo, hi = V.min(0), V.max(0); c = (lo + hi) / 2
    r = (hi - lo).max() / 2 / zoom
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
    ax.set_box_aspect((1, 1, 1)); ax.view_init(elev=elev, azim=azim); ax.set_axis_off()
    ax.computed_zorder = False
    if title: ax.set_title(title)
    plt.subplots_adjust(0, 0, 1, 1)
    fig.savefig(path, transparent=False, facecolor="white", bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)

def mesh_of(fn):
    return K.to_trimesh(fn())

def sockel_colors(mesh):
    """weiß; alles oberhalb Z=T (Rauten) blau, Lagerböcke weiß."""
    c = mesh.triangles_center
    col = np.tile(WHITE, (len(c), 1))
    rz = (c[:, 2] > K.T + 0.05) & (c[:, 2] <= K.T + K.RAUTE_H + 0.01)
    bock = np.abs(c[:, 0] - K.AX_X) < 15
    bock &= (np.abs(c[:, 1]) > K.ARM_W / 2 + K.GAP - 0.01) & (np.abs(c[:, 1]) < K.ARM_W / 2 + K.GAP + K.BOCK_T + 0.01)
    col[rz & ~bock] = BLUE
    return col

_ARM = K.to_trimesh(K.make_wurfarm())
def arm_pose(theta_deg):
    """Arm in Montageposition (gedreht um Achse um theta; + = Löffel nach unten)."""
    a = _ARM.copy()
    R = trimesh.transformations.rotation_matrix(math.radians(-theta_deg), [0, 1, 0])
    # rotation about +y by -theta: x->... check sign numerically
    a.apply_transform(R)
    a.apply_translation([K.AX_X, 0, K.T + K.AX_H])
    return a

def find_rest_angle(sign=+1):
    """kleinster Winkel, bei dem der Arm das Brettl/Rauten berührt."""
    for th in np.arange(0, 45, 0.1):
        a = arm_pose(sign * th)
        v = a.vertices
        side = v[:, 0] < K.AX_X if sign > 0 else v[:, 0] > K.AX_X
        if v[side, 2].min() <= K.T + K.RAUTE_H:
            return sign * th
    return None
