import bpy, math, os
from mathutils import Vector

OUT = os.path.abspath("output/petromax_silent.mp4")
W, H, FPS, SECONDS = 540, 960, 12, 60
TOTAL = FPS * SECONDS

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
try:
    scene.eevee.taa_render_samples = 8
except Exception:
    pass
scene.frame_start = 1
scene.frame_end = TOTAL
scene.render.image_settings.file_format = "FFMPEG"
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"
scene.render.ffmpeg.constant_rate_factor = "MEDIUM"
scene.render.filepath = OUT
scene.render.film_transparent = False
scene.world.color = (0.006, 0.014, 0.022)
scene.view_settings.view_transform = "AgX"

def material(name, color, metallic=0.0, rough=0.4, emission=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, alpha)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Metallic"].default_value = metallic
    bs.inputs["Roughness"].default_value = rough
    if emission:
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = emission
    # Keep materials opaque for compatibility with Blender versions on hosted runners.
    # The globe is tinted blue-green to suggest protective glass.
    return m

metal = material("Aged brass", (0.32, 0.19, 0.07), 0.78, 0.25)
darkmetal = material("Dark iron", (0.045, 0.07, 0.085), 0.8, 0.28)
glass = material("Lantern glass", (0.18, 0.42, 0.48), 0.15, 0.18, 0.0, 0.24)
mantle_mat = material("Incandescent mantle", (1.0, 0.66, 0.25), 0.0, 0.3, 3.5)
warm = material("Warm light", (1.0, 0.36, 0.06), 0.0, 0.4, 2.0)
blue = material("Air flow blue", (0.08, 0.48, 1.0), 0.1, 0.3, 1.2)
fuel = material("Kerosene amber", (0.95, 0.43, 0.06), 0.2, 0.3, 0.2)
ivory = material("Ivory lettering", (1.0, 0.92, 0.75), 0.0, 0.4)
background = material("Midnight teal", (0.006, 0.025, 0.035), 0.0, 0.8)

# Background
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 2, 0))
bpy.context.object.name = "Background"
bpy.context.object.data.materials.append(background)

def cylinder(name, radius, depth, loc, mat, vertices=64, bevel=0.04):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc)
    ob = bpy.context.object
    ob.name = name
    ob.data.materials.append(mat)
    if bevel:
        mod = ob.modifiers.new("Rounded edges", "BEVEL")
        mod.width = bevel
        mod.segments = 3
    return ob

def torus(name, major, minor, loc, mat, rotation=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, major_segments=64,
                                    minor_segments=12, location=loc, rotation=rotation)
    ob = bpy.context.object
    ob.name = name
    ob.data.materials.append(mat)
    return ob

def cone(name, r1, r2, depth, loc, mat):
    bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=r1, radius2=r2, depth=depth, location=loc)
    ob = bpy.context.object
    ob.name = name
    ob.data.materials.append(mat)
    return ob

# Tank and lower body
tank = cylinder("Pressurized fuel tank", 0.78, 0.78, (0,0,-1.48), metal, bevel=0.12)
torus("Tank lower rim", 0.73, 0.07, (0,0,-1.86), darkmetal)
torus("Tank upper rim", 0.72, 0.055, (0,0,-1.08), metal)

# Filler cap, pump and valve
cylinder("Filler cap", 0.18, 0.12, (0.38,0,-1.02), darkmetal)
pump = cylinder("Hand pump barrel", 0.12, 0.72, (-0.88,0,-1.42), darkmetal)
pump_handle = cylinder("Pump handle", 0.18, 0.12, (-0.88,0,-1.02), metal)
cylinder("Pressure gauge", 0.17, 0.09, (0.0,-0.81,-1.32), ivory)
cylinder("Control valve", 0.12, 0.18, (0.75,0,-0.98), metal)

# Central vaporizer and burner
cylinder("Vaporizer tube", 0.075, 1.75, (0,0,-0.22), metal, bevel=0.025)
cylinder("Burner assembly", 0.27, 0.18, (0,0,0.75), darkmetal)
cylinder("Mixing chamber", 0.16, 0.38, (0,0,0.98), metal)

# Glass globe
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.57, depth=1.38, location=(0,0,0.05))
globe = bpy.context.object
globe.name = "Protective glass globe"
globe.data.materials.append(glass)
bevel = globe.modifiers.new("Glass softened edges", "BEVEL")
bevel.width = 0.06
bevel.segments = 4

# Mantle shape
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1, location=(0,-0.03,0.35))
mantle = bpy.context.object
mantle.name = "Glowing gas mantle"
mantle.scale = (0.30,0.30,0.57)
mantle.data.materials.append(mantle_mat)

# Hood and top cap
cone("Upper hood", 0.72, 0.25, 0.48, (0,0,0.95), metal)
cylinder("Top cap", 0.23, 0.18, (0,0,1.28), darkmetal)
torus("Hood trim", 0.58, 0.045, (0,0,0.72), metal)

# Carry handle
torus("Carry handle", 0.48, 0.045, (0,0,1.48), darkmetal, rotation=(math.radians(90),0,0))

