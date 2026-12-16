"""PS1/PS2 prop kit for the panel-block apartment. One mesh per object, <=400 tris.

Each mesh keeps vertex color and gets a small PNG texture: one cell per face,
painted with that face's color. No 4K maps.

Run:
  blender --background --factory-startup --python art/ps1/build_props.py
"""
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

ROOT = os.path.dirname(os.path.abspath(__file__))
FBX_DIR = os.path.join(ROOT, "fbx")
TEX_DIR = os.path.join(ROOT, "textures")
BLEND_PATH = os.path.join(ROOT, "code0x01_props.blend")
TRI_LIMIT = 400


def srgb_hex(h):
    h = h.lstrip("#")
    rgb = [int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]

    def f(u):
        return u / 12.92 if u <= 0.04045 else ((u + 0.055) / 1.055) ** 2.4

    return (f(rgb[0]), f(rgb[1]), f(rgb[2]), 1.0)


C = {
    "furn": srgb_hex("5C5148"),
    "furn_dark": srgb_hex("3E342C"),
    "door": srgb_hex("B08948"),
    "door_dark": srgb_hex("7A5A30"),
    "monitor": srgb_hex("161616"),
    "screen": srgb_hex("7D9A78"),
    "crt": srgb_hex("6E8A72"),
    "lamp": srgb_hex("F0D060"),
    "sil": srgb_hex("0C0C0C"),
    "sil_edge": srgb_hex("1A1A1A"),
    "mirror": srgb_hex("9EB4BC"),
    "mirror_frame": srgb_hex("4A433C"),
    "true_item": srgb_hex("C5D2B0"),
    "false_item": srgb_hex("B08A98"),
    "facade": srgb_hex("5A6974"),
    "facade_seam": srgb_hex("3E4852"),
    "win_dark": srgb_hex("1A2128"),
    "win_lit": srgb_hex("D7B16A"),
    "yard": srgb_hex("2C343C"),
    "metal": srgb_hex("8A8680"),
    "black": srgb_hex("101010"),
    "tape_body": srgb_hex("1C1A22"),
    "vhs_body": srgb_hex("2A2E28"),
    "window": srgb_hex("C8C2A8"),
    "reel": srgb_hex("6A5340"),
    "radio": srgb_hex("D9D3C0"),
    "radio_scale": srgb_hex("1E2420"),
    "phone": srgb_hex("4A4650"),
    "kettle": srgb_hex("E4E6DE"),
    "mug": srgb_hex("6E3A34"),
    "wood": srgb_hex("6B4A30"),
    "photo": srgb_hex("C4BBA8"),
    "person": srgb_hex("2A2428"),
    "skin": srgb_hex("C4A080"),
    "sink": srgb_hex("8E9290"),
    "play": srgb_hex("667068"),
    "leaf": srgb_hex("3E6B3A"),
    "spine": srgb_hex("8C3A3A"),
    "disc": srgb_hex("C5C8CE"),
    "paper": srgb_hex("E4DCC8"),
    "ink": srgb_hex("1A1C22"),
    "sky": srgb_hex("3A6EA5"),
    "drop": srgb_hex("2E7FBF"),
}


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0


def new_builder(name, collection):
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    bm = bmesh.new()
    layer = bm.loops.layers.color.new("Color")
    return obj, mesh, bm, layer


def add_quad(bm, layer, center, size_y, size_z, color):
    x, y, z = center
    hy = size_y * 0.5
    hz = size_z * 0.5
    verts = [
        bm.verts.new((x, y - hy, z - hz)),
        bm.verts.new((x, y + hy, z - hz)),
        bm.verts.new((x, y + hy, z + hz)),
        bm.verts.new((x, y - hy, z + hz)),
    ]
    face = bm.faces.new(verts)
    for loop in face.loops:
        loop[layer] = color


def add_disc(bm, layer, center, radius, depth, segments, color):
    before = len(bm.faces)
    res = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=True,
        segments=segments,
        radius1=radius,
        radius2=radius,
        depth=depth,
    )
    verts = res["verts"]
    bmesh.ops.rotate(
        bm,
        verts=verts,
        cent=Vector((0.0, 0.0, 0.0)),
        matrix=Matrix.Rotation(math.radians(90.0), 4, "Y"),
    )
    bmesh.ops.translate(bm, verts=verts, vec=Vector(center))
    for face in bm.faces[before:]:
        for loop in face.loops:
            loop[layer] = color
    return verts


def add_box(bm, layer, center, size, color, rot_axis=None, rot_angle=0.0):
    before = len(bm.faces)
    res = bmesh.ops.create_cube(bm, size=1.0)
    verts = res["verts"]
    # Blender 5 create_cube(size=1) is 1×1×1, centered. Scale by the full size.
    bmesh.ops.scale(bm, verts=verts, vec=size)
    bmesh.ops.translate(bm, verts=verts, vec=center)
    if rot_axis and rot_angle:
        bmesh.ops.rotate(
            bm,
            verts=verts,
            cent=Vector(center),
            matrix=Matrix.Rotation(rot_angle, 4, rot_axis),
        )
    for face in bm.faces[before:]:
        for loop in face.loops:
            loop[layer] = color
    return verts


