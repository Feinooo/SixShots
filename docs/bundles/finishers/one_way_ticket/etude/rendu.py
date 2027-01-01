# -*- coding: utf-8 -*-
"""
Ce que les images d'étude ont en commun : matières, décor et éblouissement, calés sur les captures du jeu du 2026-12-31.
  - le néon de Roblox : sa couleur multipliée par 3 (en lumière), puis un halo autour (mesuré : 200, 90, 20 rend 250, 150, 35, et le halo
    rougit le décor sur une trentaine de points). La première version des images n'avait ni l'un ni l'autre : elles étaient trop flatteuses.
  - les faces arrière sont invisibles, comme dans le jeu ;
  - deux décors : « clair » (sol presque blanc, murs bleu pâle) et « bleu » (murs bleu vif), plus « nuit ».
"""
import bpy
import math
import os
import numpy as np
from mathutils import Matrix, Vector

NEON = 3.0
DECORS = {  # sol, murs, ciel, ambiance, soleil
    "clair": ((.80, .86, .97), (.52, .65, .89), (.05, .87, .91), .62, 1.55),
    "bleu": ((.80, .86, .97), (.10, .42, .88), (.05, .87, .91), .62, 1.55),
    "nuit": ((.30, .31, .36), (.20, .22, .30), (.02, .03, .07), .05, .25),
}


def lin(c):
    return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]


def materiau(c, alpha=1.0, neon=False, sommet=False, image=None, lueur=0.0, dos=False, eclaire=1.0, opaque=False, mat=.65, metal=0.0):
    """sommet : couleur de sommet ; image : couleur et opacité d'une image ; eclaire : part de la lumière du lieu (particules)"""
    m = bpy.data.materials.new("m")
    m.use_nodes = True
    t = m.node_tree
    N, L = t.nodes, t.links
    b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    out = next(n for n in N if n.type == "OUTPUT_MATERIAL")
    col = lin(c)
    src, a = None, None

    def fois(prise):
        x = N.new("ShaderNodeVectorMath")
        x.operation = "MULTIPLY"
        L.new(prise, x.inputs[0])
        x.inputs[1].default_value = col
        return x.outputs[0]
    if sommet:
        v = N.new("ShaderNodeVertexColor")
        v.layer_name = "Couleur"
        src = fois(v.outputs[0])
    if image:
        im = N.new("ShaderNodeTexImage")
        im.image = image
        src = fois(im.outputs[0])
    if image and not opaque:
        y = N.new("ShaderNodeMath")
        y.operation = "MULTIPLY"
        L.new(im.outputs[1], y.inputs[0])
        y.inputs[1].default_value = alpha
        a = y.outputs[0]
    if neon:
        e = N.new("ShaderNodeEmission")
        e.inputs[1].default_value = NEON if not image else eclaire
        if src:
            L.new(src, e.inputs[0])
        else:
            e.inputs[0].default_value = (*col, 1)
        sh = e.outputs[0]
    else:
        if src:
            L.new(src, b.inputs["Base Color"])
        else:
            b.inputs["Base Color"].default_value = (*col, 1)
        b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = mat, metal
        b.inputs["Emission Color"].default_value = (*col, 1)
        b.inputs["Emission Strength"].default_value = lueur
        sh = b.outputs[0]
    if alpha < .999 or a:
        tr, mx = N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeMixShader")
        if a and dos:
            L.new(a, mx.inputs[0])
        else:
            g, k = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeMath")
            k.operation = "MULTIPLY"
            s = N.new("ShaderNodeMath")
            s.operation = "SUBTRACT"
            s.inputs[0].default_value = 1
            L.new(g.outputs["Backfacing"], s.inputs[1])
            L.new(s.outputs[0], k.inputs[0])
            if a:
                L.new(a, k.inputs[1])
            else:
                k.inputs[1].default_value = alpha
            L.new(k.outputs[0], mx.inputs[0])
        L.new(tr.outputs[0], mx.inputs[1])
        L.new(sh, mx.inputs[2])
        L.new(mx.outputs[0], out.inputs[0])
        m.surface_render_method = "BLENDED"
        m.use_transparency_overlap = True
    else:
        L.new(sh, out.inputs[0])
        m.use_backface_culling = not dos
    return m


