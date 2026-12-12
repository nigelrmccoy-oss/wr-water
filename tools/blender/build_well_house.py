#!/usr/bin/env python3
"""Build a realistic municipal groundwater well house and export as GLB.
Based on Region of Waterloo well facilities (public sources).
Triangle budget: ~6k triangles.
"""

import argparse
import os
import sys

# Add the tools/blender directory to the path so we can import kit
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import (
    reset_scene,
    box,
    cyl,
    mat,
    move_to_collection,
    join_by_material,
    tri_count,
    export_glb,
    render_preview,
)

def build_well_house():
    """Build a complete well house facility."""
    reset_scene()

    # Create collections
    col_main = bpy.data.collections.new("well_house")
    col_well = bpy.data.collections.new("well_head")
    col_ground = bpy.data.collections.new("ground")
    bpy.context.scene.collection.children.link(col_main)
    bpy.context.scene.collection.children.link(col_well)
    bpy.context.scene.collection.children.link(col_ground)

    # ===== MAIN BUILDING (8 × 6 × 4.5 m) =====
    # ESTIMATE: Building dimensions based on public imagery
    building_w = 8.0
    building_d = 6.0
    building_h = 4.5

    # Walls (block construction)
    for i, (x, y) in enumerate([
        (building_w/2, 0),      # Front
        (-building_w/2, 0),     # Back
        (0, building_d/2),      # Right
        (0, -building_d/2),     # Left
    ]):
        wall_h = building_h - 0.3  # Subtract for roof overhang
        box(f"wall_{i}", (building_w if i < 2 else building_d, 0.2, wall_h),
            (x, y, wall_h/2), "cladding_beige")

    # Flat roof with slight pitch
    roof_w = building_w * 1.1
    roof_d = building_d * 1.1
    roof_h = building_h + 0.3
    box("roof", (roof_w, roof_d, 0.2), (0, 0, roof_h), "roof_grey")
    # Add slight pitch to roof
    bpy.context.active_object.rotation_euler = (0, 0, 0.05)

    # Roof hatch for pump removal (vertical turbine pump)
    hatch_size = 1.2
    hatch_loc = (0, -building_d/4, roof_h + 0.1)
    box("roof_hatch", (hatch_size, hatch_size, 0.3), hatch_loc, "steel_grey")

    # Louvered vent on side
    vent_w = 1.5
    vent_h = 0.8
    vent_loc = (-building_w/2 + 0.1, building_d/4, building_h - 0.5)
    box("vent", (vent_w, 0.1, vent_h), vent_loc, "steel_grey")
    # Add louver slats
    for i in range(6):
        slat_y = vent_loc[1] + (i - 2.5) * 0.15
        box(f"vent_slat_{i}", (vent_w - 0.2, 0.05, 0.05),
            (vent_loc[0], slat_y, vent_loc[2]), "steel_grey")

    # Chemical room annex (smaller block building attached)
    chem_w = 3.0
    chem_d = 2.5
    chem_h = 3.0
    chem_loc = (-building_w/2 - chem_w/2, building_d/2 + chem_d/2, chem_h/2)

    # Chemical room walls
    for i, (x, y) in enumerate([
        (chem_w/2, 0),      # Front
        (-chem_w/2, 0),     # Back
        (0, chem_d/2),      # Right
        (0, -chem_d/2),     # Left
    ]):
        wall_h = chem_h - 0.2
        box(f"chem_wall_{i}", (chem_w if i < 2 else chem_d, 0.15, wall_h),
            (chem_loc[0] + x, chem_loc[1] + y, wall_h/2), "cladding_beige")

    # Chemical room flat roof
    box("chem_roof", (chem_w * 1.05, chem_d * 1.05, 0.15),
        (chem_loc[0], chem_loc[1], chem_h + 0.1), "roof_grey")

    # Transformer pad
    pad_size = 4.0
    pad_loc = (building_w/2 + 1.0, -building_d/2 - pad_size/2, 0.05)
    box("transformer_pad", (pad_size, pad_size, 0.1), pad_loc, "concrete")

    # ===== WELL HEAD KIOSK =====
    # ESTIMATE: Well head dimensions based on standard installations
    well_r = 1.2
    well_h = 2.5
    well_loc = (0, -10, well_h/2)  # Place well head away from building

    # Kiosk structure (simple enclosure)
    kiosk_w = 3.0
    kiosk_d = 2.5
    kiosk_h = 2.8
    kiosk_loc = (well_loc[0], well_loc[1], kiosk_h/2)

    # Kiosk walls
    for i, (x, y) in enumerate([
        (kiosk_w/2, 0),      # Front
        (-kiosk_w/2, 0),     # Back
        (0, kiosk_d/2),      # Right
        (0, -kiosk_d/2),     # Left
    ]):
        wall_h = kiosk_h - 0.2
        box(f"kiosk_wall_{i}", (kiosk_w if i < 2 else kiosk_d, 0.1, wall_h),
            (kiosk_loc[0] + x, kiosk_loc[1] + y, wall_h/2), "cladding_beige")

    # Kiosk roof
    box("kiosk_roof", (kiosk_w * 1.05, kiosk_d * 1.05, 0.15),
        (kiosk_loc[0], kiosk_loc[1], kiosk_h + 0.1), "roof_grey")

    # Well head assembly
    cyl("well_head", radius=well_r, height=well_h, loc=well_loc, mat_name="steel_grey")
    # Add well cap
    cyl("well_cap", radius=well_r * 0.9, height=0.2, loc=(well_loc[0], well_loc[1], well_h + 0.1), mat_name="steel_grey")

    # ===== GRAVEL LOT AND FENCE =====
    # Gravel area around building
    gravel_w = building_w * 2
    gravel_d = (building_d + chem_d) * 1.5
    box("gravel_lot", (gravel_w, gravel_d, 0.1), (0, 0, 0.05), "gravel")

    # Short fence around perimeter
    fence_w = gravel_w + 2
    fence_d = gravel_d + 2
    fence_h = 1.8
    # Simplified fence - just posts and a few panels
    post_spacing = 3.0
    num_posts_w = int(fence_w / post_spacing) + 1
    num_posts_d = int(fence_d / post_spacing) + 1

    for i in range(num_posts_w):
        x = -fence_w/2 + i * post_spacing
        # Front and back posts
        cyl(f"fence_post_{i}_front", radius=0.05, height=fence_h,
            loc=(x, -fence_d/2, fence_h/2), mat_name="steel_grey")
        cyl(f"fence_post_{i}_back", radius=0.05, height=fence_h,
            loc=(x, fence_d/2, fence_h/2), mat_name="steel_grey")

    for j in range(1, num_posts_d - 1):
        y = -fence_d/2 + j * post_spacing
        # Side posts (skip corners to avoid duplicates)
        cyl(f"fence_post_front_{j}", radius=0.05, height=fence_h,
            loc=(-fence_w/2, y, fence_h/2), mat_name="steel_grey")
        cyl(f"fence_post_back_{j}", radius=0.05, height=fence_h,
            loc=(fence_w/2, y, fence_h/2), mat_name="steel_grey")

    # Add a few horizontal rails
    rail_h = fence_h - 0.2
    for i in [0, num_posts_w//2, num_posts_w-1]:
        x = -fence_w/2 + i * post_spacing
        box(f"fence_rail_front_{i}", (0.1, fence_d, 0.1),
            (x, 0, rail_h), "steel_grey")
        box(f"fence_rail_back_{i}", (0.1, fence_d, 0.1),
            (-x, 0, rail_h), "steel_grey")

    # Move objects to proper collections
    for obj in bpy.data.objects:
        if obj.name.startswith(("wall_", "roof_", "vent_", "chem_", "transformer")):
            move_to_collection(obj, col_main)
        elif obj.name.startswith(("kiosk_", "well_")):
            move_to_collection(obj, col_well)
        elif obj.name.startswith("gravel_"):
            move_to_collection(obj, col_ground)
        elif obj.name.startswith("fence_"):
            move_to_collection(obj, col_ground)

    # Merge meshes by material to reduce draw calls
    join_by_material("well_house")
    join_by_material("well_head")
    join_by_material("ground")

    # Print triangle count
    total_tri = tri_count()
    print(f"Total triangles: {total_tri}")

    return total_tri

if __name__ == "__main__":
    import bpy

    # Parse arguments - handle Blender's argument passing
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', required=True, help='Output GLB path')
    parser.add_argument('--preview', help='Preview PNG path (optional)')
    args, _ = parser.parse_known_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])

    # Build the scene
    tri_count = build_well_house()

    # Export GLB
    export_glb(args.out)

    # Render preview if requested
    if args.preview:
        render_preview(args.preview)

    print(f"Exported to {args.out}")
    if args.preview:
        print(f"Preview rendered to {args.preview}")
