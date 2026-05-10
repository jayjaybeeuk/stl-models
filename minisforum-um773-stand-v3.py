#!/usr/bin/env python3
"""Generate a vertical cradle stand for Minisforum UM773 Lite (127x128x47mm) - v3.

v2 change: centre post in vent gaps reduces max bridge span from ~44mm to ~18mm.
v3 change: rewritten with trimesh boolean union so the STL is a clean single
manifold solid — no internal faces, no overlapping geometry, slicer-safe.

Requires: pip install trimesh manifold3d
"""
import trimesh
import numpy as np

# UM773 Lite dimensions (mm)
PC_WIDTH = 127.0
PC_DEPTH = 128.0
PC_HEIGHT = 47.0  # this is the "thickness" gripped by the cradle walls

# Stand parameters
WALL_THICK = 4.0
BASE_THICK = 5.0
CRADLE_HEIGHT = 40.0
SLOT_WIDTH = PC_HEIGHT + 1.5        # slightly loose for easy insertion
BASE_WIDTH = SLOT_WIDTH + 2 * WALL_THICK + 20
BASE_DEPTH = PC_DEPTH + 10
GRIP_DEPTH = 60.0

def box(sx, sy, sz, ox=0.0, oy=0.0, oz=0.0):
    """Return a trimesh box (sx×sy×sz) with its corner at (ox, oy, oz)."""
    m = trimesh.creation.box(extents=(sx, sy, sz))
    m.apply_translation((ox + sx / 2, oy + sy / 2, oz + sz / 2))
    return m

def union(parts):
    """Boolean-union a list of trimesh meshes into one manifold solid."""
    result = parts[0]
    for part in parts[1:]:
        result = trimesh.boolean.union([result, part], engine='manifold')
    return result

def create_stand():
    parts = []

    # === BASE PLATE ===
    parts.append(box(BASE_WIDTH, BASE_DEPTH, BASE_THICK,
                     -BASE_WIDTH / 2, -BASE_DEPTH / 2, 0))

    # === SIDE WALLS with ventilation gaps ===
    vent_start_z = BASE_THICK + 8       # vents start 8mm above base top
    vent_height  = CRADLE_HEIGHT - 12   # 8mm solid margin at top and bottom
    num_vents    = 3
    segment_h    = vent_height / (2 * num_vents + 1)   # height of each band
    post_depth   = 8.0                  # Y depth of each structural post

    for side in (-1, 1):
        wall_x = -SLOT_WIDTH / 2 - WALL_THICK if side == -1 else SLOT_WIDTH / 2

        # Solid section from base up to where vents start
        parts.append(box(WALL_THICK, GRIP_DEPTH, vent_start_z,
                         wall_x, -GRIP_DEPTH / 2, 0))

        for i in range(2 * num_vents + 1):
            seg_z = vent_start_z + i * segment_h
            if i % 2 == 0:  # solid band
                parts.append(box(WALL_THICK, GRIP_DEPTH, segment_h,
                                 wall_x, -GRIP_DEPTH / 2, seg_z))
            else:           # vent gap — three posts keep max bridge ≤ ~18 mm
                # Front post
                parts.append(box(WALL_THICK, post_depth, segment_h,
                                 wall_x, -GRIP_DEPTH / 2, seg_z))
                # Centre post
                parts.append(box(WALL_THICK, post_depth, segment_h,
                                 wall_x, -post_depth / 2, seg_z))
                # Back post
                parts.append(box(WALL_THICK, post_depth, segment_h,
                                 wall_x, GRIP_DEPTH / 2 - post_depth, seg_z))

        # Solid section above vents to top of cradle
        top_z     = vent_start_z + vent_height
        remaining = CRADLE_HEIGHT + BASE_THICK - top_z
        if remaining > 0:
            parts.append(box(WALL_THICK, GRIP_DEPTH, remaining,
                             wall_x, -GRIP_DEPTH / 2, top_z))

    # === FRONT LIP ===
    lip_h = 15.0
    lip_d = WALL_THICK
    parts.append(box(SLOT_WIDTH, lip_d, lip_h + BASE_THICK,
                     -SLOT_WIDTH / 2, -GRIP_DEPTH / 2, 0))

    # === BACK LIP ===
    parts.append(box(SLOT_WIDTH, lip_d, lip_h + BASE_THICK,
                     -SLOT_WIDTH / 2, GRIP_DEPTH / 2 - lip_d, 0))

    # === SUPPORT RIBS (lift PC for bottom airflow) ===
    rib_h     = 3.0
    rib_w     = 3.0
    num_ribs  = 3
    rib_pitch = GRIP_DEPTH / (num_ribs + 1)
    for i in range(num_ribs):
        rib_y = -GRIP_DEPTH / 2 + rib_pitch * (i + 1) - rib_w / 2
        parts.append(box(SLOT_WIDTH, rib_w, BASE_THICK + rib_h,
                         -SLOT_WIDTH / 2, rib_y, 0))

    print(f"  Unioning {len(parts)} parts with manifold engine...")
    result = union(parts)
    return result


if __name__ == "__main__":
    print("Generating Minisforum UM773 Lite vertical stand v3...")
    print(f"  PC dimensions   : {PC_WIDTH}x{PC_DEPTH}x{PC_HEIGHT}mm")
    print(f"  Slot width      : {SLOT_WIDTH}mm")
    print(f"  Base            : {BASE_WIDTH}x{BASE_DEPTH}x{BASE_THICK}mm")
    print(f"  Cradle height   : {CRADLE_HEIGHT}mm")
    print(f"  Grip depth      : {GRIP_DEPTH}mm")
    print(f"  Max bridge span : ~{GRIP_DEPTH/2 - 8 - 8/2:.0f}mm")

    stand = create_stand()

    if not stand.is_watertight:
        print("  WARNING: mesh is not watertight — attempting repair...")
        trimesh.repair.fill_holes(stand)

    print(f"  Watertight      : {stand.is_watertight}")
    print(f"  Faces           : {len(stand.faces)}")

    output_path = "minisforum-um773-lite-stand-v3.stl"
    stand.export(output_path)
    print(f"\nSaved to: {output_path}")
    print(f"Print orientation : flat (base down)")
    print(f"Supports          : none needed")
