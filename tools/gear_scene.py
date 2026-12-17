"""Build a teaching model of a gear pair. Run in a fresh background Blender."""
from pathlib import Path
import math
import sys
import bpy
from mathutils import Vector

out = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
out.mkdir(parents=True, exist_ok=True)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 12
scene.cycles.use_denoising = True
scene.render.resolution_x, scene.render.resolution_y = 3840, 2160
scene.render.resolution_percentage = 100
scene.render.fps = 60
scene.world.color = (0.14, 0.17, 0.20)

def gear(name, teeth, x, phase, rgb):
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*rgb, 1)
    material.use_nodes = True
    shader = material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*rgb, 1)
    shader.inputs["Metallic"].default_value = 0.65
    shader.inputs["Roughness"].default_value = 0.28
    mesh = bpy.data.meshes.new(name)
    vertices, faces = [], []
    steps = teeth * 4
    for z, inner in [(-.18, True), (-.18, False), (.18, False), (.18, True)]:
        for i in range(steps):
            radius = teeth*.026 if inner else teeth*.060 + (.062 if i%4 in (1,2) else -.061)
            angle = 2*math.pi*i/steps + phase
            vertices.append((radius*math.cos(angle), radius*math.sin(angle), z))
    for ring in range(4):
        for i in range(steps):
            j = (i+1)%steps
            a, b = ring*steps, ((ring+1)%4)*steps
            faces.append((a+i,a+j,b+j,b+i))
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    obj.location.x = x
    obj.data.materials.append(material)
    bevel = obj.modifiers.new("Edge highlights", "BEVEL")
    bevel.width, bevel.segments = .018, 3
    obj.modifiers.new("Face normals", "WEIGHTED_NORMAL")
    return obj

large = gear("Driven gear · 28", 28, -.84, 0, (.05,.44,.47))
small = gear("Drive gear · 14", 14, 1.68, math.pi/14, (.92,.23,.07))
def aim(obj):
    obj.rotation_euler = (Vector((0,0,0)) - obj.location).to_track_quat("-Z","Y").to_euler()
for name, pos, energy in [("Key",(-3,2,6),750),("Rim",(4,3,3),620),("Fill",(0,-4,4),400)]:
    bpy.ops.object.light_add(type="AREA",location=pos)
    lamp=bpy.context.object
    lamp.name=name
    lamp.data.energy, lamp.data.shape, lamp.data.size=energy,"DISK",4
    aim(lamp)
bpy.ops.object.camera_add(location=(.4,-4.6,8.3))
cam=bpy.context.object
cam.data.type, cam.data.ortho_scale="ORTHO",10.2
cam.data.shift_y=.035
aim(cam)
scene.camera=cam
scene.render.film_transparent=True
scene.render.image_settings.color_mode="RGBA"
bpy.ops.object.select_all(action="DESELECT")
large.select_set(True)
small.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/"gears.glb"),use_selection=True,export_format="GLB")
scene.render.filepath="//gears.png"
for screen in bpy.data.screens:
    for area in screen.areas:
        for space in area.spaces:
            if space.type == "FILE_BROWSER" and space.params:
                # RNA stores this in a fixed buffer. Clear the residual bytes of its old path.
                space.params.directory = b"." * max(128, len(space.params.directory))
                space.params.directory = b"//"
bpy.ops.wm.save_as_mainfile(filepath=str(out/"gears.blend"))
bpy.ops.render.render(write_still=True)

