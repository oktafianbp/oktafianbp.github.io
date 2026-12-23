"""Generator 05 (Fase 4B, Normalized Studio Diorama Scale, 100% Pinout Architecture Parity):
Multi-Division Enterprise Cost Governance & Append-Only SHA-256 Audit Architecture.
Parity verified strictly against pinout_04_enterprise_cost_governance.svg:
- Octagonal dark-steel dais representing MySQL 8.0 InnoDB ACID + Fixed-Precision Integer Engine
  with 6 radial bus conduits to multi-division SoD RBAC approval towers.
- 6 beveled division server towers with stepped blade bezels, ventilation ribs & animated led_div_1..6.
- Central cylindrical SHA-256 cryptographic hash chain core with separated outer locking housing
  (grp_sha256_vault_shell, extras.housing=True) revealing solid inner locking splines and
  glowing led_sha256_core during X-Ray Housing.
- Orbital HTTP 304 Strong SHA-256 ETag cache ring (-85% redundant payload).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common.materials import palette
from common.utils import (
    reset_scene,
    make_group,
    add_box,
    add_cyl,
    add_torus,
    add_octa,
    add_hex_bolt,
    ground_to_z,
    merge_static_children,
)
from common.exporter import export_glb

OUT = sys.argv[-1]
reset_scene()
m = palette()

GROUND_Z = -0.94
root = make_group("grp_root_vault")

# ------------------------------------------------------------------
# 1. Octagonal ACID & Integer-Engine Dais + 6 Radial Data-Bus Channels
# ------------------------------------------------------------------
grp_base = make_group("grp_base_grid", loc=(0.0, 0.0, 0.0), parent=root)
add_cyl("dais_outer", 2.24, 2.16, 0.10, 12, (0.0, 0.0, GROUND_Z + 0.05), mat=m["chassis"], parent=grp_base, bevel_caps=0.014)
add_cyl("dais_inner", 1.16, 1.10, 0.06, 12, (0.0, 0.0, GROUND_Z + 0.13), mat=m["steel_dark"], parent=grp_base, bevel_caps=0.008)
add_cyl("vault_pedestal", 0.64, 0.56, 0.24, 16, (0.0, 0.0, GROUND_Z + 0.28), mat=m["cast_iron"], parent=grp_base, bevel_caps=0.012)
for i in range(6):
    a = (i / 6.0) * math.pi * 2.0
    add_box(f"bus_conduit_{i}", (1.06, 0.10, 0.035), (math.cos(a) * 1.12, math.sin(a) * 1.12, GROUND_Z + 0.115), rot=(0, 0, a), mat=m["steel"], parent=grp_base, bevel=0.005, bevel_segments=1)
    add_box(f"bus_cap_{i}", (0.34, 0.14, 0.022), (math.cos(a) * 0.94, math.sin(a) * 0.94, GROUND_Z + 0.136), rot=(0, 0, a), mat=m["brass"], parent=grp_base, bevel=0.003, bevel_segments=1)
    add_hex_bolt(f"dais_bolt_{i}", 0.038, 0.024, (math.cos(a + 0.52) * 1.98, math.sin(a + 0.52) * 1.98, GROUND_Z + 0.112), mat=m["brass"], parent=grp_base)

merge_static_children(grp_base)
ground_to_z(grp_base, GROUND_Z)

# ------------------------------------------------------------------
# 2. 6 Modular Beveled Division Approval Nodes (SoD RBAC Towers)
# ------------------------------------------------------------------
grp_divs = make_group("grp_divisions", loc=(0.0, 0.0, 0.0), parent=root)
DAIS_TOP_Z = GROUND_Z + 0.10
for i in range(6):
    a = (i / 6.0) * math.pi * 2.0
    px, py = math.cos(a) * 1.66, math.sin(a) * 1.56
    dg = make_group(
        f"inst_div_{i+1}",
        loc=(px, py, DAIS_TOP_Z),
        rot=(0.0, 0.0, a),
        parent=grp_divs,
        explode=(math.cos(a) * 0.72, 0.22, -math.sin(a) * 0.72),
    )
    add_box(f"div_base_{i}", (0.56, 0.56, 0.09), (0.0, 0.0, 0.045), mat=m["chassis"], parent=dg, bevel=0.012, bevel_segments=1)
    add_box(f"div_body_{i}", (0.48, 0.48, 0.74), (0.0, 0.0, 0.46), mat=m["cast_iron"], parent=dg, bevel=0.022, bevel_segments=1)
    # Stepped blade bezels & ventilation ribs
    for fi, fz in enumerate((0.22, 0.38, 0.54, 0.70)):
        add_box(f"div_fin_{i}_{fi}", (0.52, 0.36, 0.032), (0.0, 0.0, fz), mat=m["steel_dark"], parent=dg, bevel=0.005, bevel_segments=1)
    add_box(f"div_blade_face_{i}", (0.50, 0.24, 0.56), (0.0, 0.0, 0.46), mat=m["powder_dark"], parent=dg, bevel=0.006, bevel_segments=1)
    add_box(f"div_cap_{i}", (0.50, 0.50, 0.06), (0.0, 0.0, 0.86), mat=m["steel"], parent=dg, bevel=0.010, bevel_segments=1)
    merge_static_children(dg)
    add_box(f"led_div_{i+1}", (0.34, 0.34, 0.09), (0.0, 0.0, 0.935), mat=m["led_blue"], parent=dg, bevel=0.008, bevel_segments=1)

# ------------------------------------------------------------------
# 3. Central SHA-256 Hash Chain Vault (X-Ray Outer Sleeve Shell + Solid Inner Splines & Core)
# ------------------------------------------------------------------
grp_vault = make_group("grp_sha256_vault", loc=(0.0, 0.0, GROUND_Z + 0.96), parent=root, explode=(0.0, 0.75, 0.0))
# Outer protective sleeve & collars tagged housing=True -> grp_sha256_vault_shell!
add_cyl("vault_drum_top", 0.50, 0.46, 0.14, 18, (0.0, 0.0, 0.38), mat=m["steel"], parent=grp_vault, bevel_caps=0.012, housing=True)
add_cyl("vault_drum_bot", 0.46, 0.50, 0.14, 18, (0.0, 0.0, -0.38), mat=m["steel"], parent=grp_vault, bevel_caps=0.012, housing=True)
add_cyl("vault_core_sleeve", 0.41, 0.41, 0.64, 14, (0.0, 0.0, 0.0), mat=m["chassis"], parent=grp_vault, housing=True)
# Solid internal cryptographic locking splines, notched hash rings & orbital cage
for ti in range(6):
    ta = (ti / 6.0) * math.pi * 2.0
    add_box(f"vault_rib_{ti}", (0.09, 0.055, 0.76), (math.cos(ta) * 0.46, math.sin(ta) * 0.46, 0.0), rot=(0, 0, ta), mat=m["copper"], parent=grp_vault, bevel=0.006, bevel_segments=1)
    add_cyl(f"vault_pin_{ti}", 0.028, 0.028, 0.12, 8, (math.cos(ta) * 0.30, math.sin(ta) * 0.30, 0.0), (0, math.pi * 0.5, ta), mat=m["brass"], parent=grp_vault)
add_torus("vault_cage_ring", 0.66, 0.032, 28, 10, (0.0, 0.0, 0.0), (0.45, 0.30, 0.0), mat=m["steel"], parent=grp_vault)
merge_static_children(grp_vault, shell_name="grp_sha256_vault_shell")
add_octa("led_sha256_core", 0.34, (0.0, 0.0, 0.0), mat=m["led_teal"], parent=grp_vault)

# ------------------------------------------------------------------
# 4. Orbital HTTP 304 Strong SHA-256 ETag Cache Ring (-85% Payload)
# ------------------------------------------------------------------
grp_etag = make_group("grp_etag_ring", loc=(0.0, 0.0, GROUND_Z + 0.96), parent=root, explode=(0.0, 0.42, 0.0))
add_torus("etag_ring_body", 1.14, 0.028, 36, 10, (0.0, 0.0, 0.0), (0.16, 0.0, 0.0), mat=m["led_teal"], parent=grp_etag)
for ei in range(6):
    ea = (ei / 6.0) * math.pi * 2.0
    add_box(f"etag_node_{ei}", (0.09, 0.09, 0.09), (math.cos(ea) * 1.14, math.sin(ea) * 1.14, math.sin(ea) * 0.18), mat=m["led_teal"], parent=grp_etag, bevel=0.010, bevel_segments=1)
em = merge_static_children(grp_etag, keep_prefixes=())
em.name = "fx_etag_torus"

export_glb(OUT)
