import bpy, math, sys
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0]; ONLY = int(argv[1]) if len(argv) > 1 else 0
N = 16  # frames in the loop

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def mat(name, col, emit=0.0, rough=0.35, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*col, 1)
        b.inputs['Emission Strength'].default_value = emit
    return m

def hexc(h):
    h = h.lstrip('#'); r, g, b = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (f(r), f(g), f(b))

BLUE = mat('blue', hexc('#2F6BFF'), rough=0.3)
WHITE = mat('white', hexc('#F4F7FF'), rough=0.25)
DARK = mat('dark', hexc('#10203F'), rough=0.15)
CYAN = mat('cyan', hexc('#5FF2FF'), emit=4.0)
YEL = mat('yel', hexc('#FFC83D'), emit=1.5)
ORANGE = mat('orange', hexc('#FF7A1A'), rough=0.4)

def finish(o, m, sub=2, bevel=0.0):
    o.data.materials.append(m)
    if bevel:
        bv = o.modifiers.new('bv', 'BEVEL'); bv.width = bevel; bv.segments = 6
    if sub:
        s = o.modifiers.new('ss', 'SUBSURF'); s.levels = sub; s.render_levels = sub
    for p in o.data.polygons: p.use_smooth = True
    return o

def sphere(loc, scale, m, name='s'):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, location=loc)
    o = bpy.context.object; o.name = name; o.scale = scale
    return finish(o, m, sub=0)

def box(loc, scale, m, bevel=0.15, name='b'):
    bpy.ops.mesh.primitive_cube_add(size=2, location=loc)
    o = bpy.context.object; o.name = name; o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    return finish(o, m, sub=1, bevel=bevel)

def cyl(loc, r, depth, m, rot=(0, 0, 0), name='c'):
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name
    return finish(o, m, sub=0, bevel=min(r * 0.6, 0.04))

def empty(loc, name):
    e = bpy.data.objects.new(name, None); e.location = loc; sc.collection.objects.link(e); return e

def child(o, parent, loc):
    o.parent = parent; o.location = loc; return o

# ---- body ----
root = empty((0, 0, 0), 'root')
body = sphere((0, 0, 0.62), (0.52, 0.44, 0.56), BLUE, 'body'); body.parent = root
belly = sphere((0, -0.3, 0.6), (0.3, 0.16, 0.3), WHITE, 'belly'); belly.parent = root
star = sphere((0, -0.455, 0.66), (0.085, 0.03, 0.085), YEL, 'badge'); star.parent = root
for sx in (-1, 1):
    f = sphere((0.24 * sx, -0.05, 0.08), (0.2, 0.27, 0.1), DARK, 'foot'); f.parent = root

# ---- head (bobs) ----
neck = empty((0, 0, 1.1), 'neck'); neck.parent = root
head = child(box((0, 0, 0), (0.62, 0.48, 0.44), WHITE, bevel=0.22, name='head'), neck, (0, 0, 0.5))
visor = child(box((0, 0, 0), (0.5, 0.06, 0.3), DARK, bevel=0.05, name='visor'), neck, (0, -0.46, 0.5))
eyes = []
for sx in (-1, 1):
    e = child(sphere((0, 0, 0), (0.085, 0.03, 0.115), CYAN, 'eye'), neck, (0.2 * sx, -0.52, 0.55)); eyes.append(e)
    cyl_e = child(cyl((0, 0, 0), 0.13, 0.12, BLUE, rot=(0, math.pi / 2, 0), name='ear'), neck, (0.66 * sx, 0, 0.5))
