import bpy, os, time, json
OUT = os.environ['WAVE_OUT']
B = os.path.dirname(os.path.abspath(__file__))
t0 = time.time()
exec(open(os.path.join(B, 'build_scene_causal.py')).read())
dom = bpy.data.objects['FluidDomain']
bpy.context.view_layer.objects.active = dom
dom.select_set(True)
bpy.ops.fluid.bake_all()
print('BAKE_DONE', round(time.time() - t0, 1), 'sec')
res = {}
for f in (1, 10, 20, 40, 60, 80, 100, 120, 144):
    bpy.context.scene.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = dom.evaluated_get(dg); me = ev.to_mesh()
    n = len(me.vertices)
    import mathutils
    if n > 8:
        bb = [ev.matrix_world @ mathutils.Vector(c) for c in ev.bound_box]
        res[f] = {'verts': n, 'x': [round(min(v.x for v in bb), 2), round(max(v.x for v in bb), 2)], 'z': [round(min(v.z for v in bb), 2), round(max(v.z for v in bb), 2)]}
    else:
        res[f] = {'verts': 0}
    ev.to_mesh_clear()
print('FLUID_CHECK', json.dumps(res))
json.dump(res, open(os.path.join(OUT, 'fluid_check.json'), 'w'))
for f in (1, 40, 80, 144):
    bpy.context.scene.frame_set(f)
    bpy.context.scene.render.filepath = os.path.join(OUT, 'frame_%03d.png' % f)
    bpy.ops.render.render(write_still=True)
    print('RENDERED', f, round(time.time() - t0, 1), 'sec total')
print('CAUSAL_COMPLETE')
