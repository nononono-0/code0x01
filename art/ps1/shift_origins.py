# Move the mesh origin up so the actor pivot can stay at the old cube center
# while the bottom of the prop still sits on the surface.
import bpy
import os

OUT = os.path.join(os.path.dirname(__file__), "fbx")
# meters: old actor Z minus the surface the bottom must touch
OFFSETS = {
    "Vhs": 0.09,
    "Tape": 0.08,
    "Radio": 0.08,
    "Frame": 0.14,
    "Phone": 0.05,
    "Kettle": 0.06,
    "Mug": 0.03,
    "Mirror": 0.725,
    "Silhouette": 0.675,
}

for name, dz in OFFSETS.items():
    obj = bpy.data.objects[name]
    zs = [v.co.z for v in obj.data.vertices]
    if min(zs) < -0.01:
        raise RuntimeError(name + " already shifted, min z " + str(min(zs)))
    for vert in obj.data.vertices:
        vert.co.z -= dz
    obj.data.update()
    print(name, "bottom", min(v.co.z for v in obj.data.vertices))

bpy.ops.object.select_all(action="DESELECT")
for name in OFFSETS:
    obj = bpy.data.objects[name]
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    path = os.path.join(OUT, name + ".fbx")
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
    )
    obj.select_set(False)
    print("exported", name)

bpy.ops.wm.save_mainfile()
