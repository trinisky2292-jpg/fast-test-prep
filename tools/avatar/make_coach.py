"""Draws the writing helper (a friendly woman teacher's face with one small hand holding a marker) in Blender and renders a short loop.
Run:  Blender -b --factory-startup -P tools/avatar/make_coach.py -- <frames folder> [one frame number]
Then join the frames:  ffmpeg -framerate 12 -i f%02d.png -vf scale=240:240 -plays 0 -f apng img/coach.png
Frame 1 has the mouth closed and is also saved as the still picture (img/coach-still.png)."""
import bpy, math, sys, mathutils
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0]; ONLY = int(argv[1]) if len(argv) > 1 else 0
N = 16

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def hexc(h):
    h = h.lstrip('#'); r, g, b = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (f(r), f(g), f(b))

def mat(name, col, rough=0.45, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*hexc(col), 1); b.inputs['Roughness'].default_value = rough
    if emit:
        b.inputs['Emission Color'].default_value = (*hexc(col), 1); b.inputs['Emission Strength'].default_value = emit
    return m

SKIN = mat('skin', '#B97A4E', 0.6); SKIN2 = mat('skin2', '#A56A41', 0.6)
HAIR = mat('hair', '#2A1B14', 0.6); SHIRT = mat('shirt', '#2F6BFF', 0.5); COLLAR = mat('collar', '#F4F7FF', 0.5)
WHITE = mat('white', '#FFFFFF', 0.2); DARK = mat('dark', '#1B1410', 0.25); MOUTH = mat('mouth', '#6E1F2B', 0.5); LIP = mat('lip', '#C2485A', 0.4)
YEL = mat('yel', '#FFC83D', 0.4); ORANGE = mat('orange', '#FF7A1A', 0.4); CHEEK = mat('cheek', '#E08A72', 0.7)

def smooth(o, m):
    o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    return o
def sphere(scale, m, name='s'):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24); o = bpy.context.object; o.name = name; o.scale = scale
    return smooth(o, m)
def box(scale, m, bevel=0.1, name='b'):
    bpy.ops.mesh.primitive_cube_add(size=2); o = bpy.context.object; o.name = name; o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    bv = o.modifiers.new('bv', 'BEVEL'); bv.width = bevel; bv.segments = 8
    return smooth(o, m)
def cyl(r, depth, m, rot=(0, 0, 0), name='c'):
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=r, depth=depth, rotation=rot); o = bpy.context.object; o.name = name
    return smooth(o, m)
def empty(loc, name, parent=None):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.parent = parent; e.location = loc; return e
def put(o, parent, loc, rot=None):
    o.parent = parent; o.location = loc
    if rot: o.rotation_euler = rot
    return o

root = empty((0, 0, 0), 'root')
# only a face: a little neck and the top of the shoulders, cut off by the frame
put(sphere((0.5, 0.24, 0.2), SHIRT, 'shoulders'), root, (0, 0.04, 0.66))
put(cyl(0.12, 0.3, SKIN2, name='neck'), root, (0, 0, 0.92))

# head (bobs a little)
neck = empty((0, 0, 1.0), 'neckpivot', root)
put(sphere((0.43, 0.41, 0.46), SKIN, 'head'), neck, (0, 0, 0.42))
put(sphere((0.47, 0.45, 0.42), HAIR, 'hair'), neck, (0, 0.08, 0.56))
put(sphere((0.5, 0.3, 0.62), HAIR, 'hairback'), neck, (0, 0.2, 0.2))
for sx in (-1, 1):
    put(sphere((0.13, 0.2, 0.5), HAIR, 'hairside'), neck, (0.43 * sx, 0.02, 0.2), (0, math.radians(-6 * sx), 0))
    put(sphere((0.27, 0.14, 0.11), HAIR, 'fringe'), neck, (0.17 * sx, -0.25, 0.76), (0, math.radians(-22 * sx), 0))
    put(sphere((0.035, 0.035, 0.035), YEL, 'earring'), neck, (0.4 * sx, -0.12, 0.26))
for sx in (-1, 1):
    put(sphere((0.07, 0.06, 0.1), SKIN2, 'ear'), neck, (0.43 * sx, 0.02, 0.42))
    put(sphere((0.07, 0.03, 0.05), CHEEK, 'cheek'), neck, (0.24 * sx, -0.335, 0.3))
    put(box((0.085, 0.015, 0.018), HAIR, 0.012, 'brow'), neck, (0.165 * sx, -0.4, 0.6), (0, math.radians(-5 * sx), 0))
eyes = []
for sx in (-1, 1):
    e = empty((0.165 * sx, -0.365, 0.47), 'eye', neck); eyes.append(e)
    put(sphere((0.075, 0.04, 0.085), WHITE, 'eyeW'), e, (0, 0, 0))
    put(sphere((0.042, 0.025, 0.05), DARK, 'pupil'), e, (0.008, -0.028, -0.005))
    put(sphere((0.013, 0.01, 0.013), WHITE, 'glint'), e, (0.022, -0.05, 0.018))
