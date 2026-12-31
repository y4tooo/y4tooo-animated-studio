"""Day 06 — Upgraded Moody 3D Anime-Noir Cinema Shot in Blender (EEVEE NPR + Glare + Rain).

Built for @y4toooo (studio_v3):
- Optimized for Ryzen 5 4600H / GTX 1650 (4 GB VRAM) / 8 GB RAM
- Blender 4.x & 5.x safe:
    * NO read_factory_settings()
    * NO file_format = "FFMPEG" (renders PNG frames -> stitch with stitch_blender_mp4.py)
    * Guarded Compositor API (supports both 4.x scene.node_tree and 5.x compositing_node_group)
- Cinema upgrades over Day 05 blockout:
    * Vertical twilight sky gradient (#080C16 -> #1E2C42 -> warm dusk band #54392C)
    * Lightweight EEVEE Mist pass depth haze (zero heavy volumetric GPU cost)
    * Compositor Fog Glow glare/bloom on moon, lampposts, city windows & Kuro's lantern
    * Beveled noir bridge deck with wet-puddle reflection roughness + arched stone piers
    * Richer varied gothic spires with narrow warm glowing window slits
    * Upgraded stylized 3D KURO (flared coat + upturned collar, anime hair spikes,
      8-segment wind-rippled ribbon scarf, caged brass lantern + flickering flame)
    * 120 lightweight animated 3D angled falling rain streaks
- Outputs:
    * day06_cinema.blend
    * day06_cinema_preview.png (1080x1920, frame 90 — renders fast when RENDER_ANIM = False)
    * frames_v2/frame_####.png (when RENDER_ANIM = True, all 180 frames @ 30 fps)

HOW TO RUN:
  1. Open Blender -> Scripting tab
  2. Open this file -> Run Script (Alt+P)
  3. Inspect day06_cinema_preview.png first.
  4. Set RENDER_ANIM = True and re-run to export all 180 frames into frames_v2/.
"""

import math
import os
import random
import bpy
from mathutils import Vector

# ---------------------------------------------------------------------------
# USER TOGGLE
# ---------------------------------------------------------------------------
RENDER_ANIM = False  # Keep False for fast keyframe preview; True renders all 180 PNG frames.
OUT_DIR = r"c:\Users\harsh\OneDrive\Desktop\Downloads\New folder (2)\studio_v3_research\blender_scripts"
FRAMES_V2_DIR = os.path.join(OUT_DIR, "frames_v2")
PREVIEW_PNG = os.path.join(OUT_DIR, "day06_cinema_preview.png")
OUT_BLEND = os.path.join(OUT_DIR, "day06_cinema.blend")

os.makedirs(OUT_DIR, exist_ok=True)
if RENDER_ANIM:
    os.makedirs(FRAMES_V2_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# 1. CLEAN SCENE (never calls read_factory_settings!)
# ---------------------------------------------------------------------------
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

for datablock in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.worlds):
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

# Pick EEVEE safely across Blender 4.x / 5.x
for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        scene.render.engine = engine
        break
    except Exception:
        pass

if hasattr(scene, "eevee"):
    for attr, val in (("taa_render_samples", 48), ("use_raytracing", False), ("use_bloom", True), ("bloom_intensity", 0.12)):
        if hasattr(scene.eevee, attr):
            try:
                setattr(scene.eevee, attr, val)
            except Exception:
                pass

scene.view_settings.exposure = 0.15


def hex_to_linear(hex_str):
    """Convert #RRGGBB sRGB hex to Blender linear RGB tuple."""
    h = hex_str.lstrip("#")
    vals = []
    for i in (0, 2, 4):
        c = int(h[i : i + 2], 16) / 255.0
        lin = c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
        vals.append(lin)
    return tuple(vals)


def set_smooth(obj):
    if obj.type != "MESH":
        return
    for poly in obj.data.polygons:
        poly.use_smooth = True


