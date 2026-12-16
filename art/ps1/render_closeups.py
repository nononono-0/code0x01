"""Tight previews. Does not save the blend."""
import os

import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.abspath(__file__))


def look_at(camera, target):
    direction = target - camera.location
    camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def shot(names, path, gap, pull=1.6):
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            obj.hide_render = True
            obj.location = (0, 0, 0)
    y = 0.0
    shown = []
    for name in names:
        obj = bpy.data.objects[name]
        obj.hide_render = False
        obj.location.y = y
        shown.append(obj)
        y += max(obj.dimensions.x, obj.dimensions.y, 0.12) + gap
    bpy.context.view_layer.update()
    points = []
    for obj in shown:
        for corner in obj.bound_box:
            points.append(obj.matrix_world @ Vector(corner))
    center = sum(points, Vector()) / len(points)
    span = max(0.25, max((p - center).length for p in points))
    cam = bpy.context.scene.camera
    cam.location = center + Vector((span * pull, -span * pull * 0.85, span * pull * 0.45))
    cam.data.lens = 50
    look_at(cam, center)
    scene = bpy.context.scene
    scene.render.filepath = path
    scene.render.resolution_x = 1400
    scene.render.resolution_y = 800
    bpy.ops.render.render(write_still=True)
    print("wrote", path)


scene = bpy.context.scene
for candidate in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        scene.render.engine = candidate
        break
    except TypeError:
        continue
scene.render.image_settings.file_format = "PNG"

shot(["Vhs", "Tape"], os.path.join(ROOT, "preview_cassettes.png"), 0.08, 2.2)
shot(["Radio", "Phone"], os.path.join(ROOT, "preview_radio_phone.png"), 0.12, 2.0)
shot(["Kettle", "Mug", "Frame", "Clock"], os.path.join(ROOT, "preview_kitchen_frame.png"), 0.12, 1.8)
shot(["Silhouette", "Door", "Mirror"], os.path.join(ROOT, "preview_figure.png"), 0.4, 1.5)
shot(["Tv", "Monitor", "PcCase", "Lamp"], os.path.join(ROOT, "preview_electronics.png"), 0.25, 1.7)
shot(["Sofa", "Desk", "Chair", "Fridge", "Stove"], os.path.join(ROOT, "preview_furniture.png"), 0.35, 1.5)
shot(["Facade"], os.path.join(ROOT, "preview_facade.png"), 0.2, 1.15)
shot(["StreetLamp", "PlaygroundBench", "PlaygroundSlide", "PlaygroundCarousel"], os.path.join(ROOT, "preview_yard_props.png"), 0.8, 1.4)