def quadrille(c, pas=4.0):
    """le sol et les murs du jeu : une couleur, des lignes fines"""
    m = bpy.data.materials.new("decor")
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in N if x.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = .9
    br = N.new("ShaderNodeTexBrick")
    br.offset, br.squash = 0, 1
    br.inputs["Scale"].default_value = 1
    br.inputs["Brick Width"].default_value, br.inputs["Row Height"].default_value = pas, pas
    br.inputs["Mortar Size"].default_value = .03
    br.inputs["Color1"].default_value = br.inputs["Color2"].default_value = (*lin(c), 1)
    br.inputs["Mortar"].default_value = (*lin((c[0] * .72, c[1] * .80, min(1, c[2] * .97))), 1)
    g, x, y, k = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeCombineXYZ"), N.new("ShaderNodeMath")
    L.new(g.outputs["Position"], x.inputs[0])
    k.operation = "ADD"                              # (murs : la hauteur ; sol : la profondeur)
    L.new(x.outputs[1], k.inputs[0])
    L.new(x.outputs[2], k.inputs[1])
    L.new(x.outputs[0], y.inputs[0])
    L.new(k.outputs[0], y.inputs[1])
    L.new(y.outputs[0], br.inputs["Vector"])
    L.new(br.outputs[0], b.inputs["Base Color"])
    return m


def lieu(SC, decor):
    """ciel et soleil ; renvoie les matières du sol et des murs"""
    sol, mur, ciel, amb, sol_e = DECORS[decor]
    w = bpy.data.worlds.new("W")
    w.use_nodes = True
    N, L = w.node_tree.nodes, w.node_tree.links
    bg = next(x for x in N if x.type == "BACKGROUND")
    bg.inputs[0].default_value, bg.inputs[1].default_value = (.80, .86, 1.0, 1), amb
    b2 = N.new("ShaderNodeBackground")               # le ciel qu'on voit n'est pas la lumière qu'on reçoit
    b2.inputs[0].default_value = (*lin(ciel), 1)
    lp, mx = N.new("ShaderNodeLightPath"), N.new("ShaderNodeMixShader")
    out = next(x for x in N if x.type == "OUTPUT_WORLD")
    L.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
    L.new(bg.outputs[0], mx.inputs[1])
    L.new(b2.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs[0])
    SC.world = w
    s = bpy.data.lights.new("soleil", "SUN")
    s.energy, s.angle = sol_e, .02
    so = bpy.data.objects.new("soleil", s)
    so.rotation_euler = (math.radians(42), math.radians(-14), math.radians(-28))
    SC.collection.objects.link(so)
    return quadrille(sol), quadrille(mur)


def flou(im, s):
    """un flou gaussien, par la transformée de Fourier"""
    h, w = im.shape[:2]
    p = int(3 * s) + 1
    q = np.pad(im, ((p, p), (p, p), (0, 0)))
    fy, fx = np.fft.fftfreq(q.shape[0])[:, None], np.fft.rfftfreq(q.shape[1])[None]
    g = np.exp(-2 * (math.pi * s) ** 2 * (fx ** 2 + fy ** 2))[..., None]
    return np.fft.irfft2(np.fft.rfft2(q, axes=(0, 1)) * g, s=q.shape[:2], axes=(0, 1))[p:p + h, p:p + w]


POLICE = {"0": "111101101101111", "1": "010110010010111", "2": "111001111100111", "3": "111001111001111", "4": "101101111001001", "5": "111100111001111",
          "6": "111100111101111", "7": "111001010010010", "8": "111101111101111", "9": "111101111001111", ",": "000000000010100", "s": "000011110011110", " ": "0" * 15}


def finir(SC, chemin, texte="", largeur_ecran=None):
    """rend, ajoute le halo du néon, écrit le PNG et l'heure en haut à gauche"""
    exr = chemin[:-4] + ".exr"
    SC.render.image_settings.file_format = "OPEN_EXR"
    SC.render.filepath = exr
    bpy.ops.render.render(write_still=True)
    i = bpy.data.images.load(exr)
    w, h = i.size
    a = np.empty(w * h * 4, np.float32)
    i.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)[::-1, :, :3].astype(np.float64)
    bpy.data.images.remove(i)
    os.remove(exr)
    e = largeur_ecran or w
    fort = np.clip((a.max(-1, keepdims=True) - 1.0) / .35, 0, 1)
    vif = np.minimum(a, 3) * fort
    a = np.minimum(a, 1) + .62 * flou(vif, .0050 * e) + .16 * flou(vif, .016 * e)
    a = np.clip(a, 0, 1)
    a = np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)
    if texte:
        k = max(2, h // 130)
        W = k * (4 * len(texte) + 1)
        a[:k * 7, :W] *= .35
        for n, t in enumerate(texte):
            for j, b in enumerate(POLICE.get(t, "0" * 15)):
                if b == "1":
                    y, x = k * (1 + j // 3), k * (1 + 4 * n + j % 3)
                    a[y:y + k, x:x + k] = 1
    o = bpy.data.images.new("f", w, h)
    p = np.ones((h, w, 4), np.float32)
    p[..., :3] = a[::-1]
    o.pixels.foreach_set(p.ravel())
    o.filepath_raw, o.file_format = chemin, "PNG"
    o.save()
    bpy.data.images.remove(o)
