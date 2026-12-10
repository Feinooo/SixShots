# RENDUS de contrôle de la map SNOWGLOBE (Eevee, plein jour proche du jeu) — appelé par map_snowglobe.py :
#   blender -b --factory-startup -P map_snowglobe.py -- <dossier> --rendus [--vue=oeil_3 ...]
# rendus/plan.png   : vue de dessus orthographique, collisions entourées (bleu foncé = pleine hauteur, bleu clair =
#                     à hauteur de poitrine), points d'apparition en vert, barils en rouge
# rendus/aerien.png : vue 3/4 haute
# rendus/oeil_1..6  : vues à hauteur d'yeux (caméra à 4,5 au-dessus du sol, champ vertical 70°)
import math, os, struct, zlib
import bpy
import numpy as np
from mathutils import Vector

VUES = {
    # nom : (position caméra (x, y, z), point visé)
    "aerien": ((150.0, -178.0, 142.0), (0.0, 4.0, 0.0)),
    "oeil_1": ((9.0, -32.0, 4.5), (-2.0, 0.0, 10.0)),        # la place : le grand sapin, cadeaux, patinoire, marché
    "oeil_2": ((-43.0, 47.5, 4.5), (-27.0, 56.5, 7.0)),      # rue nord : le Père Noël sur son traîneau, l'atelier derrière
    "oeil_3": ((-29.0, 67.0, 4.5), (-56.0, 53.0, 7.0)),      # la maison en pain d'épices + bonhomme de neige
    "oeil_4": ((50.0, -38.0, 4.5), (92.0, 6.0, 7.0)),        # l'est : tours de cadeaux, chalet, terrasse de luge
    "oeil_5": ((31.0, 72.0, 4.5), (-6.0, 80.0, 5.0)),        # dans l'atelier du Père Noël
    "oeil_6": ((6.0, 28.0, 4.5), (38.0, 12.0, 9.0)),         # les échoppes du marché (rangée est) + guirlandes
}


