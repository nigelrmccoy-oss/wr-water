#!/usr/bin/env python3
import os
import sys
import bpy
import math
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def _nig_safe_link(objs, obj):
    if obj is None:
        return None
    try:
        if obj.name in objs:
            return None
    except Exception:
        pass
    try:
        return objs.link(obj)
    except RuntimeError as e:
        if "already in collection" in str(e).lower():
            return None
        raise


def _nig_safe_unlink(objs, obj):
    if obj is None:
        return None
    try:
        if obj.name not in objs:
            return None
    except Exception:
        pass
    try:
        return objs.unlink(obj)
    except RuntimeError as e:
        if "not in collection" in str(e).lower():
            return None
        raise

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
                _nig_safe_link(tank_col.objects, obj)
                _nig_safe_unlink(bpy.context.scene.collection.objects, obj)

    print(f"Elevated tank created with {tri_count()} triangles")

def build_legged_tank():
    """Build a classic multi-leg steel tank (4-6 legs with cross bracing, spheroid tank)."""

    # ESTIMATE: Dimensions based on typical Waterloo Region water towers
    # Tank dimensions
    tank_diameter = 15.0
    tank_height = 12.0

    # Legs
    num_legs = 6
    leg_diameter = 1.2
    leg_height = 25.0

    # Create collection for the tank
    if "legged_tank" in bpy.data.collections:
        bpy.data.collections.remove(bpy.data.collections["legged_tank"])
    tank_col = bpy.data.collections.new("legged_tank")
    bpy.context.scene.collection.children.link(tank_col)

    # Tank (spheroid shape approximated as cylinder with rounded top)
    # Main tank cylinder
    cyl("tank_main", tank_diameter/2, tank_height*0.8, (0, 0, leg_height + tank_height*0.4), "steel_grey")
    tank = bpy.context.active_object
    tank.rotation_mode = 'QUATERNION'
    tank.rotation_quaternion = Vector((0, 0, 1)).to_track_quat('Z', 'Y')

    # Tank roof (hemisphere)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=tank_diameter/2, location=(0, 0, leg_height + tank_height))
    roof = bpy.context.active_object
    roof.name = "tank_roof"
    roof.scale.z = 0.5  # Flatten to hemisphere
    roof.data.materials.clear()
    roof.data.materials.append(mat("steel_grey"))

    # Legs (arranged in a circle)
    leg_radius = tank_diameter/2 * 0.8
    for i in range(num_legs):
        angle = i * (2 * math.pi / num_legs)
        x = math.cos(angle) * leg_radius
        z = math.sin(angle) * leg_radius

        # Leg cylinder
        cyl(f"leg_{i}", leg_diameter/2, leg_height, (x, z, leg_height/2), "steel_grey")
        leg = bpy.context.active_object
        leg.rotation_mode = 'QUATERNION'
        leg.rotation_quaternion = Vector((0, 0, 1)).to_track_quat('Z', 'Y')

        # Leg base (flared)
        base_radius = leg_diameter/2 * 1.5
        cyl(f"leg_base_{i}", base_radius, leg_diameter/2, (x, z, leg_diameter/2), "steel_grey")
        base = bpy.context.active_object
        base.rotation_mode = 'QUATERNION'
        base.rotation_quaternion = Vector((0, 0, 1)).to_track_quat('Z', 'Y')

    # Cross bracing between legs
    for i in range(num_legs):
        angle1 = i * (2 * math.pi / num_legs)
        angle2 = (i + 1) % num_legs * (2 * math.pi / num_legs)

        x1 = math.cos(angle1) * leg_radius
        z1 = math.sin(angle1) * leg_radius
        x2 = math.cos(angle2) * leg_radius
        z2 = math.sin(angle2) * leg_radius

        # Bracing at top and middle
        for j, height in enumerate([leg_height*0.7, leg_height*0.3]):
            # Top bracing
            bracing_width = 0.2
            bracing_height = 0.2
            bracing_loc = ((x1 + x2)/2, (z1 + z2)/2, height)

            # Calculate rotation for bracing
            direction = Vector((x2 - x1, z2 - z1, 0))
            direction.normalize()

            box(f"bracing_{i}_{j}", (bracing_width, bracing_height, 0.1), bracing_loc, "steel_grey")
            brace = bpy.context.active_object
            brace.rotation_mode = 'QUATERNION'
            brace.rotation_quaternion = direction.to_track_quat('Z', 'Y')

    # Access ladder
    ladder_width = 0.3
    ladder_height = leg_height + tank_height*0.2
    ladder_loc = (leg_radius*0.7, 0, ladder_height/2)

    box("access_ladder", (ladder_width, 0.1, ladder_height), ladder_loc, "steel_grey")
    ladder = bpy.context.active_object
    ladder.rotation_mode = 'QUATERNION'
    ladder.rotation_quaternion = Vector((0, 1, 0)).to_track_quat('Z', 'Y')

    # Access platform
    platform_size = 3.0
    platform_loc = (leg_radius*0.7, 0, leg_height + tank_height*0.1)
    box("access_platform", (platform_size, platform_size, 0.2), platform_loc, "steel_grey")

    # Move all objects to the legged_tank collection
    for obj in bpy.context.scene.objects:
        if obj.name.startswith(("tank", "leg", "bracing", "access_ladder", "access_platform")):
            if obj.name not in tank_col.objects:
                _nig_safe_link(tank_col.objects, obj)
                _nig_safe_unlink(bpy.context.scene.collection.objects, obj)

    print(f"Legged tank created with {tri_count()} triangles")

