"""Blender 4.2 LTS PBR Material Library with Procedural Micro-PBR (EXT_texture_webp) & Vertex Color Parity.
- Connects deterministic NumPy normal + canonical ORM (ShaderNodeSeparateColor G=Roughness, B=Metallic,
  Non-Color) maps onto metallic, powdercoat matte, and concrete/asphalt shaders while keeping COLOR_0 intact.
- Adds domain PBR shaders (FR-4 PCB green/blue, Monocrystalline Solar PV, Topographic Java) and crisp
  industrial decal atlas shader helper (`make_decal_atlas_mat`).
- `enable_cycles_ao_cavity()` stays STRICTLY OUTSIDE default glTF export graphs and is invoked ONLY by
  `render_posters_cycles.py` when `render.engine == "CYCLES"`, guaranteeing COLOR_0 is never stripped.
"""
import bpy
from common import textures


def _set_input(bsdf, names, value):
    for n in names:
        if n in bsdf.inputs:
            bsdf.inputs[n].default_value = value
            return


def _wire_orm_and_normal(nt, bsdf, nrm_img=None, orm_img=None, normal_strength=0.45):
    """Wires canonical ORM (G->Roughness, B->Metallic, Non-Color) and Normal Map into Principled BSDF."""
    uv_node = nt.nodes.new("ShaderNodeTexCoord")
    if orm_img is not None:
        tex_orm = nt.nodes.new("ShaderNodeTexImage")
        tex_orm.image = orm_img
        tex_orm.extension = "REPEAT"
        nt.links.new(uv_node.outputs["UV"], tex_orm.inputs["Vector"])
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        if hasattr(sep, "mode"):
            sep.mode = "RGB"
        nt.links.new(tex_orm.outputs["Color"], sep.inputs["Color"])
        nt.links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
        nt.links.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])
    if nrm_img is not None:
        tex_nrm = nt.nodes.new("ShaderNodeTexImage")
        tex_nrm.image = nrm_img
        tex_nrm.extension = "REPEAT"
        nt.links.new(uv_node.outputs["UV"], tex_nrm.inputs["Vector"])
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = float(normal_strength)
        nt.links.new(tex_nrm.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return uv_node


def _make_vcol_shader(
    name,
    metallic=0.0,
    roughness=0.45,
    specular=0.50,
    coat=0.0,
    nrm_img=None,
    orm_img=None,
    normal_strength=0.40,
):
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
    if nrm_img is not None or orm_img is not None:
        _wire_orm_and_normal(nt, bsdf, nrm_img=nrm_img, orm_img=orm_img, normal_strength=normal_strength)
    return mat


def _make_textured_domain_shader(
    name,
    alb_img,
    nrm_img=None,
    orm_img=None,
    metallic=0.0,
    roughness=0.42,
    specular=0.52,
    coat=0.0,
    normal_strength=0.55,
):
    """Dedicated PBR domain shader using sRGB Base Color texture (no VertexColor darkening)."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF") or nt.nodes.new("ShaderNodeBsdfPrincipled")
    uv_node = _wire_orm_and_normal(nt, bsdf, nrm_img=nrm_img, orm_img=orm_img, normal_strength=normal_strength)
    tex_alb = nt.nodes.new("ShaderNodeTexImage")
    tex_alb.image = alb_img
    tex_alb.extension = "REPEAT"
    nt.links.new(uv_node.outputs["UV"], tex_alb.inputs["Vector"])
    nt.links.new(tex_alb.outputs["Color"], bsdf.inputs["Base Color"])
    if orm_img is None:
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
    _set_input(bsdf, ("Specular IOR Level", "Specular"), specular)
    if coat > 0.0:
        _set_input(bsdf, ("Coat Weight", "Clearcoat"), coat)
    return mat


def make_decal_atlas_mat(name, img, roughness=0.32, metallic=0.12):
    """Creates an opaque Principled BSDF shader for crisp 512x256 nameplate / faceplate decal plates."""
    mat_name = name if name.startswith("mat_") else f"mat_{name}"
    if mat_name in bpy.data.materials:
        return bpy.data.materials[mat_name]
    mat = bpy.data.materials.new(name=mat_name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF") or nt.nodes.new("ShaderNodeBsdfPrincipled")
    uv_node = nt.nodes.new("ShaderNodeTexCoord")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.extension = "CLIP"
    nt.links.new(uv_node.outputs["UV"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = float(metallic)
    bsdf.inputs["Roughness"].default_value = float(roughness)
    _set_input(bsdf, ("Specular IOR Level", "Specular"), 0.55)
    return mat


def enable_cycles_ao_cavity(distance=0.18, strength=0.32):
    """Injects Cycles-only ShaderNodeAmbientOcclusion crevice darkening on opaque PBR materials.
    MUST NEVER be called during glTF .glb export (only inside render_posters_cycles.py when CYCLES).
    """
    if bpy.context.scene.render.engine != "CYCLES":
        return 0
    updated = 0
    for mat in bpy.data.materials:
        if not mat or not mat.use_nodes or not mat.node_tree:
            continue
        if any(tag in mat.name for tag in ("led_", "lcd_", "glass_", "water_", "decal_")):
            continue
        nt = mat.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        if not bsdf:
            continue
        bc_in = bsdf.inputs.get("Base Color")
        if not bc_in or not bc_in.is_linked:
            continue
        if any(n.type == "AMBIENT_OCCLUSION" for n in nt.nodes):
            continue
        orig_socket = bc_in.links[0].from_socket
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 8
        ao.inputs["Distance"].default_value = float(distance)
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = float(strength)
        nt.links.new(orig_socket, mix.inputs[6])  # A
        nt.links.new(ao.outputs["Color"], mix.inputs[7])  # B
        nt.links.new(mix.outputs[2], bc_in)  # Result
        updated += 1
    return updated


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
    """Returns canonical PBR palette with procedural NumPy micro-PBR maps (EXT_texture_webp),
    Khronos PBR Safe Albedo (sRGB 30-243), KHR_materials_clearcoat (0.75-1.0), IEC 60445 /
    SNI 0225:2020 (PUIL 2020), IEC 60204-1 s13.2.4, ISO 13850 E-Stop, and IEC 60073 status lamps.
    """
    m_nrm, m_orm = textures.get_brushed_metal_maps()
    p_nrm, p_orm = textures.get_powdercoat_maps()
    c_nrm, c_orm = textures.get_concrete_asphalt_maps()
    pcb_g_alb, pcb_nrm, pcb_orm = textures.get_pcb_maps("green")
    pcb_b_alb, _, _ = textures.get_pcb_maps("blue")
    pv_alb, pv_nrm, pv_orm = textures.get_solar_pv_maps()
    topo_alb, topo_nrm = textures.get_topographic_java_maps()

    s_metal = _make_vcol_shader(
        "mat_cad_metal", metallic=0.86, roughness=0.28, specular=0.60, nrm_img=m_nrm, orm_img=m_orm, normal_strength=0.36
    )
    s_matte = _make_vcol_shader(
        "mat_cad_matte", metallic=0.08, roughness=0.52, specular=0.44, nrm_img=p_nrm, orm_img=p_orm, normal_strength=0.32
    )
    # Clearcoat 0.88 emits KHR_materials_clearcoat for porcelain insulators, enamel, E-Stop
    # Subtle micro-enamel normal uses already-packed p_nrm (0 extra images, keeps merged UV parity clean)
    s_gloss = _make_vcol_shader(
        "mat_cad_gloss", metallic=0.06, roughness=0.14, specular=0.72, coat=0.88, nrm_img=p_nrm, normal_strength=0.04
    )
    s_concrete = _make_vcol_shader(
        "mat_cad_concrete_asphalt",
        metallic=0.03,
        roughness=0.84,
        specular=0.32,
        nrm_img=c_nrm,
        orm_img=None,
        normal_strength=0.62,
    )
    s_pcb_green = _make_textured_domain_shader(
        "mat_cad_pcb_green", pcb_g_alb, nrm_img=pcb_nrm, orm_img=None, metallic=0.16, roughness=0.34, specular=0.58, normal_strength=0.52
    )
    s_pcb_blue = _make_textured_domain_shader(
        "mat_cad_pcb_blue", pcb_b_alb, nrm_img=pcb_nrm, orm_img=None, metallic=0.16, roughness=0.34, specular=0.58, normal_strength=0.52
    )
    s_solar_pv = _make_textured_domain_shader(
        "mat_cad_solar_pv", pv_alb, nrm_img=pv_nrm, orm_img=None, metallic=0.18, roughness=0.14, specular=0.74, coat=0.88, normal_strength=0.44
    )
    s_topo_java = _make_textured_domain_shader(
        "mat_cad_topo_java", topo_alb, nrm_img=topo_nrm, metallic=0.06, roughness=0.56, specular=0.42, normal_strength=0.48
    )

    return {
        # Metallic CAD parts -> brushed-metal PBR + Khronos safe sRGB painted into Col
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
        # Matte industrial plastics, DIN rails, wiring, rubber (powder-coat micro-PBR)
        "panel_dark": (s_matte, (0.15, 0.18, 0.23)),
        "din_grey": (s_matte, (0.48, 0.51, 0.56)),
        "ic_black": (s_matte, (0.13, 0.14, 0.17)),
        # Domain-specific FR-4 PCB shaders (copper traces, golden pads, silkscreen)
        "pcb": s_pcb_green,
        "pcb_blue": s_pcb_blue,
        # Concrete / asphalt / paddy soil aggregate micro-PBR + COLOR_0
        "concrete": (s_concrete, (0.54, 0.57, 0.61)),
        "asphalt": (s_concrete, (0.17, 0.20, 0.25)),
        "terracotta_soil": (s_concrete, (0.46, 0.29, 0.19)),
        # Topographic Java relief contour shader
        "topo_java": s_topo_java,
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
        # Glossy clearcoat ceramics, PV monocrystalline silicon glass, enamel housings
        "ceramic": (s_gloss, (0.54, 0.25, 0.15)),
        "solar": s_solar_pv,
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
