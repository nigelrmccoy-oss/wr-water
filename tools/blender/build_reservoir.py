#!/usr/bin/env python3
"""Build a treated-water reservoir with pumping station and export GLB + preview.
Usage: blender -b -P build_reservoir.py -- --out data/models/reservoir.glb --preview data/models/previews/reservoir.png
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from kit import (
    reset_scene,
    mat,
    box,
    cyl,
    pipe,
    valve,
    vessel_h,
    tank,
    bund,
    metal_building,
    pipe_rack,
    fence,
    gravel_pad,
    stack,
    light_pole,
    join_by_material,
    tri_count,
    export_glb,
    render_preview,
    parse_args,
)

def build_reservoir():
    """Build the reservoir site."""
    # Create collection for the reservoir site
    if "reservoir" in bpy.data.collections:
        bpy.data.collections.remove(bpy.data.collections["reservoir"])
    col = bpy.data.collections.new("reservoir")
    bpy.context.scene.collection.children.link(col)

    # Site dimensions - ESTIMATE based on typical reservoir sites
    site_w = 80.0
    site_d = 60.0
    site_center = (0.0, 0.0, 0.0)

    # 1. Reservoir structure (60x40m, buried with grass roof)
    reservoir_w = 60.0
    reservoir_d = 40.0
    reservoir_depth = 8.0  # buried depth
    roof_height = 1.0  # grassed roof above grade

    # Reservoir walls (concrete)
    wall_thickness = 0.6
    box(f"reservoir_wall_north", (reservoir_w, wall_thickness, reservoir_depth), (0, reservoir_d/2 + wall_thickness/2, -reservoir_depth/2), "concrete")
    box(f"reservoir_wall_south", (reservoir_w, wall_thickness, reservoir_depth), (0, -reservoir_d/2 - wall_thickness/2, -reservoir_depth/2), "concrete")
    box(f"reservoir_wall_east", (wall_thickness, reservoir_d, reservoir_depth), (reservoir_w/2 + wall_thickness/2, 0, -reservoir_depth/2), "concrete")
    box(f"reservoir_wall_west", (wall_thickness, reservoir_d, reservoir_depth), (-reservoir_w/2 - wall_thickness/2, 0, -reservoir_depth/2), "concrete")

    # Reservoir floor (concrete)
    box(f"reservoir_floor", (reservoir_w, reservoir_d, 0.5), (0, 0, -reservoir_depth + 0.25), "concrete")

    # Reservoir roof (grass)
    box(f"reservoir_roof", (reservoir_w, reservoir_d, 0.3), (0, 0, roof_height - 0.15), "grass")

    # Access hatches (4 hatches on roof)
    hatch_size = 1.5
    hatch_spacing = 10.0
    for i in range(2):
        for j in range(2):
            hatch_x = -reservoir_w/2 + hatch_size/2 + i * hatch_spacing
            hatch_y = -reservoir_d/2 + hatch_size/2 + j * hatch_spacing
            box(f"reservoir_hatch_{i}_{j}", (hatch_size, hatch_size, 0.2), (hatch_x, hatch_y, roof_height + 0.1), "concrete")

    # Vent stacks (4 corners)
    vent_radius = 0.3
    vent_height = 3.0
    for corner in [(-1, -1), (-1, 1), (1, -1), (1, 1)]:
        x = corner[0] * (reservoir_w/2 - 2)
        y = corner[1] * (reservoir_d/2 - 2)
        cyl(f"reservoir_vent_{corner[0]}_{corner[1]}", vent_radius, vent_height, (x, y, roof_height + vent_height/2), "steel_grey")

    # 2. Pumping station building (20x12x7m metal building)
    pump_station_w = 20.0
    pump_station_d = 12.0
    pump_station_h = 7.0
    pump_station_loc = (reservoir_w/2 + 5, 0, 0)

    metal_building("pump_station", pump_station_w, pump_station_d, pump_station_h, pump_station_loc, "cladding_beige")

    # Pump bays inside building (4 bays)
    bay_w = 4.0
    bay_d = 3.0
    bay_spacing = 2.0
    for i in range(4):
        bay_x = pump_station_loc[0] - pump_station_w/2 + bay_w/2 + i * (bay_w + bay_spacing)
        bay_y = pump_station_loc[1] - pump_station_d/2 + bay_d/2
        box(f"pump_bay_{i}", (bay_w, bay_d, 2.0), (bay_x, bay_y, 1.0), "concrete")

    # Standby generator enclosure (5x4x3m)
    gen_w = 5.0
    gen_d = 4.0
    gen_h = 3.0
    gen_loc = (pump_station_loc[0] - pump_station_w/2 + 1, pump_station_loc[1] + pump_station_d/2 - gen_d/2 - 1, gen_h/2)
    metal_building("generator_enclosure", gen_w, gen_d, gen_h, gen_loc, "cladding_blue")

    # Chlorine analyser kiosk (3x2x2.5m)
    kiosk_w = 3.0
    kiosk_d = 2.0
    kiosk_h = 2.5
    kiosk_loc = (pump_station_loc[0] + pump_station_w/2 - kiosk_w/2 - 1, pump_station_loc[1] - pump_station_d/2 + kiosk_d/2 + 1, kiosk_h/2)
    metal_building("chlorine_kiosk", kiosk_w, kiosk_d, kiosk_h, kiosk_loc, "cladding_blue")

    # 3. Piping and valves
    # Main inlet pipe from reservoir
    inlet_points = [
        (reservoir_w/2 - 1, reservoir_d/2 - 1, roof_height - 0.5),
        (reservoir_w/2 + 2, reservoir_d/2 - 1, roof_height - 0.5),
        (reservoir_w/2 + 2, reservoir_d/2 - 1, 2.0),
        (pump_station_loc[0] - pump_station_w/2 + 2, pump_station_loc[1] - pump_station_d/2 + 2, 2.0)
    ]
    pipe("inlet_pipe", inlet_points, 0.5, "pipe_grey")

    # Outlet pipes to distribution
    outlet_points = [
        (pump_station_loc[0] - pump_station_w/2 - 2, pump_station_loc[1] - pump_station_d/2 + 2, 2.0),
        (pump_station_loc[0] - pump_station_w/2 - 2, pump_station_loc[1] - pump_station_d/2 + 2, 0.5),
        (pump_station_loc[0] - pump_station_w/2 - 10, pump_station_loc[1] - pump_station_d/2 + 2, 0.5)
    ]
    pipe("outlet_pipe", outlet_points, 0.5, "pipe_grey")

    # Valves
    valve((pump_station_loc[0] - pump_station_w/2 + 1, pump_station_loc[1] - pump_station_d/2 + 2, 2.0), 0.3, "X")
    valve((pump_station_loc[0] - pump_station_w/2 - 3, pump_station_loc[1] - pump_station_d/2 + 2, 2.0), 0.3, "Y")

    # 4. Fencing (perimeter fence)
    fence("perimeter_fence", site_w, site_d, 2.4)

    # 5. Gravel pad around pumping station
    gravel_pad("gravel_pad", site_w, site_d)

    # 6. Light poles (4 around site)
    light_pole((-site_w/2 + 5, -site_d/2 + 5, 0))
    light_pole((-site_w/2 + 5, site_d/2 - 5, 0))
    light_pole((site_w/2 - 5, -site_d/2 + 5, 0))
    light_pole((site_w/2 - 5, site_d/2 - 5, 0))

    # 7. Pipe rack for smaller pipes
    pipe_rack("pipe_rack", (-site_w/2 + 10, -site_d/2 + 10), (site_w/2 - 10, -site_d/2 + 10), 4.0, 2)

    # Move all objects to the reservoir collection
    for obj in bpy.data.objects:
        if obj.name.startswith(("reservoir_", "pump_", "generator_", "chlorine_", "inlet_", "outlet_", "perimeter_", "gravel_", "light_", "pipe_rack")):
            if obj.name not in col.objects:
                col.objects.link(obj)
                bpy.context.scene.collection.objects.unlink(obj)

    # Join meshes by material to reduce draw calls
    join_by_material("reservoir")

    # Print triangle count
    print(f"Total triangles: {tri_count()}")

def main():
    reset_scene()
    build_reservoir()

    args = parse_args()
    export_glb(args.out)
    if args.preview:
        render_preview(args.preview)
    print(f"Exported to {args.out}")
    if args.preview:
        print(f"Preview rendered to {args.preview}")

if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""Build a treated-water reservoir with pumping station and export GLB + preview.
Usage: blender -b -P build_reservoir.py -- --out data/models/reservoir.glb --preview data/models/previews/reservoir.png
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from kit import (
    reset_scene,
    mat,
    box,
    cyl,
    pipe,
    valve,
    vessel_h,
    tank,
    bund,
    metal_building,
    pipe_rack,
    fence,
    gravel_pad,
    stack,
    light_pole,
    join_by_material,
    tri_count,
    export_glb,
    render_preview,
    parse_args,
)

def build_reservoir():
    """Build the reservoir site."""
    # Create collection for the reservoir site
    if "reservoir" in bpy.data.collections:
        bpy.data.collections.remove(bpy.data.collections["reservoir"])
    col = bpy.data.collections.new("reservoir")
    bpy.context.scene.collection.children.link(col)

    # Site dimensions - ESTIMATE based on typical reservoir sites
    site_w = 80.0
    site_d = 60.0
    site_center = (0.0, 0.0, 0.0)

    # 1. Reservoir structure (60x40m, buried with grass roof)
    reservoir_w = 60.0
    reservoir_d = 40.0
    reservoir_depth = 8.0  # buried depth
    roof_height = 1.0  # grassed roof above grade

    # Reservoir walls (concrete)
    wall_thickness = 0.6
    box(f"reservoir_wall_north", (reservoir_w, wall_thickness, reservoir_depth), (0, reservoir_d/2 + wall_thickness/2, -reservoir_depth/2), "concrete")
    box(f"reservoir_wall_south", (reservoir_w, wall_thickness, reservoir_depth), (0, -reservoir_d/2 - wall_thickness/2, -reservoir_depth/2), "concrete")
    box(f"reservoir_wall_east", (wall_thickness, reservoir_d, reservoir_depth), (reservoir_w/2 + wall_thickness/2, 0, -reservoir_depth/2), "concrete")
    box(f"reservoir_wall_west", (wall_thickness, reservoir_d, reservoir_depth), (-reservoir_w/2 - wall_thickness/2, 0, -reservoir_depth/2), "concrete")

    # Reservoir floor (concrete)
    box(f"reservoir_floor", (reservoir_w, reservoir_d, 0.5), (0, 0, -reservoir_depth + 0.25), "concrete")

    # Reservoir roof (grass)
    box(f"reservoir_roof", (reservoir_w, reservoir_d, 0.3), (0, 0, roof_height - 0.15), "grass")

    # Access hatches (4 hatches on roof)
    hatch_size = 1.5
    hatch_spacing = 10.0
    for i in range(2):
        for j in range(2):
            hatch_x = -reservoir_w/2 + hatch_size/2 + i * hatch_spacing
            hatch_y = -reservoir_d/2 + hatch_size/2 + j * hatch_spacing
            box(f"reservoir_hatch_{i}_{j}", (hatch_size, hatch_size, 0.2), (hatch_x, hatch_y, roof_height + 0.1), "concrete")

    # Vent stacks (4 corners)
    vent_radius = 0.3
    vent_height = 3.0
    for corner in [(-1, -1), (-1, 1), (1, -1), (1, 1)]:
        x = corner[0] * (reservoir_w/2 - 2)
        y = corner[1] * (reservoir_d/2 - 2)
        cyl(f"reservoir_vent_{corner[0]}_{corner[1]}", vent_radius, vent_height, (x, y, roof_height + vent_height/2), "steel_grey")

    # 2. Pumping station building (20x12x7m metal building)
    pump_station_w = 20.0
    pump_station_d = 12.0
    pump_station_h = 7.0
    pump_station_loc = (reservoir_w/2 + 5, 0, 0)

    metal_building("pump_station", pump_station_w, pump_station_d, pump_station_h, pump_station_loc, "cladding_beige")

    # Pump bays inside building (4 bays)
    bay_w = 4.0
    bay_d = 3.0
    bay_spacing = 2.0
    for i in range(4):
        bay_x = pump_station_loc[0] - pump_station_w/2 + bay_w/2 + i * (bay_w + bay_spacing)
        bay_y = pump_station_loc[1] - pump_station_d/2 + bay_d/2
        box(f"pump_bay_{i}", (bay_w, bay_d, 2.0), (bay_x, bay_y, 1.0), "concrete")

    # Standby generator enclosure (5x4x3m)
    gen_w = 5.0
    gen_d = 4.0
    gen_h = 3.0
    gen_loc = (pump_station_loc[0] - pump_station_w/2 + 1, pump_station_loc[1] + pump_station_d/2 - gen_d/2 - 1, gen_h/2)
    metal_building("generator_enclosure", gen_w, gen_d, gen_h, gen_loc, "cladding_blue")

    # Chlorine analyser kiosk (3x2x2.5m)
    kiosk_w = 3.0
    kiosk_d = 2.0
    kiosk_h = 2.5
    kiosk_loc = (pump_station_loc[0] + pump_station_w/2 - kiosk_w/2 - 1, pump_station_loc[1] - pump_station_d/2 + kiosk_d/2 + 1, kiosk_h/2)
    metal_building("chlorine_kiosk", kiosk_w, kiosk_d, kiosk_h, kiosk_loc, "cladding_blue")

    # 3. Piping and valves
    # Main inlet pipe from reservoir
    inlet_points = [
        (reservoir_w/2 - 1, reservoir_d/2 - 1, roof_height - 0.5),
        (reservoir_w/2 + 2, reservoir_d/2 - 1, roof_height - 0.5),
        (reservoir_w/2 + 2, reservoir_d/2 - 1, 2.0),
        (pump_station_loc[0] - pump_station_w/2 + 2, pump_station_loc[1] - pump_station_d/2 + 2, 2.0)
    ]
    pipe("inlet_pipe", inlet_points, 0.5, "pipe_grey")

    # Outlet pipes to distribution
    outlet_points = [
        (pump_station_loc[0] - pump_station_w/2 - 2, pump_station_loc[1] - pump_station_d/2 + 2, 2.0),
        (pump_station_loc[0] - pump_station_w/2 - 2, pump_station_loc[1] - pump_station_d/2 + 2, 0.5),
        (pump_station_loc[0] - pump_station_w/2 - 10, pump_station_loc[1] - pump_station_d/2 + 2, 0.5)
    ]
    pipe("outlet_pipe", outlet_points, 0.5, "pipe_grey")

    # Valves
    valve((pump_station_loc[0] - pump_station_w/2 + 1, pump_station_loc[1] - pump_station_d/2 + 2, 2.0), 0.3, "X")
    valve((pump_station_loc[0] - pump_station_w/2 - 3, pump_station_loc[1] - pump_station_d/2 + 2, 2.0), 0.3, "Y")

    # 4. Fencing (perimeter fence)
    fence("perimeter_fence", site_w, site_d, 2.4)

    # 5. Gravel pad around pumping station
    gravel_pad("gravel_pad", site_w, site_d)

    # 6. Light poles (4 around site)
    light_pole((-site_w/2 + 5, -site_d/2 + 5, 0))
    light_pole((-site_w/2 + 5, site_d/2 - 5, 0))
    light_pole((site_w/2 - 5, -site_d/2 + 5, 0))
    light_pole((site_w/2 - 5, site_d/2 - 5, 0))

    # 7. Pipe rack for smaller pipes
    pipe_rack("pipe_rack", (-site_w/2 + 10, -site_d/2 + 10), (site_w/2 - 10, -site_d/2 + 10), 4.0, 2)

    # Move all objects to the reservoir collection
    for obj in bpy.data.objects:
        if obj.name.startswith(("reservoir_", "pump_", "generator_", "chlorine_", "inlet_", "outlet_", "perimeter_", "gravel_", "light_", "pipe_rack")):
            if obj.name not in col.objects:
                col.objects.link(obj)
                bpy.context.scene.collection.objects.unlink(obj)

    # Join meshes by material to reduce draw calls
    join_by_material("reservoir")

    # Print triangle count
    print(f"Total triangles: {tri_count()}")

def main():
    reset_scene()
    build_reservoir()

    args = parse_args()
    export_glb(args.out)
    if args.preview:
        render_preview(args.preview)
    print(f"Exported to {args.out}")
    if args.preview:
        print(f"Preview rendered to {args.preview}")

if __name__ == "__main__":
    main()