def build_standpipe():
    """Build a ground-level steel standpipe."""

    # ESTIMATE: Dimensions based on typical Waterloo Region standpipes
    # Standpipe dimensions
    diameter = 12.0
    height = 30.0

    # Create collection for the standpipe
    if "standpipe" in bpy.data.collections:
        bpy.data.collections.remove(bpy.data.collections["standpipe"])
    pipe_col = bpy.data.collections.new("standpipe")
    bpy.context.scene.collection.children.link(pipe_col)

    # Main standpipe cylinder
    cyl("standpipe_main", diameter/2, height, (0, 0, height/2), "steel_grey")
    pipe = bpy.context.active_object
    pipe.rotation_mode = 'QUATERNION'
    pipe.rotation_quaternion = Vector((0, 0, 1)).to_track_quat('Z', 'Y')

    # Roof (flat top)
    box("standpipe_roof", (diameter*0.95, diameter*0.95, 0.3), (0, 0, height), "steel_grey")

    # Access hatch
    hatch_size = 1.2
    hatch_loc = (diameter/2 - hatch_size/2 - 0.1, 0, height*0.8)
    box("access_hatch", (hatch_size, hatch_size, 0.2), hatch_loc, "steel_grey")

    # Vent pipe
    vent_radius = 0.3
    vent_height = 2.0
    vent_loc = (0, diameter/2 - vent_radius - 0.1, height + vent_height/2)
    cyl("vent_pipe", vent_radius, vent_height, vent_loc, "steel_grey")
    vent = bpy.context.active_object
    vent.rotation_mode = 'QUATERNION'
    vent.rotation_quaternion = Vector((0, 0, 1)).to_track_quat('Z', 'Y')

    # Support columns (4 around the base)
    num_columns = 4
    column_radius = 0.4
    column_height = 1.5
    column_spacing = diameter/2 * 0.8

    for i in range(num_columns):
        angle = i * (2 * math.pi / num_columns)
        x = math.cos(angle) * column_spacing
        z = math.sin(angle) * column_spacing

        cyl(f"support_column_{i}", column_radius, column_height, (x, z, column_height/2), "steel_grey")
        col = bpy.context.active_object
        col.rotation_mode = 'QUATERNION'
        col.rotation_quaternion = Vector((0, 0, 1)).to_track_quat('Z', 'Y')

    # Move all objects to the standpipe collection
    for obj in bpy.context.scene.objects:
        if obj.name.startswith(("standpipe", "access_hatch", "vent_pipe", "support_column")):
            if obj.name not in pipe_col.objects:
                _nig_safe_link(pipe_col.objects, obj)
                _nig_safe_unlink(bpy.context.scene.collection.objects, obj)

    print(f"Standpipe created with {tri_count()} triangles")

