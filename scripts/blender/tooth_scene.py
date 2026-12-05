"""Blender (4.2) test shot for YouTube Shorts: photoreal macro of lower molars in
wet gums with a soft toothbrush brushing along the gumline at 45 degrees.
Procedural (metaball teeth), Cycles + OpenImageDenoise, 1080x1920.

blender -b -P scripts/blender/tooth_scene.py -- <out_dir> <first_frame> <last_frame> [samples]
"""
import math
import os
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
OUT, F0, F1 = argv[0], int(argv[1]), int(argv[2])
SAMPLES = int(argv[3]) if len(argv) > 3 else 48
HDRI = os.environ.get("HDRI", "")
FPS, LEN = 30, 150

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.cycles.denoiser = "OPENIMAGEDENOISE"
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, LEN
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.image_settings.file_format = "JPEG"
sc.render.image_settings.quality = 93


def mat(name, base, sss=0.0, sss_rad=(1, .4, .3), rough=.3, coat=0.0, spec=.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Subsurface Radius"].default_value = sss_rad
    b.inputs["Subsurface Scale"].default_value = .08
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = .05
    b.inputs["Specular IOR Level"].default_value = spec
    return m


ENAMEL = mat("enamel", (.93, .90, .82), sss=.35, sss_rad=(1, .9, .7), rough=.18, coat=.6)
GUM = mat("gum", (.78, .36, .40), sss=.55, sss_rad=(1, .3, .25), rough=.3, coat=.85)
HANDLE = mat("handle", (.16, .52, .78), rough=.25, coat=.3)
BRISTLE = mat("bristle", (.96, .97, .98), sss=.2, rough=.35)
FOAM = mat("foam", (.98, .98, .98), sss=.6, sss_rad=(1, 1, 1), rough=.6)


def metaball_tooth(name, x, scale=1.0):
    mb = bpy.data.metaballs.new(name)
    mb.resolution = .02
    mb.render_resolution = .012
    ob = bpy.data.objects.new(name, mb)
    sc.collection.objects.link(ob)

    def el(co, r, size=(1, 1, 1), stiff=2.0):
        e = mb.elements.new()
        e.type = "ELLIPSOID"
        e.co = Vector(co) * scale
        e.radius = r * scale
        e.size_x, e.size_y, e.size_z = size
        e.stiffness = stiff
    el((0, 0, .55), .55, (1.0, .9, .55))                         # crown body
    for dx, dy in ((-.32, -.28), (.32, -.28), (-.32, .28), (.32, .28)):
        el((dx, dy, .9), .32, (1, 1, .7), 2.5)                    # cusps
    el((-.3, 0, -.5), .32, (.6, .7, 1.8), 1.6)                    # roots
    el((.3, 0, -.5), .32, (.6, .7, 1.8), 1.6)
    ob.location.x = x
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.convert(target="MESH")
    ob = bpy.context.active_object
    ob.data.materials.append(ENAMEL)
    bpy.ops.object.shade_smooth()
    m = ob.modifiers.new("smooth", "CORRECTIVE_SMOOTH")
    m.iterations = 6
    ob.select_set(False)
    return ob


for i, x in enumerate((-1.25, 0.0, 1.25)):
    metaball_tooth(f"molar{i}", x, 1.0 - .04 * abs(i - 1))

# gums: a thick bent slab hugging the tooth necks
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -.25))
gum = bpy.context.active_object
gum.scale = (4.6, 1.5, .8)
bpy.ops.object.transform_apply(scale=True)
sub = gum.modifiers.new("sub", "SUBSURF")
sub.levels, sub.render_levels = 3, 4
bev = gum.modifiers.new("disp", "DISPLACE")
tex = bpy.data.textures.new("gumtex", "CLOUDS")
tex.noise_scale = .35
bev.texture, bev.strength = tex, .05
gum.data.materials.append(GUM)
bpy.ops.object.shade_smooth()