def ecrire_png(chemin, img):
    a = (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)
    h, w = a.shape[:2]
    brut = b"".join(b"\x00" + a[r].tobytes() for r in range(h))
    def bloc(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    with open(chemin, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                + bloc(b"IDAT", zlib.compress(brut, 6)) + bloc(b"IEND", b""))


def _essayer(obj, attr, val):
    try:
        setattr(obj, attr, val)
    except Exception:
        pass


def preparer(sc):
    r = sc.render
    try:
        r.engine = "BLENDER_EEVEE"
    except TypeError:
        r.engine = "BLENDER_EEVEE_NEXT"
    ee = sc.eevee
    _essayer(ee, "taa_render_samples", 48)
    _essayer(ee, "use_shadows", True)
    _essayer(ee, "shadow_ray_count", 2)
    _essayer(ee, "shadow_step_count", 8)
    _essayer(ee, "use_gtao", True)
    _essayer(ee, "gtao_distance", 3.0)
    _essayer(ee, "use_raytracing", False)
    _essayer(ee, "fast_gi_distance", 6.0)
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.film_transparent = False
    sc.view_settings.view_transform = "Standard"
    _essayer(sc.view_settings, "look", "None")
    sc.view_settings.exposure = -0.1
    sc.view_settings.gamma = 1.0
    # ciel : dégradé bleu (horizon pâle -> zénith bleu franc), éclaire aussi la scène (ombres bleutées)
    w = bpy.data.worlds.get("Snowglobe_ciel") or bpy.data.worlds.new("Snowglobe_ciel")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    bg = nt.nodes.new("ShaderNodeBackground")
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0
    cr.elements[0].color = (0.62, 0.74, 0.92, 1)
    cr.elements[1].position = 0.55
    cr.elements[1].color = (0.20, 0.42, 0.86, 1)
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.85
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    # soleil : haut dans le ciel, venant du sud-sud-ouest (ombres vers le nord-nord-est)
    sun = bpy.data.objects.get("Snowglobe_soleil")
    if sun is None:
        ld = bpy.data.lights.new("Snowglobe_soleil", "SUN")
        sun = bpy.data.objects.new("Snowglobe_soleil", ld)
        sc.collection.objects.link(sun)
    sun.data.energy = 2.6
    sun.data.color = (1.0, 0.975, 0.93)
    _essayer(sun.data, "angle", math.radians(1.5))
    elev, azim = math.radians(54), math.radians(200)      # azimut : direction d'où vient la lumière (0 = +x)
    d = Vector((math.cos(elev) * math.cos(azim), math.cos(elev) * math.sin(azim), math.sin(elev)))
    sun.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()


def camera(sc, nom, pos, vise, angle_v=70.0, ortho=None, res=(1600, 900)):
    cam = bpy.data.objects.get(nom)
    if cam is None:
        cam = bpy.data.objects.new(nom, bpy.data.cameras.new(nom))
        sc.collection.objects.link(cam)
    cam.location = pos
    cam.rotation_euler = (Vector(vise) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    cd = cam.data
    cd.clip_start = 0.3
    cd.clip_end = 2000
    if ortho:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho
    else:
        cd.type = "PERSP"
        cd.sensor_fit = "VERTICAL"
        cd.angle_y = math.radians(angle_v)
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    return cam


def rendre_vers(sc, chemin):
    sc.render.filepath = chemin
    bpy.ops.render.render(write_still=True)
    print("rendu :", chemin)


def lire_png_blender(chemin):
    im = bpy.data.images.load(chemin, check_existing=False)
    w, h = im.size
    px = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1, :, :3]
    bpy.data.images.remove(im)
    return px


def plan(sc, cols, sp, ba, D, dossier):
    S = 2 * (D + 12)
    N = 1600
    cam = camera(sc, "Snowglobe_cam_plan", (0, 0, 300), (0, 0, 0), ortho=S, res=(N, N))
    cam.rotation_euler = (0, 0, 0)
    tmp = os.path.join(dossier, "_plan_brut.png")
    rendre_vers(sc, tmp)
    img = lire_png_blender(tmp)
    os.remove(tmp)
    yy, xx = np.mgrid[0:N, 0:N]
    X = (xx + 0.5) / N * S - S / 2
    Y = S / 2 - (yy + 0.5) / N * S
    px = S / N
    def contour(masque, coul, ep=1):
        m = masque
        bord = m & ~(np.roll(m, ep, 0) & np.roll(m, -ep, 0) & np.roll(m, ep, 1) & np.roll(m, -ep, 1))
        img[bord] = coul
    plein, bas = (0.05, 0.12, 0.55), (0.10, 0.75, 0.95)
    import math as _m
    for c in cols:
        t = c["t"]
        if t in ("box", "rampe"):
            a0, a1, b0, b1, z0, z1 = c["b"]
            if z1 <= 0.01 or z0 > 20:
                continue
            m = (X >= a0) & (X <= a1) & (Y >= b0) & (Y <= b1)
            haut = z1
        elif t == "obox":
            (cx, cy, cz), (sx, sy, sz) = c["c"], c["s"]
            a = _m.radians(c["yaw"])
            lx = (X - cx) * _m.cos(a) + (Y - cy) * _m.sin(a)
            ly = -(X - cx) * _m.sin(a) + (Y - cy) * _m.cos(a)
            m = (np.abs(lx) <= sx / 2) & (np.abs(ly) <= sy / 2)
            haut, z0 = cz + sz / 2, cz - sz / 2
        elif t == "cyl":
            (cx, cy), (z0, haut), r = c["c"], c["z"], c["r"]
            m = (X - cx) ** 2 + (Y - cy) ** 2 <= r * r
        else:
            (cx, cy, cz), r = c["c"], c["r"]
            m = (X - cx) ** 2 + (Y - cy) ** 2 <= r * r
            haut, z0 = cz + r, cz - r
        if z0 > 6:
            continue
        contour(m, plein if haut > 4.6 else bas, 2)
    for (x, y, z) in sp:
        d2 = (X - x) ** 2 + (Y - y) ** 2
        img[d2 <= (3.0) ** 2] = (0.0, 0.35, 0.0)
        img[d2 <= (2.3) ** 2] = (0.15, 0.9, 0.25)
    for (x, y) in ba:
        d2 = (X - x) ** 2 + (Y - y) ** 2
        img[d2 <= (2.6) ** 2] = (0.35, 0.0, 0.0)
        img[d2 <= (2.0) ** 2] = (0.95, 0.15, 0.12)
    ecrire_png(os.path.join(dossier, "plan.png"), img)
    print("rendu : plan.png")


def rendre(sc, col, pieces, cols, dossier, vues, sp_ba, D):
    os.makedirs(dossier, exist_ok=True)
    preparer(sc)
    noms = [v.split("=", 1)[1] for v in vues] if vues else ["plan"] + list(VUES)
    sp, ba = sp_ba
    for nom in noms:
        if nom == "plan":
            plan(sc, cols, sp, ba, D, dossier)
            continue
        pos, vise = VUES[nom]
        if nom == "aerien":
            camera(sc, "Snowglobe_cam", pos, vise, angle_v=38.0, res=(1800, 1100))
        else:
            camera(sc, "Snowglobe_cam", pos, vise, angle_v=70.0, res=(1600, 900))
        rendre_vers(sc, os.path.join(dossier, nom + ".png"))