def main():
    reset_scene()
    args = parse_args()
    build_elevated_tank()
    build_legged_tank()
    build_standpipe()
    export_glb(args.out)
    if args.preview:
        render_preview(args.preview)
    print(f"Exported to {args.out}")
    if args.preview:
        print(f"Preview rendered to {args.preview}")

if __name__ == "__main__":
    main()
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
            tank_col.objects.link(obj)
            bpy.context.scene.collection.objects.unlink(obj)

    print(f"Elevated tank created with {tri_count()} triangles")

def build_legged_tank():
    """Build a classic multi-leg steel tank (4-6 legs with cross bracing, spheroid tank)."""

    # ESTIMATE: Dimensions based on typical Waterloo Region water towers
    # Tank dimensions
    tank_diameter = 15.0
    tank_height = 12.0

    # Legs
    num_legs = 6
    leg_diameter = 1.2
    leg_height = 25.0

    # Create collection for the tank
    if "legged_tank" in bpy.data.collections:
        bpy.data.collections.remove(bpy.data.collections["legged_tank"])
    tank_col = bpy.data.collections.new("legged_tank")
    bpy.context.scene.collection.children.link(tank_col)

    # Tank (spheroid shape approximated as cylinder with rounded top)
    # Main tank cylinder
    cyl("tank_main", tank_diameter/2, tank_height*0.8, (0, 0, leg_height + tank_height*0.4), "steel_grey")
    tank = bpy.context.active_object
    tank.rotation_mode = 'QUATERNION'
    tank.rotation_quaternion = Vector((0, 0, 1)).to_track_quat('Z', 'Y')

    # Tank roof (hemisphere)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=tank_diameter/2, location=(0, 0, leg_height + tank_height))
    roof = bpy.context.active_object
    roof.name = "tank_roof"
    roof.scale.z = 0.5  # Flatten to hemisphere
    roof.data.materials.clear()
    roof.data.materials.append(mat("steel_grey"))

    # Legs (arranged in a circle)
    leg_radius = tank_diameter/2 * 0.8
    for i in range(num_legs):
        angle = i * (2 * math.pi / num_legs)
        x = math.cos(angle) * leg_radius
        z = math.sin(angle) * leg_radius

        # Leg cylinder
        cyl(f"leg_{i}", leg_diameter/2, leg_height, (x, z, leg_height/2), "steel_grey")
        leg = bpy.context.active_object
        leg.rotation_mode = 'QUATERNION'
        leg.rotation_quaternion = Vector((0, 0, 1)).to_track_quat('Z', 'Y')

        # Leg base (flared)
        base_radius = leg_diameter/2 * 1.5
        cyl(f"leg_base_{i}", base_radius, leg_diameter/2, (x, z, leg_diameter/2), "steel_grey")
        base = bpy.context.active_object
        base.rotation_mode = 'QUATERNION'
        base.rotation_quaternion = Vector((0, 0, 1)).to_track_quat('Z', 'Y')

    # Cross bracing between legs
    for i in range(num_legs):
        angle1 = i * (2 * math.pi / num_legs)
        angle2 = (i + 1) % num_legs * (2 * math.pi / num_legs)

        x1 = math.cos(angle1) * leg_radius
        z1 = math.sin(angle1) * leg_radius
        x2 = math.cos(angle2) * leg_radius
        z2 = math.sin(angle2) * leg_radius

        # Bracing at top and middle
        for j, height in enumerate([leg_height*0.7, leg_height*0.3]):
            # Top bracing
            bracing_width = 0.2
            bracing_height = 0.2
            bracing_loc = ((x1 + x2)/2, (z1 + z2)/2, height)

            # Calculate rotation for bracing
            direction = Vector((x2 - x1, z2 - z1, 0))
            direction.normalize()

            box(f"bracing_{i}_{j}", (bracing_width, bracing_height, 0.1), bracing_loc, "steel_grey")
            brace = bpy.context.active_object
            brace.rotation_mode = 'QUATERNION'
            brace.rotation_quaternion = direction.to_track_quat('Z', 'Y')

    # Access ladder
    ladder_width = 0.3
    ladder_height = leg_height + tank_height*0.2
    ladder_loc = (leg_radius*0.7, 0, ladder_height/2)

    box("access_ladder", (ladder_width, 0.1, ladder_height), ladder_loc, "steel_grey")
    ladder = bpy.context.active_object
    ladder.rotation_mode = 'QUATERNION'
    ladder.rotation_quaternion = Vector((0, 1, 0)).to_track_quat('Z', 'Y')

    # Access platform
    platform_size = 3.0
    platform_loc = (leg_radius*0.7, 0, leg_height + tank_height*0.1)
    box("access_platform", (platform_size, platform_size, 0.2), platform_loc, "steel_grey")

    # Move all objects to the legged_tank collection
    for obj in bpy.context.scene.objects:
        if obj.name.startswith(("tank", "leg", "bracing", "access_ladder", "access_platform")):
            tank_col.objects.link(obj)
            bpy.context.scene.collection.objects.unlink(obj)

    print(f"Legged tank created with {tri_count()} triangles")

