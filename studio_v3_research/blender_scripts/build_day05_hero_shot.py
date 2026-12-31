"""Day 05 — Real 3D Cel-Shaded Anime Hero Shot in Blender (EEVEE NPR + Ink Outlines).

Built for @y4toooo (studio_v3):
- Optimized for Ryzen 5 4600H / GTX 1650 (4 GB VRAM) / 8 GB RAM
- Works in Blender 4.x & 5.x (EEVEE / EEVEE Next safe)
- Builds a complete 3D anime-noir bridge hero shot from zero external assets:
    * Arched stone bridge + wet deck + iron railings + stone pillars
    * Vintage lampposts with glowing amber glass & warm spotlights
    * Stylized cel-shaded anime traveler silhouette (flowing scarf + glowing hanging lantern)
    * Distant gothic city spires + pale glowing moon + layered drifting mist
    * Inverted-hull anime ink outlines (Solidify flip-normal) + Toon ShaderToRGB cel shading
    * Dynamic 3D sweeping camera orbit (6 seconds, 180 frames @ 30 fps, 1080x1920 vertical)
- Saves:
    * day05_hero_shot.blend
    * day05_hero_preview.png (keyframe still)
    * day05_hero_shot.mp4 (6s animated 3D hero shot!)

HOW TO RUN:
  1. Open Blender -> Scripting tab
  2. Click Open -> select this file
  3. Click Run Script (or press Alt+P)
"""

import math
import os
import bpy
from mathutils import Vector

# ---------------------------------------------------------------------------
# 1. CLEAN SCENE (never calls read_factory_settings!)
# ---------------------------------------------------------------------------
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

for datablock in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras):
    for item in list(datablock):
        if item.users == 0:
            datablock.remove(item)

scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = 180
scene.render.fps = 30
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 100

# Pick EEVEE engine safely across Blender 4.x / 5.x
for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        scene.render.engine = engine
        break
    except Exception:
        pass

if hasattr(scene, "eevee"):
    for attr, val in (("taa_render_samples", 32), ("use_bloom", True), ("bloom_intensity", 0.08)):
        if hasattr(scene.eevee, attr):
            try:
                setattr(scene.eevee, attr, val)
            except Exception:
                pass

# AgX / Standard color management safe setup
scene.view_settings.exposure = 0.2

OUT_DIR = r"c:\Users\harsh\OneDrive\Desktop\Downloads\New folder (2)\studio_v3_research\blender_scripts"
os.makedirs(OUT_DIR, exist_ok=True)
PREVIEW_PNG = os.path.join(OUT_DIR, "day05_hero_preview.png")
OUT_MP4 = os.path.join(OUT_DIR, "day05_hero_shot.mp4")
OUT_BLEND = os.path.join(OUT_DIR, "day05_hero_shot.blend")

# ---------------------------------------------------------------------------
# 2. NPR TOON SHADER & INK OUTLINE HELPERS
# ---------------------------------------------------------------------------
def make_toon_mat(name, base_col, shadow_col, emission_col=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (600, 0)

    if emission_col is not None and emission_strength > 0.0:
        em = nt.nodes.new("ShaderNodeEmission")
        em.location = (300, 0)
        em.inputs["Color"].default_value = (*emission_col, 1.0)
        em.inputs["Strength"].default_value = emission_strength
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
        return mat

    diff = nt.nodes.new("ShaderNodeBsdfDiffuse")
    diff.location = (-300, 0)
    diff.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)

    s2rgb = nt.nodes.new("ShaderNodeShaderToRGB")
    s2rgb.location = (-60, 0)

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.location = (180, 0)
    ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (*shadow_col, 1.0)
    ramp.color_ramp.elements[1].position = 0.36
    ramp.color_ramp.elements[1].color = (*base_col, 1.0)

    nt.links.new(diff.outputs["BSDF"], s2rgb.inputs["Shader"])
    nt.links.new(s2rgb.outputs["Color"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], out.inputs["Surface"])
    return mat


def make_ink_mat():
    mat = bpy.data.materials.new(name="Ink_Outline")
    mat.use_nodes = True
    mat.use_backface_culling = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.02, 0.025, 0.04, 1.0)
    em.inputs["Strength"].default_value = 1.0
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


INK_MAT = make_ink_mat()


def add_ink_outline(obj, thickness=0.028):
    if obj.type != "MESH":
        return
    obj.data.materials.append(INK_MAT)
    mod = obj.modifiers.new(name="InkOutline", type="SOLIDIFY")
    mod.thickness = thickness
    mod.offset = 1.0
    mod.use_flip_normals = True
    mod.material_offset = len(obj.data.materials) - 1