# toothbrush: handle + head + bristle tufts, parented to an empty that animates
pivot = bpy.data.objects.new("brush", None)
sc.collection.objects.link(pivot)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
head = bpy.context.active_object
head.scale = (1.3, .42, .12)
bpy.ops.object.transform_apply(scale=True)
head.modifiers.new("bev", "BEVEL").width = .08
head.modifiers["bev"].segments = 6
head.data.materials.append(HANDLE)
bpy.ops.mesh.primitive_cube_add(size=1, location=(2.4, 0, .02))
neck = bpy.context.active_object
neck.scale = (3.6, .22, .1)
bpy.ops.object.transform_apply(scale=True)
neck.modifiers.new("bev", "BEVEL").width = .06
neck.modifiers["bev"].segments = 6
neck.data.materials.append(HANDLE)
tufts = []
for ix in range(8):
    for iy in range(3):
        bpy.ops.mesh.primitive_cylinder_add(radius=.055, depth=.42, vertices=12,
                                            location=(-.55 + ix * .157, -.13 + iy * .13, -.27))
        t = bpy.context.active_object
        t.data.materials.append(BRISTLE)
        tufts.append(t)
for o in [head, neck, *tufts]:
    o.parent = pivot
    bpy.ops.object.shade_smooth()
# a little foam blob at the bristle tips
bpy.ops.mesh.primitive_uv_sphere_add(radius=.28, location=(0, 0, -.55))
foam = bpy.context.active_object
foam.scale = (1.8, .8, .45)
foam.data.materials.append(FOAM)
foam.modifiers.new("disp", "DISPLACE").texture = tex
foam.modifiers["disp"].strength = .08
bpy.ops.object.shade_smooth()
foam.parent = pivot

# brush sits on the buccal gumline (y negative side) tilted 45 degrees, sweeps along x
pivot.rotation_euler = (math.radians(45), 0, 0)
for f, x in ((1, -1.6), (38, -.4), (75, -1.4), (112, -.2), (150, -1.2)):
    pivot.location = (x, -1.05, .35)
    pivot.keyframe_insert("location", frame=f)
for fc in pivot.animation_data.action.fcurves:
    for k in fc.keyframe_points:
        k.interpolation = "BEZIER"

# camera: macro, slow dolly and slight orbit
cam_data = bpy.data.cameras.new("cam")
cam_data.lens = 70
cam_data.dof.use_dof = True
cam_data.dof.aperture_fstop = 2.8
cam = bpy.data.objects.new("cam", cam_data)
sc.collection.objects.link(cam)
sc.camera = cam
target = bpy.data.objects.new("target", None)
sc.collection.objects.link(target)
target.location = (0, -.3, .45)
cam_data.dof.focus_object = target
con = cam.constraints.new("TRACK_TO")
con.target = target
for f, loc in ((1, (-1.6, -7.8, 3.4)), (LEN, (1.2, -6.6, 2.8))):
    cam.location = loc
    cam.keyframe_insert("location", frame=f)

# light: HDRI (if given) + key softbox + rim
world = bpy.data.worlds.new("w")
sc.world = world
world.use_nodes = True
nt = world.node_tree
bg = nt.nodes["Background"]
if HDRI and os.path.exists(HDRI):
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(HDRI)
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = .6
else:
    bg.inputs["Color"].default_value = (.06, .14, .16, 1)
    bg.inputs["Strength"].default_value = .5
for name, loc, energy, size, color in (("key", (-4, -5, 6), 1400, 4, (1, .96, .9)),
                                       ("rim", (3, 4, 4), 900, 2, (.85, .95, 1)),
                                       ("fill", (5, -4, 1), 300, 5, (1, .92, .88))):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.size, ld.color = energy, size, color
    lo = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(lo)
    lo.location = loc
    tc = lo.constraints.new("TRACK_TO")
    tc.target = target

os.makedirs(OUT, exist_ok=True)
for f in range(F0, F1 + 1):
    sc.frame_set(f)
    sc.render.filepath = os.path.join(OUT, f"f{f:04d}.jpg")
    bpy.ops.render.render(write_still=True)
    print("rendered", f, flush=True)
