"""Day 06 — Auto-Import VRoid/Mixamo Rigged Anime Character into Blender 3D Noir Bridge.

Supports:
  - `.fbx` (recommended: VRoid Studio -> export VRM -> convert or Mixamo FBX)
  - `.glb` / `.gltf` (direct modern 3D character format)
  - `.vrm` (if the free Blender VRM add-on is installed)

HOW TO USE:
  1. Put your character file inside:
     c:\\Users\\harsh\\OneDrive\\Desktop\\Downloads\\New folder (2)\\studio_v3_research\\blender_scripts\\characters\\
     (e.g. kuro.fbx, kuro.glb, or kuro.vrm)
  2. Open `day05_hero_shot.blend` in Blender -> Scripting tab
  3. Open this script and click Run Script (Alt+P)
"""

import glob
import math
import os
import bpy

BASE_DIR = r"c:\Users\harsh\OneDrive\Desktop\Downloads\New folder (2)\studio_v3_research\blender_scripts"
CHAR_DIR = os.path.join(BASE_DIR, "characters")
os.makedirs(CHAR_DIR, exist_ok=True)
PREVIEW_PNG = os.path.join(BASE_DIR, "day06_vroid_preview.png")

# Find first character file
candidates = []
for ext in ("*.fbx", "*.glb", "*.gltf", "*.vrm"):
    candidates.extend(glob.glob(os.path.join(CHAR_DIR, ext)))

if not candidates:
    raise FileNotFoundError(
        f"No character file found in {CHAR_DIR}.\n"
        "Drop a .fbx, .glb, .gltf, or .vrm file there (e.g. from VRoid Studio or Mixamo) and run again."
    )

char_path = candidates[0]
ext = os.path.splitext(char_path)[1].lower()
print(f"Importing character: {char_path}")

# Hide old blockout hero so the real anime character takes center stage
for obj in list(bpy.data.objects):
    if obj.name.startswith("KURO_") or obj.name.startswith("Kuro_") or obj.name.startswith("Scarf_"):
        obj.hide_render = True
        obj.hide_viewport = True

# Record existing objects so we only tag newly imported meshes
before = set(bpy.data.objects)

if ext == ".fbx":
    bpy.ops.import_scene.fbx(filepath=char_path)
elif ext in (".glb", ".gltf"):
    bpy.ops.import_scene.gltf(filepath=char_path)
elif ext == ".vrm":
    if hasattr(bpy.ops.import_scene, "vrm"):
        bpy.ops.import_scene.vrm(filepath=char_path)
    else:
        raise RuntimeError(
            "Install the free 'VRM Add-on for Blender' (Edit -> Preferences -> Get Extensions -> VRM) "
            "or export your character as .fbx / .glb instead."
        )

new_objs = [o for o in bpy.data.objects if o not in before]
root_objs = [o for o in new_objs if o.parent is None]

# Place cleanly on bridge deck at KURO's hero spot facing slightly toward camera
for r in root_objs:
    r.location = (-1.4, 0.0, 0.0)
    r.rotation_euler[2] += math.radians(22.0)

# Build reusable dark ink outline material (backface culled)
ink_mat = bpy.data.materials.get("Ink_Outline")
if ink_mat is None:
    ink_mat = bpy.data.materials.new("Ink_Outline")
    ink_mat.use_nodes = True
    ink_mat.use_backface_culling = True
    nt = ink_mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.02, 0.025, 0.04, 1.0)
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])

# Add subtle anime ink outline to character meshes (preserving VRoid/Mixamo textures!)
for o in new_objs:
    if o.type == "MESH" and not o.modifiers.get("InkOutline"):
        o.data.materials.append(ink_mat)
        mod = o.modifiers.new("InkOutline", "SOLIDIFY")
        mod.thickness = 0.008
        mod.offset = 1.0
        mod.use_flip_normals = True
        mod.material_offset = len(o.data.materials) - 1

# Warm amber hero rim + crisp keyframe render
scene = bpy.context.scene
scene.frame_set(90)
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = PREVIEW_PNG
bpy.ops.render.render(write_still=True)
print(f"DAY 06 REAL ANIME CHARACTER PREVIEW SAVED: {PREVIEW_PNG}")
