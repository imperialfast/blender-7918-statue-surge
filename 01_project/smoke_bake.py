import bpy, os, time
OUT = os.environ['WAVE_OUT']
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, 'scene.blend'))
dom = bpy.data.objects['FluidDomain']
bpy.ops.object.select_all(action='DESELECT')
dom.select_set(True)
bpy.context.view_layer.objects.active = dom
bpy.context.view_layer.update()
t0 = time.time()
bpy.ops.fluid.bake_all()
print('BAKE_DONE', round(time.time() - t0, 1), 'sec')
last = bpy.context.scene.frame_end
for f in (1, 8, last):
    bpy.context.scene.frame_set(f)
    bpy.context.scene.render.filepath = os.path.join(OUT, 'frame_%03d.png' % f)
    bpy.ops.render.render(write_still=True)
    print('RENDERED', f, round(time.time() - t0, 1), 'sec total')
print('SMOKE_COMPLETE')