def build_standpipe():
    """Build a ground-level steel standpipe."""

    # ESTIMATE: Dimensions based on typical Waterloo Region standpipes
    # Standpipe dimensions
    diameter = 12.0
    height = 30.0

    # Create collection for the standpipe
    if "standpipe" in bpy.data.collections:
        bpy.data.collections.remove(bpy.data.collections["standpipe"])
    pipe_col = bpy.data.collections.new("standpipe")
    bpy.context.scene.collection.children.link(pipe_col)

    # Main standpipe cylinder
    cyl("standpipe_main", diameter/2, height, (0, 0, height/2), "steel_grey")
    pipe = bpy.context.active_object
    pipe.rotation_mode = 'QUATERNION'
    pipe.rotation_quaternion = Vector((0, 0, 1)).to_track_quat('Z', 'Y')

    # Roof (flat top)
    box("standpipe_roof", (diameter*0.95, diameter*0.95, 0.3), (0, 0, height), "steel_grey")

    # Access hatch
    hatch_size = 1.2
    hatch_loc = (diameter/2 - hatch_size/2 - 0.1, 0, height*0.8)
    box("access_hatch", (hatch_size, hatch_size, 0.2), hatch_loc, "steel_grey")

    # Vent pipe
    vent_radius = 0.3
    vent_height = 2.0
    vent_loc = (0, diameter/2 - vent_radius - 0.1, height + vent_height/2)
    cyl("vent_pipe", vent_radius, vent_height, vent_loc, "steel_grey")
    vent = bpy.context.active_object
    vent.rotation_mode = 'QUATERNION'
    vent.rotation_quaternion = Vector((0, 0, 1)).to_track_quat('Z', 'Y')

    # Support columns (4 around the base)
    num_columns = 4
    column_radius = 0.4
    column_height = 1.5
    column_spacing = diameter/2 * 0.8

    for i in range(num_columns):
        angle = i * (2 * math.pi / num_columns)
        x = math.cos(angle) * column_spacing
        z = math.sin(angle) * column_spacing

        cyl(f"support_column_{i}", column_radius, column_height, (x, z, column_height/2), "steel_grey")
        col = bpy.context.active_object
        col.rotation_mode = 'QUATERNION'
        col.rotation_quaternion = Vector((0, 0, 1)).to_track_quat('Z', 'Y')

    # Move all objects to the standpipe collection
    for obj in bpy.context.scene.objects:
        if obj.name.startswith(("standpipe", "access_hatch", "vent_pipe", "support_column")):
            pipe_col.objects.link(obj)
            bpy.context.scene.collection.objects.unlink(obj)

    print(f"Standpipe created with {tri_count()} triangles")

def main():
    reset_scene()
    args = parse_args()
    build_elevated_tank()
    build_legged_tank()
    build_standpipe()
    export_glb(args.out)
    if args.preview:
        render_preview(args.preview)
    print(f"Exported to {args.out}")
    if args.preview:
        print(f"Preview rendered to {args.preview}")

if __name__ == "__main__":
    main()
