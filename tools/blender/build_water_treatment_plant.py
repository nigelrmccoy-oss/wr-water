#!/usr/bin/env python3
"""Build a realistic surface-water treatment plant using Blender's Python API."""

import math
import os
import sys

# Add the tools/blender directory to the path so we can import kit
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import (  # noqa: E402
    box, bund, cyl, fence, gravel_pad, join_by_material, light_pole,
    mat, metal_building, move_to_collection, parse_args, pipe, pipe_rack,
    render_preview, reset_scene, tank, tri_count, valve, vessel_h, vessel_v,
)

import bpy  # noqa: E402

# Constants for the plant layout
SITE_WIDTH = 120.0
SITE_DEPTH = 80.0
ROAD_WIDTH = 6.0

def build_intake_structure():
    """Build river intake structure with screens and pumping station."""
    # Intake structure (concrete)
    intake_loc = (-SITE_WIDTH/3, -SITE_DEPTH/2 + 15, 0)
    box("intake_structure", (30, 10, 4), intake_loc, "concrete")

    # Screens (steel)
    for i in range(3):
        screen_loc = (
            intake_loc[0] - 12 + i*8,
            intake_loc[1],
            intake_loc[2] + 2
        )
        box(f"screen_{i}", (6, 8, 3), screen_loc, "steel_grey")

    # Low-lift pumping station (metal building)
    pump_loc = (intake_loc[0], intake_loc[1] + 5, 0)
    metal_building("pump_station", 20, 12, 6, pump_loc, "cladding_beige")

def build_rapid_mix_and_flocculation():
    """Build rapid-mix and flocculation tanks."""
    # Rapid-mix tanks (4 circular tanks)
    for i in range(4):
        tank_loc = (
            -SITE_WIDTH/3 + 10 + i*8,
            -SITE_DEPTH/2 + 35,
            0
        )
        vessel_v(f"rapid_mix_{i}", 5, 6, tank_loc)

    # Flocculation tanks (4 rectangular basins)
    for i in range(4):
        basin_loc = (
            -SITE_WIDTH/3 + 10 + i*8,
            -SITE_DEPTH/2 + 50,
            0
        )
        bund(f"flocc_basin_{i}", (12, 6, 0), basin_loc, 1.5)

def build_sedimentation_basins():
    """Build 4 rectangular sedimentation basins."""
    for i in range(4):
        basin_loc = (
            -SITE_WIDTH/3 + 15 + i*18,
            -SITE_DEPTH/2 + 70,
            0
        )
        bund(f"sed_basin_{i}", (60, 15, 0), basin_loc, 1.5)

def build_filter_building():
    """Build filter building with 8 gravity filter cells."""
    # Filter building (metal)
    filter_loc = (-SITE_WIDTH/3 + 20, -SITE_DEPTH/2 + 110, 0)
    metal_building("filter_building", 60, 40, 8, filter_loc, "cladding_blue")

    # Filter cells (inside the building)
    for i in range(4):
        for j in range(2):
            cell_loc = (
                filter_loc[0] - 25 + i*12,
                filter_loc[1] - 15 + j*18,
                3
            )
            vessel_h(f"filter_cell_{i}_{j}", 4, 6, cell_loc)

def build_ozone_and_uv_building():
    """Build ozone and UV treatment building."""
    ozone_loc = (SITE_WIDTH/3 - 20, -SITE_DEPTH/2 + 110, 0)
    metal_building("ozone_building", 30, 20, 6, ozone_loc, "cladding_beige")

    # Chemical tanks
    for i in range(2):
        tank_loc = (
            ozone_loc[0] - 8 + i*10,
            ozone_loc[1],
            4
        )
        vessel_v(f"ozone_tank_{i}", 3, 5, tank_loc)

def build_clearwell():
    """Build buried clearwell reservoir."""
    clearwell_loc = (SITE_WIDTH/3 - 20, -SITE_DEPTH/2 + 80, -1)
    tank("clearwell", 20, 4, clearwell_loc, "floating")

def build_high_lift_pumping():
    """Build high-lift pumping station."""
    pump_loc = (SITE_WIDTH/3 - 20, -SITE_DEPTH/2 + 50, 0)
    metal_building("high_lift", 20, 15, 6, pump_loc, "cladding_beige")

def build_chemical_building():
    """Build chemical storage building with tanks."""
    chem_loc = (SITE_WIDTH/3 - 20, -SITE_DEPTH/2 + 20, 0)
    metal_building("chemical_building", 30, 25, 6, chem_loc, "cladding_beige")

    # Chemical storage tanks
    for i in range(3):
        tank_loc = (
            chem_loc[0] - 8 + i*8,
            chem_loc[1],
            4
        )
        vessel_v(f"chem_tank_{i}", 4, 6, tank_loc)

