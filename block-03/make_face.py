"""Block-03 / B – code-generated stylized human face with animation.

Run headless:
    blender --background --python make_face.py

Produces (next to this script):
    face.blend  – the saved scene (with animation)
    face.png    – a rendered preview

Object names are fixed by the task: head, eye_L, eye_R, mouth (separate meshes).
The scene animates a blink (eye squash) and mouth movement via object scale
keyframes over frames 1-48 at 24 fps.  This is a stylized smoke test, not a
photoreal reconstruction or lip-sync.
"""

import os
import bpy


OUT_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()

FPS = 24
FRAME_START = 1
FRAME_END = 48


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_material(name, color, roughness=0.5):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
    return mat


def set_render_engine():
    available = {item.identifier for item in
                 bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
    for candidate in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "CYCLES"):
        if candidate in available:
            bpy.context.scene.render.engine = candidate
            break
    if bpy.context.scene.render.engine == "CYCLES":
        bpy.context.scene.cycles.device = "CPU"
        bpy.context.scene.cycles.samples = 32


def add_head():
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1.0,
                                         location=(0.0, 0.0, 0.0))
    head = bpy.context.active_object
    head.name = "head"
    head.scale = (0.9, 0.85, 1.1)
    head.data.materials.append(make_material("Skin", (0.95, 0.75, 0.62), roughness=0.6))
    return head


def add_eye(name, x):
    # White sclera with a dark pupil joined into the same mesh object.
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.18,
                                         location=(x, -0.78, 0.28))
    eye = bpy.context.active_object
    eye.name = name
    eye.data.materials.append(make_material("EyeWhite", (1.0, 1.0, 1.0), roughness=0.3))

    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=0.08,
                                         location=(x, -0.92, 0.28))
    pupil = bpy.context.active_object
    pupil.data.materials.append(make_material("Pupil", (0.02, 0.02, 0.02), roughness=0.2))

    # Join pupil into the eye so each eye stays a single named mesh object.
    bpy.ops.object.select_all(action="DESELECT")
    pupil.select_set(True)
    eye.select_set(True)
    bpy.context.view_layer.objects.active = eye
    bpy.ops.object.join()
    return eye


def add_mouth():
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, -0.82, -0.42))
    mouth = bpy.context.active_object
    mouth.name = "mouth"
    mouth.scale = (0.42, 0.06, 0.10)
    mouth.data.materials.append(make_material("Mouth", (0.55, 0.08, 0.10), roughness=0.4))
    return mouth


def add_camera_and_light():
    target = bpy.data.objects.new("CamTarget", None)
    bpy.context.collection.objects.link(target)
    target.location = (0.0, 0.0, 0.0)

    cam_data = bpy.data.cameras.new("Camera")
    cam = bpy.data.objects.new("Camera", cam_data)
    bpy.context.collection.objects.link(cam)
    cam.location = (0.0, -4.5, 0.6)
    con = cam.constraints.new(type="TRACK_TO")
    con.target = target
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    bpy.context.scene.camera = cam

    key = bpy.data.lights.new("Key", type="AREA")
    key.energy = 400.0
    key.size = 3.0
    key_obj = bpy.data.objects.new("Key", key)
    bpy.context.collection.objects.link(key_obj)
    key_obj.location = (2.5, -3.0, 3.0)
    c2 = key_obj.constraints.new(type="TRACK_TO")
    c2.target = target
    c2.track_axis = "TRACK_NEGATIVE_Z"
    c2.up_axis = "UP_Y"

    world = bpy.data.worlds.new("World")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.04, 0.04, 0.05, 1.0)
        bg.inputs[1].default_value = 1.0
    bpy.context.scene.world = world


def animate(eyes, mouth):
    """Blink (eye Z-scale) + mouth open/close, at least two keyframe values."""
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.frame_start = FRAME_START
    scene.frame_end = FRAME_END

    # Blink: open -> closed -> open -> closed -> open across the clip.
    blink_frames = {
        1: 1.0,    # open
        6: 0.08,   # closed
        11: 1.0,   # open
        24: 1.0,   # open (hold)
        30: 0.08,  # closed
        36: 1.0,   # open
    }
    for eye in eyes:
        eye.scale = (1.0, 1.0, 1.0)
        for frame, z in blink_frames.items():
            eye.scale = (1.0, 1.0, z)
            eye.keyframe_insert(data_path="scale", frame=frame)

    # Mouth movement: closed (thin) <-> open (tall).
    mouth_frames = {
        1: 0.10,   # nearly closed
        8: 0.55,   # open
        14: 0.15,  # closed
        20: 0.60,  # open
        26: 0.12,  # closed
        34: 0.50,  # open
        42: 0.10,  # closed
    }
    for frame, z in mouth_frames.items():
        mouth.scale = (0.42, 0.06, z)
        mouth.keyframe_insert(data_path="scale", frame=frame)


def main():
    reset_scene()
    set_render_engine()

    head = add_head()
    eye_l = add_eye("eye_L", 0.32)
    eye_r = add_eye("eye_R", -0.32)
    mouth = add_mouth()
    add_camera_and_light()
    animate([eye_l, eye_r], mouth)

    scene = bpy.context.scene
    scene.render.resolution_x = 700
    scene.render.resolution_y = 700
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.frame_set(FRAME_START)

    blend_path = os.path.join(OUT_DIR, "face.blend")
    png_path = os.path.join(OUT_DIR, "face.png")

    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    scene.render.filepath = png_path
    bpy.ops.render.render(write_still=True)
    print("WROTE:", blend_path, png_path)


if __name__ == "__main__":
    main()