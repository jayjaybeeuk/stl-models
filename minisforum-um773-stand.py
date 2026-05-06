#!/usr/bin/env python3
"""Generate a vertical cradle stand for Minisforum UM773 Lite (127x128x47mm)."""
import numpy as np
from stl import mesh
import math

# UM773 Lite dimensions (mm)
PC_WIDTH = 127.0   # x - this sits in the cradle
PC_DEPTH = 128.0   # y - front to back
PC_HEIGHT = 47.0   # z - but in vertical stand, this is the "thickness" held by cradle

# Stand parameters
WALL_THICK = 4.0        # wall thickness
BASE_THICK = 5.0        # base plate thickness
CRADLE_HEIGHT = 40.0    # how high the side walls go
SLOT_WIDTH = PC_HEIGHT + 1.5  # slot to hold the PC (slightly loose for easy insertion)
TOLERANCE = 1.0         # extra space around PC
BASE_WIDTH = SLOT_WIDTH + 2 * WALL_THICK + 20  # total base width (extra for stability)
BASE_DEPTH = PC_DEPTH + 10  # base depth (slightly larger than PC)
GRIP_DEPTH = 60.0       # how deep the PC sits into the cradle (not full depth - for airflow)
VENT_SLOT_W = 8.0       # ventilation slot width
VENT_SLOT_GAP = 12.0    # gap between vent slots
FILLET_R = 3.0          # cosmetic radius (approximated with chamfers)

def box(x, y, z, ox=0, oy=0, oz=0):
    """Create a box mesh at offset (ox, oy, oz) with dimensions (x, y, z)."""
    vertices = np.array([
        [ox, oy, oz], [ox+x, oy, oz], [ox+x, oy+y, oz], [ox, oy+y, oz],
        [ox, oy, oz+z], [ox+x, oy, oz+z], [ox+x, oy+y, oz+z], [ox, oy+y, oz+z]
    ])
    faces = np.array([
        [0,3,1],[1,3,2],  # bottom
        [4,5,7],[5,6,7],  # top
        [0,1,5],[0,5,4],  # front
        [2,3,7],[2,7,6],  # back
        [0,4,7],[0,7,3],  # left
        [1,2,6],[1,6,5],  # right
    ])
    m = mesh.Mesh(np.zeros(12, dtype=mesh.Mesh.dtype))
    for i, f in enumerate(faces):
        for j in range(3):
            m.vectors[i][j] = vertices[f[j]]
    return m

def combine_meshes(meshes):
    """Combine multiple meshes into one."""
    total_faces = sum(len(m.vectors) for m in meshes)
    combined = mesh.Mesh(np.zeros(total_faces, dtype=mesh.Mesh.dtype))
    offset = 0
    for m in meshes:
        for i, v in enumerate(m.vectors):
            combined.vectors[offset + i] = v
        offset += len(m.vectors)
    return combined

