import bpy, os, time, sys
OUT = os.environ['WAVE_OUT']
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, 'scene.blend'))
scn = bpy.context.scene
scn.render.image_settings.file_format = 'PNG'
os.makedirs(os.path.join(OUT, 'frames'), exist_ok=True)
t0 = time.time()
for f in range(scn.frame_start, scn.frame_end + 1):
    if f % 20 == 1 or f == scn.frame_end:
        print('RENDER_FRAME', f, round(time.time() - t0, 1), flush=True)
    scn.frame_set(f)
    scn.render.filepath = os.path.join(OUT, 'frames', 'f%03d.png' % f)
    bpy.ops.render.render(write_still=True)
print('RENDER_ALL_DONE', round(time.time() - t0, 1), 'sec total', flush=True)
