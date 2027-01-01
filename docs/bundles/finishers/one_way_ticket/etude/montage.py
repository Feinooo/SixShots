# -*- coding: utf-8 -*-
"""
Planches et film (aucun outil extérieur) : blender.exe -b --factory-startup -P montage.py -- planche <sortie.jpg> <colonnes> <image.png> ...
                                            blender.exe -b --factory-startup -P montage.py -- film <sortie.mp4> <images par seconde> <image.png> ...
"""
import bpy
import os
import sys
import numpy as np

a = sys.argv[sys.argv.index("--") + 1:]
if a[0] == "planche":
    col, L = int(a[2]), []
    for p in a[3:]:
        i = bpy.data.images.load(os.path.abspath(p))
        w, h = i.size
        q = np.empty(w * h * 4, np.float32)
        i.pixels.foreach_get(q)
        L.append(q.reshape(h, w, 4)[::-1])
        bpy.data.images.remove(i)
    h, w = max(q.shape[0] for q in L), max(q.shape[1] for q in L)
    n = (len(L) + col - 1) // col
    g = 6
    S = np.ones((n * h + (n + 1) * g, col * w + (col + 1) * g, 4), np.float32)
    S[..., :3] = .10
    for k, q in enumerate(L):
        y, x = g + (k // col) * (h + g), g + (k % col) * (w + g)
        S[y:y + q.shape[0], x:x + q.shape[1]] = q
    o = bpy.data.images.new("p", S.shape[1], S.shape[0])
    o.pixels.foreach_set(S[::-1].ravel())
    r = bpy.context.scene.render.image_settings
    r.file_format, r.quality = "JPEG", 90
    bpy.context.scene.view_settings.view_transform = "Standard"
    o.filepath_raw, o.file_format = os.path.abspath(a[1]), "JPEG"
    o.save(quality=90)
    print("PLANCHE", S.shape)
else:
    SC = bpy.context.scene
    SC.sequence_editor_create()
    im = a[3:]
    i = bpy.data.images.load(os.path.abspath(im[0]))
    SC.render.resolution_x, SC.render.resolution_y = i.size
    SC.render.resolution_percentage = 100
    strips = getattr(SC.sequence_editor, "strips", None) or SC.sequence_editor.sequences
    st = strips.new_image("film", os.path.abspath(im[0]), 1, 1)
    for p in im[1:]:
        st.elements.append(os.path.basename(p))
    st.frame_final_duration = len(im)
    SC.frame_start, SC.frame_end = 1, len(im)
    SC.render.fps = int(a[2])
    SC.view_settings.view_transform = "Standard"
    s = SC.render.image_settings
    if hasattr(s, "media_type"):
        s.media_type = "VIDEO"
    s.file_format = "FFMPEG"
    SC.render.ffmpeg.format, SC.render.ffmpeg.codec = "MPEG4", "H264"
    SC.render.ffmpeg.constant_rate_factor = "HIGH"
    SC.render.filepath = os.path.abspath(a[1])
    bpy.ops.render.render(animation=True)
    print("FILM", len(im))
