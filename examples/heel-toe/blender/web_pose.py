"""Export shot 31 from Controls.blend as geometry and discrete, per-frame poses."""

import bpy
import json
from pathlib import Path
import sys
from mathutils import Matrix

scene = bpy.data.scenes["01  |  HEEL & TOE  ·  Pedals"]
bpy.context.window.scene = scene
start = scene.timeline_markers["31_Pedals"].frame
end = scene.timeline_markers["32_Pedals"].frame
objects = [o for o in scene.objects if o.type == "MESH"]
dest = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
if dest.exists():
    raise FileExistsError(dest)
poses = {o.name: [] for o in objects}
to_y_up = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
for frame in range(start, end):
    scene.frame_set(frame)
    for obj in objects:
        matrix = to_y_up @ obj.matrix_world @ to_y_up.transposed()
        poses[obj.name].append([round(value, 6) for row in matrix for value in row])

scene.frame_set(start)
bpy.ops.object.select_all(action="DESELECT")
# Export a static mesh with exact poses stored as extras. Only the in-memory copy is changed.
for obj in objects:
    obj.select_set(True)
    obj["studioFrames"] = json.dumps(poses[obj.name], separators=(",", ":"))
    if obj.data.get("webMaterials"):
        continue
    for index, slot in enumerate(obj.material_slots):
        original = slot.material.name
        mat = bpy.data.materials.new("Web " + original)
        mat.use_nodes = True
        nodes = mat.node_tree.nodes
        shader = nodes.get("Principled BSDF")
        shader.inputs["Roughness"].default_value = 0.64
        if "Lettering" in original:
            color = nodes.new("ShaderNodeTexImage")
            color.image = bpy.data.images["Decals.png"]
        else:
            color = nodes.new("ShaderNodeVertexColor")
            color.layer_name = "Paint"
        mat.node_tree.links.new(color.outputs["Color"], shader.inputs["Base Color"])
        obj.data.materials[index] = mat
    obj.data["webMaterials"] = True
bpy.ops.export_scene.gltf(
    filepath=str(dest),
    export_format="GLB",
    use_selection=True,
    export_animations=False,
    export_extras=True,
    export_yup=True,
)