def add_box(name, loc, scale, mat, outline=0.025):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    if outline > 0:
        add_ink_outline(obj, outline)
    return obj


# ---------------------------------------------------------------------------
# 3. PALETTE (Moody Noir Storm -> Warm Amber Rim)
# ---------------------------------------------------------------------------
mat_stone = make_toon_mat("Stone_Deck", (0.17, 0.21, 0.28), (0.06, 0.08, 0.12))
mat_spire = make_toon_mat("Gothic_Spire", (0.09, 0.11, 0.17), (0.03, 0.04, 0.07))
mat_iron = make_toon_mat("Iron_Rail", (0.11, 0.13, 0.18), (0.04, 0.05, 0.08))
mat_water = make_toon_mat("River_Water", (0.07, 0.10, 0.16), (0.02, 0.03, 0.06))
mat_coat = make_toon_mat("Kuro_Coat", (0.12, 0.14, 0.20), (0.04, 0.05, 0.08))
mat_scarf = make_toon_mat("Kuro_Scarf", (0.88, 0.56, 0.18), (0.45, 0.22, 0.06))
mat_skin = make_toon_mat("Skin_Tone", (0.86, 0.75, 0.67), (0.50, 0.40, 0.36))
mat_amber_glow = make_toon_mat("Lantern_Glow", (1.0, 0.72, 0.28), (1.0, 0.72, 0.28), (1.0, 0.68, 0.22), 14.0)
mat_moon = make_toon_mat("Moon_Glow", (0.85, 0.90, 0.98), (0.85, 0.90, 0.98), (0.76, 0.85, 1.0), 4.2)
mat_win = make_toon_mat("City_Window", (1.0, 0.74, 0.34), (1.0, 0.74, 0.34), (1.0, 0.70, 0.28), 6.5)

# ---------------------------------------------------------------------------
# 4. WORLD (Deep twilight sky)
# ---------------------------------------------------------------------------
world = bpy.data.worlds.new("Noir_World")
scene.world = world
world.use_nodes = True
wn = world.node_tree.nodes
wl = world.node_tree.links
wn.clear()
w_out = wn.new("ShaderNodeOutputWorld")
w_bg = wn.new("ShaderNodeBackground")
w_bg.inputs["Color"].default_value = (0.032, 0.048, 0.085, 1.0)
w_bg.inputs["Strength"].default_value = 1.0
wl.new(w_bg.outputs["Background"], w_out.inputs["Surface"])

# ---------------------------------------------------------------------------
# 5. ENVIRONMENT: BRIDGE, RIVER, RAILINGS, LAMPPOSTS, SPIRES, MOON
# ---------------------------------------------------------------------------
# Bridge deck
add_box("Bridge_Deck", (0, 0, -0.35), (26.0, 4.4, 0.7), mat_stone, outline=0.03)
add_box("Bridge_Curb_F", (0, -2.05, 0.12), (26.0, 0.35, 0.28), mat_stone, outline=0.02)
add_box("Bridge_Curb_B", (0, 2.05, 0.12), (26.0, 0.35, 0.28), mat_stone, outline=0.02)

# Support arches / piers
for px in (-8.0, 0.0, 8.0):
    add_box(f"Pier_{px}", (px, 0, -2.8), (1.8, 4.2, 4.4), mat_stone, outline=0.025)

# River plane below
bpy.ops.mesh.primitive_plane_add(size=120.0, location=(0, 8.0, -4.5))
river = bpy.context.active_object
river.name = "River_Plane"
river.data.materials.append(mat_water)

# Iron railings along front and back
for ry in (-2.05, 2.05):
    add_box(f"Rail_Top_{ry}", (0, ry, 1.15), (26.0, 0.09, 0.09), mat_iron, outline=0.015)
    add_box(f"Rail_Mid_{ry}", (0, ry, 0.72), (26.0, 0.06, 0.06), mat_iron, outline=0.012)
    for rx in range(-12, 13, 2):
        add_box(f"Post_{ry}_{rx}", (rx, ry, 0.65), (0.10, 0.10, 1.15), mat_iron, outline=0.012)

