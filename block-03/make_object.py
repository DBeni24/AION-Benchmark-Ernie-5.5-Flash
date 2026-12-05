"""Block-03 / A – code-generated Blender robot vehicle.

Run headless:
    blender --background --python make_object.py

Produces (next to this script):
    object.blend  – the saved scene
    object.png    – a rendered preview

The model is a small two-axle, four-wheeled robot car with a blue body and a
separate sensor.  Object names are fixed by the task:
    body, wheel_FL, wheel_FR, wheel_RL, wheel_RR, sensor
Each part is a separate mesh; the four wheels sit on two distinct X (axles) and
two distinct Y (left/right) coordinates.
"""

import os
import math
import bpy


OUT_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_material(name, color, metallic=0.0, roughness=0.5):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
    return mat


def set_render_engine():
    """Pick an available render engine, preferring EEVEE, else Cycles (CPU)."""
    available = {item.identifier for item in
                 bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
    for candidate in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "CYCLES"):
        if candidate in available:
            bpy.context.scene.render.engine = candidate
            break
    if bpy.context.scene.render.engine == "CYCLES":
        bpy.context.scene.cycles.device = "CPU"
        bpy.context.scene.cycles.samples = 32


def add_body():
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.75))
    body = bpy.context.active_object
    body.name = "body"
    body.scale = (2.6, 1.6, 0.6)
    body.data.materials.append(make_material("BodyBlue", (0.05, 0.25, 0.85), roughness=0.35))
    return body


def add_wheel(name, location):
    # Cylinder axis points along Y so the wheel rolls around the Y axis.
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32, radius=0.5, depth=0.35, location=location,
        rotation=(math.radians(90.0), 0.0, 0.0),
    )
    wheel = bpy.context.active_object
    wheel.name = name
    wheel.data.materials.append(make_material("WheelDark", (0.02, 0.02, 0.02), roughness=0.7))
    return wheel


def add_sensor():
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.28, depth=0.35,
                                        location=(0.0, 0.0, 1.35))
    sensor = bpy.context.active_object
    sensor.name = "sensor"
    sensor.data.materials.append(make_material("SensorRed", (0.8, 0.05, 0.05), roughness=0.3))
    return sensor


def add_camera_and_light():
    # Track-to target so the camera always frames the model.
    target = bpy.data.objects.new("CamTarget", None)
    bpy.context.collection.objects.link(target)
    target.location = (0.0, 0.0, 0.6)

    cam_data = bpy.data.cameras.new("Camera")
    cam = bpy.data.objects.new("Camera", cam_data)
    bpy.context.collection.objects.link(cam)
    cam.location = (5.0, -5.0, 3.6)
    con = cam.constraints.new(type="TRACK_TO")
    con.target = target
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    bpy.context.scene.camera = cam

    sun_data = bpy.data.lights.new("Sun", type="SUN")
    sun_data.energy = 3.0
    sun = bpy.data.objects.new("Sun", sun_data)
    bpy.context.collection.objects.link(sun)
    sun.location = (4.0, -3.0, 6.0)
    sun.rotation_euler = (math.radians(50.0), 0.0, math.radians(30.0))

    world = bpy.data.worlds.new("World")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.05, 0.05, 0.06, 1.0)
        bg.inputs[1].default_value = 1.0
    bpy.context.scene.world = world


def main():
    reset_scene()
    set_render_engine()

    add_body()
    # Two axles (front X=+1.2, rear X=-1.2) x two sides (Y=+/-0.9).
    add_wheel("wheel_FL", (1.2, 0.9, 0.5))
    add_wheel("wheel_FR", (1.2, -0.9, 0.5))
    add_wheel("wheel_RL", (-1.2, 0.9, 0.5))
    add_wheel("wheel_RR", (-1.2, -0.9, 0.5))
    add_sensor()
    add_camera_and_light()

    scene = bpy.context.scene
    scene.render.resolution_x = 800
    scene.render.resolution_y = 600
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    blend_path = os.path.join(OUT_DIR, "object.blend")
    png_path = os.path.join(OUT_DIR, "object.png")

    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    scene.render.filepath = png_path
    bpy.ops.render.render(write_still=True)
    print("WROTE:", blend_path, png_path)


if __name__ == "__main__":
    main()