def center_origin(obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    if bpy.context.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.origin_set(type="ORIGIN_GEOMETRY", center="BOUNDS")


def finish(obj, mesh, bm):
    bm.to_mesh(mesh)
    bm.free()
    for poly in mesh.polygons:
        poly.use_smooth = False
    mesh.update()
    tris = sum(len(p.vertices) - 2 for p in mesh.polygons)
    obj["tris"] = tris
    dims = tuple(round(v, 3) for v in obj.dimensions)
    print(f"{obj.name}: {tris} tris, {len(mesh.polygons)} faces, dim {dims}")
    if obj.name == "Vhs" and not (0.15 < obj.dimensions.y < 0.25):
        raise SystemExit(f"Vhs width {obj.dimensions.y}: cube scale is wrong")
    if tris > TRI_LIMIT:
        raise SystemExit(f"{obj.name} has {tris} tris, limit is {TRI_LIMIT}")
    if not mesh.color_attributes:
        raise SystemExit(f"{obj.name} has no vertex color")
    paint_texture(obj, mesh)
    return tris


def linear_to_srgb(channel):
    if channel <= 0.0031308:
        return 12.92 * channel
    return 1.055 * (channel ** (1.0 / 2.4)) - 0.055


def paint_texture(obj, mesh):
    faces = list(mesh.polygons)
    count = len(faces)
    cols = max(1, math.ceil(math.sqrt(count)))
    rows = max(1, math.ceil(count / cols))
    size = 64 if count <= 16 else 128 if count <= 100 else 256
    image = bpy.data.images.new(obj.name + "Tex", size, size, alpha=True)
    pixels = [0.04, 0.04, 0.045, 1.0] * (size * size)
    uv_layer = mesh.uv_layers.new(name="UVMap")
    cell_u = 1.0 / cols
    cell_v = 1.0 / rows
    pad_u = cell_u * 0.08
    pad_v = cell_v * 0.08
    color_attr = mesh.color_attributes["Color"]
    for index, poly in enumerate(faces):
        cx = index % cols
        cy = index // cols
        u0 = cx * cell_u + pad_u
        u1 = (cx + 1) * cell_u - pad_u
        v0 = cy * cell_v + pad_v
        v1 = (cy + 1) * cell_v - pad_v
        loops = list(poly.loop_indices)
        for corner, loop_index in enumerate(loops):
            if len(loops) == 4:
                uv_layer.data[loop_index].uv = ((u0, v0), (u1, v0), (u1, v1), (u0, v1))[corner]
            else:
                turns = corner / len(loops)
                ang = turns * math.tau
                uv_layer.data[loop_index].uv = (
                    (u0 + u1) * 0.5 + math.cos(ang) * (u1 - u0) * 0.5,
                    (v0 + v1) * 0.5 + math.sin(ang) * (v1 - v0) * 0.5,
                )
        red = green = blue = 0.0
        for loop_index in loops:
            sample = color_attr.data[loop_index].color
            red += sample[0]
            green += sample[1]
            blue += sample[2]
        scale = float(len(loops))
        red = linear_to_srgb(red / scale)
        green = linear_to_srgb(green / scale)
        blue = linear_to_srgb(blue / scale)
        x0 = max(0, min(size - 1, int(u0 * size)))
        x1 = max(x0 + 1, min(size, int(u1 * size)))
        y0 = max(0, min(size - 1, int(v0 * size)))
        y1 = max(y0 + 1, min(size, int(v1 * size)))
        for y in range(y0, y1):
            row = y * size
            for x in range(x0, x1):
                pixel = (row + x) * 4
                pixels[pixel] = red
                pixels[pixel + 1] = green
                pixels[pixel + 2] = blue
                pixels[pixel + 3] = 1.0
    image.pixels.foreach_set(pixels)
    image.update()
    os.makedirs(TEX_DIR, exist_ok=True)
    image.filepath_raw = os.path.join(TEX_DIR, f"{obj.name}.png")
    image.file_format = "PNG"
    image.save()
    image.pack()
    material = texture_material(obj.name, image)
    mesh.materials.clear()
    mesh.materials.append(material)


def texture_material(name, image):
    material = bpy.data.materials.new("M_" + name)
    material.use_nodes = True
    nodes = material.node_tree.nodes
    nodes.clear()
    output = nodes.new("ShaderNodeOutputMaterial")
    emission = nodes.new("ShaderNodeEmission")
    texture = nodes.new("ShaderNodeTexImage")
    texture.image = image
    emission.inputs["Strength"].default_value = 1.0
    material.node_tree.links.new(texture.outputs["Color"], emission.inputs["Color"])
    material.node_tree.links.new(emission.outputs["Emission"], output.inputs["Surface"])
    return material


def col(name):
    return bpy.data.collections.new(name)


def build_vhs(collection):
    obj, mesh, bm, layer = new_builder("Vhs", collection)
    add_box(bm, layer, (0, 0, 0.052), (0.028, 0.188, 0.104), C["vhs_body"])
    add_box(bm, layer, (0.018, 0, 0.050), (0.010, 0.130, 0.064), C["window"])
    add_box(bm, layer, (0.024, -0.034, 0.050), (0.006, 0.026, 0.026), C["reel"])
    add_box(bm, layer, (0.024, 0.034, 0.050), (0.006, 0.026, 0.026), C["reel"])
    add_box(bm, layer, (0.018, 0, 0.092), (0.008, 0.150, 0.014), C["true_item"])
    finish(obj, mesh, bm)


def build_tape(collection):
    obj, mesh, bm, layer = new_builder("Tape", collection)
    add_box(bm, layer, (0, 0, 0.032), (0.014, 0.10, 0.064), C["tape_body"])
    add_box(bm, layer, (0.010, 0, 0.034), (0.006, 0.032, 0.018), C["window"])
    add_box(bm, layer, (0.014, -0.012, 0.034), (0.004, 0.010, 0.010), C["reel"])
    add_box(bm, layer, (0.014, 0.012, 0.034), (0.004, 0.010, 0.010), C["reel"])
    finish(obj, mesh, bm)


def build_radio(collection):
    obj, mesh, bm, layer = new_builder("Radio", collection)
    add_box(bm, layer, (0, 0, 0.06), (0.08, 0.16, 0.12), C["radio"])
    add_box(bm, layer, (0.046, 0, 0.088), (0.012, 0.12, 0.026), C["radio_scale"])
    for y in (-0.045, -0.022, 0.0, 0.022, 0.045):
        add_box(bm, layer, (0.054, y, 0.088), (0.006, 0.004, 0.018), C["window"])
    add_box(bm, layer, (0.046, -0.045, 0.042), (0.012, 0.045, 0.040), C["furn_dark"])
    add_box(bm, layer, (0.050, 0.050, 0.045), (0.016, 0.016, 0.016), C["metal"])
    add_box(bm, layer, (0.0, 0.02, 0.20), (0.008, 0.008, 0.16), C["metal"])
    add_box(
        bm, layer, (0.0, 0.07, 0.27), (0.008, 0.10, 0.008), C["metal"], "X", math.radians(-25)
    )
    finish(obj, mesh, bm)


def build_phone(collection):
    obj, mesh, bm, layer = new_builder("Phone", collection)
    add_box(bm, layer, (0, 0, 0.025), (0.16, 0.10, 0.05), C["phone"])
    add_box(bm, layer, (0.02, 0.0, 0.045), (0.08, 0.055, 0.012), C["false_item"])
    for row in range(4):
        for col_i in range(3):
            add_box(
                bm,
                layer,
                (0.01 + (row - 1.5) * 0.018, (col_i - 1) * 0.016, 0.054),
                (0.012, 0.012, 0.008),
                C["window"],
            )
    add_box(bm, layer, (-0.02, 0.0, 0.09), (0.008, 0.008, 0.07), C["metal"])
    finish(obj, mesh, bm)


def build_frame(collection):
    obj, mesh, bm, layer = new_builder("Frame", collection)
    add_box(bm, layer, (0, 0, 0.14), (0.02, 0.20, 0.28), C["wood"])
    add_box(bm, layer, (0.012, 0, 0.14), (0.008, 0.15, 0.20), C["photo"])
    add_box(bm, layer, (0.018, 0, 0.105), (0.006, 0.09, 0.08), C["person"])
    add_box(bm, layer, (0.022, 0, 0.168), (0.006, 0.042, 0.048), C["skin"])
    add_box(bm, layer, (0, -0.04, 0.02), (0.08, 0.02, 0.04), C["wood"])
    finish(obj, mesh, bm)


def build_kettle(collection):
    obj, mesh, bm, layer = new_builder("Kettle", collection)
    add_box(bm, layer, (0, 0, 0.07), (0.12, 0.12, 0.12), C["kettle"])
    add_box(bm, layer, (0, 0, 0.135), (0.10, 0.10, 0.02), C["true_item"])
    add_box(bm, layer, (0, 0, 0.155), (0.03, 0.03, 0.02), C["black"])
    add_box(bm, layer, (0.08, 0, 0.08), (0.06, 0.04, 0.04), C["kettle"])
    finish(obj, mesh, bm)


def build_mug(collection):
    obj, mesh, bm, layer = new_builder("Mug", collection)
    add_box(bm, layer, (0, 0, 0.045), (0.08, 0.08, 0.09), C["mug"])
    add_box(bm, layer, (0, 0, 0.088), (0.07, 0.07, 0.012), C["false_item"])
    add_box(bm, layer, (0.055, 0, 0.045), (0.02, 0.012, 0.04), C["mug"])
    add_box(bm, layer, (0.045, 0, 0.07), (0.02, 0.012, 0.012), C["mug"])
    add_box(bm, layer, (0.045, 0, 0.02), (0.02, 0.012, 0.012), C["mug"])
    finish(obj, mesh, bm)


def build_mirror(collection):
    obj, mesh, bm, layer = new_builder("Mirror", collection)
    add_box(bm, layer, (0, 0, 0.72), (0.03, 0.50, 1.44), C["mirror_frame"])
    add_box(bm, layer, (0.020, 0, 0.72), (0.010, 0.42, 1.28), C["mirror"])
    finish(obj, mesh, bm)


def build_silhouette(collection):
    obj, mesh, bm, layer = new_builder("Silhouette", collection)
    add_box(bm, layer, (-0.06, 0, 0.42), (0.12, 0.10, 0.84), C["sil"])
    add_box(bm, layer, (0.06, 0, 0.42), (0.12, 0.10, 0.84), C["sil"])
    add_box(bm, layer, (0, 0, 1.20), (0.32, 0.18, 0.70), C["sil"])
    add_box(bm, layer, (-0.24, 0, 1.08), (0.12, 0.08, 0.52), C["sil_edge"])
    add_box(bm, layer, (0.24, 0, 1.02), (0.12, 0.08, 0.46), C["sil_edge"])
    add_box(bm, layer, (0, 0, 1.74), (0.16, 0.16, 0.26), C["sil"])
    finish(obj, mesh, bm)


def build_tv(collection):
    obj, mesh, bm, layer = new_builder("Tv", collection)
    add_box(bm, layer, (0.0, 0, 0.28), (0.32, 0.72, 0.52), C["monitor"])
    add_box(bm, layer, (0.17, 0, 0.30), (0.02, 0.52, 0.38), C["crt"])
    add_box(bm, layer, (0.18, 0.30, 0.16), (0.02, 0.04, 0.04), C["metal"])
    add_box(bm, layer, (0.18, 0.30, 0.24), (0.02, 0.04, 0.04), C["metal"])
    add_box(bm, layer, (0.18, -0.30, 0.12), (0.02, 0.06, 0.10), C["furn_dark"])
    add_box(bm, layer, (0, 0, 0.02), (0.16, 0.40, 0.04), C["furn_dark"])
    finish(obj, mesh, bm)


def build_tv_stand(collection):
    obj, mesh, bm, layer = new_builder("TvStand", collection)
    add_box(bm, layer, (0, 0, 0.16), (0.40, 1.20, 0.32), C["furn"])
    add_box(bm, layer, (0.20, -0.28, 0.16), (0.02, 0.36, 0.22), C["furn_dark"])
    add_box(bm, layer, (0.20, 0.28, 0.16), (0.02, 0.36, 0.22), C["furn_dark"])
    add_box(bm, layer, (0, 0, 0.34), (0.42, 1.30, 0.04), C["furn_dark"])
    finish(obj, mesh, bm)


def build_sofa(collection):
    obj, mesh, bm, layer = new_builder("Sofa", collection)
    add_box(bm, layer, (0.10, 0, 0.20), (0.70, 1.50, 0.40), C["furn"])
    add_box(bm, layer, (-0.22, 0, 0.48), (0.16, 1.46, 0.48), C["furn_dark"])
    add_box(bm, layer, (0.10, -0.72, 0.32), (0.70, 0.12, 0.28), C["furn_dark"])
    add_box(bm, layer, (0.10, 0.72, 0.32), (0.70, 0.12, 0.28), C["furn_dark"])
    finish(obj, mesh, bm)


def build_shelf(collection):
    obj, mesh, bm, layer = new_builder("Shelf", collection)
    add_box(bm, layer, (0, 0, 0.02), (0.22, 0.70, 0.04), C["furn"])
    add_box(bm, layer, (-0.09, -0.32, -0.04), (0.04, 0.04, 0.08), C["furn_dark"])
    add_box(bm, layer, (-0.09, 0.32, -0.04), (0.04, 0.04, 0.08), C["furn_dark"])
    finish(obj, mesh, bm)


def build_nightstand(collection):
    obj, mesh, bm, layer = new_builder("Nightstand", collection)
    add_box(bm, layer, (0, 0, 0.24), (0.40, 0.40, 0.48), C["furn"])
    add_box(bm, layer, (0.20, 0, 0.30), (0.02, 0.32, 0.14), C["furn_dark"])
    add_box(bm, layer, (0.20, 0, 0.12), (0.02, 0.32, 0.14), C["furn_dark"])
    finish(obj, mesh, bm)


def build_desk(collection):
    obj, mesh, bm, layer = new_builder("Desk", collection)
    add_box(bm, layer, (0, 0, 0.72), (0.70, 1.05, 0.05), C["furn"])
    add_box(bm, layer, (-0.28, -0.48, 0.36), (0.05, 0.05, 0.72), C["furn_dark"])
    add_box(bm, layer, (-0.28, 0.48, 0.36), (0.05, 0.05, 0.72), C["furn_dark"])
    add_box(bm, layer, (0.28, -0.48, 0.36), (0.05, 0.05, 0.72), C["furn_dark"])
    add_box(bm, layer, (0.28, 0.48, 0.36), (0.05, 0.05, 0.72), C["furn_dark"])
    finish(obj, mesh, bm)


def build_chair(collection):
    obj, mesh, bm, layer = new_builder("Chair", collection)
    add_box(bm, layer, (0, 0, 0.44), (0.36, 0.36, 0.04), C["furn"])
    add_box(bm, layer, (0, -0.17, 0.66), (0.32, 0.04, 0.44), C["furn"])
    for x in (-0.15, 0.15):
        for y in (-0.15, 0.15):
            add_box(bm, layer, (x, y, 0.22), (0.04, 0.04, 0.44), C["furn_dark"])
    finish(obj, mesh, bm)


def build_monitor(collection):
    obj, mesh, bm, layer = new_builder("Monitor", collection)
    add_box(bm, layer, (0.0, 0, 0.22), (0.28, 0.42, 0.34), C["monitor"])
    add_box(bm, layer, (0.15, 0, 0.24), (0.02, 0.30, 0.22), C["screen"])
    add_box(bm, layer, (0.04, 0, 0.04), (0.16, 0.16, 0.04), C["furn_dark"])
    add_box(bm, layer, (0.02, 0, 0.08), (0.06, 0.06, 0.08), C["monitor"])
    finish(obj, mesh, bm)


def build_pc(collection):
    obj, mesh, bm, layer = new_builder("PcCase", collection)
    add_box(bm, layer, (0, 0, 0.20), (0.42, 0.20, 0.40), C["monitor"])
    add_box(bm, layer, (0.21, 0, 0.28), (0.02, 0.12, 0.04), C["metal"])
    add_box(bm, layer, (0.22, 0, 0.12), (0.02, 0.03, 0.03), C["lamp"])
    finish(obj, mesh, bm)


def build_lamp(collection):
    obj, mesh, bm, layer = new_builder("Lamp", collection)
    add_box(bm, layer, (0, 0, 0.02), (0.14, 0.14, 0.04), C["furn_dark"])
    add_box(bm, layer, (0, 0, 0.18), (0.03, 0.03, 0.28), C["metal"])
    add_box(bm, layer, (0, 0, 0.36), (0.16, 0.16, 0.10), C["lamp"])
    finish(obj, mesh, bm)


def build_clock(collection):
    obj, mesh, bm, layer = new_builder("Clock", collection)
    add_box(bm, layer, (0, 0, 0.06), (0.06, 0.14, 0.12), C["monitor"])
    add_box(bm, layer, (-0.02, 0, 0.07), (0.01, 0.10, 0.08), C["win_dark"])
    add_box(bm, layer, (-0.028, 0.0, 0.08), (0.006, 0.006, 0.03), C["lamp"])
    add_box(bm, layer, (-0.028, 0.012, 0.07), (0.006, 0.03, 0.006), C["lamp"])
    finish(obj, mesh, bm)


def build_counter(collection):
    obj, mesh, bm, layer = new_builder("KitchenCounter", collection)
    add_box(bm, layer, (0, 0, 0.42), (0.58, 1.10, 0.84), C["furn"])
    add_box(bm, layer, (0, 0, 0.86), (0.60, 1.15, 0.04), C["furn_dark"])
    add_box(bm, layer, (-0.02, -0.15, 0.85), (0.28, 0.36, 0.02), C["sink"])
    add_box(bm, layer, (0.30, 0.35, 0.50), (0.02, 0.40, 0.28), C["furn_dark"])
    finish(obj, mesh, bm)


def build_stove(collection):
    obj, mesh, bm, layer = new_builder("Stove", collection)
    add_box(bm, layer, (0, 0, 0.40), (0.55, 0.45, 0.80), C["monitor"])
    add_box(bm, layer, (0, 0, 0.82), (0.56, 0.46, 0.04), C["metal"])
    for x in (-0.12, 0.12):
        for y in (-0.10, 0.10):
            add_box(bm, layer, (x, y, 0.85), (0.12, 0.12, 0.015), C["black"])
    add_box(bm, layer, (-0.24, 0, 0.45), (0.02, 0.08, 0.16), C["furn_dark"])
    finish(obj, mesh, bm)


def build_fridge(collection):
    obj, mesh, bm, layer = new_builder("Fridge", collection)
    add_box(bm, layer, (0, 0, 0.75), (0.58, 0.55, 1.50), C["yard"])
    add_box(bm, layer, (0.29, 0, 1.05), (0.02, 0.48, 0.70), C["facade"])
    add_box(bm, layer, (0.29, 0, 0.40), (0.02, 0.48, 0.55), C["facade_seam"])
    add_box(bm, layer, (0.31, 0.18, 0.85), (0.02, 0.03, 0.16), C["metal"])
    finish(obj, mesh, bm)


def build_table(collection):
    obj, mesh, bm, layer = new_builder("KitchenTable", collection)
    add_box(bm, layer, (0, 0, 0.72), (0.70, 0.70, 0.05), C["furn"])
    for x in (-0.30, 0.30):
        for y in (-0.30, 0.30):
            add_box(bm, layer, (x, y, 0.36), (0.05, 0.05, 0.72), C["furn_dark"])
    finish(obj, mesh, bm)


def build_door(collection, name, width, height):
    obj, mesh, bm, layer = new_builder(name, collection)
    body = C["door"] if name == "Door" else C["furn"]
    panel = C["door_dark"] if name == "Door" else C["furn_dark"]
    add_box(bm, layer, (0, 0, height * 0.5), (0.05, width, height), body)
    add_box(bm, layer, (0.02, 0, height * 0.62), (0.012, width * 0.72, height * 0.28), panel)
    add_box(bm, layer, (0.02, 0, height * 0.28), (0.012, width * 0.72, height * 0.22), panel)
    if name == "Door":
        add_box(bm, layer, (0.04, width * 0.32, 1.0), (0.04, 0.08, 0.14), C["metal"])
        add_box(bm, layer, (0.04, 0, 1.55), (0.03, 0.05, 0.05), C["black"])
    else:
        add_box(bm, layer, (0.03, width * 0.32, 1.0), (0.02, 0.03, 0.10), C["metal"])
    finish(obj, mesh, bm)


def build_window(collection, name, width, height):
    obj, mesh, bm, layer = new_builder(name, collection)
    t = 0.05
    add_box(bm, layer, (0, 0, height - t * 0.5), (0.08, width, t), C["furn"])
    add_box(bm, layer, (0, 0, t * 0.5), (0.08, width, t), C["furn"])
    add_box(bm, layer, (0, -width * 0.5 + t * 0.5, height * 0.5), (0.08, t, height), C["furn"])
    add_box(bm, layer, (0, width * 0.5 - t * 0.5, height * 0.5), (0.08, t, height), C["furn"])
    add_box(bm, layer, (0, 0, height * 0.5), (0.06, t, height - t * 2), C["furn_dark"])
    finish(obj, mesh, bm)


def build_sill(collection, name, width):
    obj, mesh, bm, layer = new_builder(name, collection)
    add_box(bm, layer, (0.06, 0, 0.02), (0.22, width, 0.04), C["furn"])
    finish(obj, mesh, bm)


def build_lamp_post(collection):
    obj, mesh, bm, layer = new_builder("StreetLamp", collection)
    add_box(bm, layer, (0, 0, 2.55), (0.10, 0.10, 5.10), C["furn_dark"])
    add_box(bm, layer, (0.15, 0, 5.05), (0.40, 0.16, 0.08), C["monitor"])
    add_box(bm, layer, (0.15, 0, 4.98), (0.32, 0.12, 0.04), C["lamp"])
    finish(obj, mesh, bm)


def build_facade(collection):
    obj, mesh, bm, layer = new_builder("Facade", collection)
    width, height, depth = 24.0, 15.0, 0.35
    add_box(bm, layer, (0, 0, height * 0.5), (depth, width, height), C["facade"])
    cols, floors = 10, 5
    win_w, win_h = 1.15, 1.45
    for floor in range(floors):
        z = 1.6 + floor * 2.7
        for i in range(cols):
            y = -width * 0.5 + (i + 0.5) * (width / cols)
            lit = (floor + i) % 4 == 0
            color = C["win_lit"] if lit else C["win_dark"]
            add_quad(bm, layer, (depth * 0.5 + 0.02, y, z), win_w, win_h, color)
    for i in range(1, 4):
        y = -width * 0.5 + i * (width / 3.0)
        add_box(bm, layer, (depth * 0.5 + 0.005, y, height * 0.5), (0.01, 0.08, height), C["facade_seam"])
    finish(obj, mesh, bm)


def build_bench(collection):
    obj, mesh, bm, layer = new_builder("PlaygroundBench", collection)
    add_box(bm, layer, (0, 0, 0.45), (0.40, 1.40, 0.06), C["play"])
    add_box(bm, layer, (-0.16, 0, 0.62), (0.06, 1.40, 0.28), C["furn_dark"])
    for y in (-0.55, 0.55):
        add_box(bm, layer, (0, y, 0.22), (0.08, 0.08, 0.44), C["furn_dark"])
    finish(obj, mesh, bm)


def build_slide(collection):
    obj, mesh, bm, layer = new_builder("PlaygroundSlide", collection)
    add_box(bm, layer, (0, 0, 0.15), (0.7, 0.7, 0.3), C["play"])
    add_box(bm, layer, (0.15, 0, 0.7), (0.08, 0.08, 0.9), C["metal"])
    add_box(bm, layer, (-0.15, 0, 0.7), (0.08, 0.08, 0.9), C["metal"])
    add_box(bm, layer, (0, 0, 1.15), (0.5, 0.5, 0.06), C["play"])
    add_box(
        bm, layer, (-0.45, 0, 0.62), (1.15, 0.36, 0.06), C["door"], "Y", math.radians(-28)
    )
    finish(obj, mesh, bm)


def build_carousel(collection):
    obj, mesh, bm, layer = new_builder("PlaygroundCarousel", collection)
    add_box(bm, layer, (0, 0, 0.15), (0.12, 0.12, 0.30), C["metal"])
    add_box(bm, layer, (0, 0, 0.32), (1.1, 1.1, 0.06), C["play"])
    for i in range(4):
        ang = i * math.pi / 2
        add_box(
            bm,
            layer,
            (math.cos(ang) * 0.42, math.sin(ang) * 0.42, 0.48),
            (0.08, 0.28, 0.28),
            C["door"],
            "Z",
            ang,
        )
    finish(obj, mesh, bm)


def build_wall_clock(collection):
    obj, mesh, bm, layer = new_builder("WallClock", collection)
    add_disc(bm, layer, (0.0, 0, 0.16), 0.15, 0.028, 12, C["furn_dark"])
    add_disc(bm, layer, (0.018, 0, 0.16), 0.122, 0.012, 12, C["paper"])
    add_box(bm, layer, (0.030, 0, 0.16), (0.010, 0.018, 0.018), C["spine"])
    add_box(bm, layer, (0.032, 0.0, 0.205), (0.008, 0.012, 0.09), C["ink"])
    add_box(bm, layer, (0.032, 0.04, 0.155), (0.008, 0.07, 0.016), C["ink"])
    for index in range(12):
        angle = index * math.pi / 6.0
        reach = 0.102
        y = math.sin(angle) * reach
        z = 0.16 + math.cos(angle) * reach
        mark = (0.008, 0.012, 0.028) if index % 3 == 0 else (0.006, 0.01, 0.016)
        add_box(bm, layer, (0.030, y, z), mark, C["ink"], "X", -angle)
    finish(obj, mesh, bm)
    center_origin(obj)


def build_calendar(collection):
    obj, mesh, bm, layer = new_builder("Calendar", collection)
    add_box(bm, layer, (0, 0, 0.20), (0.02, 0.30, 0.40), C["paper"])
    add_box(bm, layer, (0.014, 0, 0.36), (0.012, 0.30, 0.06), C["door"])
    for row in range(4):
        for col_i in range(5):
            mark = C["ink"] if (row + col_i) % 5 else C["door"]
            add_box(
                bm,
                layer,
                (0.016, (col_i - 2) * 0.05, 0.24 - row * 0.07),
                (0.008, 0.03, 0.04),
                mark,
            )
    finish(obj, mesh, bm)
    center_origin(obj)


def build_cds(collection):
    obj, mesh, bm, layer = new_builder("Cds", collection)
    for index, z in enumerate((0.012, 0.028, 0.044)):
        shift = (index - 1) * 0.012
        add_box(bm, layer, (0, shift, z), (0.14, 0.14, 0.012), C["disc"])
        add_box(bm, layer, (0, shift, z + 0.008), (0.03, 0.03, 0.008), C["ink"])
    finish(obj, mesh, bm)
    center_origin(obj)


def add_bolt(bm, layer, x, color):
    # One filled zigzag, the ordinary warning-sign bolt.
    raw = [(13, 0), (0, 14), (8, 14), (3, 24), (16, 10), (8, 10)]
    width, height = 0.20, 0.34
    ys = [p[0] for p in raw]
    zs = [p[1] for p in raw]
    y_mid = (min(ys) + max(ys)) * 0.5
    z_mid = (min(zs) + max(zs)) * 0.5
    y_span = max(ys) - min(ys)
    z_span = max(zs) - min(zs)
    pts = []
    for sy, sz in raw:
        pts.append(((sy - y_mid) / y_span * width, 0.28 - (sz - z_mid) / z_span * height))
    area = 0.0
    for index, (y, z) in enumerate(pts):
        y2, z2 = pts[(index + 1) % len(pts)]
        area += y * z2 - y2 * z
    if area < 0.0:
        pts.reverse()
    verts = [bm.verts.new((x, y, z)) for y, z in pts]
    face = bm.faces.new(verts)
    for loop in face.loops:
        loop[layer] = color


def build_panel(collection):
    obj, mesh, bm, layer = new_builder("Panel", collection)
    add_box(bm, layer, (0, 0, 0.28), (0.05, 0.36, 0.56), C["metal"])
    add_box(bm, layer, (0.028, 0, 0.28), (0.012, 0.30, 0.48), C["furn_dark"])
    add_bolt(bm, layer, 0.040, C["lamp"])
    finish(obj, mesh, bm)
    center_origin(obj)


def build_alarm(collection):
    obj, mesh, bm, layer = new_builder("Alarm", collection)
    add_box(bm, layer, (0, 0, 0.05), (0.10, 0.10, 0.08), C["paper"])
    add_box(bm, layer, (0.028, 0, 0.055), (0.012, 0.055, 0.05), C["ink"])
    add_box(bm, layer, (0.038, 0, 0.068), (0.008, 0.008, 0.028), C["lamp"])
    add_box(bm, layer, (0.038, 0.014, 0.050), (0.008, 0.024, 0.008), C["lamp"])
    add_box(bm, layer, (0.044, 0, 0.055), (0.006, 0.012, 0.012), C["spine"])
    add_box(bm, layer, (0, -0.07, 0.10), (0.04, 0.04, 0.04), C["metal"])
    add_box(bm, layer, (0, 0.07, 0.10), (0.04, 0.04, 0.04), C["metal"])
    add_box(bm, layer, (0, 0, 0.125), (0.02, 0.10, 0.02), C["metal"])
    add_box(bm, layer, (0, -0.03, 0.012), (0.04, 0.02, 0.024), C["furn_dark"])
    add_box(bm, layer, (0, 0.03, 0.012), (0.04, 0.02, 0.024), C["furn_dark"])
    finish(obj, mesh, bm)


POSTER_PIXELS = (
    "BBBBBBBBBBBB",
    "BBBBBYYBBBBB",
    "BBBYYYYYBBBB",
    "BBBBBYYBBBBW",
    "BBBBBBBBBBBB",
    "BBBBBBBBBBBB",
    "BBBBBBGGGGBB",
    "BBBGGGGGGGGB",
    "BBGGGGGGGGGG",
    "BBBBBBGGGBBB",
    "BBKKKKKKKKBB",
    "BBKWWKKWWKBB",
    "BBKWWKKWWKBB",
    "BBKKKKKKKKBB",
    "BBKKKKKKKKBB",
    "GGGGGGGGGGGG",
)


def build_poster(collection):
    obj, mesh, bm, layer = new_builder("Poster", collection)
    add_box(bm, layer, (0, 0, 0.24), (0.012, 0.36, 0.48), C["ink"])
    pixel = {"B": C["sky"], "Y": C["lamp"], "W": C["paper"], "G": C["leaf"], "K": C["furn_dark"]}
    rows = len(POSTER_PIXELS)
    cols = len(POSTER_PIXELS[0])
    width, height = 0.32, 0.42
    cell_y = width / cols
    cell_z = height / rows
    top = 0.24 + height * 0.5
    left = width * 0.5
    for row, line in enumerate(POSTER_PIXELS):
        for col, mark in enumerate(line):
            add_quad(
                bm,
                layer,
                (0.012, left - (col + 0.5) * cell_y, top - (row + 0.5) * cell_z),
                cell_y * 0.96,
                cell_z * 0.96,
                pixel[mark],
            )
    finish(obj, mesh, bm)
    center_origin(obj)


def build_books(collection):
    obj, mesh, bm, layer = new_builder("Books", collection)
    spines = (C["spine"], C["door"], C["wood"], C["false_item"])
    for index, color in enumerate(spines):
        add_box(bm, layer, (0, (index - 1.5) * 0.045, 0.09), (0.14, 0.04, 0.18), color)
        add_box(bm, layer, (0.04, (index - 1.5) * 0.045, 0.09), (0.02, 0.028, 0.14), C["paper"])
    finish(obj, mesh, bm)


def build_ficus(collection):
    obj, mesh, bm, layer = new_builder("Ficus", collection)
    add_box(bm, layer, (0, 0, 0.04), (0.12, 0.12, 0.08), C["wood"])
    add_box(bm, layer, (0, 0, 0.16), (0.03, 0.03, 0.16), C["furn_dark"])
    for y, z, sx in ((-0.06, 0.26, 0.10), (0.05, 0.30, 0.12), (0.0, 0.22, 0.14), (-0.02, 0.34, 0.08)):
        add_box(bm, layer, (0, y, z), (0.02, sx, 0.06), C["leaf"])
    finish(obj, mesh, bm)


def build_cactus(collection):
    obj, mesh, bm, layer = new_builder("Cactus", collection)
    add_box(bm, layer, (0, 0, 0.03), (0.09, 0.09, 0.06), C["wood"])
    add_box(bm, layer, (0, 0, 0.12), (0.07, 0.07, 0.14), C["leaf"])
    add_box(bm, layer, (-0.05, 0, 0.14), (0.04, 0.04, 0.08), C["leaf"])
    add_box(bm, layer, (0.05, 0, 0.12), (0.04, 0.04, 0.07), C["leaf"])
    for y, z in ((-0.02, 0.20), (0.02, 0.18), (0, 0.16), (-0.04, 0.15)):
        add_box(bm, layer, (0.04, y, z), (0.012, 0.012, 0.02), C["true_item"])
    finish(obj, mesh, bm)


def build_meter(collection):
    obj, mesh, bm, layer = new_builder("Meter", collection)
    add_box(bm, layer, (0, 0, 0.13), (0.07, 0.18, 0.26), C["metal"])
    add_disc(bm, layer, (0.040, 0, 0.16), 0.055, 0.012, 10, C["ink"])
    add_disc(bm, layer, (0.048, 0, 0.16), 0.042, 0.008, 10, C["paper"])
    for index in range(8):
        angle = index * math.pi / 4.0
        reach = 0.032
        add_box(
            bm,
            layer,
            (0.056, math.sin(angle) * reach, 0.16 + math.cos(angle) * reach),
            (0.005, 0.006, 0.014),
            C["ink"],
            "X",
            -angle,
        )
    add_box(bm, layer, (0.058, 0.016, 0.182), (0.006, 0.010, 0.046), C["ink"], "X", math.radians(-35))
    add_box(bm, layer, (0.060, 0, 0.078), (0.008, 0.032, 0.038), C["drop"])
    add_box(bm, layer, (0.060, 0, 0.102), (0.008, 0.016, 0.016), C["drop"])
    add_box(bm, layer, (0, 0, 0.30), (0.04, 0.04, 0.10), C["furn_dark"])
    finish(obj, mesh, bm)


def preview_material():
    mat = bpy.data.materials.new("M_PreviewVertex")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emit = nt.nodes.new("ShaderNodeEmission")
    attr = nt.nodes.new("ShaderNodeVertexColor")
    attr.layer_name = "Color"
    emit.inputs["Strength"].default_value = 1.0
    nt.links.new(attr.outputs["Color"], emit.inputs["Color"])
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return mat


def assign_preview(mat):
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            obj.data.materials.append(mat)


def export_fbx():
    os.makedirs(FBX_DIR, exist_ok=True)
    for obj in list(bpy.data.objects):
        if obj.type != "MESH":
            continue
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        path = os.path.join(FBX_DIR, f"{obj.name}.fbx")
        bpy.ops.export_scene.fbx(
            filepath=path,
            use_selection=True,
            apply_unit_scale=True,
            apply_scale_options="FBX_SCALE_ALL",
            axis_forward="-Y",
            axis_up="Z",
            mesh_smooth_type="FACE",
            use_mesh_modifiers=False,
            colors_type="SRGB",
            object_types={"MESH"},
            path_mode="COPY",
            embed_textures=True,
        )


def lineup():
    order = [
        "Vhs", "Tape", "Radio", "Phone", "Frame", "Kettle", "Mug",
        "Mirror", "Silhouette", "Clock", "WallClock", "Calendar", "Cds",
        "Panel", "Alarm", "Poster", "Books", "Ficus", "Cactus", "Meter",
        "Lamp", "Monitor", "PcCase",
        "Chair", "Nightstand", "Tv", "Shelf", "Door", "BathroomDoor",
        "WindowFrame", "KitchenWindowFrame", "Stove", "Fridge",
        "KitchenCounter", "KitchenTable", "Desk", "Sofa", "TvStand",
        "StreetLamp", "PlaygroundBench", "PlaygroundSlide", "PlaygroundCarousel",
        "Facade",
    ]
    x = 0.0
    for name in order:
        obj = bpy.data.objects[name]
        span = obj.dimensions.y + 0.35
        obj.location.x = 0
        obj.location.y = x + obj.dimensions.y * 0.5
        obj.location.z = 0
        x += span


def look_at(camera, target):
    direction = target - camera.location
    camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def render_range(names, path, lens):
    for obj in bpy.data.objects:
        obj.hide_render = obj.name not in names
    bpy.context.view_layer.update()
    points = []
    for name in names:
        obj = bpy.data.objects[name]
        for corner in obj.bound_box:
            points.append(obj.matrix_world @ Vector(corner))
    center = sum(points, Vector()) / len(points)
    span = max((p - center).length for p in points)
    cam = bpy.context.scene.camera
    cam.location = center + Vector((span * 1.15, -span * 1.35, span * 0.72))
    cam.data.lens = lens
    look_at(cam, center + Vector((0, 0, span * 0.05)))
    scene = bpy.context.scene
    scene.render.filepath = path
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900
    bpy.ops.render.render(write_still=True)
    for obj in bpy.data.objects:
        obj.hide_render = False


def main():
    clear_scene()
    targets = col("PhotoTargets")
    furn = col("Set")
    yard = col("Yard")
    for c in (targets, furn, yard):
        bpy.context.scene.collection.children.link(c)

    for fn in (
        build_vhs, build_tape, build_radio, build_phone, build_frame,
        build_kettle, build_mug, build_mirror, build_silhouette,
        build_wall_clock, build_calendar, build_cds, build_panel, build_alarm,
        build_poster, build_books, build_ficus, build_cactus, build_meter,
    ):
        fn(targets)
    for fn in (
        build_tv, build_tv_stand, build_sofa, build_shelf, build_nightstand,
        build_desk, build_chair, build_monitor, build_pc, build_lamp, build_clock,
        build_counter, build_stove, build_fridge, build_table, build_bench,
        build_slide, build_carousel,
    ):
        fn(furn)
    build_door(furn, "Door", 0.80, 2.05)
    build_door(furn, "BathroomDoor", 0.70, 2.00)
    build_window(furn, "WindowFrame", 1.50, 1.40)
    build_window(furn, "KitchenWindowFrame", 1.30, 1.40)
    build_sill(furn, "Sill", 1.50)
    build_lamp_post(yard)
    build_facade(yard)

    lineup()

    scene = bpy.context.scene
    cam_data = bpy.data.cameras.new("PreviewCam")
    cam = bpy.data.objects.new("PreviewCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    world = bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.02, 0.022, 0.028, 1)
    bg.inputs["Strength"].default_value = 1.0

    engine = None
    for candidate in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            scene.render.engine = candidate
            engine = candidate
            break
        except TypeError:
            continue
    if engine is None:
        scene.render.engine = "CYCLES"
        scene.cycles.samples = 16
    scene.render.image_settings.file_format = "PNG"
    print("render engine", scene.render.engine)

    small = [
        "Vhs", "Tape", "Radio", "Phone", "Frame", "Kettle", "Mug", "Clock", "Lamp",
    ]
    fresh = [
        "WallClock", "Calendar", "Cds", "Panel", "Alarm",
        "Poster", "Books", "Ficus", "Cactus", "Meter",
    ]
    rooms = [
        "Mirror", "Silhouette", "Monitor", "PcCase", "Chair", "Nightstand", "Tv",
        "Shelf", "Door", "BathroomDoor", "WindowFrame", "Stove", "Fridge",
        "KitchenCounter", "KitchenTable", "Desk", "Sofa", "TvStand",
    ]
    big = ["StreetLamp", "Facade", "PlaygroundBench", "PlaygroundSlide", "PlaygroundCarousel"]
    render_range(small, os.path.join(ROOT, "preview_targets.png"), 50)
    render_range(fresh, os.path.join(ROOT, "preview_new_targets.png"), 50)
    render_range(rooms, os.path.join(ROOT, "preview_rooms.png"), 35)
    render_range(big, os.path.join(ROOT, "preview_yard.png"), 35)

    # File on disk keeps objects at the origin. The lineup was only for the preview.
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            obj.location = (0, 0, 0)
            obj.hide_render = False

    export_fbx()
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    print("saved", BLEND_PATH)


if __name__ == "__main__":
    main()
