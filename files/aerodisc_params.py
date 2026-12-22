import numpy as np
import trimesh
from manifold3d import Manifold, CrossSection, JoinType

LIP_R = 245.0
SKIRT_CLEAR = 0.5
SKIRT_WALL = 2.0
SKIRT_END_Z = 6.0
EDGE_Z = -26.0
RING_IN_R = 195.0
FLAT_Z = -2.0
CONE_TOP_R = 96.0
CONE_BOT_R = 76.0
CONE_BOT_Z = 22.0
PLATE_T = 4.0
BOT_T = 6.0
HUB_PLANE_Z = 66.6
PAD_THICK = 18.0
POST_END_Z = HUB_PLANE_Z - PAD_THICK
PCD_R = 56.0
POST_R_OUT = 17.0
HOLE_R = 13.0
N_BOLTS = 5
BOLT_PHASE = 18.0
N_WIN = 20
WIN_R1 = 210.0
WIN_R2 = 238.0
BAR_W = 14.0
WIN_CORNER = 5.0
POCKET_R = 70.5
POCKET_D = 2.5
CAP_R = 70.0
CAP_DOME = 1.0
BOSS_R = 7.0
BOSS_LEN = 12.0
SCREW_HOLE_R = 2.1
CAP_HOLE_R = 2.7

Ro = LIP_R + SKIRT_CLEAR + SKIRT_WALL
Ri = LIP_R + SKIRT_CLEAR
inner_bot_z = CONE_BOT_Z + BOT_T

profile = [
    (0, CONE_BOT_Z), (CONE_BOT_R, CONE_BOT_Z), (CONE_TOP_R, FLAT_Z),
    (RING_IN_R, FLAT_Z), (Ro, EDGE_Z), (Ro, SKIRT_END_Z), (Ri, SKIRT_END_Z),
    (Ri, EDGE_Z + PLATE_T), (RING_IN_R, FLAT_Z + PLATE_T),
    (CONE_TOP_R, FLAT_Z + PLATE_T), (CONE_BOT_R + 2, inner_bot_z), (0, inner_bot_z),
]


def revolve(pts):
    b = Manifold.revolve(CrossSection([pts]), 360)
    if b.volume() < 0 or b.is_empty():
        b = Manifold.revolve(CrossSection([pts[::-1]]), 360)
    return b


def window_poly():
    pitch = 2 * np.pi / N_WIN
    h1 = WIN_R1 * pitch / 2 - BAR_W / 2
    h2 = WIN_R2 * pitch / 2 - BAR_W / 2
    return [(WIN_R1, -h1), (WIN_R2, -h2), (WIN_R2, h2), (WIN_R1, h1)]


def build_cover():
    body = revolve(profile)
    w = CrossSection([window_poly()])
    w = w.offset(-WIN_CORNER, JoinType.Miter, 2.0, 16).offset(WIN_CORNER, JoinType.Round, 2.0, 16)
    win = Manifold.extrude(w, 80).translate((0, 0, -40))
    for k in range(N_WIN):
        body = body - win.rotate((0, 0, 360.0 / N_WIN * k + 180.0 / N_WIN))
    post_h = POST_END_Z - inner_bot_z
    posts = []
    for k in range(N_BOLTS):
        a = np.radians(BOLT_PHASE + 360.0 / N_BOLTS * k)
        posts.append((PCD_R * np.cos(a), PCD_R * np.sin(a)))
    for x, y in posts:
        body = body + Manifold.cylinder(post_h + 0.5, POST_R_OUT, POST_R_OUT, 64).translate((x, y, inner_bot_z - 0.5))
    boss = Manifold.cylinder(BOSS_LEN + 4, BOSS_R, BOSS_R, 48).translate((0, 0, inner_bot_z - 0.5))
    body = body + boss
    for x, y in posts:
        body = body - Manifold.cylinder(200, HOLE_R, HOLE_R, 64).translate((x, y, -60))
    pocket = Manifold.cylinder(CONE_BOT_Z + POCKET_D + 20, POCKET_R, POCKET_R, 128).translate((0, 0, CONE_BOT_Z - 20))
    pocket = Manifold.cylinder(POCKET_D + 5, POCKET_R, POCKET_R, 128).translate((0, 0, CONE_BOT_Z - 5))
    body = body - pocket
    body = body - Manifold.cylinder(60, SCREW_HOLE_R, SCREW_HOLE_R, 32).translate((0, 0, CONE_BOT_Z))
    return body


NUT_FLANGE_R = 70.0
NUT_FLANGE_T = 4.0
NUT_HEX_AF = 104.0
NUT_HEX_H = 12.0
NUT_TOP_FLAT_R = 46.0
NUT_CHAMFER_DROP = 5.0
NUT_LOGO_R = 40.0
NUT_LOGO_D = 1.5


def build_nut():
    floor_z = CONE_BOT_Z + POCKET_D
    fl_in = floor_z
    fl_out = floor_z - NUT_FLANGE_T
    top_z = fl_out - NUT_HEX_H
    flange = revolve([(0, fl_out), (NUT_FLANGE_R - 1.5, fl_out), (NUT_FLANGE_R, fl_out + 1.5), (NUT_FLANGE_R, fl_in - 0.3), (0, fl_in - 0.3)])
    R = NUT_HEX_AF / np.sqrt(3.0)
    hexpts = [(R * np.cos(np.radians(60 * i)), R * np.sin(np.radians(60 * i))) for i in range(6)]
    hexp = Manifold.extrude(CrossSection([hexpts]), NUT_HEX_H + 0.5).translate((0, 0, top_z))
    cham = revolve([(0, top_z), (NUT_TOP_FLAT_R, top_z), (R + 2, top_z + NUT_CHAMFER_DROP + 2 * 0.58), (R + 2, fl_out + 0.5), (0, fl_out + 0.5)])
    hexp = hexp ^ cham
    nut = flange + hexp
    nut = nut - Manifold.cylinder(NUT_LOGO_D + 2, NUT_LOGO_R, NUT_LOGO_R, 128).translate((0, 0, top_z - 2 + NUT_LOGO_D))
    nut = nut - Manifold.cylinder(60, CAP_HOLE_R, CAP_HOLE_R, 32).translate((0, 0, top_z - 10))
    return nut


def export(man, path):
    m = man.to_mesh()
    mesh = trimesh.Trimesh(vertices=np.array(m.vert_properties)[:, :3], faces=np.array(m.tri_verts))
    mesh.export(path)
    return mesh


if __name__ == "__main__":
    cov = export(build_cover(), "/mnt/user-data/outputs/aerodisc_draft_v4.stl")
    cap = export(build_nut(), "/mnt/user-data/outputs/aerodisc_nut_v4.stl")
    print("cover", cov.is_watertight, cov.bounds.round(1).tolist(), round(cov.volume / 1000, 1), "cm3")
    print("nut", cap.is_watertight, cap.bounds.round(1).tolist(), round(cap.volume / 1000, 1), "cm3")
