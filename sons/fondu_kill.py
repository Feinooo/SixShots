import bpy, sys
args = sys.argv[sys.argv.index("--") + 1:]
source, sortie = args[0], args[1]
DEBUT = float(args[2]) if len(args) > 2 else 0.0
FIN = float(args[3]) if len(args) > 3 else -1.0
FONDU = float(args[4]) if len(args) > 4 else 0.0
GAIN = float(args[5]) if len(args) > 5 else 1.0
scene = bpy.context.scene
scene.render.fps = 100
scene.render.fps_base = 1
seqs = scene.sequence_editor_create()
coll = seqs.strips if hasattr(seqs, "strips") else seqs.sequences
strip = coll.new_sound("son", source, 1, 1)
print("DUREE_TOTALE", strip.frame_duration / 100)
strip.frame_offset_start = int(DEBUT * 100)
if FIN > 0:
    strip.frame_offset_end = max(0, strip.frame_duration - int(FIN * 100))
debut, fin = strip.frame_final_start, strip.frame_final_end
strip.volume = GAIN
if FONDU > 0:
    strip.volume = GAIN
    strip.keyframe_insert("volume", frame=fin - int(FONDU * 100))
    strip.volume = 0.0
    strip.keyframe_insert("volume", frame=fin)
scene.frame_start, scene.frame_end = debut, fin
bpy.ops.sound.mixdown(filepath=sortie, container="WAV", codec="PCM", format="S16", mixrate=44100, split_channels=False)
print("OK", (fin - debut) / 100)