def add_bevel(obj, width=0.04, segments=2):
    mod = obj.modifiers.new(name="Bevel", type="BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    mod.angle_limit = math.radians(30)
    return mod


# ---------------------------------------------------------------------------
# 2. NPR TOON SHADER, WET STONE & INK OUTLINE HELPERS
# ---------------------------------------------------------------------------
def make_toon_mat(name, base_col, shadow_col, emission_col=None, emission_strength=0.0, mid_pos=0.38):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (620, 0)

    if emission_col is not None and emission_strength > 0.0:
        em = nt.nodes.new("ShaderNodeEmission")
        em.location = (300, 0)
        em.inputs["Color"].default_value = (*emission_col, 1.0)
        em.inputs["Strength"].default_value = emission_strength
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
        return mat

    diff = nt.nodes.new("ShaderNodeBsdfDiffuse")
    diff.location = (-320, 0)
    diff.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)

    s2rgb = nt.nodes.new("ShaderNodeShaderToRGB")
    s2rgb.location = (-80, 0)

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.location = (180, 0)
    ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (*shadow_col, 1.0)
    ramp.color_ramp.elements[1].position = mid_pos
    ramp.color_ramp.elements[1].color = (*base_col, 1.0)

    nt.links.new(diff.outputs["BSDF"], s2rgb.inputs["Shader"])
    nt.links.new(s2rgb.outputs["Color"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], out.inputs["Surface"])
    return mat


