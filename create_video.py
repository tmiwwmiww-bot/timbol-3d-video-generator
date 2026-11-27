import bpy, math, os
from mathutils import Vector

OUT = os.path.abspath("output/timbol_turbocharger.mp4")
W, H, FPS, SECONDS = 540, 960, 12, 5

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene

try:
    scene.render.engine = "BLENDER_EEVEE_NEXT"
except:
    scene.render.engine = "BLENDER_EEVEE"

scene.render.resolution_x = W
scene.render.resolution_y = H
scene.render.resolution_percentage = 100
scene.render.fps = FPS
scene.frame_start = 1
scene.frame_end = FPS * SECONDS
scene.render.image_settings.file_format = "FFMPEG"
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"
scene.render.ffmpeg.constant_rate_factor = "MEDIUM"
scene.render.filepath = OUT
scene.render.film_transparent = False
scene.world.color = (0.008, 0.018, 0.028)
scene.view_settings.view_transform = "AgX"

def mat(name, color, metallic=0.0, rough=0.35, emission=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Metallic"].default_value = metallic
    bs.inputs["Roughness"].default_value = rough
    if emission:
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = emission
    return m

steel = mat("Gunmetal", (0.10, 0.17, 0.21), 0.8, 0.24)
gold = mat("Hot turbine alloy", (0.95, 0.31, 0.055), 0.7, 0.22, 0.12)
blue = mat("Compressed air blue", (0.025, 0.35, 0.9), 0.25, 0.22, 0.7)
cream = mat("Warm ivory text", (1.0, 0.91, 0.72), 0, 0.4)
bgmat = mat("Deep teal background", (0.006, 0.025, 0.035), 0, 0.8)

bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 3, 0))
bpy.context.object.data.materials.append(bgmat)

bpy.ops.mesh.primitive_torus_add(
    major_radius=1.28, minor_radius=0.23, major_segments=64,
    minor_segments=16, location=(0, 0, 0),
    rotation=(math.radians(90), 0, 0))
bpy.context.object.name = "Turbo housing"
bpy.context.object.data.materials.append(steel)

bpy.ops.mesh.primitive_torus_add(
    major_radius=1.53, minor_radius=0.045, major_segments=64,
    minor_segments=12, location=(0, 0.02, 0),
    rotation=(math.radians(90), 0, 0))
bpy.context.object.data.materials.append(gold)

bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0, -0.12, 0))
rotor = bpy.context.object
rotor.name = "Animated rotor"

bpy.ops.mesh.primitive_cylinder_add(
    vertices=48, radius=0.30, depth=0.42,
    location=(0, -0.12, 0), rotation=(math.radians(90), 0, 0))
hub = bpy.context.object
hub.data.materials.append(gold)
hub.parent = rotor
hub.matrix_parent_inverse = rotor.matrix_world.inverted()

for i in range(10):
    a = 2 * math.pi * i / 10
    x, z = 0.68 * math.cos(a), 0.68 * math.sin(a)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, -0.14, z))
    blade = bpy.context.object
    blade.dimensions = (0.16, 0.15, 0.78)
    blade.rotation_euler[1] = -a
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    blade.data.materials.append(blue if i % 3 == 0 else gold)
    bevel = blade.modifiers.new("Rounded blade edges", "BEVEL")
    bevel.width = 0.055
    bevel.segments = 3
    blade.parent = rotor
    blade.matrix_parent_inverse = rotor.matrix_world.inverted()

for x in (-1.35, 1.35):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=40, radius=0.27, depth=0.72,
        location=(x, 0, -0.12), rotation=(0, math.radians(90), 0))
    pipe = bpy.context.object
    pipe.data.materials.append(steel)
    bevel = pipe.modifiers.new("Pipe edge", "BEVEL")
    bevel.width = 0.06
    bevel.segments = 3

def add_text(body, loc, size, material, name):
    curve = bpy.data.curves.new(name, "FONT")
    curve.body = body
    curve.size = size
    curve.align_x = "CENTER"
    curve.extrude = 0.002
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = (math.radians(90), 0, 0)
    obj.data.materials.append(material)

add_text("CARA KERJA", (0, -2.0, 3.15), 0.38, cream, "Title 1")
add_text("TURBOCHARGER", (0, -2.0, 2.65), 0.34, gold, "Title 2")
add_text("ANIMASI 3D • EXPLAINER", (0, -2.0, 2.18), 0.15, blue, "Eyebrow")
add_text("GAS BUANG MEMUTAR TURBIN", (0, -2.0, -2.35), 0.16, cream, "Caption 1")
add_text("UDARA MASUK LEBIH PADAT", (0, -2.0, -2.62), 0.16, cream, "Caption 2")

bpy.ops.object.camera_add(location=(0, -13, 0))
cam = bpy.context.object
cam.rotation_euler = (Vector((0, 0, 0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.type = "ORTHO"
cam.data.ortho_scale = 7.5
scene.camera = cam

def area(name, loc, power, color, size):
    bpy.ops.object.light_add(type="AREA", location=loc)
    light = bpy.context.object
    light.name = name
    light.data.energy = power
    light.data.color = color
    light.data.shape = "DISK"
    light.data.size = size
    light.rotation_euler = (Vector((0, 0, 0)) - light.location).to_track_quat("-Z", "Y").to_euler()

area("Warm key", (4, -5, 5), 1000, (1.0, 0.55, 0.28), 4)
area("Blue fill", (-4, -4, 1), 850, (0.18, 0.45, 1.0), 4)
area("Top rim", (0, 2, 4), 1100, (1.0, 0.25, 0.08), 3)

rotor.rotation_euler[1] = 0
rotor.keyframe_insert(data_path="rotation_euler", frame=1, index=1)
rotor.rotation_euler[1] = math.tau * 4
rotor.keyframe_insert(data_path="rotation_euler", frame=scene.frame_end, index=1)
if rotor.animation_data and rotor.animation_data.action:
    for fc in rotor.animation_data.action.fcurves:
        for key in fc.keyframe_points:
            key.interpolation = "LINEAR"

os.makedirs("output", exist_ok=True)
scene.frame_set(1)
print("Rendering:", OUT)
bpy.ops.render.render(animation=True)
print("DONE:", OUT)
