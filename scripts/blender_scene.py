"""Собирает редактируемую сцену Blender (1 unit = 1 m, отображение в мм).

Запуск:
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" --background \
      --python scripts/blender_scene.py -- --render
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "models"
CAD = ROOT / "cad"
IMAGES = ROOT / "assets" / "img"
SCALE = 0.001  # STL в мм -> метры Blender


def look_at(obj: bpy.types.Object, target: Vector) -> None:
    direction = target - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def make_material(name: str, color, metallic: float, roughness: float, coat: float = 0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is None:
        return mat
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    for key in ("Coat Weight", "Clearcoat"):
        if key in bsdf.inputs:
            bsdf.inputs[key].default_value = coat
            break
    for key in ("Coat Roughness", "Clearcoat Roughness"):
        if key in bsdf.inputs:
            bsdf.inputs[key].default_value = 0.08
            break
    return mat


def import_stl(name: str, path: Path, material, target_z: float = 0.2475):
    before = set(bpy.data.objects)
    bpy.ops.wm.stl_import(filepath=str(path), global_scale=SCALE, use_mesh_validate=True)
    new_objects = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
    if len(new_objects) != 1:
        raise RuntimeError(f"Expected one mesh from {path}, got {len(new_objects)}")
    obj = new_objects[0]
    obj.name = name
    obj.data.name = f"{name}_Mesh"
    # STL: Z — ось колеса, наружная сторона в -Z. Ставим диск вертикально лицом к камере (-Y).
    obj.rotation_euler = (math.radians(-90.0), 0.0, 0.0)
    obj.location.z = target_z
    obj.data.materials.clear()
    obj.data.materials.append(material)

    # Коллекция AeroDisc
    col = bpy.data.collections.get("AeroDisc")
    if col is None:
        col = bpy.data.collections.new("AeroDisc")
        bpy.context.scene.collection.children.link(col)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)

    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    try:
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(32.0))
    except Exception:
        try:
            bpy.ops.object.shade_auto_smooth(angle=math.radians(32.0))
        except Exception:
            for poly in obj.data.polygons:
                poly.use_smooth = True
    obj.select_set(False)
    return obj


def main() -> None:
    do_render = "--render" in sys.argv
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.unit_settings.length_unit = "MILLIMETERS"
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1200
    scene.render.resolution_y = 900
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.look = "AgX - Medium High Contrast"

    silver = make_material("AeroDisc | Satin silver", (0.40, 0.43, 0.49), 0.9, 0.25, 0.35)
    graphite = make_material("AeroDisc | Graphite titanium", (0.055, 0.065, 0.08), 0.9, 0.22, 0.25)

    cover = import_stl("AeroDisc_Cover_v4", MODELS / "aerodisc_draft_v4.stl", silver)
    nut = import_stl("AeroDisc_Nut_v4", MODELS / "aerodisc_nut_v4.stl", graphite)
    cover["version"] = "v4 draft"
    cover["outer_diameter_mm"] = 495.0
    cover["source"] = "src/aerodisc_params.py"
    nut["hex_af_mm"] = 104.0

    # Студия
    bpy.ops.mesh.primitive_plane_add(size=8.0, location=(0, 0, 0))
    floor = bpy.context.object
    floor.name = "Studio_Floor"
    floor.data.materials.append(make_material("Studio | Charcoal", (0.018, 0.020, 0.025), 0.0, 0.42))

    def add_area(name, location, target, energy, size, color):
        data = bpy.data.lights.new(name, "AREA")
        data.energy = energy
        data.shape = "DISK"
        data.size = size
        data.color = color
        obj = bpy.data.objects.new(name, data)
        scene.collection.objects.link(obj)
        obj.location = location
        look_at(obj, Vector(target))

    add_area("Key", (-0.7, -0.7, 1.0), (0, 0, 0.25), 95.0, 0.75, (1.0, 0.96, 0.9))
    add_area("Fill", (0.8, -0.55, 0.5), (0, 0, 0.22), 38.0, 0.9, (0.85, 0.92, 1.0))
    add_area("Rim", (0.25, 0.75, 0.85), (0, 0, 0.25), 150.0, 0.5, (1.0, 1.0, 1.0))

    cam_data = bpy.data.cameras.new("Camera")
    cam = bpy.data.objects.new("Camera", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.location = (0.40, -1.22, 0.55)
    cam_data.lens = 60
    look_at(cam, Vector((0.0, 0.02, 0.255)))

    world = bpy.data.worlds.new("Studio World")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.008, 0.010, 0.014, 1.0)
    bg.inputs[1].default_value = 0.35
    scene.world = world

    # Текстовый блок с подсказкой
    text = bpy.data.texts.new("README_AeroDisc")
    text.write(
        "AeroDisc v4 draft. 1 Blender unit = 1 m; display units = mm.\n"
        "Cover and Nut are separate mesh objects in collection 'AeroDisc'.\n"
        "Outer diameter 495 mm; cover bounds 495 x 495 x 74.6 mm.\n"
        "Outer face points toward -Y. Source: src/aerodisc_params.py.\n"
        "Draft geometry, mounting concept is NOT validated for road use.\n"
    )

    CAD.mkdir(exist_ok=True)
    IMAGES.mkdir(parents=True, exist_ok=True)
    blend_path = CAD / "aerodisc_v4.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    if do_render:
        scene.render.filepath = str(IMAGES / "render_v4.png")
        bpy.ops.render.render(write_still=True)
        print("RENDERED", scene.render.filepath)

    print("SAVED", blend_path)


if __name__ == "__main__":
    main()
