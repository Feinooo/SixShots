# -*- coding: utf-8 -*-
"""Assemble des images en film (30 images par seconde), à vitesse réelle puis trois fois plus lentement.
    (dans serie.py)  film.py <sortie.mp4> <début du nom des images>"""
import bpy
import glob
import sys

SORTIE, DEBUT = sys.argv[sys.argv.index("--") + 1:][:2]
I = sorted(glob.glob(DEBUT + "*.png"))
S = bpy.data.scenes.new("film")
im = bpy.data.images.load(I[0])
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = im.size[0], im.size[1], 100
S.render.fps = 30
S.view_settings.view_transform = "Standard"
E = S.sequence_editor_create()
bandes = E.strips if hasattr(E, "strips") else E.sequences
t = 1
for lent in (1, 3):
    for f in I:
        b = bandes.new_image(name="i", filepath=f, channel=1, frame_start=t)
        b.frame_final_duration = lent
        t += lent
S.frame_start, S.frame_end = 1, t - 1
r = S.render
if hasattr(r.image_settings, "media_type"):
    r.image_settings.media_type = "VIDEO"
r.image_settings.file_format = "FFMPEG"
r.ffmpeg.format, r.ffmpeg.codec, r.ffmpeg.constant_rate_factor = "MPEG4", "H264", "HIGH"
r.filepath = SORTIE
bpy.ops.render.render(animation=True, scene=S.name)
print("FILM", SORTIE, len(I), "images")