put(sphere((0.05, 0.05, 0.045), SKIN2, 'nose'), neck, (0, -0.42, 0.36))
mouth = put(sphere((0.12, 0.03, 0.02), MOUTH, 'mouth'), neck, (0, -0.375, 0.2))
cu = bpy.data.curves.new('smile', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.02; cu.bevel_resolution = 6
sp = cu.splines.new('BEZIER'); sp.bezier_points.add(2)
for bp, (x, z) in zip(sp.bezier_points, [(-0.15, 0.035), (0, -0.03), (0.15, 0.035)]):
    bp.co = (x, 0, z); bp.handle_left_type = bp.handle_right_type = 'AUTO'
smile = bpy.data.objects.new('smile', cu); sc.collection.objects.link(smile); smile.data.materials.append(LIP)
put(smile, neck, (0, -0.39, 0.215))

# one small hand with the marker; this hand writes
ra = empty((0.52, -0.3, 0.42), 'ra', root)
put(sphere((0.13, 0.11, 0.13), SKIN, 'handR'), ra, (0, 0, 0))
put(sphere((0.05, 0.05, 0.09), SKIN, 'thumb'), ra, (-0.09, -0.06, 0.06), (0, math.radians(30), 0))
mk = empty((0.02, -0.08, 0.04), 'mk', ra); mk.rotation_euler = (0, math.radians(-55), 0)
put(cyl(0.04, 0.4, ORANGE, (0, math.pi / 2, 0), 'marker'), mk, (0.1, 0, 0)); put(cyl(0.022, 0.07, DARK, (0, math.pi / 2, 0), 'tip'), mk, (0.33, 0, 0))

# one seamless loop: the arm writes, the head nods, the mouth talks, one blink
TALK = [0.0, 0.6, 1.0, 0.5, 0.15, 0.8, 1.0, 0.4, 0.1, 0.7, 0.95, 0.5, 0.2, 0.75, 0.6, 0.2]
for f in range(1, N + 2):
    t = (f - 1) / N * 2 * math.pi
    ra.location = (0.52 + 0.05 * math.sin(2 * t), -0.3, 0.42 + 0.04 * math.sin(4 * t)); ra.keyframe_insert('location', frame=f)
    ra.rotation_euler = (0, math.radians(6 * math.sin(2 * t)), 0); ra.keyframe_insert('rotation_euler', frame=f)
    neck.rotation_euler = (math.radians(2.5 * math.sin(t)), math.radians(4 * math.sin(t)), math.radians(2 * math.sin(t))); neck.keyframe_insert('rotation_euler', frame=f)
    root.location = (0, 0, 0.015 * (1 + math.sin(t))); root.keyframe_insert('location', frame=f)
    o = TALK[(f - 1) % N]
    mouth.scale = (0.085 - 0.015 * o, 0.03, 0.004 + 0.045 * o); mouth.keyframe_insert('scale', frame=f)
    smile.scale = (1, 1, 1) if o < 0.05 else (0.001, 0.001, 0.001); smile.keyframe_insert('scale', frame=f)
    for e in eyes:
        e.scale = (1, 1, 0.12 if f == 13 else 1.0); e.keyframe_insert('scale', frame=f)
for ob in bpy.data.objects:
    if ob.animation_data and ob.animation_data.action:
        try:
            for fc in ob.animation_data.action.fcurves:
                for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
        except Exception: pass

cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam)
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2.0
cam.location = (0.06, -8, 1.17); cam.rotation_euler = (math.radians(90), 0, 0); sc.camera = cam
def area(loc, energy, size, col=(1, 1, 1)):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = energy; l.size = size; l.color = col
    o = bpy.data.objects.new('l', l); o.location = loc; sc.collection.objects.link(o)
    o.rotation_euler = (mathutils.Vector((0, 0, 1.0)) - o.location).to_track_quat('-Z', 'Y').to_euler()
area((-2.5, -4, 4), 620, 4); area((3.5, -3, 2), 240, 5, (1, 0.95, 0.9)); area((0, 3, 3), 350, 4, (0.8, 0.85, 1))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (1, 0.97, 0.94, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.6
for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try: sc.render.engine = eng; break
    except Exception: pass
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = 420
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
try: sc.view_settings.view_transform = 'Standard'
except Exception: pass
for f in ([ONLY] if ONLY else range(1, N + 1)):
    sc.frame_set(f); sc.render.filepath = '%s/f%02d.png' % (OUT, f)
    bpy.ops.render.render(write_still=True)
print('RENDERED', sc.render.engine)