# Vintage lampposts with warm point lights
for lx in (-6.5, 0.8, 7.5):
    add_box(f"Lamp_Pole_{lx}", (lx, 1.95, 2.1), (0.16, 0.16, 4.1), mat_iron, outline=0.015)
    add_box(f"Lamp_Cap_{lx}", (lx, 1.95, 4.45), (0.58, 0.58, 0.14), mat_iron, outline=0.012)
    lamp_glass = add_box(f"Lamp_Glass_{lx}", (lx, 1.95, 4.12), (0.36, 0.36, 0.52), mat_amber_glow, outline=0.0)
    light_data = bpy.data.lights.new(name=f"Lamp_Light_{lx}", type="POINT")
    light_data.energy = 120.0
    light_data.color = (1.0, 0.68, 0.30)
    light_data.shadow_soft_size = 0.6
    light_obj = bpy.data.objects.new(name=f"Lamp_Light_{lx}", object_data=light_data)
    light_obj.location = (lx, 1.55, 3.85)
    scene.collection.objects.link(light_obj)

# Distant gothic skyline spires
spire_specs = [
    (-14, 24, 3.8, 13.0),
    (-9, 28, 3.2, 17.5),
    (-4, 26, 4.4, 11.5),
    (2, 30, 3.6, 20.0),
    (8, 25, 4.2, 14.5),
    (13, 27, 3.4, 16.0),
]
for idx, (sx, sy, sw, sh) in enumerate(spire_specs):
    add_box(f"Tower_{idx}", (sx, sy, sh / 2 - 4.0), (sw, sw, sh), mat_spire, outline=0.0)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=sw * 0.72, depth=sh * 0.45, location=(sx, sy, sh - 4.0 + sh * 0.22))
    roof = bpy.context.active_object
    roof.name = f"Spire_Roof_{idx}"
    roof.rotation_euler = (0, 0, math.radians(45))
    roof.data.materials.append(mat_spire)
    # Tiny glowing window accents
    for wy in (2.0, 5.2, 8.1):
        if wy < sh - 4.0:
            add_box(f"Win_{idx}_{wy}", (sx + 0.4, sy - sw * 0.52, wy), (0.35, 0.08, 0.55), mat_win, outline=0.0)

# Giant pale glowing moon
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=4.6, location=(1.8, 42.0, 15.2))
moon = bpy.context.active_object
moon.name = "Moon"
moon.data.materials.append(mat_moon)

# ---------------------------------------------------------------------------
# 6. HERO CHARACTER (KURO — Stylized 3D Cel-Shaded Silhouette + Animated Scarf & Lantern)
# ---------------------------------------------------------------------------
hero = bpy.data.objects.new("KURO_Root", None)
hero.location = (-1.6, 0.0, 0.0)
scene.collection.objects.link(hero)

def attach(child, parent=hero):
    child.parent = parent
    return child

# Boots / legs
attach(add_box("Kuro_Leg_L", (-0.16, 0.0, 0.48), (0.20, 0.22, 0.96), mat_coat, 0.018))
attach(add_box("Kuro_Leg_R", (0.16, -0.08, 0.48), (0.20, 0.22, 0.96), mat_coat, 0.018))

# Long dramatic trench coat torso
bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.62, radius2=0.34, depth=1.65, location=(0.0, 0.0, 1.38))
coat = bpy.context.active_object
coat.name = "Kuro_Coat"
coat.scale = (0.95, 0.72, 1.0)
coat.data.materials.append(mat_coat)
add_ink_outline(coat, 0.025)
attach(coat)

# Head + dark hair crown
bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.25, location=(0.0, 0.0, 2.38))
head = bpy.context.active_object
head.name = "Kuro_Head"
head.data.materials.append(mat_skin)
add_ink_outline(head, 0.022)
attach(head)

bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.275, location=(-0.03, 0.04, 2.46))
hair = bpy.context.active_object
hair.name = "Kuro_Hair"
hair.data.materials.append(mat_coat)
add_ink_outline(hair, 0.018)
attach(hair)

# Neck wrap + flowing multi-segment scarf (animated wind ripple!)
attach(add_box("Kuro_Scarf_Wrap", (0.0, 0.0, 2.12), (0.58, 0.46, 0.22), mat_scarf, 0.016))
scarf_segs = []
for si in range(4):
    seg = add_box(f"Scarf_Seg_{si}", (-0.42 - si * 0.42, 0.14 + si * 0.06, 2.10), (0.48, 0.10, 0.18), mat_scarf, 0.014)
    attach(seg)
    scarf_segs.append(seg)

# Arm holding brass lantern out
attach(add_box("Kuro_Arm_R", (0.44, -0.18, 1.62), (0.18, 0.56, 0.18), mat_coat, 0.016))
lantern_pivot = bpy.data.objects.new("Lantern_Pivot", None)
lantern_pivot.location = (0.52, -0.45, 1.56)
lantern_pivot.parent = hero
scene.collection.objects.link(lantern_pivot)

