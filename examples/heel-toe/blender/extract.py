"""Export the selected shots from an edited Controls.blend into a local cache."""

from pathlib import Path
import bpy as b
import json
import numpy as np

base = Path(__file__).resolve().parent
src = base / "cache"
src.mkdir(exist_ok=True)
D = b.data
log = print
poses = json.loads((base / "shots.json").read_text(encoding="utf8"))
names = ["01  |  HEEL & TOE  ·  Pedals", "02  |  SHIFT  ·  Gear lever"]
material_names = [
    "Trim",
    "Clearcoat",
    "Metal",
    "Lettering",
    "Glass",
    "Brake light",
    "Mesh grille",
    "Lamps",
    "Circuit",
    "Skyline",
    "Kerbs",
    "Contact",
    "Skid marks",
    "Sidewall",
    "Forged alloy",
    "Disc",
]
assert D.images.get("Decals.png") and D.images["Decals.png"].packed_file
for action in D.actions:
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    x = np.empty(len(curve.keyframe_points), dtype="i4")
                    curve.keyframe_points.foreach_get("interpolation", x)
                    assert not np.any(x)
# Export actual Blender mesh loops to the GPU renderer, matching custom split normals and vertex paint.
meshdata = {}
for mesh in D.meshes:
    if mesh.color_attributes.get("Paint") is None:
        continue
    n = len(mesh.loops)
    assert n == 3 * len(mesh.polygons)
    buf = np.zeros((n, 12), dtype="f4")
    coords = np.empty(3 * len(mesh.vertices), dtype="f4")
    mesh.vertices.foreach_get("co", coords)
    index = np.empty(n, dtype="i4")
    mesh.loops.foreach_get("vertex_index", index)
    buf[:, :3] = coords.reshape(-1, 3)[index]
    normals = np.empty(n * 3, dtype="f4")
    mesh.corner_normals.foreach_get("vector", normals)
    buf[:, 3:6] = normals.reshape(-1, 3)
    rgba = np.empty(n * 4, dtype="f4")
    mesh.color_attributes["Paint"].data.foreach_get("color", rgba)
    col = rgba.reshape(-1, 4)[:, :3]
    buf[:, 6:9] = np.where(
        col <= 0.0031308, col * 12.92, 1.055 * col ** (1 / 2.4) - 0.055
    )
    kinds = np.empty(n // 3, dtype="i4")
    mesh.polygons.foreach_get("material_index", kinds)
    ids = np.array(
        [material_names.index(m.name.split("  /  ")[1]) for m in mesh.materials]
    )
    buf[:, 9] = np.repeat(ids[kinds], 3)
    if mesh.uv_layers.get("Decals"):
        uv = np.empty(n * 2, dtype="f4")
        mesh.uv_layers["Decals"].data.foreach_get("uv", uv)
        buf[:, 10:] = uv.reshape(-1, 2)
        buf[:, 11] = 1 - buf[:, 11]
    meshdata[mesh.name] = buf
np.savez(src / "blender.npz", **meshdata)
for i, nm in enumerate(names):
    sc = D.scenes[nm]
    b.context.window.scene = sc
    assert (sc.render.resolution_x, sc.render.resolution_y, sc.render.fps) == (
        3840,
        2160,
        60,
    )
    channel = {ob["source_channel"]: ob for ob in sc.objects if ob != sc.camera}
    for name, start, end in poses[i]["shots"]:
        records = []
        for n in range(start, end):
            sc.frame_set(n)
            cam = sc.camera
            visible = {
                k: [
                    ob.data.name,
                    [list(row) for row in ob.matrix_world],
                    ob.color[0] if k in ("Clutch", "Brake", "Throttle") else 0,
                ]
                for k, ob in channel.items()
                if not ob.hide_render
            }
            assert all(key in meshdata for key, m, v in visible.values())
            records.append(
                [[[list(row) for row in cam.matrix_world], cam.data.lens], visible]
            )
        (src / (name + ".motion")).write_text(
            json.dumps(records, separators=(",", ":")), encoding="utf8"
        )
        log(name, len(records), "frames")