def build_admin_building():
    """Build admin building with parking."""
    admin_loc = (SITE_WIDTH/3 - 20, SITE_DEPTH/2 - 25, 0)
    metal_building("admin", 40, 30, 8, admin_loc, "cladding_beige")

    # Parking lot
    gravel_pad("parking", 60, 40)
    gravel_pad.loc = (admin_loc[0], admin_loc[1] - 20, 0)

def build_roads_and_fence():
    """Build roads and perimeter fence."""
    # Main road (loop around site)
    road_width = 6
    road_height = 0.2

    # Outer road
    bund("road_outer", (SITE_WIDTH + road_width*2, ROAD_WIDTH, 0),
         (-SITE_WIDTH/2 - road_width, -SITE_DEPTH/2 - road_width, 0), road_height)
    bund("road_inner", (SITE_WIDTH - road_width*2, ROAD_WIDTH, 0),
         (-SITE_WIDTH/2 + road_width, -SITE_DEPTH/2 - road_width, 0), road_height)

    # Cross roads
    bund("road_cross_1", (ROAD_WIDTH, SITE_DEPTH - road_width*2, 0),
         (0, -SITE_DEPTH/2 + road_width, 0), road_height)
    bund("road_cross_2", (ROAD_WIDTH, SITE_DEPTH - road_width*2, 0),
         (0, SITE_DEPTH/2 - road_width, 0), road_height)

    # Perimeter fence
    fence("perimeter_fence", SITE_WIDTH + ROAD_WIDTH*2, SITE_DEPTH + ROAD_WIDTH*2, 2.4)

def build_piping_and_utilities():
    """Build piping between structures and utility poles."""
    # Main pipe runs
    pipe_points = [
        (-SITE_WIDTH/3, -SITE_DEPTH/2 + 15, 2),  # From intake
        (-SITE_WIDTH/3, -SITE_DEPTH/2 + 50, 2),  # To flocculation
        (-SITE_WIDTH/3, -SITE_DEPTH/2 + 70, 2),  # To sedimentation
        (0, -SITE_DEPTH/2 + 70, 2),              # Across to filter building
        (-SITE_WIDTH/3 + 20, -SITE_DEPTH/2 + 110, 2),  # To filter building
        (SITE_WIDTH/3 - 20, -SITE_DEPTH/2 + 110, 2),  # To ozone building
        (SITE_WIDTH/3 - 20, -SITE_DEPTH/2 + 80, 2),  # To clearwell
        (SITE_WIDTH/3 - 20, -SITE_DEPTH/2 + 50, 2),  # To high-lift
    ]
    pipe("main_pipe", pipe_points, 0.3, "pipe_grey")

    # Utility poles along roads
    for i in range(6):
        pole_loc = (
            -SITE_WIDTH/2 + ROAD_WIDTH + i*20,
            -SITE_DEPTH/2 - ROAD_WIDTH + 1,
            0
        )
        light_pole(pole_loc)

def build_water_treatment_plant():
    """Build complete water treatment plant."""
    reset_scene()

    # Create collections for organization
    collections = {
        "intake": "Intake",
        "pretreatment": "Pretreatment",
        "sedimentation": "Sedimentation",
        "filtration": "Filtration",
        "disinfection": "Disinfection",
        "storage": "Storage",
        "pumping": "Pumping",
        "chemical": "Chemical",
        "admin": "Admin",
        "infrastructure": "Infrastructure",
    }

    for name in collections.values():
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)  # noqa: E1101

    # Build all structures
    build_intake_structure()
    build_rapid_mix_and_flocculation()
    build_sedimentation_basins()
    build_filter_building()
    build_ozone_and_uv_building()
    build_clearwell()
    build_high_lift_pumping()
    build_chemical_building()
    build_admin_building()
    build_roads_and_fence()
    build_piping_and_utilities()

    # Merge meshes by material to reduce draw calls
    for col_name in collections.values():
        join_by_material(col_name)

    # Print triangle count
    print(f"Total triangles: {tri_count()}")

def main():
    """Main entry point."""
    args = parse_args()

    # Build the plant
    build_water_treatment_plant()

    # Export GLB
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    from kit import export_glb  # Import here to avoid circular dependency
    export_glb(args.out)

    # Render preview if requested
    if args.preview:
        os.makedirs(os.path.dirname(args.preview), exist_ok=True)
        render_preview(args.preview)

if __name__ == "__main__":
    main()
