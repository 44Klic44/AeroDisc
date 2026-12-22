r"""AeroDisc v4 — параметрическая модель накладки и центральной гайки.

Единицы: миллиметры. Ось Z — ось колеса:
  z < 0 — наружу (к зрителю), z > 0 — внутрь (к ступице).
Вся геометрия задаётся константами ниже. После правки констант запустите:

    .venv\Scripts\python.exe src\aerodisc_params.py

STL будут перезаписаны в папке models/.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import CrossSection, JoinType, Manifold

# ---------------------------------------------------------------------------
# ПАРАМЕТРЫ НАКЛАДКИ (v4, черновик)
# ---------------------------------------------------------------------------
LIP_R = 245.0          # радиус по внутренней кромке юбки (под штатный обод ~Ø490)
SKIRT_CLEAR = 0.5      # зазор между юбкой и кромкой обода
SKIRT_WALL = 2.0       # толщина юбки
SKIRT_END_Z = 6.0      # докуда юбка заходит внутрь за плоскость кромки
EDGE_Z = -26.0         # наружная кромка кольца: подъём наружу на 26 мм
RING_IN_R = 195.0      # где начинается подъём кольца с плоского поля
FLAT_Z = -2.0          # плоскость плоского поля
CONE_TOP_R = 96.0      # радиус начала центрального углубления
CONE_BOT_R = 76.0      # радиус дна углубления
CONE_BOT_Z = 22.0      # глубина дна углубления от плоскости кромки
PLATE_T = 4.0          # толщина оболочки кольца/поля/конуса
BOT_T = 6.0            # толщина дна углубления

# Крепление (пока концепт, не проверено на реальных деталях)
HUB_PLANE_Z = 66.6     # расчётная плоскость ступицы для 8J ET35
PAD_THICK = 18.0       # ПРЕДПОЛОЖЕНИЕ: толщина центральной части диска
POST_END_Z = HUB_PLANE_Z - PAD_THICK
PCD_R = 56.0           # радиус окружности 5×112
POST_R_OUT = 17.0      # наружный радиус стоек
HOLE_R = 13.0          # отверстие Ø26 под головку болта (условно)
N_BOLTS = 5
BOLT_PHASE = 18.0      # градусов

# Окна по внешнему кольцу
N_WIN = 20
WIN_R1 = 210.0
WIN_R2 = 238.0
BAR_W = 14.0
WIN_CORNER = 5.0

# Карман под фланец гайки
POCKET_R = 70.5
POCKET_D = 2.5

# Центральная бобышка под винт M5 (держится только на винте — концепт)
BOSS_R = 7.0
BOSS_LEN = 12.0
SCREW_HOLE_R = 2.1

# ---------------------------------------------------------------------------
# ПАРАМЕТРЫ ГАЙКИ (v4)
# ---------------------------------------------------------------------------
NUT_FLANGE_R = 70.0
NUT_FLANGE_T = 4.0
NUT_HEX_AF = 104.0     # размер шестигранника под ключ
NUT_HEX_H = 12.0
NUT_TOP_FLAT_R = 46.0
NUT_CHAMFER_DROP = 5.0
NUT_LOGO_R = 40.0
NUT_LOGO_D = 1.5
CAP_HOLE_R = 2.7

# Производные величины
Ro = LIP_R + SKIRT_CLEAR + SKIRT_WALL
Ri = LIP_R + SKIRT_CLEAR
inner_bot_z = CONE_BOT_Z + BOT_T

# Замкнутый профиль сечения (r, z) для тела вращения
profile = [
    (0, CONE_BOT_Z), (CONE_BOT_R, CONE_BOT_Z), (CONE_TOP_R, FLAT_Z),
    (RING_IN_R, FLAT_Z), (Ro, EDGE_Z), (Ro, SKIRT_END_Z), (Ri, SKIRT_END_Z),
    (Ri, EDGE_Z + PLATE_T), (RING_IN_R, FLAT_Z + PLATE_T),
    (CONE_TOP_R, FLAT_Z + PLATE_T), (CONE_BOT_R + 2, inner_bot_z), (0, inner_bot_z),
]


def revolve(points: list[tuple[float, float]]) -> Manifold:
    body = Manifold.revolve(CrossSection([points]), 360)
    if body.volume() < 0 or body.is_empty():
        body = Manifold.revolve(CrossSection([points[::-1]]), 360)
    return body


def window_polygon() -> list[tuple[float, float]]:
    pitch = 2 * np.pi / N_WIN
    h1 = WIN_R1 * pitch / 2 - BAR_W / 2
    h2 = WIN_R2 * pitch / 2 - BAR_W / 2
    return [(WIN_R1, -h1), (WIN_R2, -h2), (WIN_R2, h2), (WIN_R1, h1)]


def build_cover() -> Manifold:
    body = revolve(profile)

    # Окна: трапеции со скруглёнными углами, вырезаются по кругу
    w = CrossSection([window_polygon()])
    w = w.offset(-WIN_CORNER, JoinType.Miter, 2.0, 16).offset(WIN_CORNER, JoinType.Round, 2.0, 16)
    win = Manifold.extrude(w, 80).translate((0, 0, -40))
    for k in range(N_WIN):
        body = body - win.rotate((0, 0, 360.0 / N_WIN * k + 180.0 / N_WIN))

    # Пять стоек под болты 5×112
    post_h = POST_END_Z - inner_bot_z
    posts = []
    for k in range(N_BOLTS):
        angle = np.radians(BOLT_PHASE + 360.0 / N_BOLTS * k)
        posts.append((PCD_R * np.cos(angle), PCD_R * np.sin(angle)))
    for x, y in posts:
        body = body + Manifold.cylinder(post_h + 0.5, POST_R_OUT, POST_R_OUT, 64).translate(
            (x, y, inner_bot_z - 0.5)
        )

    # Центральная бобышка под винт M5
    boss = Manifold.cylinder(BOSS_LEN + 4, BOSS_R, BOSS_R, 48).translate((0, 0, inner_bot_z - 0.5))
    body = body + boss

    # Отверстия под болты/головки
    for x, y in posts:
        body = body - Manifold.cylinder(200, HOLE_R, HOLE_R, 64).translate((x, y, -60))

    # Карман глубиной 2.5 мм под фланец гайки
    pocket = Manifold.cylinder(POCKET_D + 5, POCKET_R, POCKET_R, 128).translate(
        (0, 0, CONE_BOT_Z - 5)
    )
    body = body - pocket

    # Центральное отверстие под винт M5
    body = body - Manifold.cylinder(60, SCREW_HOLE_R, SCREW_HOLE_R, 32).translate(
        (0, 0, CONE_BOT_Z)
    )
    return body


def build_nut() -> Manifold:
    floor_z = CONE_BOT_Z + POCKET_D
    fl_in = floor_z
    fl_out = floor_z - NUT_FLANGE_T
    top_z = fl_out - NUT_HEX_H

    flange = revolve([
        (0, fl_out), (NUT_FLANGE_R - 1.5, fl_out), (NUT_FLANGE_R, fl_out + 1.5),
        (NUT_FLANGE_R, fl_in - 0.3), (0, fl_in - 0.3),
    ])

    R = NUT_HEX_AF / np.sqrt(3.0)
    hexpts = [(R * np.cos(np.radians(60 * i)), R * np.sin(np.radians(60 * i))) for i in range(6)]
    hexp = Manifold.extrude(CrossSection([hexpts]), NUT_HEX_H + 0.5).translate((0, 0, top_z))
    cham = revolve([
        (0, top_z), (NUT_TOP_FLAT_R, top_z), (R + 2, top_z + NUT_CHAMFER_DROP + 2 * 0.58),
        (R + 2, fl_out + 0.5), (0, fl_out + 0.5),
    ])
    hexp = hexp ^ cham

    nut = flange + hexp
    nut = nut - Manifold.cylinder(NUT_LOGO_D + 2, NUT_LOGO_R, NUT_LOGO_R, 128).translate(
        (0, 0, top_z - 2 + NUT_LOGO_D)
    )
    nut = nut - Manifold.cylinder(60, CAP_HOLE_R, CAP_HOLE_R, 32).translate((0, 0, top_z - 10))
    return nut


def export(manifold: Manifold, path: Path) -> trimesh.Trimesh:
    mesh_data = manifold.to_mesh()
    mesh = trimesh.Trimesh(
        vertices=np.asarray(mesh_data.vert_properties)[:, :3],
        faces=np.asarray(mesh_data.tri_verts),
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    mesh.export(path)
    return mesh


def describe(name: str, mesh: trimesh.Trimesh) -> None:
    print(
        f"{name}: {'watertight' if mesh.is_watertight else 'NOT WATERTIGHT'}, "
        f"bounds={mesh.bounds.round(1).tolist()}, "
        f"volume={round(mesh.volume / 1000, 1)} cm3, faces={len(mesh.faces)}"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Build AeroDisc v4 STL files")
    parser.add_argument(
        "--out",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "models",
        help="output directory (default: <project>/models)",
    )
    args = parser.parse_args()

    cover = export(build_cover(), args.out / "aerodisc_draft_v4.stl")
    nut = export(build_nut(), args.out / "aerodisc_nut_v4.stl")
    describe("cover", cover)
    describe("nut", nut)


if __name__ == "__main__":
    main()
