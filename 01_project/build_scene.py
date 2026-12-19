import bpy, math, os

THEME = os.environ.get('WAVE_THEME', 'statue')
FRAMES = int(os.environ.get('WAVE_FRAMES', '16'))
DOMAIN_RES = int(os.environ.get('WAVE_RES', '32'))
DOMAIN_X = 12.0
BOX_Z = float(os.environ.get('WAVE_BOX_Z', '2.2'))
PULSE_FRAC = float(os.environ.get('WAVE_PULSE_FRAC', '0.28'))
OUT = os.environ.get('WAVE_OUT', os.path.dirname(os.path.abspath(__file__)) + '/smoke')
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
scn.frame_start = 1
scn.frame_end = FRAMES
scn.render.fps = 24

world = bpy.data.worlds.new('World')
scn.world = world
world.use_nodes = True
nt = world.node_tree
sky = nt.nodes.new('ShaderNodeTexSky')
sky.sky_type = 'NISHITA'
sky.sun_elevation = math.radians(35)
bg = nt.nodes.get('Background')
bg.inputs['Strength'].default_value = 1.0
nt.links.new(sky.outputs['Color'], bg.inputs['Color'])

def stone_mat(name, color=(0.055, 0.05, 0.045, 1), rough=0.92):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = color
    b.inputs['Roughness'].default_value = rough
    n = m.node_tree.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = 18.0
    bump = m.node_tree.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.35
    m.node_tree.links.new(n.outputs['Fac'], bump.inputs['Height'])
    m.node_tree.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m

def make_rock(name, loc, scale):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1.0, location=loc)
    m = bpy.context.active_object; m.name = name
    m.scale = scale
    t = bpy.data.textures.new(name + '_tex', type='CLOUDS')
    t.noise_scale = 0.9
    mod = m.modifiers.new('Displace', 'DISPLACE')
    mod.texture = t; mod.strength = 0.55; mod.mid_level = 0.4
    bpy.ops.object.modifier_apply(modifier='Displace')
    m.data.materials.append(stone_mat(name + '_mat'))
    return m

def build_obstacles():
    obs = []
    if THEME == 'statue':
        _statue_on = os.environ.get('WAVE_CAUSAL') != '1'
        if _statue_on:
            obs.append(make_rock('ReefA', (0.0, 0.0, -0.6), (2.2, 2.6, 1.1)))
            obs.append(make_rock('ReefB', (-3.4, 1.8, -0.7), (1.4, 1.6, 0.9)))
            obs.append(make_rock('ReefC', (3.2, 2.4, -0.7), (1.5, 1.3, 0.8)))
        for (prim, kw, loc, nm, col) in ([
            (bpy.ops.mesh.primitive_cylinder_add, dict(radius=0.9, depth=0.5), (0, 0, 0.75), 'Statue_Pedestal', (0.28, 0.27, 0.25, 1)),
            (bpy.ops.mesh.primitive_cone_add, dict(radius1=0.55, radius2=0.35, depth=1.3), (0, 0, 1.6), 'Statue_Body', (0.28, 0.27, 0.25, 1)),
            (bpy.ops.mesh.primitive_uv_sphere_add, dict(radius=0.28), (0, 0, 2.55), 'Statue_Head', (0.30, 0.29, 0.27, 1)),
        ] if _statue_on else []):
            prim(location=loc, **kw)
            o = bpy.context.active_object; o.name = nm
            o.data.materials.append(stone_mat(nm + '_mat', col, 0.85))
            obs.append(o)
    elif THEME == 'rock':
        obs.append(make_rock('CliffA', (0, 0, -0.8), (3.0, 2.2, 1.6)))
        obs.append(make_rock('CliffB', (-2.8, 2.0, -0.9), (1.8, 1.4, 1.2)))
    else:
        bpy.ops.mesh.primitive_cube_add(size=3.2, location=(0, 0, 0.2))
        plat = bpy.context.active_object; plat.name = 'Temple_Platform'; obs.append(plat)
        for i, (x, y) in enumerate([(-1.2, -1.2), (1.2, -1.2), (-1.2, 1.2), (1.2, 1.2)]):
            bpy.ops.mesh.primitive_cylinder_add(radius=0.22, depth=1.1, location=(x, y, 1.15))
            c = bpy.context.active_object; c.name = 'Temple_Col' + str(i); obs.append(c)
        for o in obs:
            o.data.materials.append(stone_mat(o.name + '_mat', (0.16, 0.14, 0.12, 1), 0.9))
    return obs

obstacles = build_obstacles()
if os.environ.get('WAVE_CAUSAL') == '1':
    _keep = [o for o in obstacles if not o.name.startswith('Statue_')]
    for o in obstacles:
        if o.name.startswith('Statue_'):
            bpy.data.objects.remove(o, do_unlink=True)
    obstacles[:] = _keep
    print('CAUSAL_MODE: statue removed')

bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -2.2))
floor = bpy.context.active_object; floor.name = 'SeaFloor'
floor.data.materials.append(stone_mat('SeaFloor_mat', (0.02, 0.03, 0.03, 1), 1.0))

# ---------- Mantaflow (Blender 4.2 nested API, object-motion inflow) ----------
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.2))
dom = bpy.context.active_object; dom.name = 'FluidDomain'
dom.scale = (12, 10, 5)
bpy.ops.object.transform_apply(scale=True)
fd = dom.modifiers.new('Mantaflow', 'FLUID')
fd.fluid_type = 'DOMAIN'
ds = fd.domain_settings
ds.domain_type = 'LIQUID'
ds.resolution_max = DOMAIN_RES
ds.time_scale = 0.5
ds.cache_type = 'MODULAR'
ds.cache_frame_start = 1
ds.cache_frame_end = FRAMES
ds.cache_directory = os.path.join(OUT, 'cache')
fc = floor.modifiers.new('Mantaflow', 'FLUID')
fc.fluid_type = 'EFFECTOR'
for o in obstacles:
    f = o.modifiers.new('Mantaflow', 'FLUID')
    f.fluid_type = 'EFFECTOR'
    if hasattr(f.effector_settings, 'surface_distance'):
        f.effector_settings.surface_distance = 0.01
# inflow: big water source at the west edge INSIDE the domain, slides +X to create a surge
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
flow = bpy.context.active_object; flow.name = 'WaveFlow'
flow.scale = (4.0, 8.6, BOX_Z)  # x 加厚：薄盒 inflow 在 12m 大 domain 零發射（verts=8 根因），4m 水塊前緣＝浪湧
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
ff = flow.modifiers.new('Mantaflow', 'FLUID')
ff.fluid_type = 'FLOW'
fs = ff.flow_settings
fs.flow_type = 'LIQUID'
if hasattr(fs, 'use_inflow'):
    fs.use_inflow = True
# animate the inflow object sliding east (fluid inherits object motion) = the wave surge
# 浪脈衝（16:26 定案）：盒必須完全在 domain 內（半出邊界＝零發射，實測根因）；速度 1 格/幀；y 漂移 0.6＝斜向；脈衝後 inflow 關（show_render 假）＝浪湧而非注水
DOMAIN_X = 12.0
CELL = DOMAIN_X / DOMAIN_RES
PULSE_END = max(6, int(FRAMES * PULSE_FRAC))
F_START_X = -4.0
F_END_X = min(F_START_X + (PULSE_END - 1) * CELL, DOMAIN_X / 2 - 2.2)
Y_DRIFT = 0.6
flow.location = (F_START_X, -Y_DRIFT, -0.1)
flow.keyframe_insert('location', frame=1)
flow.location = (F_END_X, Y_DRIFT, -0.1)
flow.keyframe_insert('location', frame=PULSE_END)
ff.show_render = True
ff.show_viewport = True
ff.keyframe_insert('show_render', frame=1)
ff.keyframe_insert('show_viewport', frame=1)
ff.show_render = False
ff.show_viewport = False
ff.keyframe_insert('show_render', frame=PULSE_END + 1)
ff.keyframe_insert('show_viewport', frame=PULSE_END + 1)
if flow.animation_data and flow.animation_data.action:
    for fcurve in flow.animation_data.action.fcurves:
        for kp in fcurve.keyframe_points:
            kp.interpolation = 'BEZIER'

# ---------- camera ----------
bpy.ops.object.camera_add(location=(-7, -9, 3.2))
cam = bpy.context.active_object; cam.name = 'Cam_Main'
cam.rotation_euler = (math.radians(72), 0, math.radians(-38))
scn.camera = cam
cam.location = (-7, -9, 3.2)
cam.keyframe_insert('location', frame=1)
if FRAMES >= 144:
    cam.location = (-5.5, -7.5, 2.6)
    cam.keyframe_insert('location', frame=FRAMES)

scn.render.engine = 'CYCLES'
scn.cycles.device = 'CPU'
scn.cycles.samples = 16 if DOMAIN_RES < 64 else 32
scn.cycles.use_denoising = True
scn.render.resolution_x = 1280
scn.render.resolution_y = 720
scn.render.image_settings.file_format = 'PNG'
scn.render.image_settings.color_depth = '16'
scn.view_settings.view_transform = 'Filmic'

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'scene.blend'))
print('SCENE_BUILT theme=' + THEME + ' frames=' + str(FRAMES) + ' res=' + str(DOMAIN_RES))