def make_wet_stone_mat(name):
    """Damp noir stone with procedural puddle roughness for warm lamp reflections."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (620, 0)

    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (260, 0)
    bsdf.inputs["Base Color"].default_value = (0.085, 0.105, 0.145, 1.0)
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.65

    tex = nt.nodes.new("ShaderNodeTexCoord")
    tex.location = (-560, -80)

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.location = (-320, -80)
    noise.inputs["Scale"].default_value = 4.2
    noise.inputs["Detail"].default_value = 5.0
    noise.inputs["Roughness"].default_value = 0.55

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.location = (-40, -80)
    ramp.color_ramp.elements[0].position = 0.36
    ramp.color_ramp.elements[0].color = (0.07, 0.07, 0.07, 1.0)  # glossy wet puddle
    ramp.color_ramp.elements[1].position = 0.62
    ramp.color_ramp.elements[1].color = (0.58, 0.58, 0.58, 1.0)  # damp stone

    nt.links.new(tex.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Roughness"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_water_mat(name):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (580, 0)

    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (240, 0)
    bsdf.inputs["Base Color"].default_value = (0.025, 0.04, 0.075, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.14

    tex = nt.nodes.new("ShaderNodeTexCoord")
    tex.location = (-520, -120)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.location = (-280, -120)
    noise.inputs["Scale"].default_value = 18.0
    noise.inputs["Detail"].default_value = 4.0

    bump = nt.nodes.new("ShaderNodeBump")
    bump.location = (-20, -120)
    bump.inputs["Strength"].default_value = 0.18
    bump.inputs["Distance"].default_value = 0.06

    nt.links.new(tex.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_ink_mat():
    mat = bpy.data.materials.new(name="Ink_Outline")
    mat.use_nodes = True
    mat.use_backface_culling = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.015, 0.018, 0.03, 1.0)
    em.inputs["Strength"].default_value = 1.0
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


def make_rain_mat():
    mat = bpy.data.materials.new(name="Rain_Streak")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.76, 0.84, 0.96, 1.0)
    em.inputs["Strength"].default_value = 1.8
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = 0.34
    nt.links.new(transp.outputs["BSDF"], mix.inputs[1])
    nt.links.new(em.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    if hasattr(mat, "blend_method"):
        try:
            mat.blend_method = "BLEND"
        except Exception:
            pass
    return mat


INK_MAT = make_ink_mat()


def add_ink_outline(obj, thickness=0.024):
    if obj.type != "MESH":
        return
    obj.data.materials.append(INK_MAT)
    mod = obj.modifiers.new(name="InkOutline", type="SOLIDIFY")
    mod.thickness = thickness
    mod.offset = 1.0
    mod.use_flip_normals = True
    mod.material_offset = len(obj.data.materials) - 1


def add_box(name, loc, scale, mat, outline=0.02, bevel_w=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    if bevel_w > 0.0:
        add_bevel(obj, width=bevel_w, segments=2)
    if outline > 0.0:
        add_ink_outline(obj, outline)
    return obj


# ---------------------------------------------------------------------------
# 3. MATERIALS
# ---------------------------------------------------------------------------
mat_stone_wet = make_wet_stone_mat("Stone_Deck_Wet")
mat_stone = make_toon_mat("Stone_Pier", (0.16, 0.20, 0.27), (0.055, 0.072, 0.115))
mat_spire = make_toon_mat("Gothic_Spire", (0.075, 0.095, 0.15), (0.025, 0.032, 0.058))
mat_iron = make_toon_mat("Iron_Rail", (0.10, 0.12, 0.17), (0.035, 0.042, 0.07))
mat_brass = make_toon_mat("Brass_Lantern", (0.72, 0.50, 0.20), (0.30, 0.18, 0.07))
mat_water = make_water_mat("River_Water")
mat_coat = make_toon_mat("Kuro_Coat", (0.11, 0.135, 0.195), (0.032, 0.042, 0.072), mid_pos=0.40)
mat_coat_trim = make_toon_mat("Kuro_Trim", (0.18, 0.22, 0.30), (0.06, 0.08, 0.12))
mat_scarf = make_toon_mat("Kuro_Scarf", (0.90, 0.56, 0.17), (0.44, 0.21, 0.055), mid_pos=0.35)
mat_skin = make_toon_mat("Skin_Tone", (0.86, 0.74, 0.66), (0.48, 0.38, 0.35))
mat_amber_glow = make_toon_mat("Lantern_Glow", (1.0, 0.74, 0.30), (1.0, 0.74, 0.30), (1.0, 0.66, 0.22), 18.0)
mat_flame = make_toon_mat("Lantern_Flame", (1.0, 0.90, 0.55), (1.0, 0.90, 0.55), (1.0, 0.85, 0.45), 26.0)
mat_moon = make_toon_mat("Moon_Glow", (0.86, 0.91, 1.0), (0.86, 0.91, 1.0), (0.78, 0.86, 1.0), 6.0)
mat_win = make_toon_mat("City_Window", (1.0, 0.74, 0.34), (1.0, 0.74, 0.34), (1.0, 0.68, 0.26), 9.0)
mat_rain = make_rain_mat()

# ---------------------------------------------------------------------------
# 4. WORLD: VERTICAL TWILIGHT SKY GRADIENT + LIGHTWEIGHT EEVEE MIST PASS
# ---------------------------------------------------------------------------
world = bpy.data.worlds.new("Noir_Cinema_World")
scene.world = world
world.use_nodes = True
wn = world.node_tree.nodes
wl = world.node_tree.links
wn.clear()

w_out = wn.new("ShaderNodeOutputWorld")
w_out.location = (620, 0)
w_bg = wn.new("ShaderNodeBackground")
w_bg.location = (380, 0)
w_bg.inputs["Strength"].default_value = 1.05

tex_coord = wn.new("ShaderNodeTexCoord")
tex_coord.location = (-520, 0)
sep_xyz = wn.new("ShaderNodeSeparateXYZ")
sep_xyz.location = (-300, 0)
sky_ramp = wn.new("ShaderNodeValToRGB")
sky_ramp.location = (-40, 0)
sky_ramp.color_ramp.interpolation = "EASE"

e0 = sky_ramp.color_ramp.elements[0]
e0.position = 0.00
e0.color = (*hex_to_linear("#54392C"), 1.0)  # faint warm dusk horizon band

e1 = sky_ramp.color_ramp.elements[1]
e1.position = 0.16
e1.color = (*hex_to_linear("#1E2C42"), 1.0)  # cool slate mid-horizon

e2 = sky_ramp.color_ramp.elements.new(0.48)
e2.color = (*hex_to_linear("#080C16"), 1.0)  # deep zenith

wl.new(tex_coord.outputs["Generated"], sep_xyz.inputs["Vector"])
wl.new(sep_xyz.outputs["Z"], sky_ramp.inputs["Fac"])
wl.new(sky_ramp.outputs["Color"], w_bg.inputs["Color"])
wl.new(w_bg.outputs["Background"], w_out.inputs["Surface"])

# Lightweight Mist pass for atmospheric depth haze (fast on GTX 1650 4 GB!)
try:
    bpy.context.view_layer.use_pass_mist = True
    world.mist_settings.use_mist = True
    world.mist_settings.start = 9.0
    world.mist_settings.depth = 46.0
    world.mist_settings.falloff = "QUADRATIC"
except Exception:
    pass

# ---------------------------------------------------------------------------
# 5. ENVIRONMENT: BEVELED WET BRIDGE, ARCH PIERS, LAMPPOSTS, SPIRES, MOON
# ---------------------------------------------------------------------------
add_box("Bridge_Deck", (0, 0, -0.35), (28.0, 4.4, 0.72), mat_stone_wet, outline=0.025, bevel_w=0.05)
add_box("Bridge_Curb_F", (0, -2.05, 0.14), (28.0, 0.36, 0.30), mat_stone, outline=0.018, bevel_w=0.03)
add_box("Bridge_Curb_B", (0, 2.05, 0.14), (28.0, 0.36, 0.30), mat_stone, outline=0.018, bevel_w=0.03)

# Sculpted stone piers + curved arch ribs under deck
for px in (-8.5, 0.0, 8.5):
    pier = add_box(f"Pier_{px}", (px, 0, -2.7), (1.9, 4.25, 4.2), mat_stone, outline=0.022, bevel_w=0.06)
    set_smooth(pier)
    add_box(f"Pier_Cap_{px}", (px, 0, -0.78), (2.25, 4.55, 0.32), mat_stone, outline=0.018, bevel_w=0.04)

# Arch span fascia trims between piers
for ax in (-4.25, 4.25):
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=3.75, depth=4.05, location=(ax, 0.0, -3.55))
    arch = bpy.context.active_object
    arch.name = f"Arch_Rim_{ax}"
    arch.rotation_euler = (math.radians(90), 0, 0)
    arch.scale = (1.0, 0.62, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    arch.data.materials.append(mat_stone)
    add_ink_outline(arch, 0.018)
    set_smooth(arch)

# Rippling dark river below
bpy.ops.mesh.primitive_plane_add(size=140.0, location=(0, 10.0, -4.4))
river = bpy.context.active_object
river.name = "River_Plane"
river.data.materials.append(mat_water)

# Iron railings + subtle stone corner bollards
for ry in (-2.05, 2.05):
    add_box(f"Rail_Top_{ry}", (0, ry, 1.18), (28.0, 0.10, 0.09), mat_iron, outline=0.014, bevel_w=0.015)
    add_box(f"Rail_Mid_{ry}", (0, ry, 0.72), (28.0, 0.06, 0.06), mat_iron, outline=0.010)
    for rx in range(-12, 13, 2):
        add_box(f"Post_{ry}_{rx}", (rx, ry, 0.68), (0.11, 0.11, 1.16), mat_iron, outline=0.012, bevel_w=0.015)

# Vintage lampposts with warm amber glass & pools of golden light
for lx in (-6.8, 1.1, 8.2):
    add_box(f"Lamp_Base_{lx}", (lx, 1.95, 0.35), (0.34, 0.34, 0.62), mat_iron, outline=0.014, bevel_w=0.03)
    add_box(f"Lamp_Pole_{lx}", (lx, 1.95, 2.25), (0.15, 0.15, 3.85), mat_iron, outline=0.014, bevel_w=0.02)
    add_box(f"Lamp_Cap_{lx}", (lx, 1.95, 4.62), (0.64, 0.64, 0.16), mat_iron, outline=0.012, bevel_w=0.02)
    add_box(f"Lamp_Glass_{lx}", (lx, 1.95, 4.24), (0.38, 0.38, 0.56), mat_amber_glow, outline=0.0)
    ld = bpy.data.lights.new(name=f"Lamp_Light_{lx}", type="POINT")
    ld.energy = 190.0
    ld.color = (1.0, 0.67, 0.28)
    ld.shadow_soft_size = 0.75
    lo = bpy.data.objects.new(name=f"Lamp_Light_{lx}", object_data=ld)
    lo.location = (lx, 1.45, 3.92)
    scene.collection.objects.link(lo)

# Varied gothic skyline spires with glowing narrow window slits
spire_specs = [
    (-17.0, 26.0, 3.8, 14.0),
    (-11.8, 30.0, 3.2, 19.5),
    (-7.2, 24.5, 4.2, 11.5),
    (-2.4, 33.0, 3.6, 23.0),
    (2.8, 29.0, 4.0, 21.0),
    (7.6, 25.5, 3.6, 15.0),
    (12.2, 31.0, 3.4, 18.0),
    (17.5, 27.0, 4.0, 13.0),
]
rng = random.Random(42)
for idx, (sx, sy, sw, sh) in enumerate(spire_specs):
    add_box(f"Tower_{idx}", (sx, sy, sh / 2 - 4.2), (sw, sw, sh), mat_spire, outline=0.0, bevel_w=0.04)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=sw * 0.74, depth=sh * 0.46, location=(sx, sy, sh - 4.2 + sh * 0.22))
    roof = bpy.context.active_object
    roof.name = f"Spire_Roof_{idx}"
    roof.rotation_euler = (0, 0, math.radians(45))
    roof.data.materials.append(mat_spire)
    # Narrow gothic window slits
    for wy in (1.2, 3.6, 6.2, 8.8, 11.6):
        if wy < sh - 4.8 and rng.random() > 0.25:
            wx_off = rng.uniform(-sw * 0.22, sw * 0.22)
            add_box(f"Win_{idx}_{wy}", (sx + wx_off, sy - sw * 0.51, wy), (0.18, 0.08, 0.78), mat_win, outline=0.0)

# Pale glowing moon positioned nicely behind spire silhouettes
bpy.ops.mesh.primitive_uv_sphere_add(segments=36, ring_count=18, radius=4.8, location=(2.1, 44.0, 15.6))
moon = bpy.context.active_object
moon.name = "Moon"
moon.data.materials.append(mat_moon)
set_smooth(moon)

# ---------------------------------------------------------------------------
# 6. UPGRADED STYLIZED 3D KURO (Flared Coat, Collar, Hair Spikes, 8-Seg Scarf, Caged Lantern)
# ---------------------------------------------------------------------------
hero = bpy.data.objects.new("KURO_Root", None)
hero.location = (-1.5, 0.0, 0.0)
scene.collection.objects.link(hero)


def attach(child, parent=hero):
    child.parent = parent
    return child


# Legs / boots
attach(add_box("Kuro_Leg_L", (-0.17, 0.03, 0.48), (0.19, 0.22, 0.96), mat_coat, 0.016, bevel_w=0.03))
attach(add_box("Kuro_Leg_R", (0.17, -0.09, 0.48), (0.19, 0.22, 0.96), mat_coat, 0.016, bevel_w=0.03))

# Smooth flared trench coat (subdivided cone + subtle waist taper)
bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.68, radius2=0.33, depth=1.68, location=(0.0, 0.0, 1.36))
coat = bpy.context.active_object
coat.name = "Kuro_Coat"
coat.scale = (0.98, 0.74, 1.0)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
coat.data.materials.append(mat_coat)
sub = coat.modifiers.new(name="Subsurf", type="SUBSURF")
sub.levels = 1
sub.render_levels = 1
set_smooth(coat)
add_ink_outline(coat, 0.022)
attach(coat)

# Shoulder capelet + upturned noir collar
bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=0.56, radius2=0.31, depth=0.46, location=(0.0, 0.0, 1.98))
cape = bpy.context.active_object
cape.name = "Kuro_Capelet"
cape.scale = (1.02, 0.76, 1.0)
cape.data.materials.append(mat_coat_trim)
set_smooth(cape)
add_ink_outline(cape, 0.018)
attach(cape)

attach(add_box("Kuro_Collar_L", (-0.20, 0.06, 2.22), (0.08, 0.26, 0.26), mat_coat_trim, 0.012, bevel_w=0.02))
attach(add_box("Kuro_Collar_R", (0.20, 0.06, 2.22), (0.08, 0.26, 0.26), mat_coat_trim, 0.012, bevel_w=0.02))

# Head + sharper anime hair spike clusters
bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=0.245, location=(0.0, 0.0, 2.40))
head = bpy.context.active_object
head.name = "Kuro_Head"
head.data.materials.append(mat_skin)
set_smooth(head)
add_ink_outline(head, 0.020)
attach(head)

bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.265, location=(-0.02, 0.04, 2.49))
hair_crown = bpy.context.active_object
hair_crown.name = "Kuro_Hair_Crown"
hair_crown.data.materials.append(mat_coat)
set_smooth(hair_crown)
add_ink_outline(hair_crown, 0.016)
attach(hair_crown)

spike_specs = [
    (-0.22, 0.08, 2.60, 0.09, 0.28, (math.radians(15), math.radians(-58), 0)),
    (-0.14, 0.16, 2.68, 0.08, 0.26, (math.radians(34), math.radians(-30), 0)),
    (0.02, 0.20, 2.68, 0.09, 0.25, (math.radians(48), math.radians(10), 0)),
    (0.16, 0.12, 2.62, 0.08, 0.24, (math.radians(24), math.radians(42), 0)),
    (-0.08, -0.22, 2.52, 0.07, 0.22, (math.radians(-62), math.radians(-18), 0)),
    (0.08, -0.21, 2.50, 0.07, 0.20, (math.radians(-60), math.radians(20), 0)),
]
for i, (hx, hy, hz, hr, hd, rot) in enumerate(spike_specs):
    bpy.ops.mesh.primitive_cone_add(vertices=5, radius1=hr, depth=hd, location=(hx, hy, hz), rotation=rot)
    sp = bpy.context.active_object
    sp.name = f"Kuro_Hair_Spike_{i}"
    sp.data.materials.append(mat_coat)
    set_smooth(sp)
    add_ink_outline(sp, 0.012)
    attach(sp)

# Neck wrap + 8-segment wind-swept amber ribbon scarf
attach(add_box("Kuro_Scarf_Wrap", (0.0, 0.0, 2.13), (0.58, 0.46, 0.20), mat_scarf, 0.014, bevel_w=0.04))
scarf_segs = []
for si in range(8):
    seg_w = 0.30 - si * 0.010
    seg_h = 0.17 - si * 0.008
    seg = add_box(
        f"Scarf_Seg_{si}",
        (-0.34 - si * 0.26, 0.12 + si * 0.05, 2.11),
        (seg_w, 0.055, seg_h),
        mat_scarf,
        0.010,
        bevel_w=0.012,
    )
    attach(seg)
    scarf_segs.append(seg)

# Arm + detailed caged brass lantern with flickering flame
attach(add_box("Kuro_Arm_R", (0.44, -0.20, 1.64), (0.17, 0.58, 0.17), mat_coat, 0.015, bevel_w=0.03))
lantern_pivot = bpy.data.objects.new("Lantern_Pivot", None)
lantern_pivot.location = (0.54, -0.48, 1.56)
lantern_pivot.parent = hero
scene.collection.objects.link(lantern_pivot)

attach(add_box("Lantern_Handle", (0, 0, -0.09), (0.04, 0.04, 0.18), mat_brass, 0.008), lantern_pivot)
attach(add_box("Lantern_Cap", (0, 0, -0.20), (0.30, 0.30, 0.07), mat_brass, 0.010, bevel_w=0.015), lantern_pivot)
attach(add_box("Lantern_Base", (0, 0, -0.62), (0.30, 0.30, 0.07), mat_brass, 0.010, bevel_w=0.015), lantern_pivot)
attach(add_box("Lantern_Glass", (0, 0, -0.41), (0.20, 0.20, 0.36), mat_amber_glow, 0.0), lantern_pivot)

# 4 vertical brass corner cage struts
for sx in (-0.12, 0.12):
    for sy in (-0.12, 0.12):
        attach(add_box(f"Lantern_Strut_{sx}_{sy}", (sx, sy, -0.41), (0.03, 0.03, 0.42), mat_brass, 0.006), lantern_pivot)

# Inner flickering flame core
bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.075, location=(0, 0, -0.41))
flame = bpy.context.active_object
flame.name = "Lantern_Flame"
flame.scale = (0.85, 0.85, 1.45)
flame.data.materials.append(mat_flame)
attach(flame, lantern_pivot)

hl_data = bpy.data.lights.new(name="Hero_Lantern_Light", type="POINT")
hl_data.energy = 240.0
hl_data.color = (1.0, 0.66, 0.24)
hl_data.shadow_soft_size = 0.40
hl_obj = bpy.data.objects.new(name="Hero_Lantern_Light", object_data=hl_data)
hl_obj.location = (0, 0, -0.41)
hl_obj.parent = lantern_pivot
scene.collection.objects.link(hl_obj)

# Dual anime rim lighting: cool blue moon rim + subtle back-left silhouette kicker
moon_sun = bpy.data.lights.new(name="Moon_Rim_Light", type="SUN")
moon_sun.energy = 2.8
moon_sun.color = (0.64, 0.78, 1.0)
moon_sun_obj = bpy.data.objects.new(name="Moon_Rim_Light", object_data=moon_sun)
moon_sun_obj.rotation_euler = (math.radians(-56), math.radians(16), math.radians(158))
scene.collection.objects.link(moon_sun_obj)

fill_data = bpy.data.lights.new(name="Cool_Kicker_Area", type="AREA")
fill_data.energy = 90.0
fill_data.size = 2.5
fill_data.color = (0.50, 0.68, 0.96)
fill_obj = bpy.data.objects.new(name="Cool_Kicker_Area", object_data=fill_data)
fill_obj.location = (-4.2, 2.2, 3.6)
fill_obj.rotation_euler = (Vector((-1.2, 0.0, 1.6)) - fill_obj.location).to_track_quat("-Z", "Y").to_euler()
scene.collection.objects.link(fill_obj)

# ---------------------------------------------------------------------------
# 7. LIGHTWEIGHT 3D ANIMATED FALLING RAIN STREAKS (120 angled thin planes)
# ---------------------------------------------------------------------------
rain_parent = bpy.data.objects.new("Rain_System", None)
scene.collection.objects.link(rain_parent)

verts = []
edges = []
faces = []
rain_rng = random.Random(7)
for i in range(120):
    rx = rain_rng.uniform(-7.5, 6.5)
    ry = rain_rng.uniform(-5.5, 5.5)
    rz = rain_rng.uniform(-0.5, 11.5)
    rlen = rain_rng.uniform(0.38, 0.85)
    slant = rlen * 0.14
    w = 0.011
    b = len(verts)
    verts.extend([
        (rx, ry, rz),
        (rx + w, ry, rz),
        (rx + slant + w, ry, rz - rlen),
        (rx + slant, ry, rz - rlen),
    ])
    faces.append((b, b + 1, b + 2, b + 3))

rain_mesh = bpy.data.meshes.new("Rain_Streaks_Mesh")
rain_mesh.from_pydata(verts, edges, faces)
rain_mesh.update()
rain_obj = bpy.data.objects.new("Rain_Streaks", rain_mesh)
rain_obj.data.materials.append(mat_rain)
rain_obj.parent = rain_parent
scene.collection.objects.link(rain_obj)

# ---------------------------------------------------------------------------
# 8. COMPOSITOR: MIST HAZE + FOG GLOW ANIME BLOOM (Blender 4.x & 5.x Safe)
# ---------------------------------------------------------------------------
def setup_compositor():
    nt = None
    if hasattr(scene, "node_tree") and hasattr(scene, "use_nodes"):
        try:
            scene.use_nodes = True
            nt = scene.node_tree
        except Exception:
            nt = None
    if nt is None and hasattr(scene, "compositing_node_group"):
        try:
            ng = bpy.data.node_groups.new("Day06_Compositor", "CompositorNodeTree")
            scene.compositing_node_group = ng
            nt = ng
        except Exception:
            nt = None
    if nt is None:
        print("Compositor skipped (API unavailable in this Blender build).")
        return

    try:
        cn = nt.nodes
        cl = nt.links
        cn.clear()

        rl = cn.new("CompositorNodeRLayers")
        rl.location = (-500, 0)

        glare = cn.new("CompositorNodeGlare")
        glare.location = (180, 0)
        if hasattr(glare, "glare_type"):
            glare.glare_type = "FOG_GLOW"
        if hasattr(glare, "quality"):
            glare.quality = "MEDIUM"
        if hasattr(glare, "threshold"):
            glare.threshold = 1.05
        if hasattr(glare, "size"):
            glare.size = 7
        if hasattr(glare, "mix"):
            glare.mix = -0.35

        # Optional Mist haze blend if socket exists
        out_src = rl.outputs.get("Image") or rl.outputs[0]
        if "Mist" in rl.outputs:
            mist_mix = cn.new("CompositorNodeMixRGB")
            mist_mix.location = (-160, 0)
            mist_mix.blend_type = "MIX"
            mist_mix.inputs[2].default_value = (*hex_to_linear("#131B2B"), 1.0)
            mist_mul = cn.new("CompositorNodeMath")
            mist_mul.operation = "MULTIPLY"
            mist_mul.location = (-320, -180)
            mist_mul.inputs[1].default_value = 0.42
            cl.new(rl.outputs["Mist"], mist_mul.inputs[0])
            cl.new(mist_mul.outputs[0], mist_mix.inputs["Fac"])
            cl.new(out_src, mist_mix.inputs[1])
            cl.new(mist_mix.outputs["Image"], glare.inputs["Image"])
        else:
            cl.new(out_src, glare.inputs["Image"])

        # Blender 4.x uses CompositorNodeComposite; 5.x may expose Group Output
        comp = None
        try:
            comp = cn.new("CompositorNodeComposite")
        except Exception:
            comp = cn.new("NodeGroupOutput")
            if hasattr(nt, "interface"):
                nt.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        comp.location = (480, 0)
        cl.new(glare.outputs["Image"], comp.inputs[0])
    except Exception as exc:
        print(f"Compositor fallback (continuing cleanly): {exc}")


setup_compositor()

# ---------------------------------------------------------------------------
# 9. ANIMATE CAMERA, KURO, 8-SEG SCARF, LANTERN & FALLING RAIN (180 frames)
# ---------------------------------------------------------------------------
cam_data = bpy.data.cameras.new(name="Hero_Camera")
cam_data.lens = 36.0
cam_obj = bpy.data.objects.new(name="Hero_Camera", object_data=cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

target = Vector((-0.55, 0.0, 1.72))

for f in range(1, 181, 6):
    t = (f - 1) / 30.0
    angle = math.radians(-26.0 + 42.0 * (f / 180.0))
    dist = 6.35 - 1.20 * (f / 180.0)
    cam_obj.location = (
        target.x + math.sin(angle) * dist,
        target.y - math.cos(angle) * dist,
        1.12 + 0.34 * math.sin(t * 0.55),
    )
    cam_obj.rotation_euler = (target - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
    cam_obj.keyframe_insert(data_path="location", frame=f)
    cam_obj.keyframe_insert(data_path="rotation_euler", frame=f)

    hero.location = (-1.5 + 0.62 * (f / 180.0), 0.0, 0.028 * abs(math.sin(t * 3.1)))
    hero.keyframe_insert(data_path="location", frame=f)

    # Smooth 8-segment ribbon scarf wind wave
    for si, seg in enumerate(scarf_segs):
        seg.location.z = 2.11 + (0.04 + si * 0.014) * math.sin(t * 5.6 - si * 0.65)
        seg.location.y = 0.12 + si * 0.05 + 0.045 * math.cos(t * 4.8 - si * 0.55)
        seg.rotation_euler = (0.0, math.radians(10.0 * math.sin(t * 5.2 - si * 0.6)), 0.0)
        seg.keyframe_insert(data_path="location", frame=f)
        seg.keyframe_insert(data_path="rotation_euler", frame=f)

    # Swinging caged lantern + flickering energy + flame pulse
    lantern_pivot.rotation_euler = (0.0, math.radians(11.0 * math.sin(t * 2.8)), 0.0)
    lantern_pivot.keyframe_insert(data_path="rotation_euler", frame=f)

    hl_data.energy = 235.0 + 42.0 * math.sin(t * 9.2)
    hl_data.keyframe_insert(data_path="energy", frame=f)

    f_scale = 0.85 + 0.22 * math.sin(t * 14.0)
    flame.scale = (0.85 * f_scale, 0.85 * f_scale, 1.45 * f_scale)
    flame.keyframe_insert(data_path="scale", frame=f)

    # Steady diagonal falling rain loop (wraps cleanly every 30 frames)
    rain_z = -(f % 30) * 0.22
    rain_x = (f % 30) * 0.03
    rain_parent.location = (rain_x, 0.0, rain_z)
    rain_parent.keyframe_insert(data_path="location", frame=f)

# Save .blend file
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print(f"BLEND SAVED: {OUT_BLEND}")

# Render crisp preview keyframe still first
scene.frame_set(90)
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = PREVIEW_PNG
bpy.ops.render.render(write_still=True)
print(f"DAY 06 CINEMA PREVIEW SAVED: {PREVIEW_PNG}")

# Optional full 180-frame export -> stitch with stitch_blender_mp4.py
if RENDER_ANIM:
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = os.path.join(FRAMES_V2_DIR, "frame_")
    bpy.ops.render.render(animation=True)
    print(f"ALL 180 FRAMES SAVED TO: {FRAMES_V2_DIR}")
else:
    print("RENDER_ANIM=False -> preview only. Flip RENDER_ANIM=True to export frames_v2/ for stitch_blender_mp4.py.")
