"""Pure-Python + NumPy Procedural PBR Texture & Industrial Decal Atlas Generator (Blender 4.2 LTS).
- Zero Pillow dependency, zero external image files, 100% deterministic across Windows & Colab Linux.
- Generates packed 256x256 tiling micro-PBR normal + ORM (G=Roughness, B=Metallic) maps and
  domain albedo maps (FR-4 PCB green/blue, Monocrystalline Solar PV, Java Topographic Map).
- Generates crisp 512x256 industrial nameplate / faceplate / warning / floor-marking decal atlases
  using a deterministic 5x7 pixel-crisp industrial bitmap font + vector borders/chevrons.
"""
import bpy
import numpy as np


# Deterministic 5x7 uppercase + digit + engineering symbol bitmap font (7 rows of 5-bit patterns)
_FONT_5X7 = {
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "11110", "10001", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11100", "10010", "10001", "10001", "10001", "10010", "11100"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01110"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "00100", "00100", "01000"),
    ":": ("00000", "00100", "00100", "00000", "00100", "00100", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "~": ("00000", "00000", "01001", "10101", "10010", "00000", "00000"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "\u00b0": ("01100", "10010", "01100", "00000", "00000", "00000", "00000"),
    "\u00b7": ("00000", "00000", "00100", "01110", "00100", "00000", "00000"),
}


def _pack_rgba_image(name, rgba_u8, colorspace="sRGB", flip_y=True):
    """Packs an (H, W, 4) uint8 numpy array into a cached Blender image."""
    if name in bpy.data.images:
        return bpy.data.images[name]
    h, w, c = rgba_u8.shape
    assert c == 4, f"Expected 4 channels, got {c}"
    arr = rgba_u8[::-1, :, :] if flip_y else rgba_u8
    flat = np.ascontiguousarray(arr.astype(np.float32) * (1.0 / 255.0)).ravel()
    img = bpy.data.images.new(name=name, width=w, height=h, alpha=False)
    # CRITICAL Blender 4.2 order: set colorspace BEFORE writing pixels & packing!
    if colorspace == "Non-Color":
        try:
            img.colorspace_settings.name = "Non-Color"
        except Exception:
            pass
    img.pixels.foreach_set(flat)
    img.update()
    img.pack()
    return img


def _height_to_normal_u8(height_f32, strength=2.2):
    """Converts a seamless tiling float32 heightfield (H, W) into tangent-space RGB normal map (H, W, 4) uint8."""
    gx = (np.roll(height_f32, -1, axis=1) - np.roll(height_f32, 1, axis=1)) * 0.5 * strength
    gy = (np.roll(height_f32, -1, axis=0) - np.roll(height_f32, 1, axis=0)) * 0.5 * strength
    nz = np.ones_like(height_f32, dtype=np.float32)
    inv_len = 1.0 / np.sqrt(gx * gx + gy * gy + nz * nz + 1e-8)
    nx = (-gx * inv_len) * 0.5 + 0.5
    ny = (gy * inv_len) * 0.5 + 0.5
    nz = (nz * inv_len) * 0.5 + 0.5
    h, w = height_f32.shape
    out = np.empty((h, w, 4), dtype=np.uint8)
    out[:, :, 0] = np.clip(nx * 255.0, 0, 255).astype(np.uint8)
    out[:, :, 1] = np.clip(ny * 255.0, 0, 255).astype(np.uint8)
    out[:, :, 2] = np.clip(nz * 255.0, 0, 255).astype(np.uint8)
    out[:, :, 3] = 255
    return out


def _make_orm_u8(rough_f32, metal_f32, ao_f32=None):
    """Packs canonical glTF ORM texture: R=AO (default 1.0), G=Roughness, B=Metallic."""
    h, w = rough_f32.shape
    out = np.empty((h, w, 4), dtype=np.uint8)
    out[:, :, 0] = 255 if ao_f32 is None else np.clip(ao_f32 * 255.0, 0, 255).astype(np.uint8)
    out[:, :, 1] = np.clip(rough_f32 * 255.0, 0, 255).astype(np.uint8)
    out[:, :, 2] = np.clip(metal_f32 * 255.0, 0, 255).astype(np.uint8)
    out[:, :, 3] = 255
    return out


def _tile_smooth_noise(h, w, seed, blur_iters=2):
    rng = np.random.default_rng(seed)
    n = rng.standard_normal((h, w)).astype(np.float32)
    for _ in range(blur_iters):
        n = (
            n * 0.40
            + (np.roll(n, 1, axis=0) + np.roll(n, -1, axis=0) + np.roll(n, 1, axis=1) + np.roll(n, -1, axis=1)) * 0.15
        )
    mn, mx = float(n.min()), float(n.max())
    return (n - mn) / max(1e-6, mx - mn)


def get_brushed_metal_maps(size=256):
    """Anisotropic horizontal brushed-metal normal + ORM maps (G=Roughness 0.22..0.34, B=Metallic 0.82..0.90)."""
    n_name, o_name = "tex_brushed_metal_nrm", "tex_brushed_metal_orm"
    if n_name in bpy.data.images and o_name in bpy.data.images:
        return bpy.data.images[n_name], bpy.data.images[o_name]
    rng = np.random.default_rng(101)
    row_streaks = rng.uniform(0.0, 1.0, (size, 1)).astype(np.float32)
    fine = rng.uniform(-0.18, 0.18, (size, size)).astype(np.float32)
    # Stretch fine grain horizontally for brushed-steel anisotropy
    for _ in range(5):
        fine = 0.50 * fine + 0.25 * np.roll(fine, 1, axis=1) + 0.25 * np.roll(fine, -1, axis=1)
    y = np.linspace(0.0, 2.0 * np.pi * 6.0, size, endpoint=False, dtype=np.float32)[:, None]
    height = np.clip(0.55 * row_streaks + 0.35 * (fine + 0.5) + 0.10 * (0.5 + 0.5 * np.sin(y)), 0.0, 1.0)
    nrm_u8 = _height_to_normal_u8(height, strength=1.45)
    rough = np.clip(0.23 + 0.11 * height, 0.18, 0.38)
    metal = np.clip(0.84 + 0.06 * (1.0 - height), 0.80, 0.92)
    orm_u8 = _make_orm_u8(rough, metal)
    return (
        _pack_rgba_image(n_name, nrm_u8, colorspace="Non-Color", flip_y=False),
        _pack_rgba_image(o_name, orm_u8, colorspace="Non-Color", flip_y=False),
    )


def get_powdercoat_maps(size=256):
    """Micro-pebble RAL industrial powder-coat / ABS enclosure normal + ORM maps."""
    n_name, o_name = "tex_powdercoat_nrm", "tex_powdercoat_orm"
    if n_name in bpy.data.images and o_name in bpy.data.images:
        return bpy.data.images[n_name], bpy.data.images[o_name]
    coarse = _tile_smooth_noise(size, size, seed=202, blur_iters=3)
    fine = _tile_smooth_noise(size, size, seed=203, blur_iters=1)
    height = 0.62 * coarse + 0.38 * fine
    nrm_u8 = _height_to_normal_u8(height, strength=1.55)
    rough = np.clip(0.46 + 0.14 * height, 0.40, 0.64)
    metal = np.full((size, size), 0.08, dtype=np.float32)
    orm_u8 = _make_orm_u8(rough, metal)
    return (
        _pack_rgba_image(n_name, nrm_u8, colorspace="Non-Color", flip_y=False),
        _pack_rgba_image(o_name, orm_u8, colorspace="Non-Color", flip_y=False),
    )


def get_pcb_maps(variant="green", size=256):
    """FR-4 PCB albedo (green or blue solder mask + copper traces + golden pads + silkscreen) + shared normal & ORM."""
    alb_name = f"tex_pcb_{variant}_alb"
    n_name, o_name = "tex_pcb_shared_nrm", "tex_pcb_shared_orm"
    have_shared = n_name in bpy.data.images and o_name in bpy.data.images
    if alb_name in bpy.data.images and have_shared:
        return bpy.data.images[alb_name], bpy.data.images[n_name], bpy.data.images[o_name]

    # Build deterministic PCB trace, pad, via, and silkscreen masks
    trace_mask = np.zeros((size, size), dtype=np.float32)
    pad_mask = np.zeros((size, size), dtype=np.float32)
    silk_mask = np.zeros((size, size), dtype=np.float32)

    # Parallel orthogonal bus runs (45-deg corners simulated via stepped bands)
    for row in range(12, size, 24):
        trace_mask[row : row + 3, 8 : size - 8] = 1.0
        trace_mask[row + 7 : row + 9, 20 : size - 20] = 0.85
    for col in range(16, size, 32):
        trace_mask[10 : size - 10, col : col + 3] = 1.0

    # IC pin-header gold pad arrays + through-hole vias
    yy, xx = np.mgrid[0:size, 0:size]
    for cy in range(24, size, 48):
        for cx in range(24, size, 32):
            d2 = (xx - cx) ** 2 + (yy - cy) ** 2
            pad_mask[(d2 <= 22) & (d2 >= 5)] = 1.0
            trace_mask[d2 < 5] = 0.0
    for cy in range(12, size, 48):
        for cx in range(16, size, 64):
            pad_mask[cy : cy + 7, cx : cx + 10] = 1.0

    # White silkscreen component outlines & reference ticks
    for box_y in range(8, size - 32, 64):
        for box_x in range(8, size - 48, 64):
            silk_mask[box_y : box_y + 2, box_x : box_x + 42] = 1.0
            silk_mask[box_y + 28 : box_y + 30, box_x : box_x + 42] = 1.0
            silk_mask[box_y : box_y + 30, box_x : box_x + 2] = 1.0
            silk_mask[box_y : box_y + 30, box_x + 40 : box_x + 42] = 1.0

    weave = _tile_smooth_noise(size, size, seed=303, blur_iters=1) * 0.08
    if variant == "blue":
        base_col = np.array([22.0, 62.0, 128.0], dtype=np.float32)
        trace_col = np.array([42.0, 108.0, 188.0], dtype=np.float32)
    else:
        base_col = np.array([20.0, 82.0, 48.0], dtype=np.float32)
        trace_col = np.array([38.0, 134.0, 74.0], dtype=np.float32)
    gold_col = np.array([218.0, 184.0, 92.0], dtype=np.float32)
    silk_col = np.array([232.0, 238.0, 242.0], dtype=np.float32)

    rgb = np.broadcast_to(base_col, (size, size, 3)).copy()
    rgb += weave[:, :, None] * 28.0
    rgb = rgb * (1.0 - trace_mask[:, :, None]) + trace_col * trace_mask[:, :, None]
    rgb = rgb * (1.0 - pad_mask[:, :, None]) + gold_col * pad_mask[:, :, None]
    rgb = rgb * (1.0 - silk_mask[:, :, None]) + silk_col * silk_mask[:, :, None]

    alb_u8 = np.empty((size, size, 4), dtype=np.uint8)
    alb_u8[:, :, :3] = np.clip(rgb, 24, 243).astype(np.uint8)
    alb_u8[:, :, 3] = 255
    alb_img = _pack_rgba_image(alb_name, alb_u8, colorspace="sRGB", flip_y=True)

    if not have_shared:
        height = np.clip(0.30 + 0.35 * trace_mask + 0.45 * pad_mask + 0.20 * silk_mask + weave, 0.0, 1.0)
        nrm_u8 = _height_to_normal_u8(height, strength=2.6)
        rough = np.clip(0.36 - 0.14 * pad_mask + 0.18 * silk_mask - 0.05 * trace_mask, 0.16, 0.62)
        metal = np.clip(0.06 + 0.84 * pad_mask + 0.20 * trace_mask, 0.04, 0.92)
        orm_u8 = _make_orm_u8(rough, metal)
        nrm_img = _pack_rgba_image(n_name, nrm_u8, colorspace="Non-Color", flip_y=True)
        orm_img = _pack_rgba_image(o_name, orm_u8, colorspace="Non-Color", flip_y=True)
    else:
        nrm_img, orm_img = bpy.data.images[n_name], bpy.data.images[o_name]
    return alb_img, nrm_img, orm_img


def get_solar_pv_maps(size=256):
    """Monocrystalline solar PV cell array (chamfered dark silicon, white diamond corners, silver busbars & fingers)."""
    a_name, n_name, o_name = "tex_solar_pv_alb", "tex_solar_pv_nrm", "tex_solar_pv_orm"
    if a_name in bpy.data.images and n_name in bpy.data.images and o_name in bpy.data.images:
        return bpy.data.images[a_name], bpy.data.images[n_name], bpy.data.images[o_name]

    cell = size // 4  # 4x4 grid of cells per tile
    yy, xx = np.mgrid[0:size, 0:size]
    ly = yy % cell
    lx = xx % cell
    # Cell gap borders + chamfered corner diamonds (classic monocrystalline wafer cut)
    gap = (lx <= 1) | (lx >= cell - 2) | (ly <= 1) | (ly >= cell - 2)
    dc = np.minimum(lx, cell - 1 - lx) + np.minimum(ly, cell - 1 - ly)
    diamond = dc < 9
    white_backsheet = gap | diamond

    # Fine horizontal silver collector fingers + twin vertical busbars
    fingers = ((ly % 6) == 0) & (~white_backsheet)
    busbars = ((np.abs(lx - cell // 3) <= 1) | (np.abs(lx - (2 * cell) // 3) <= 1)) & (~white_backsheet)

    grain = _tile_smooth_noise(size, size, seed=404, blur_iters=2)
    rgb = np.empty((size, size, 3), dtype=np.float32)
    # Deep monocrystalline cobalt-indigo silicon (Khronos safe sRGB >= 30)
    rgb[:, :, 0] = 28.0 + 10.0 * grain
    rgb[:, :, 1] = 52.0 + 14.0 * grain
    rgb[:, :, 2] = 114.0 + 22.0 * grain

    rgb[fingers] = np.array([148.0, 168.0, 196.0], dtype=np.float32)
    rgb[busbars] = np.array([212.0, 222.0, 232.0], dtype=np.float32)
    rgb[white_backsheet] = np.array([224.0, 232.0, 238.0], dtype=np.float32)

    alb_u8 = np.empty((size, size, 4), dtype=np.uint8)
    alb_u8[:, :, :3] = np.clip(rgb, 26, 242).astype(np.uint8)
    alb_u8[:, :, 3] = 255

    height = np.where(white_backsheet, 0.25, 0.65).astype(np.float32)
    height = np.where(busbars, 0.85, height)
    height = np.where(fingers, 0.72, height)
    nrm_u8 = _height_to_normal_u8(height, strength=2.4)
    rough = np.where(white_backsheet, 0.34, 0.14).astype(np.float32)
    rough = np.where(busbars, 0.18, rough)
    metal = np.where(busbars | fingers, 0.78, 0.12).astype(np.float32)
    metal = np.where(white_backsheet, 0.04, metal)
    orm_u8 = _make_orm_u8(rough, metal)

    return (
        _pack_rgba_image(a_name, alb_u8, colorspace="sRGB", flip_y=True),
        _pack_rgba_image(n_name, nrm_u8, colorspace="Non-Color", flip_y=True),
        _pack_rgba_image(o_name, orm_u8, colorspace="Non-Color", flip_y=True),
    )


def get_concrete_asphalt_maps(size=256):
    """Aggregate stone / cast-concrete / asphalt / soil normal + ORM maps (tinted cleanly via COLOR_0)."""
    n_name, o_name = "tex_concrete_asphalt_nrm", "tex_concrete_asphalt_orm"
    if n_name in bpy.data.images and o_name in bpy.data.images:
        return bpy.data.images[n_name], bpy.data.images[o_name]
    c1 = _tile_smooth_noise(size, size, seed=505, blur_iters=4)
    c2 = _tile_smooth_noise(size, size, seed=506, blur_iters=1)
    rng = np.random.default_rng(507)
    speckle = rng.uniform(0.0, 1.0, (size, size)).astype(np.float32)
    height = np.clip(0.50 * c1 + 0.32 * c2 + 0.18 * speckle, 0.0, 1.0)
    nrm_u8 = _height_to_normal_u8(height, strength=3.0)
    rough = np.clip(0.72 + 0.20 * height, 0.65, 0.94)
    metal = np.full((size, size), 0.03, dtype=np.float32)
    orm_u8 = _make_orm_u8(rough, metal)
    return (
        _pack_rgba_image(n_name, nrm_u8, colorspace="Non-Color", flip_y=False),
        _pack_rgba_image(o_name, orm_u8, colorspace="Non-Color", flip_y=False),
    )


def get_topographic_java_maps(size=256):
    """Cartographic elevation contours + coordinate graticule (105E-115E) + subtle bathymetry ticks."""
    a_name, n_name = "tex_topo_java_alb", "tex_topo_java_nrm"
    if a_name in bpy.data.images and n_name in bpy.data.images:
        return bpy.data.images[a_name], bpy.data.images[n_name]
    elev = _tile_smooth_noise(size, size, seed=707, blur_iters=6)
    # Crisp topographic contour rings every 0.12 elevation band
    iso = np.abs(np.sin(elev * np.pi * 10.0)) < 0.09
    yy, xx = np.mgrid[0:size, 0:size]
    grat = ((xx % 32) == 0) | ((yy % 32) == 0)
    sub_grat = (((xx % 8) == 0) & ((yy % 32) < 3)) | (((yy % 8) == 0) & ((xx % 32) < 3))

    rgb = np.empty((size, size, 3), dtype=np.float32)
    rgb[:, :, 0] = 32.0 + 18.0 * elev
    rgb[:, :, 1] = 52.0 + 26.0 * elev
    rgb[:, :, 2] = 72.0 + 30.0 * elev
    rgb[iso] = np.array([76.0, 148.0, 142.0], dtype=np.float32)
    rgb[grat] = np.array([56.0, 102.0, 114.0], dtype=np.float32)
    rgb[sub_grat] = np.array([94.0, 178.0, 168.0], dtype=np.float32)

    alb_u8 = np.empty((size, size, 4), dtype=np.uint8)
    alb_u8[:, :, :3] = np.clip(rgb, 28, 236).astype(np.uint8)
    alb_u8[:, :, 3] = 255
    height = np.clip(elev + iso.astype(np.float32) * 0.12, 0.0, 1.0)
    nrm_u8 = _height_to_normal_u8(height, strength=1.8)
    return (
        _pack_rgba_image(a_name, alb_u8, colorspace="sRGB", flip_y=True),
        _pack_rgba_image(n_name, nrm_u8, colorspace="Non-Color", flip_y=True),
    )


def _draw_rect(buf, x0, y0, x1, y1, color):
    h, w, _ = buf.shape
    x0, x1 = max(0, int(x0)), min(w, int(x1))
    y0, y1 = max(0, int(y0)), min(h, int(y1))
    if x1 > x0 and y1 > y0:
        buf[y0:y1, x0:x1, :3] = color[:3]
        buf[y0:y1, x0:x1, 3] = 255


def _draw_border(buf, x0, y0, x1, y1, thick, color):
    _draw_rect(buf, x0, y0, x1, y0 + thick, color)
    _draw_rect(buf, x0, y1 - thick, x1, y1, color)
    _draw_rect(buf, x0, y0, x0 + thick, y1, color)
    _draw_rect(buf, x1 - thick, y0, x1, y1, color)


def _draw_chevron_bar(buf, x0, y0, x1, y1, c1, c2, pitch=14):
    h, w, _ = buf.shape
    x0, x1 = max(0, int(x0)), min(w, int(x1))
    y0, y1 = max(0, int(y0)), min(h, int(y1))
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    stripe = (((xx + yy) // pitch) % 2) == 0
    sub = buf[y0:y1, x0:x1]
    sub[stripe, :3] = c1[:3]
    sub[~stripe, :3] = c2[:3]
    sub[:, :, 3] = 255


def _draw_text_5x7(buf, x, y, text, color, scale=2, max_x=None):
    """Draws pixel-crisp 5x7 bitmap text top-down onto RGBA uint8 buffer."""
    cx = int(x)
    cy = int(y)
    s = max(1, int(scale))
    h, w, _ = buf.shape
    limit_x = w if max_x is None else min(w, int(max_x))
    for ch in str(text).upper():
        glyph = _FONT_5X7.get(ch, _FONT_5X7[" "])
        if cx + 5 * s > limit_x:
            break
        for r_idx, row_bits in enumerate(glyph):
            py0 = cy + r_idx * s
            py1 = min(h, py0 + s)
            if py0 >= h or py1 <= 0:
                continue
            for c_idx, bit in enumerate(row_bits):
                if bit == "1":
                    px0 = cx + c_idx * s
                    px1 = min(w, px0 + s)
                    if px0 < w and px1 > 0:
                        buf[max(0, py0) : py1, max(0, px0) : px1, :3] = color[:3]
                        buf[max(0, py0) : py1, max(0, px0) : px1, 3] = 255
        cx += 6 * s


def build_decal_atlas(name, panels, w=512, h=256):
    """Builds a single packed 512x256 sRGB industrial decal atlas from a list of panel dicts.

    Each panel dict supports:
      - id: unique string key returned in uv_map
      - rect: (x0, y0, pw, ph) in top-down pixel coordinates inside (w, h)
      - bg: (r, g, b) background 0..255
      - border: optional (r, g, b) border color
      - header_bg: optional (r, g, b) top bar background
      - header_text: optional header string
      - header_fg: optional (r, g, b) header text color
      - lines: list of (text, fg_rgb, scale) tuples
      - chevron: optional ("top"|"bottom"|"both", c1_rgb, c2_rgb, bar_h)
      - rivets: bool (draws 4 corner mounting screws)
      - ticks: optional ("ruler", fg_rgb) for vertical sight-gauge calibration markings

    Returns (bpy_image, uv_map) where uv_map[id] = (u0, v0, u1, v1) in Blender bottom-up UV space.
    """
    atlas_name = name if name.startswith("tex_") else f"tex_{name}"
    buf = np.zeros((h, w, 4), dtype=np.uint8)
    buf[:, :, :3] = (24, 30, 38)
    buf[:, :, 3] = 255
    uv_map = {}

    for p in panels:
        pid = p["id"]
        x0, y0, pw, ph = [int(v) for v in p["rect"]]
        x1, y1 = x0 + pw, y0 + ph
        bg = p.get("bg", (26, 34, 44))
        _draw_rect(buf, x0, y0, x1, y1, bg)

        chev = p.get("chevron")
        top_pad = 4
        bot_pad = 4
        if chev:
            mode, c1, c2, ch_h = chev
            if mode in ("top", "both"):
                _draw_chevron_bar(buf, x0 + 2, y0 + 2, x1 - 2, y0 + 2 + ch_h, c1, c2)
                top_pad = ch_h + 6
            if mode in ("bottom", "both"):
                _draw_chevron_bar(buf, x0 + 2, y1 - 2 - ch_h, x1 - 2, y1 - 2, c1, c2)
                bot_pad = ch_h + 6

        hdr_bg = p.get("header_bg")
        hdr_txt = p.get("header_text")
        cur_y = y0 + top_pad
        if hdr_bg is not None and hdr_txt:
            hdr_s = int(p.get("header_scale", 2))
            hdr_h = 7 * hdr_s + 8
            _draw_rect(buf, x0 + 2, cur_y, x1 - 2, cur_y + hdr_h, hdr_bg)
            _draw_text_5x7(
                buf,
                x0 + 8,
                cur_y + 4,
                hdr_txt,
                p.get("header_fg", (244, 248, 250)),
                scale=hdr_s,
                max_x=x1 - 6,
            )
            cur_y += hdr_h + 5

        if p.get("ticks") == "ruler":
            tick_col = p.get("tick_fg", (220, 232, 242))
            for k in range(11):
                ty = int(y0 + 10 + k * (ph - 20) / 10.0)
                tlen = 26 if (k % 2 == 0) else 14
                _draw_rect(buf, x0 + 6, ty, x0 + 6 + tlen, ty + 2, tick_col)

        for entry in p.get("lines", []):
            txt, fg, sc = entry
            _draw_text_5x7(buf, x0 + 8, cur_y, txt, fg, scale=sc, max_x=x1 - 6)
            cur_y += 7 * int(sc) + max(4, int(sc) * 2 + 1)

        if p.get("rivets", False):
            rc = p.get("rivet_fg", (175, 188, 202))
            for rx, ry in ((x0 + 5, y0 + 5), (x1 - 9, y0 + 5), (x0 + 5, y1 - 9), (x1 - 9, y1 - 9)):
                _draw_rect(buf, rx, ry, rx + 4, ry + 4, rc)

        border = p.get("border")
        if border is not None:
            _draw_border(buf, x0, y0, x1, y1, int(p.get("border_thick", 2)), border)

        # Convert top-down pixel rect to inset bottom-up Blender UV rect (1 px bleed margin)
        u0 = (x0 + 1.0) / float(w)
        u1 = (x1 - 1.0) / float(w)
        v0 = 1.0 - (y1 - 1.0) / float(h)
        v1 = 1.0 - (y0 + 1.0) / float(h)
        uv_map[pid] = (u0, v0, u1, v1)

    img = _pack_rgba_image(atlas_name, buf, colorspace="sRGB", flip_y=True)
    return img, uv_map