# Fuel pickup line and flow path
cylinder("Fuel pickup pipe", 0.055, 1.0, (0.45,0,-0.35), fuel, bevel=0.015)
# Side vaporizer connection
cylinder("Feed connector", 0.07, 0.55, (0.25,0,-0.9), metal, bevel=0.02)

# Small glowing particles animated upward through vaporizer
for i in range(7):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.07,
                                        location=(0.12,-0.16,-0.85 + i*0.23))
    p = bpy.context.object
    p.name = f"Fuel vapor particle {i+1}"
    p.data.materials.append(fuel if i%2==0 else warm)
    p.keyframe_insert(data_path="location", frame=1)
    p.location.z += 1.35
    p.keyframe_insert(data_path="location", frame=TOTAL)

# Air flow particles entering from pump side
for i in range(5):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.075,
                                        location=(-0.95,-0.12,-1.3 + i*0.12))
    p = bpy.context.object
    p.name = f"Air pressure particle {i+1}"
    p.data.materials.append(blue)
    p.keyframe_insert(data_path="location", frame=1)
    p.location.x = -0.35
    p.keyframe_insert(data_path="location", frame=TOTAL)

# Text facing camera
def add_text(body, loc, size, mat, name):
    curve = bpy.data.curves.new(name, type="FONT")
    curve.body = body
    curve.size = size
    curve.align_x = "CENTER"
    curve.extrude = 0.001
    ob = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (math.radians(90),0,0)
    ob.data.materials.append(mat)
    return ob

add_text("BEDAH TEKNOLOGI", (0,-2.0,3.35), 0.20, blue, "Series label")
add_text("CARA KERJA", (0,-2.0,2.92), 0.34, ivory, "Main title line")
add_text("LAMPU PETROMAK", (0,-2.0,2.48), 0.32, warm, "Main title line 2")

# Scene callouts, visible for their 10-second segment
callouts = [
    ("MISTERI CAHAYA PETROMAK", "Terang tanpa listrik", 1),
    ("TEKANAN UDARA", "Pompa menekan udara di tangki", 2),
    ("PENGUAPAN MINYAK TANAH", "Vaporizer mengubah cairan menjadi uap", 3),
    ("UAP + UDARA", "Campuran mengalir menuju pembakar", 4),
    ("MANTEL PIJAR", "Panas membuat mantel berpijar putih", 5),
    ("CAHAYA YANG TERANG", "Tekanan • Uap • Mantel pijar", 6),
]
for idx, (headline, sub, n) in enumerate(callouts):
    start = (idx*10)*FPS + 1
    end = min((idx+1)*10*FPS, TOTAL)
    h = add_text(headline, (0,-2.05,-2.48), 0.205, warm, f"Scene {n} heading")
    s = add_text(sub, (0,-2.05,-2.82), 0.13, ivory, f"Scene {n} subheading")
    for ob in (h,s):
        ob.hide_render = True
        ob.keyframe_insert(data_path="hide_render", frame=1)
        ob.hide_render = False
        ob.keyframe_insert(data_path="hide_render", frame=start)
        ob.hide_render = True
        ob.keyframe_insert(data_path="hide_render", frame=end+1)

# Camera
bpy.ops.object.camera_add(location=(0,-13,0.0))
cam = bpy.context.object
cam.rotation_euler = (Vector((0,0,0)) - cam.location).to_track_quat("-Z","Y").to_euler()
cam.data.type = "ORTHO"
cam.data.ortho_scale = 7.6
scene.camera = cam

# Camera movement: gentle push-in/pull-out over the minute
cam.location = (0,-13,0)
cam.keyframe_insert(data_path="location", frame=1)
cam.location = (0.45,-12.3,0.12)
cam.keyframe_insert(data_path="location", frame=TOTAL//2)
cam.location = (-0.25,-13.2,0)
cam.keyframe_insert(data_path="location", frame=TOTAL)

def area(name, loc, power, color, size):
    bpy.ops.object.light_add(type="AREA", location=loc)
    ob = bpy.context.object
    ob.name = name
    ob.data.energy = power
    ob.data.color = color
    ob.data.shape = "DISK"
    ob.data.size = size
    ob.rotation_euler = (Vector((0,0,0))-ob.location).to_track_quat("-Z","Y").to_euler()

area("Warm key light", (4,-5,5), 1200, (1.0,0.57,0.28), 4)
area("Cool fill light", (-4,-4,1), 900, (0.18,0.48,1.0), 4)
area("Top rim light", (0,2,4), 1500, (1.0,0.32,0.08), 3)

# Mantle glow pulses subtly
bs = mantle_mat.node_tree.nodes.get("Principled BSDF")
bs.inputs["Emission Strength"].default_value = 2.8
bs.inputs["Emission Strength"].keyframe_insert(data_path="default_value", frame=1)
bs.inputs["Emission Strength"].default_value = 4.0
bs.inputs["Emission Strength"].keyframe_insert(data_path="default_value", frame=TOTAL//2)
bs.inputs["Emission Strength"].default_value = 3.2
bs.inputs["Emission Strength"].keyframe_insert(data_path="default_value", frame=TOTAL)

os.makedirs("output", exist_ok=True)
scene.frame_set(1)
print("Rendering Petromax 3D animation...")
bpy.ops.render.render(animation=True)
print("Finished silent render:", OUT)
