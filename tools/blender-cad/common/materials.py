"""Blender 4.2 LTS (and 2.93+ fallback) scalar Principled BSDF PBR material library.
- Strictly scalar Principled BSDF parameters (Base Color, Roughness, Metallic, Specular IOR Level,
  optional Coat Weight, Emissive, Alpha). Zero bitmap textures, zero non-glTF procedural shaders.
- Uses 3 shared vertex-color shaders (cad_metal, cad_matte, cad_gloss) so detailed assemblies
  merge cleanly into <= 24 glTF primitives per model.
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
    """Returns canonical scalar PBR palette calibrated to Khronos PBR Safe Albedo (sRGB 30-243),
    KHR_materials_clearcoat (0.75-1.0), IEC 60445 / SNI 0225:2020 (PUIL 2020), IEC 60204-1 s13.2.4,
    ISO 13850 E-Stop, and IEC 60073 status lamps.
    """
    s_metal = _make_vcol_shader("mat_cad_metal", metallic=0.86, roughness=0.28, specular=0.60)
    s_matte = _make_vcol_shader("mat_cad_matte", metallic=0.08, roughness=0.52, specular=0.44)
    # Clearcoat 0.88 emits KHR_materials_clearcoat for porcelain insulators, PV glass, enamel, E-Stop
    s_gloss = _make_vcol_shader("mat_cad_gloss", metallic=0.06, roughness=0.14, specular=0.72, coat=0.88)

    return {
        # Metallic CAD parts -> tuple (shader, Khronos safe sRGB [0.12..0.95] painted into Col)
        "cast_iron": (s_metal, (0.24, 0.31, 0.40)),
        "chassis": (s_metal, (0.16, 0.21, 0.28)),
        "steel": (s_metal, (0.66, 0.72, 0.80)),
        "steel_dark": (s_metal, (0.32, 0.38, 0.46)),
        "brushed_alu": (s_metal, (0.78, 0.81, 0.85)),
        "galvanized_steel": (s_metal, (0.58, 0.62, 0.66)),
        "anodized_teal": (s_metal, (0.16, 0.50, 0.46)),
        "copper": (s_metal, (0.86, 0.48, 0.18)),
        "brass": (s_metal, (0.84, 0.66, 0.24)),
        "powder_dark": (s_metal, (0.15, 0.18, 0.22)),
        # Matte industrial plastics, DIN rails, PCB, soil, concrete, rubber (sRGB >= 30/255 = 0.118)
        "panel_dark": (s_matte, (0.15, 0.18, 0.23)),
        "din_grey": (s_matte, (0.48, 0.51, 0.56)),
        "ic_black": (s_matte, (0.13, 0.14, 0.17)),
        "pcb": (s_matte, (0.12, 0.36, 0.22)),
        "pcb_blue": (s_matte, (0.13, 0.30, 0.58)),
        "terracotta_soil": (s_matte, (0.44, 0.27, 0.18)),
        # IEC 60445 / SNI 0225:2020 (PUIL 2020) 3-phase power + Neutral + PE earth
        "wire_l1_brown": (s_matte, (0.44, 0.26, 0.16)),
        "wire_l2_black": (s_matte, (0.14, 0.15, 0.17)),
        "wire_l3_grey": (s_matte, (0.50, 0.53, 0.58)),
        "wire_n_blue": (s_matte, (0.22, 0.56, 0.88)),
        "wire_pe_green": (s_matte, (0.16, 0.62, 0.26)),
        "wire_pe_yellow": (s_matte, (0.90, 0.78, 0.14)),
        # Backwards-compatible aliases mapped to IEC 60445 modern phases
        "wire_r": (s_matte, (0.44, 0.26, 0.16)),
        "wire_s": (s_matte, (0.14, 0.15, 0.17)),
        "wire_t": (s_matte, (0.50, 0.53, 0.58)),
        "wire_pe": (s_matte, (0.16, 0.62, 0.26)),
        # IEC 60204-1 s13.2.4 internal control panel wiring
        "ctrl_ac_red": (s_matte, (0.80, 0.16, 0.16)),
        "ctrl_dc_blue": (s_matte, (0.16, 0.40, 0.80)),
        "ctrl_interlock_orange": (s_matte, (0.88, 0.44, 0.14)),
        # ISO 13850 E-Stop & IEC 60073 industrial safety colors
        "estop_red_ral3001": (s_gloss, (0.78, 0.13, 0.16)),
        "estop_yellow_ral1003": (s_gloss, (0.92, 0.74, 0.12)),
        "concrete": (s_matte, (0.52, 0.55, 0.59)),
        "asphalt": (s_matte, (0.16, 0.19, 0.24)),
        "rubber": (s_matte, (0.13, 0.14, 0.16)),
        "white_paint": (s_matte, (0.86, 0.89, 0.92)),
        "safety_amber": (s_matte, (0.92, 0.66, 0.12)),
        "safety_red": (s_matte, (0.82, 0.14, 0.18)),
        "safety_green": (s_matte, (0.14, 0.66, 0.38)),
        "w012_yellow": (s_matte, (0.93, 0.77, 0.12)),
        "w012_yellow_metal": (s_metal, (0.92, 0.76, 0.14)),
        "w012_black_metal": (s_metal, (0.14, 0.15, 0.18)),
        "pe_green_metal": (s_metal, (0.16, 0.62, 0.26)),
        "park_green": (s_matte, (0.14, 0.40, 0.22)),
        "relief_slate": (s_matte, (0.18, 0.26, 0.35)),
        "lcd_matte": (s_matte, (0.13, 0.46, 0.56)),
        # Glossy clearcoat ceramics, PV glass, enamel housings (Coat Weight 0.88)
        "ceramic": (s_gloss, (0.54, 0.25, 0.15)),
        "solar": (s_gloss, (0.13, 0.25, 0.58)),
        "enamel_cream": (s_gloss, (0.88, 0.86, 0.80)),
        # Dedicated emissive / translucent shaders (never vertex-colored so JS can tint them cleanly)
        "lcd_bg": make_pbr_mat(
            "mat_lcd_bg",
            (0.12, 0.40, 0.50),
            metallic=0.10,
            roughness=0.18,
            specular=0.65,
            emission=(0.08, 0.62, 0.74),
            emission_strength=1.0,
            coat=0.75,
        ),
        "glass_teal": make_pbr_mat(
            "mat_glass_teal",
            (0.24, 0.84, 0.78),
            metallic=0.08,
            roughness=0.12,
            specular=0.68,
            alpha=0.26,
            coat=0.80,
        ),
        "glass_clear": make_pbr_mat(
            "mat_glass_clear",
            (0.48, 0.72, 0.88),
            metallic=0.06,
            roughness=0.10,
            specular=0.70,
            alpha=0.38,
            coat=0.85,
        ),
        "water_clear": make_pbr_mat(
            "mat_water_clear",
            (0.26, 0.66, 0.82),
            metallic=0.04,
            roughness=0.08,
            specular=0.72,
            alpha=0.46,
            coat=0.90,
        ),
        "led_teal": make_pbr_mat(
            "mat_led_teal",
            (0.37, 0.92, 0.83),
            metallic=0.18,
            roughness=0.20,
            emission=(0.08, 0.78, 0.68),
            emission_strength=1.45,
            coat=0.85,
        ),
        "led_amber": make_pbr_mat(
            "mat_led_amber",
            (0.95, 0.84, 0.38),
            metallic=0.18,
            roughness=0.20,
            emission=(0.88, 0.56, 0.05),
            emission_strength=1.45,
            coat=0.85,
        ),
        "led_rose": make_pbr_mat(
            "mat_led_rose",
            (0.95, 0.40, 0.50),
            metallic=0.18,
            roughness=0.20,
            emission=(0.90, 0.12, 0.28),
            emission_strength=1.55,
            coat=0.85,
        ),
        "led_blue": make_pbr_mat(
            "mat_led_blue",
            (0.38, 0.65, 0.95),
            metallic=0.26,
            roughness=0.20,
            emission=(0.14, 0.40, 0.92),
            emission_strength=1.30,
            coat=0.85,
        ),
    }
