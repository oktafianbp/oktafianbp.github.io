"""glTF 2.0 (.glb) exporter preserving custom extras (explodeVec, housing, partInfo, screenSpec),
COLOR_0, TEXCOORD_0, and packed EXT_texture_webp micro-PBR maps across Blender 4.2 LTS.
Coordinate invariant: Blender right-handed +Z-up is exported to glTF +Y-up via export_yup=True.
"""
import os
import bpy
from common.utils import audit_and_clean_scene


def export_glb(filepath):
    os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
    audit_and_clean_scene()

    op_rna = bpy.ops.export_scene.gltf.get_rna_type()
    props = {p.identifier: p for p in op_rna.properties}

    kwargs = {
        "filepath": filepath,
        "export_format": "GLB",
        "export_yup": True,
        "export_apply": True,
        "export_extras": True,
        "export_materials": "EXPORT",
        "export_texcoords": True,
        "export_normals": True,
        "export_tangents": True,
        "export_image_format": "WEBP",
        "export_image_quality": 82,
        "export_image_webp_fallback": False,
        "export_cameras": False,
        "export_lights": False,
    }

    # Blender 4.2 LTS uses export_vertex_color + export_attributes instead of export_colors
    if "export_vertex_color" in props:
        enum_ids = [item.identifier for item in props["export_vertex_color"].enum_items]
        if "MATERIAL" in enum_ids:
            kwargs["export_vertex_color"] = "MATERIAL"
        elif "ACTIVE" in enum_ids:
            kwargs["export_vertex_color"] = "ACTIVE"
        if "export_all_vertex_colors" in props:
            kwargs["export_all_vertex_colors"] = False
        if "export_attributes" in props:
            kwargs["export_attributes"] = True
    elif "export_colors" in props:
        kwargs["export_colors"] = True

    filtered = {k: v for k, v in kwargs.items() if k in props}
    bpy.ops.export_scene.gltf(**filtered)
    tri_count = sum(sum(max(1, len(p.vertices) - 2) for p in m.polygons) for m in bpy.data.meshes)
    print(
        f"BLENDER_EXPORT_OK {os.path.basename(filepath)} "
        f"ver={bpy.app.version_string.split()[0]} meshes={len(bpy.data.meshes)} "
        f"tris={tri_count} images={len(bpy.data.images)} "
        f"vcol_key={'export_vertex_color' if 'export_vertex_color' in filtered else 'export_colors'}"
    )
