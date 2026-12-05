"""Render an isolated procedural scene; use -- --output to save the PNG."""
import argparse
from pathlib import Path
import struct
import sys

import bpy
from mathutils import Vector


def aim(obj, point):
    obj.rotation_euler = (Vector(point) - obj.location).to_track_quat("-Z", "Y").to_euler()


def solid(obj, name, color):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (*color, 1.0)
    obj.data.materials.append(mat)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, help="PNG destination; omit for an in-memory smoke test")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.world = bpy.data.worlds.new("Neutral world")
    scene.world.color = (0.1, 0.1, 0.1)

    bpy.ops.mesh.primitive_plane_add(size=200)
    solid(bpy.context.object, "Neutral floor", (0.19, 0.22, 0.27))
    bpy.ops.mesh.primitive_cube_add(size=1.25, location=(-0.58, 0, 0.625))
    cube = bpy.context.object
    cube.rotation_euler.z = 0.27
    solid(cube, "Orange cube", (0.76, 0.23, 0.055))
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.47, location=(0.61, 0, 0.47))
    solid(bpy.context.object, "Teal sphere", (0.028, 0.39, 0.45))

    bpy.ops.object.camera_add(location=(3.9, -5.5, 3.1))
    scene.camera = bpy.context.object
    scene.camera.data.lens = 48
    aim(scene.camera, (0, 0, 0.55))

    bpy.ops.object.light_add(type="AREA", location=(0.5, -2.5, 4.0))
    light = bpy.context.object
    light.data.energy = 650
    light.data.shape = "DISK"
    light.data.size = 3.0
    aim(light, (0, 0, 0.35))

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 8
    scene.cycles.use_denoising = False
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 2
    scene.render.resolution_x = 192
    scene.render.resolution_y = 128
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    if args.output is not None:
        path = args.output.resolve()
        if path.suffix.lower() != ".png":
            parser.error("--output must end in .png")
        scene.render.use_file_extension = True
        scene.render.filepath = str(path)
    if "FINISHED" not in bpy.ops.render.render(write_still=args.output is not None):
        raise RuntimeError("Render did not finish")
    if args.output is not None:
        with path.open("rb") as stream:
            hdr = stream.read(24)
        if len(hdr) != 24 or hdr[:16] != b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR":
            raise RuntimeError("Output is not a PNG")
        if struct.unpack(">II", hdr[16:]) != (192, 128) or path.stat().st_size <= 1024:
            raise RuntimeError("Output has unexpected dimensions or size")
        image = bpy.data.images.load(str(path))
        rgb = tuple(image.pixels)[::4]
        if max(rgb) - min(rgb) < 0.05:
            raise RuntimeError("Output appears flat")
        print("Verified procedural PNG: 192 x 128")
    else:
        print("In-memory procedural render completed (no output requested)")


if __name__ == "__main__":
    main()