def create_stand():
    parts = []
    
    # Center the stand on origin (x-axis)
    # The PC slot is centered on x=0
    
    # === BASE PLATE ===
    base_ox = -BASE_WIDTH / 2
    base_oy = -BASE_DEPTH / 2
    parts.append(box(BASE_WIDTH, BASE_DEPTH, BASE_THICK, base_ox, base_oy, 0))
    
    # === LEFT WALL (cradle side) ===
    left_wall_x = -SLOT_WIDTH / 2 - WALL_THICK
    parts.append(box(WALL_THICK, GRIP_DEPTH, CRADLE_HEIGHT + BASE_THICK, 
                     left_wall_x, -GRIP_DEPTH / 2, 0))
    
    # === RIGHT WALL (cradle side) ===
    right_wall_x = SLOT_WIDTH / 2
    parts.append(box(WALL_THICK, GRIP_DEPTH, CRADLE_HEIGHT + BASE_THICK,
                     right_wall_x, -GRIP_DEPTH / 2, 0))
    
    # === FRONT LIP (prevents PC sliding forward) ===
    lip_height = 15.0
    lip_depth = WALL_THICK
    parts.append(box(SLOT_WIDTH, lip_depth, lip_height + BASE_THICK,
                     -SLOT_WIDTH / 2, -GRIP_DEPTH / 2, 0))
    
    # === BACK LIP (prevents PC sliding backward) ===
    parts.append(box(SLOT_WIDTH, lip_depth, lip_height + BASE_THICK,
                     -SLOT_WIDTH / 2, GRIP_DEPTH / 2 - lip_depth, 0))
    
    # === SUPPORT RIBS on base (inside slot, to lift PC slightly for bottom airflow) ===
    rib_height = 3.0
    rib_width = 3.0
    num_ribs = 3
    rib_spacing = GRIP_DEPTH / (num_ribs + 1)
    for i in range(num_ribs):
        rib_y = -GRIP_DEPTH / 2 + rib_spacing * (i + 1) - rib_width / 2
        parts.append(box(SLOT_WIDTH, rib_width, BASE_THICK + rib_height,
                         -SLOT_WIDTH / 2, rib_y, 0))
    
    # === VENTILATION SLOTS in the side walls ===
    # We'll create the walls with cutouts by building them in segments
    # Actually, since boolean operations are complex with numpy-stl,
    # let's add decorative vent indicators as raised features instead
    # 
    # Better approach: build side walls as segments with gaps
    
    # Remove the solid left and right walls we added, rebuild with vents
    parts = parts[:1]  # keep only base
    
    # Rebuild walls with ventilation gaps
    vent_start_z = BASE_THICK + 8  # start vents 8mm above base
    vent_height = CRADLE_HEIGHT - 12  # leave 8mm at top and bottom
    num_vents = 3
    segment_h = vent_height / (2 * num_vents + 1)  # alternating solid/gap
    
    for side in [-1, 1]:  # left and right
        wall_x = -SLOT_WIDTH / 2 - WALL_THICK if side == -1 else SLOT_WIDTH / 2
        
        # Bottom solid section
        parts.append(box(WALL_THICK, GRIP_DEPTH, vent_start_z,
                         wall_x, -GRIP_DEPTH / 2, 0))
        
        # Alternating solid segments (with gaps = vents)
        for i in range(2 * num_vents + 1):
            seg_z = vent_start_z + i * segment_h
            if i % 2 == 0:  # solid
                parts.append(box(WALL_THICK, GRIP_DEPTH, segment_h,
                                 wall_x, -GRIP_DEPTH / 2, seg_z))
            # odd = vent gap (we still need front and back posts for structure)
            else:
                post_depth = 8.0
                # Front post
                parts.append(box(WALL_THICK, post_depth, segment_h,
                                 wall_x, -GRIP_DEPTH / 2, seg_z))
                # Back post
                parts.append(box(WALL_THICK, post_depth, segment_h,
                                 wall_x, GRIP_DEPTH / 2 - post_depth, seg_z))
        
        # Top solid section
        top_z = vent_start_z + vent_height
        remaining = CRADLE_HEIGHT + BASE_THICK - top_z
        if remaining > 0:
            parts.append(box(WALL_THICK, GRIP_DEPTH, remaining,
                             wall_x, -GRIP_DEPTH / 2, top_z))
    
    # Front and back lips
    lip_height = 15.0
    lip_depth = WALL_THICK
    parts.append(box(SLOT_WIDTH, lip_depth, lip_height + BASE_THICK,
                     -SLOT_WIDTH / 2, -GRIP_DEPTH / 2, 0))
    parts.append(box(SLOT_WIDTH, lip_depth, lip_height + BASE_THICK,
                     -SLOT_WIDTH / 2, GRIP_DEPTH / 2 - lip_depth, 0))
    
    # Support ribs
    rib_height = 3.0
    rib_width = 3.0
    num_ribs = 3
    rib_spacing = GRIP_DEPTH / (num_ribs + 1)
    for i in range(num_ribs):
        rib_y = -GRIP_DEPTH / 2 + rib_spacing * (i + 1) - rib_width / 2
        parts.append(box(SLOT_WIDTH, rib_width, BASE_THICK + rib_height,
                         -SLOT_WIDTH / 2, rib_y, 0))
    
    # === STABILITY FEET (wider base extensions) ===
    foot_w = 10.0
    foot_d = BASE_DEPTH
    foot_h = BASE_THICK
    # Already covered by the base plate being wider than the slot
    
    combined = combine_meshes(parts)
    return combined

if __name__ == "__main__":
    print("Generating Minisforum UM773 Lite vertical stand...")
    print(f"  PC dimensions: {PC_WIDTH}x{PC_DEPTH}x{PC_HEIGHT}mm")
    print(f"  Slot width: {SLOT_WIDTH}mm (PC thickness + tolerance)")
    print(f"  Base: {BASE_WIDTH}x{BASE_DEPTH}x{BASE_THICK}mm")
    print(f"  Cradle height: {CRADLE_HEIGHT}mm")
    print(f"  Grip depth: {GRIP_DEPTH}mm (open top/sides for airflow)")
    
    stand = create_stand()
    output_path = "/opt/data/minisforum-um773-lite-stand.stl"
    stand.save(output_path)
    print(f"\nSaved to: {output_path}")
    print(f"Print orientation: flat (base down)")
    print(f"Suggested settings: 0.2mm layer, 20% infill, no supports needed")