# smile
cu = bpy.data.curves.new('smile', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.022; cu.bevel_resolution = 6
sp = cu.splines.new('BEZIER'); sp.bezier_points.add(2)
for bp, (x, z) in zip(sp.bezier_points, [(-0.13, 0.0), (0, -0.07), (0.13, 0.0)]):
    bp.co = (x, 0, z); bp.handle_left_type = bp.handle_right_type = 'AUTO'
smile = bpy.data.objects.new('smile', cu); sc.collection.objects.link(smile); smile.data.materials.append(CYAN)
child(smile, neck, (0, -0.525, 0.36))
ant = child(cyl((0, 0, 0), 0.03, 0.28, DARK, name='ant'), neck, (0, 0, 1.06))
bulb = child(sphere((0, 0, 0), (0.085, 0.085, 0.085), YEL, 'bulb'), neck, (0, 0, 1.25))

# ---- left arm: holds a small pad against the body ----
la = empty((-0.5, -0.05, 0.86), 'la'); la.parent = root; la.rotation_euler = (0, math.radians(62), 0)
child(cyl((0, 0, 0), 0.085, 0.42, BLUE, rot=(0, math.pi / 2, 0), name='larm'), la, (-0.21, 0, 0))
child(sphere((0, 0, 0), (0.115, 0.115, 0.115), WHITE, 'lhand'), la, (-0.46, -0.04, 0))
pad = box((0, 0, 0), (0.2, 0.025, 0.26), YEL, bevel=0.02, name='pad'); pad.parent = root; pad.location = (-0.52, -0.36, 0.56); pad.rotation_euler = (math.radians(-12), 0, math.radians(-14))
paper = box((0, 0, 0), (0.165, 0.012, 0.215), WHITE, bevel=0.01, name='paper'); paper.parent = pad; paper.location = (0, -0.03, -0.01)
for i in range(3):
    ln = box((0, 0, 0), (0.11 - 0.02 * i, 0.004, 0.012), DARK, bevel=0.003, name='ln'); ln.parent = pad; ln.location = (-0.01 * i - 0.01, -0.045, 0.1 - 0.085 * i)

# ---- right arm: raised toward the board, holding a marker; this arm writes ----
ra = empty((0.5, -0.05, 0.9), 'ra'); ra.parent = root
child(cyl((0, 0, 0), 0.085, 0.5, BLUE, rot=(0, math.pi / 2, 0), name='rarm'), ra, (0.25, 0, 0))
child(sphere((0, 0, 0), (0.12, 0.12, 0.12), WHITE, 'rhand'), ra, (0.54, -0.02, 0))
mk = empty((0.56, -0.04, 0.0), 'mk'); mk.parent = ra; mk.rotation_euler = (0, math.radians(-40), 0)
child(cyl((0, 0, 0), 0.04, 0.36, ORANGE, rot=(0, math.pi / 2, 0), name='marker'), mk, (0.14, 0, 0))
child(cyl((0, 0, 0), 0.022, 0.07, DARK, rot=(0, math.pi / 2, 0), name='tip'), mk, (0.35, 0, 0))

# ---- animation: one seamless loop ----
def key(o, path, f): o.keyframe_insert(data_path=path, frame=f)
for f in range(1, N + 2):
    t = (f - 1) / N * 2 * math.pi
    ra.rotation_euler = (0, math.radians(-38 + 9 * math.sin(2 * t)), math.radians(4 * math.sin(t)))
    key(ra, 'rotation_euler', f)
    neck.rotation_euler = (math.radians(2 * math.sin(t)), math.radians(4 * math.sin(t)), 0)
    key(neck, 'rotation_euler', f)
    root.location = (0, 0, 0.025 * (1 + math.sin(t)))
    key(root, 'location', f)
    blink = 0.12 if f in (13,) else 1.0
    for e in eyes:
        e.scale = (0.085, 0.03, 0.115 * blink); key(e, 'scale', f)

# ---- camera, light, render ----
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam)
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 3.0
cam.location = (0.2, -8, 1.72); cam.rotation_euler = (math.radians(86), 0, 0); sc.camera = cam
def area(loc, energy, size, col=(1, 1, 1)):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = energy; l.size = size; l.color = col
    o = bpy.data.objects.new('l', l); o.location = loc; sc.collection.objects.link(o)
    d = o.location; import mathutils
    o.rotation_euler = (mathutils.Vector((0, 0, 0.9)) - d).to_track_quat('-Z', 'Y').to_euler()
area((-2.5, -4, 4), 900, 4)
area((3.5, -3, 2), 350, 5, (0.8, 0.9, 1))
area((0, 3, 3), 400, 4, (0.7, 0.8, 1))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.9, 0.93, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.55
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
