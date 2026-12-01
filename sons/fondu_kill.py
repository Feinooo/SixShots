import bpy, sys
args = sys.argv[sys.argv.index("--") + 1:]
source, sortie = args[0], args[1]
DEBUT, FIN, FONDU = 0.4, 1.8, 0.65   # on garde 0.4 s -> 1.8 s du son d'origine, atténuation sur les 0.65 s de fin
scene = bpy.context.scene
scene.render.fps = 100
scene.render.fps_base = 1
seqs = scene.sequence_editor_create()
coll = seqs.strips if hasattr(seqs, "strips") else seqs.sequences
strip = coll.new_sound("kill", source, 1, 1)
fps = 100
strip.frame_offset_start = int(DEBUT * fps)
strip.frame_offset_end = max(0, strip.frame_duration - int(FIN * fps))
debut = strip.frame_final_start
fin = strip.frame_final_end
print("GARDE", (fin - debut) / fps, "s")
strip.volume = 1.0
strip.keyframe_insert("volume", frame=fin - int(FONDU * fps))
strip.volume = 0.0
strip.keyframe_insert("volume", frame=fin)
scene.frame_start = debut
scene.frame_end = fin
bpy.ops.sound.mixdown(filepath=sortie, container="WAV", codec="PCM", format="S16", mixrate=44100, split_channels=False)
print("OK")
