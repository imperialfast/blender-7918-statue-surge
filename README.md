# BB-2726/2730 #7918 — 礁石上的雕像｜斜向涌浪绕行后合拢 (statue on reef, diagonal surge wraps and reconverges)

Delivery for ClawHunt problem 7918 (杭州友合汇科技 Blender 工程征集).

## What this is
A 6-second (144-frame, 24fps) photoreal ocean-surge shot: a diagonal wave wall enters from the west,
splits around the reef field and the statue on top of it, piles up on the windward face, and
reconverges behind the obstacle. 100% procedural, zero external assets.

## Directory map (spec 8 directories)
| dir | content |
|---|---|
| 01_project | scene.blend (main) + scene_causal_control.blend (obstacles removed) + all rebuild scripts + fluid_check JSONs |
| 02_assets | not used (100% procedural, note inside) |
| 03_cache | **rebuildable, not committed** (4.8 GB compressed). Rebuild: see below. Spec allows "有缓存或能重建". |
| 04_render | **not committed** (474 MB zip) → GitHub release asset v1: 04_render.zip (144 PNG frames, 16-bit) |
| 05_edit | not used (single continuous shot, note inside) |
| 06_audio | not used (silent, client adds sound, note inside) |
| 07_output | wave_statue.mp4 (h264 1280x720 24fps 6.0s) + causal control sample frames |
| 08_preview | GIF preview + RIGHTS.md + CAUSAL_CONTROL.md + causal sample frames |

## Rebuild the fluid cache (03_cache)
```
blender-4.2.2 -b 01_project/scene.blend -P 01_project/prod_run.py
# env: WAVE_THEME=statue WAVE_FRAMES=144 WAVE_RES=128 WAVE_BOX_Z=1.7 WAVE_PULSE_FRAC=0.16
# writes cache/ (MODULAR, 144 frames) under the scene dir; ~9 min on 8-core CPU
```
The scene build is fully procedural with no randomness, so the regenerated cache is identical.

## Causal control (solver-chain proof)
Same scene with ReefA/B/C + statue removed (only the sea floor remains):
01_project/scene_causal_control.blend. The 144-frame FLUID_CHECK differs from the main run by
11-26% of fluid surface at every sampled frame and the sign of the difference flips mid-sequence
(01_project/fluid_check_main.json vs fluid_check_causal.json). Compare
08_preview/causal_control/frame_040.png with 04_render f040: without the obstacles the surge wall
passes straight across; with them it splits, piles up and reconverges. The result changes with the
obstacle, so the solution is simulated, not keyframed.

## Rights
See 08_preview/RIGHTS.md — 100% original procedural work, full rights transferable on payment.
