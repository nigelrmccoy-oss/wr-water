import math
import random
from typing import List, Tuple

import bpy
import bmesh
from mathutils import Vector

# Import the kit module as L (as required)
import sys
import os

# Add the tools/blender directory to the path so we can import kit
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import kit as L

def create_well_building():
    """Create the ASR well building with injection/recovery piping and treatment skid."""
    # ESTIMATE: Building dimensions based on typical well houses scaled up for ASR
    building_w = 8.0
    building_d = 6.0
    building_h = 3.5

    # Main building structure
    L.metal_building("well_building", building_w, building_d, building_h,
                    (0.0, 0.0, building_h/2), "cladding_beige")

    # Open bay door (remove one wall panel to show piping)
    bpy.ops.object.select_all(action='DESELECT')
    for obj in bpy.data.objects:
        if "well_building_wall" in obj.name and "_1" in obj.name:  # Front wall
            obj.select_set(True)
            bpy.ops.object.delete()

    # Injection/Recovery piping manifold (visible through open bay)
    manifold_points = [
        (-building_w/2 + 1.0, -building_d/2 + 1.5, building_h/2 + 0.5),
        (-building_w/2 + 1.0, -building_d/2 + 1.5, building_h/2 + 1.5),
        (-building_w/2 + 1.0, building_d/2 - 1.5, building_h/2 + 1.5),
        (-building_w/2 + 1.0, building_d/2 - 1.5, building_h/2 + 0.5)
    ]
    L.pipe("manifold", manifold_points, 0.15, "pipe_grey")

    # Flow meter vault hatch
    hatch_loc = (0.0, -building_d/2 + 0.5, building_h/2 + 0.1)
    L.box("flow_meter_hatch", (1.2, 1.0, 0.2), hatch_loc, "steel_grey")

    # Treatment skid
    skid_w = 3.0
    skid_d = 2.0
    skid_h = 1.8
    skid_loc = (building_w/2 - skid_w/2 - 0.5, 0.0, skid_h/2)

    # Skid frame
    L.box("skid_frame", (skid_w, skid_d, skid_h), skid_loc, "steel_grey")

    # Skid equipment (simplified as boxes)
    L.box("skid_pump", (0.8, 0.6, 0.5), (skid_loc[0], skid_loc[1] - 0.3, skid_h/2 + 0.2), "steel_grey")
    L.box("skid_filter", (0.6, 0.4, 0.8), (skid_loc[0] + 0.5, skid_loc[1] + 0.3, skid_h/2 + 0.4), "steel_grey")
    L.box("skid_control", (0.5, 0.3, 0.6), (skid_loc[0] - 0.5, skid_loc[1], skid_h/2 + 0.3), "cladding_blue")

def create_well_head():
    """Create the ASR well head assembly."""
    # ESTIMATE: Well head dimensions
    well_r = 0.8
    well_h = 2.5

    # Well casing
    L.cyl("well_casing", radius=well_r, height=well_h,
          loc=(0.0, 0.0, well_h/2), mat_name="steel_grey")

    # Well head flange
    flange_loc = (0.0, 0.0, well_h + 0.1)
    L.cyl("well_flange", radius=well_r*1.2, height=0.2,
          loc=flange_loc, mat_name="steel_grey")

    # Valves and fittings
    valve_locs = [
        (well_r*1.5, 0.0, well_h + 0.3),
        (-well_r*1.5, 0.0, well_h + 0.3),
        (0.0, well_r*1.5, well_h + 0.3),
        (0.0, -well_r*1.5, well_h + 0.3)
    ]

    for i, loc in enumerate(valve_locs):
        L.valve(loc, 0.1, "Z")

