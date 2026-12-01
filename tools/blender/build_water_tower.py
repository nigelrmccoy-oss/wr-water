#!/usr/bin/env python3
import os
import sys
import bpy
import math
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import (
    reset_scene,
    box,
    cyl,
    mat,
    export_glb,
    render_preview,
    parse_args,
    tri_count,
)

def build_elevated_tank():
    """Build a fluted-column composite elevated tank (concrete pedestal + steel bowl)."""

    # ESTIMATE: Dimensions based on typical Waterloo Region water towers
    # Concrete pedestal
    pedestal_diameter = 6.0
    pedestal_height = 30.0

    # Steel bowl
    bowl_diameter = 18.0
    bowl_height = 8.0

    # Total height
    total_height = pedestal_height + bowl_height

    # Create collection for the tank
    if "elevated_tank" in bpy.data.collections:
        bpy.data.collections.remove(bpy.data.collections["elevated_tank"])
    tank_col = bpy.data.collections.new("elevated_tank")
    bpy.context.scene.collection.children.link(tank_col)

    # Concrete pedestal (fluted column)
    # Main pedestal cylinder
    cyl("pedestal_main", pedestal_diameter/2, pedestal_height, (0, 0, pedestal_height/2), "concrete")
    pedestal = bpy.context.active_object
    pedestal.rotation_mode = 'QUATERNION'
    pedestal.rotation_quaternion = Vector((0, 0, 1)).to_track_quat('Z', 'Y')

    # Flutes (vertical ribs)
    num_flutes = 24
    flute_depth = 0.3
    flute_spacing = (math.pi * pedestal_diameter) / num_flutes

    for i in range(num_flutes):
        angle = i * (2 * math.pi / num_flutes)
        x = math.cos(angle) * (pedestal_diameter/2 - flute_depth/2)
        z = math.sin(angle) * (pedestal_diameter/2 - flute_depth/2)

        # Flute (vertical rectangle)
        box(f"pedestal_flute_{i}", (flute_depth, 0.2, pedestal_height), (x, z, pedestal_height/2), "concrete")
        flute = bpy.context.active_object
        flute.rotation_mode = 'QUATERNION'
        flute.rotation_quaternion = Vector((x, z, 0)).to_track_quat('Z', 'Y')

    # Steel bowl
    # Main bowl cylinder
    cyl("bowl_main", bowl_diameter/2, bowl_height, (0, 0, pedestal_height + bowl_height/2), "steel_grey")
    bowl = bpy.context.active_object
    bowl.rotation_mode = 'QUATERNION'
    bowl.rotation_quaternion = Vector((0, 0, 1)).to_track_quat('Z', 'Y')

    # Bowl roof (flat top)
    box("bowl_roof", (bowl_diameter*0.95, bowl_diameter*0.95, 0.2), (0, 0, pedestal_height + bowl_height), "steel_grey")

    # Access door
    door_width = 1.5
    door_height = 2.0
    door_loc = (bowl_diameter/2 - door_width/2 - 0.1, 0, pedestal_height + bowl_height/2)
    box("access_door", (door_width, door_height, 0.1), door_loc, "steel_grey")

    # Top railing
    railing_height = 1.2
    railing_thickness = 0.05
    railing_diameter = bowl_diameter * 1.05

    # Outer railing ring
    cyl("railing_ring", railing_diameter/2, railing_thickness, (0, 0, pedestal_height + bowl_height + railing_height/2), "steel_grey")
    railing = bpy.context.active_object
    railing.rotation_mode = 'QUATERNION'
    railing.rotation_quaternion = Vector((0, 0, 1)).to_track_quat('Z', 'Y')

    # Support posts for railing (every 45 degrees)
    num_posts = 8
    for i in range(num_posts):
        angle = i * (2 * math.pi / num_posts)
        x = math.cos(angle) * (railing_diameter/2)
        y = math.sin(angle) * (railing_diameter/2)

        box(f"railing_post_{i}", (0.1, 0.1, railing_height), (x, y, pedestal_height + bowl_height + railing_height/2), "steel_grey")

    # Antenna mounts (4 mounts around the top)
    antenna_radius = bowl_diameter/2 * 0.9
    antenna_height = 0.5
    for i in range(4):
        angle = i * (math.pi/2)
        x = math.cos(angle) * antenna_radius
        y = math.sin(angle) * antenna_radius

        box(f"antenna_mount_{i}", (0.2, 0.2, antenna_height), (x, y, pedestal_height + bowl_height + antenna_height/2), "steel_grey")

    # Move all objects to the elevated_tank collection
    for obj in bpy.context.scene.objects:
        if obj.name.startswith(("pedestal", "bowl", "access_door", "railing", "antenna_mount")):
            if obj.name not in tank_col.objects:
                tank_col.objects.link(obj)
                bpy.context.scene.collection.objects.unlink(obj)

    print(f"Elevated tank created with {tri_count()} triangles")

def main():
    reset_scene()
    args = parse_args()
    build_elevated_tank()
    export_glb(args.out)
    if args.preview:
        render_preview(args.preview)
    print(f"Exported to {args.out}")
    if args.preview:
        print(f"Preview rendered to {args.preview}")

if __name__ == "__main__":
    main()