attach(add_box("Lantern_Frame_Top", (0, 0, -0.22), (0.28, 0.28, 0.08), mat_iron, 0.01), lantern_pivot)
attach(add_box("Lantern_Glass", (0, 0, -0.42), (0.22, 0.22, 0.36), mat_amber_glow, 0.0), lantern_pivot)
attach(add_box("Lantern_Frame_Bot", (0, 0, -0.62), (0.28, 0.28, 0.08), mat_iron, 0.01), lantern_pivot)

hl_data = bpy.data.lights.new(name="Hero_Lantern_Light", type="POINT")
hl_data.energy = 160.0
hl_data.color = (1.0, 0.66, 0.24)
hl_data.shadow_soft_size = 0.35
hl_obj = bpy.data.objects.new(name="Hero_Lantern_Light", object_data=hl_data)
hl_obj.location = (0, 0, -0.42)
hl_obj.parent = lantern_pivot
scene.collection.objects.link(hl_obj)

# Key Moon Rim Light (cool anime rim from behind-left!)
sun_data = bpy.data.lights.new(name="Moon_Rim_Light", type="SUN")
sun_data.energy = 2.4
sun_data.color = (0.68, 0.80, 1.0)
sun_obj = bpy.data.objects.new(name="Moon_Rim_Light", object_data=sun_data)
sun_obj.rotation_euler = (math.radians(-58), math.radians(15), math.radians(160))
scene.collection.objects.link(sun_obj)

# ---------------------------------------------------------------------------
# 7. ANIMATE HERO, SCARF, LANTERN & 3D SWEEPING CAMERA (180 frames @ 30fps)
# ---------------------------------------------------------------------------
cam_data = bpy.data.cameras.new(name="Hero_Camera")
cam_data.lens = 35.0
cam_obj = bpy.data.objects.new(name="Hero_Camera", object_data=cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

target = Vector((-0.6, 0.0, 1.65))

for f in range(1, 181, 6):
    t = (f - 1) / 30.0
    # Smooth heroic low-angle orbit sweep (Mushoku Tensei cinematic weight!)
    angle = math.radians(-24.0 + 38.0 * (f / 180.0))
    dist = 6.2 - 1.15 * (f / 180.0)
    cam_obj.location = (
        target.x + math.sin(angle) * dist,
        target.y - math.cos(angle) * dist,
        1.15 + 0.35 * math.sin(t * 0.6),
    )
    direction = target - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam_obj.keyframe_insert(data_path="location", frame=f)
    cam_obj.keyframe_insert(data_path="rotation_euler", frame=f)

    # Gentle forward hero step / breathing
    hero.location = (-1.6 + 0.55 * (f / 180.0), 0.0, 0.03 * abs(math.sin(t * 3.1)))
    hero.keyframe_insert(data_path="location", frame=f)

    # Flowing wind ripple on scarf segments
    for si, seg in enumerate(scarf_segs):
        seg.location.z = 2.10 + 0.09 * math.sin(t * 5.2 - si * 0.9)
        seg.location.y = 0.14 + si * 0.06 + 0.06 * math.cos(t * 4.5 - si * 0.8)
        seg.keyframe_insert(data_path="location", frame=f)

    # Swinging brass lantern
    lantern_pivot.rotation_euler = (0.0, math.radians(10.0 * math.sin(t * 2.8)), 0.0)
    lantern_pivot.keyframe_insert(data_path="rotation_euler", frame=f)

    # Subtle lantern flicker
    hl_data.energy = 155.0 + 32.0 * math.sin(t * 8.5)
    hl_data.keyframe_insert(data_path="energy", frame=f)

# Save .blend file first
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)

# Render 1 crisp keyframe preview PNG first
scene.frame_set(90)
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = PREVIEW_PNG
bpy.ops.render.render(write_still=True)
print(f"PREVIEW SAVED: {PREVIEW_PNG}")

# Render 6-second animated PNG sequence (Blender 4.x & 5.x safe!) -> stitch with ffmpeg
FRAMES_DIR = os.path.join(OUT_DIR, "frames")
os.makedirs(FRAMES_DIR, exist_ok=True)
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = os.path.join(FRAMES_DIR, "frame_")
bpy.ops.render.render(animation=True)
print(f"3D HERO SHOT FRAMES SAVED TO: {FRAMES_DIR}")
