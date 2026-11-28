# Blocky "What if" video kit
- scene_lie_dollar.py : Blender (pip bpy) scene: town, cafe, bench, 3 actors + 3 pedestrians, IK arms/legs, faces (blink/smile/talk/brows), props (phone/cup), per-frame posing via frame_change handler. 24 fps, 30 s.
  Render: python3 -c "import sys; sys.argv=['x','--','OUTDIR','START','END']; exec(open('scene_lie_dollar.py').read())"
  Specific frames: pass 'f1,f2,...' as START and 0 as END.
- overlay_lie_dollar.py SRC DST : adds title, balance counter, clock, -$1 pops, captions, phone UI, end card (Pillow, 1080x1920).
- Encode: ffmpeg -framerate 24 -i DST/o_%04d.png -c:v libx264 -crf 18 -pix_fmt yuv420p out.mp4
Known gotchas: head rotation +x = look DOWN; props attach via attach(); keep phone/cup offsets toward camera.
