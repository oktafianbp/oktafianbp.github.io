"""Blender 4.2 LTS (and 2.93+ fallback) scalar Principled BSDF PBR material library.
- Strictly scalar Principled BSDF parameters (Base Color, Roughness, Metallic, Specular IOR Level,
  optional Coat Weight, Emissive, Alpha). Zero bitmap textures, zero non-glTF procedural shaders.
- Uses 3 shared vertex-color shaders (cad_metal, cad_matte, cad_gloss) so detailed assemblies
  merge cleanly into <= 14 glTF primitives per model.
- Blender 4.2 EEVEE Next compatible (surface_render_method='BLENDED' with < 4.2 blend_method fallback).
"""
import bpy


def _set_input(bsdf, names, value):
    for n in names:
        if n in bsdf.inputs:
            bsdf.inputs[n].default_value = value
            return


def _make_vcol_shader(name, metallic=0.0, roughness=0.45, specular=0.50, coat=0.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF") or nt.nodes.new("ShaderNodeBsdfPrincipled")
    vcol = nt.nodes.new("ShaderNodeVertexColor")
    vcol.layer_name = "Col"
    nt.links.new(vcol.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    _set_input(bsdf, ("Specular IOR Level", "Specular"), specular)
    if coat > 0.0:
        _set_input(bsdf, ("Coat Weight", "Clearcoat"), coat)
    return mat


def make_pbr_mat(
    name,
    rgba,
    metallic=0.0,
    roughness=0.45,
    specular=0.5,
    emission=None,
    emission_strength=0.0,
    alpha=1.0,
    coat=0.0,
):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF") or nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (rgba[0], rgba[1], rgba[2], 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    _set_input(bsdf, ("Specular IOR Level", "Specular"), specular)
    if coat > 0.0:
        _set_input(bsdf, ("Coat Weight", "Clearcoat"), coat)
    if emission is not None and emission_strength > 0.0:
        _set_input(bsdf, ("Emission Color", "Emission"), (emission[0], emission[1], emission[2], 1.0))
        _set_input(bsdf, ("Emission Strength",), emission_strength)
    if alpha < 0.999:
        bsdf.inputs["Alpha"].default_value = alpha
        if hasattr(mat, "surface_render_method"):
            mat.surface_render_method = "BLENDED"
        if hasattr(mat, "blend_method"):
            mat.blend_method = "BLEND"
        if hasattr(mat, "shadow_method"):
            mat.shadow_method = "NONE"
    return mat


def palette():
    """Returns canonical scalar PBR palette (IEC 60445 conductor & IEC 60073 status inspired)."""
    s_metal = _make_vcol_shader("mat_cad_metal", metallic=0.86, roughness=0.28, specular=0.60)
    s_matte = _make_vcol_shader("mat_cad_matte", metallic=0.10, roughness=0.52, specular=0.42)
    s_gloss = _make_vcol_shader("mat_cad_gloss", metallic=0.06, roughness=0.14, specular=0.70)

    return {
        # Metallic CAD parts -> tuple (shader, sRGB color painted into Col color attribute)
        "cast_iron": (s_metal, (0.20, 0.27, 0.36)),
        "chassis": (s_metal, (0.10, 0.14, 0.20)),
        "steel": (s_metal, (0.64, 0.70, 0.78)),
        "steel_dark": (s_metal, (0.30, 0.36, 0.44)),
        "copper": (s_metal, (0.86, 0.48, 0.16)),
        "brass": (s_metal, (0.84, 0.66, 0.24)),
        "powder_dark": (s_metal, (0.06, 0.08, 0.11)),
        # Matte industrial plastics, PCB, cables, concrete, rubber, cab
        "panel_dark": (s_matte, (0.06, 0.08, 0.12)),
        "ic_black": (s_matte, (0.05, 0.06, 0.08)),
        "pcb": (s_matte, (0.03, 0.28, 0.16)),
        "pcb_blue": (s_matte, (0.06, 0.24, 0.52)),
        "wire_r": (s_matte, (0.76, 0.15, 0.12)),
        "wire_s": (s_matte, (0.88, 0.62, 0.08)),
        "wire_t": (s_matte, (0.16, 0.38, 0.74)),
        "wire_pe": (s_matte, (0.18, 0.62, 0.26)),
        "concrete": (s_matte, (0.50, 0.53, 0.57)),
        "asphalt": (s_matte, (0.11, 0.14, 0.19)),
        "rubber": (s_matte, (0.04, 0.045, 0.055)),
        "white_paint": (s_matte, (0.86, 0.89, 0.92)),
        "safety_amber": (s_matte, (0.95, 0.64, 0.06)),
        "safety_red": (s_matte, (0.84, 0.12, 0.16)),
        "safety_green": (s_matte, (0.10, 0.68, 0.38)),
        "park_green": (s_matte, (0.08, 0.36, 0.18)),
        "relief_slate": (s_matte, (0.14, 0.22, 0.31)),
        "lcd_matte": (s_matte, (0.06, 0.44, 0.54)),
        # Glossy ceramic insulators (Roughness 0.14 + Specular 0.70) & PV cells
        "ceramic": (s_gloss, (0.52, 0.23, 0.13)),
        "solar": (s_gloss, (0.07, 0.20, 0.56)),
        # Dedicated emissive / translucent shaders (never vertex-colored so JS can tint them cleanly)
        "lcd_bg": make_pbr_mat(
            "mat_lcd_bg",
            (0.05, 0.38, 0.48),
            metallic=0.10,
            roughness=0.18,
            specular=0.65,
            emission=(0.08, 0.62, 0.74),
            emission_strength=1.0,
        ),
        "glass_teal": make_pbr_mat(
            "mat_glass_teal",
            (0.24, 0.84, 0.78),
            metallic=0.08,
            roughness=0.12,
            specular=0.68,
            alpha=0.26,
        ),
        "glass_clear": make_pbr_mat(
            "mat_glass_clear",
            (0.48, 0.72, 0.88),
            metallic=0.06,
            roughness=0.10,
            specular=0.70,
            alpha=0.38,
        ),
        "led_teal": make_pbr_mat(
            "mat_led_teal",
            (0.37, 0.92, 0.83),
            metallic=0.2,
            roughness=0.22,
            emission=(0.08, 0.78, 0.68),
            emission_strength=1.45,
        ),
        "led_amber": make_pbr_mat(
            "mat_led_amber",
            (0.99, 0.86, 0.42),
            metallic=0.2,
            roughness=0.22,
            emission=(0.88, 0.56, 0.05),
            emission_strength=1.45,
        ),
        "led_rose": make_pbr_mat(
            "mat_led_rose",
            (0.99, 0.42, 0.52),
            metallic=0.2,
            roughness=0.22,
            emission=(0.90, 0.12, 0.28),
            emission_strength=1.55,
        ),
        "led_blue": make_pbr_mat(
            "mat_led_blue",
            (0.38, 0.65, 0.98),
            metallic=0.30,
            roughness=0.22,
            emission=(0.14, 0.40, 0.92),
            emission_strength=1.30,
        ),
    }