def create_piping_network():
    """Create the piping network connecting well to treatment skid."""
    # Main header pipe from well to building
    header_points = [
        (0.0, 0.0, 2.5),  # From well head
        (0.0, -3.0, 2.5),  # To building front
        (0.0, -3.0, 1.8)   # Down to manifold level
    ]
    L.pipe("header_pipe", header_points, 0.2, "pipe_grey")

    # Branch pipes to skid equipment
    branch_points = [
        (0.0, -3.0, 1.8),  # From header
        (4.0, -3.0, 1.8),  # To skid area
        (4.0, -3.0, 2.0)   # Up to skid level
    ]
    L.pipe("branch_pipe", branch_points, 0.15, "pipe_grey")

def create_fenced_area():
    """Create the fenced gravel pad area around the well."""
    # ESTIMATE: Fenced area dimensions
    fence_w = 12.0
    fence_d = 10.0
    fence_h = 2.4

    # Gravel pad
    L.gravel_pad("gravel_pad", fence_w, fence_d)

    # Chain link fence
    L.fence("site_fence", fence_w, fence_d, fence_h)

    # Gate in fence
    gate_loc = (fence_w/2 - 0.5, -fence_d/2, fence_h/2)
    L.box("fence_gate", (1.2, 0.05, fence_h), gate_loc, "steel_grey")

def create_accessories():
    """Create additional site accessories like light poles and misc equipment."""
    # ESTIMATE: Fenced area dimensions for light pole placement
    fence_w = 12.0
    fence_d = 10.0

    # Light poles at corners
    corner_locs = [
        (fence_w/2 - 0.5, fence_d/2 - 0.5, 0.0),
        (-fence_w/2 + 0.5, fence_d/2 - 0.5, 0.0),
        (-fence_w/2 + 0.5, -fence_d/2 + 0.5, 0.0),
        (fence_w/2 - 0.5, -fence_d/2 + 0.5, 0.0)
    ]

    for loc in corner_locs:
        L.light_pole(loc)

    # Misc equipment
    L.box("control_cabinet", (1.0, 0.8, 1.5),
          (3.0, -2.0, 0.75), "cladding_blue")
    L.box("chemical_tank", (1.2, 1.2, 1.0),
          (-3.0, -2.0, 0.5), "steel_grey")

def organize_scene():
    """Organize objects into collections and prepare for export."""
    # Create collections
    collections = {
        "building": [],
        "piping": [],
        "well": [],
        "fence": [],
        "accessories": []
    }

    # Assign objects to collections
    for obj in bpy.data.objects:
        if obj.type != 'MESH':
            continue

        if "well_building" in obj.name or "skid" in obj.name:
            collections["building"].append(obj)
        elif "pipe" in obj.name or "manifold" in obj.name:
            collections["piping"].append(obj)
        elif "well" in obj.name and "casing" not in obj.name:
            collections["well"].append(obj)
        elif "fence" in obj.name or "gravel" in obj.name:
            collections["fence"].append(obj)
        elif "light" in obj.name or "cabinet" in obj.name or "tank" in obj.name:
            collections["accessories"].append(obj)

    # Create and populate collections
    for col_name, objs in collections.items():
        if col_name not in bpy.data.collections:
            col = bpy.data.collections.new(col_name)
            bpy.context.scene.collection.children.link(col)
        else:
            col = bpy.data.collections[col_name]

        for obj in objs:
            L.move_to_collection(obj, col)

    # Merge meshes by material
    for col_name in collections.keys():
        if col_name in bpy.data.collections:
            L.join_by_material(col_name)

def main():
    """Main function to build the ASR site."""
    # Reset scene and set up
    L.reset_scene()

    # Create all site components
    create_well_building()
    create_well_head()
    create_piping_network()
    create_fenced_area()
    create_accessories()

    # Organize scene
    organize_scene()

    # Print triangle count
    tri_count = L.tri_count()
    print(f"Total triangles: {tri_count}")

    # Export and render preview
    args = L.parse_args()
    L.export_glb(args.out)
    if args.preview:
        L.render_preview(args.preview)

if __name__ == "__main__":
    main()
