# Causal control (solver-chain proof)

Same scene, same inflow motion, same resolution - the reef field (ReefA/B/C) AND the statue are REMOVED (only the sea floor remains).
Compare causal_control/frame_040.png with 04_render/f040.png: without the obstacles the surge wall passes straight across the domain; with them, the front splits around the reef+statue, piles up on the windward face and reconverges behind.
Solver data: the 144-frame FLUID_CHECK of the main run vs the causal run differ by 11-26% of fluid surface at every sampled frame and the sign of the difference flips mid-sequence (01_project/fluid_check_main.json vs fluid_check_causal.json) - the result changes with the obstacle, it is not keyframed.
Rebuild: blender -b scene_causal_control.blend then prod_run_causal.py (env WAVE_CAUSAL=1 WAVE_THEME=statue WAVE_FRAMES=144 WAVE_RES=128 WAVE_BOX_Z=1.7 WAVE_PULSE_FRAC=0.16).
