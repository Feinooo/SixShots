"""BLACKTHORN : le couteau avec sa VRAIE peinture (textures du modèle) dans la vue du jeu, sans Blender : triangles du FBX tracés par la LuaJIT, même ciel et même contour noir que le banc du Sheriff
(../sheriff/banc/rendu.py). Pour les planches et les films.
  bash py.sh rendu.py <dossier de sortie> <scène de simuler.py> [t=0.1,0.2,... | de=0 a=1 pas=.05] [haut=540] [cadre=x0,y0,x1,y1] [cols=6] [fond=clair|ombre|sombre] [couleur=Base]"""
import math, os, sys; sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); BANC = os.path.join(ICI, "..", "sheriff", "banc"); sys.path[:0] = [ICI]; sys.path.append(BANC)
import numpy as np
import simuler as S
RACINE = os.path.abspath(os.path.join(ICI, *[".."] * 5)); MOD = os.path.join(RACINE, "blender", "skins_v3", "blackthorn", "couteau")
import importlib.util
def module(nom, f): s = importlib.util.spec_from_file_location(nom, f); m = importlib.util.module_from_spec(s); sys.modules[nom] = m; s.loader.exec_module(m); return m
R = module("rendu_sheriff", os.path.join(BANC, "rendu.py")); A = R.A
D = np.load(os.path.join(MOD, "_cache", "mailles.npz")); NOMS = sorted({k[:-4] for k in D.files if k.endswith("_pos")})
POS, NOR, UV = (np.concatenate([D[n + q] for n in NOMS]).astype(float) for q in ("_pos", "_nor", "_uv")); QUI = np.concatenate([np.full(len(D[n + "_pos"]), i) for i, n in enumerate(NOMS)]); NB = len(POS)
def carte(nom, couleur): f = os.path.join(MOD, "couleurs", "Blackthorn_%s_%s.png" % (couleur, nom)); return A.lire(f if couleur != "Base" and os.path.exists(f) else os.path.join(MOD, "Blackthorn_%s.png" % nom))
CARTES = {}
B_POS, B_NOR = R.boite()
def bras_jeu():
    """le bras du simulateur : un bloc de 0,96 x 0,93 stud qui part de z = -0,5"""
    lx, ly = .96 * .6, .93 * .6; P = B_POS.copy(); P[..., 0] *= .96 / lx; P[..., 1] *= .93 / ly; P[..., 2] = P[..., 2] * 1.6 - .5; return P
BP = bras_jeu(); SS = 2
def image(im, h=540, lum="clair", couleur="Base", fov=80., aspect=16 / 9, braise=0., etincelles=()):
    w = int(round(h * aspect)); H, L = h * SS, w * SS; f = H / 2 / math.tan(math.radians(fov / 2)); P, N = np.empty((NB + len(BP), 3, 3)), np.empty((NB + len(BP), 3, 3))
    for i, n in enumerate(NOMS): k = np.nonzero(QUI == i)[0]; M = S.place(im, n); P[k] = POS[k] @ M[:3, :3].T + M[:3, 3]; N[k] = NOR[k] @ M[:3, :3].T * np.sign(np.linalg.det(M[:3, :3]))
    M = im["brasD"]; P[NB:] = BP @ M[:3, :3].T + M[:3, 3]; N[NB:] = B_NOR @ M[:3, :3].T
    if np.linalg.det(S.place(im, NOMS[0])[:3, :3]) < 0: P[:NB] = P[:NB, ::-1]; N[:NB] = N[:NB, ::-1]; uv_ = UV[:, ::-1]
    else: uv_ = UV
    z = np.maximum(-P[..., 2], 1e-3); E = np.ascontiguousarray(np.stack([L / 2 + P[..., 0] / z * f, H / 2 - P[..., 1] / z * f, np.where(-P[..., 2] > .12, 1 / z, -1)], -1), np.float64)
    Z, I, B = np.zeros((H, L), np.float32), np.full((H, L), -1, np.int32), np.zeros((H, L, 2), np.float32)
    R.traceur()("TRACER(%d, %d, %d, %d, %d, %d, %d)" % (E.ctypes.data, Z.ctypes.data, I.ctypes.data, B.ctypes.data, len(E), L, H))
    F = R.fond((0, 0, 1920, 1080), lum, 1)[np.minimum((np.arange(h) * 1080 / h).astype(int), 1079)][:, np.minimum((np.arange(w) * 1920 / w).astype(int), 1919)]
    k = I >= 0
    if not k.any(): return F
    t = I[k]; b = B[k]; b = np.stack([1 - b.sum(1), b[:, 0], b[:, 1]], 1)[..., None]; pos = (P[t] * b).sum(1); n = (N[t] * b).sum(1); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    C, Me, Ru = np.tile(A.lin(np.array((.80, .60, .47), np.float32)), (len(t), 1)).astype(np.float32), np.zeros(len(t), np.float32), np.full(len(t), .8, np.float32); a = t < NB; Br = np.zeros(len(t), np.float32)
    if a.any():
        if couleur not in CARTES: CARTES[couleur] = {q: carte(q, couleur) for q in ("Couleur", "Metal", "Rugosite")} | {"Braise": carte("Emissif_Gris", "Base")}
        T = CARTES[couleur]; uv = (uv_[t[a]] * b[a]).sum(1); r = T["Couleur"].shape[0]
        def lit(q):                                            # moyenne de 4 textels voisins (l'image est plus petite que la texture)
            s = 0
            for dx, dy in ((-.8, -.8), (.8, -.8), (-.8, .8), (.8, .8)): s = s + q[np.clip(((1 - uv[:, 1]) * r + dy).astype(int), 0, r - 1), np.clip((uv[:, 0] * r + dx).astype(int), 0, r - 1)]
            return s / 4
        C[a] = A.lin(lit(T["Couleur"])[..., :3].astype(np.float32)); Me[a] = lit(T["Metal"])[..., 0]; Ru[a] = np.clip(lit(T["Rugosite"])[..., 0], .32, 1)
        if braise: lame = QUI[t[a]] == NOMS.index("Teinte_Lame"); C[a] *= np.where(lame, 1 - .75 * braise / 1.6, 1)[:, None].astype(np.float32); Br[a] = lit(T["Braise"])[..., 0] * lame * braise
    if lum not in R.CIELS: R.CIELS[lum] = R.ciel(lum)
    A._c.clear(); A._c.update(R.CIELS[lum]); vers = lambda v: np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1); W = -pos / np.linalg.norm(pos, axis=1, keepdims=True)
    li = A.eclairer(C, Me, Ru, vers(n).astype(np.float32), vers(W).astype(np.float32), None) * (1.0 if lum == "clair" else 1.15) + Br[:, None] * A.lin(np.array((1., .376, .11), np.float32)); col = A.srgb(np.clip(li, 0, 1))
    prof = np.where(Z > 0, 1 / np.maximum(Z, 1e-6), 1e3).astype(np.float32); s = np.zeros_like(prof)
    for r_ in (3, 7):
        for q in range(8): dx, dy = int(round(r_ * H / 2160 * 2 * math.cos(q * math.pi / 4))), int(round(r_ * H / 2160 * 2 * math.sin(q * math.pi / 4))); d = prof - np.roll(prof, (dy, dx), (0, 1)); s += np.clip(d - .01, 0, .2) / .2 * (d < .6)
    col = col * (1 - .5 * np.clip(s[k] / 8, 0, 1))[:, None]; rgb = np.zeros((H, L, 3), np.float32); rgb[k] = col; al = R.moyenne(k.astype(np.float32)[..., None])[..., 0]; ma = np.zeros((H, L), np.float32); ma[k] = a; ma = R.moyenne(ma[..., None])[..., 0]
    F = F * (1 - np.clip(R.dilater((ma > .3).astype(np.float32), 1) - ma, 0, 1)[..., None]); F = F * (1 - al[..., None]) + R.moyenne(rgb)
    c, d = h // 2, w // 2; F[c, d - 4:d + 5] = F[c - 4:c + 5, d] = (.95, .1, .1); return F
if __name__ == "__main__":
    opt = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); dos, *noms = [a for a in sys.argv[1:] if "=" not in a]; mod = S.Module(); Sc = S.scenes(mod); h = int(opt.get("haut", 540)); cad = [float(x) for x in opt.get("cadre", "0,0,1,1").split(",")]
    for nom in noms:
        duree, _, ev = Sc[nom]; ims = S.jouer(mod, ev, duree)[0]; ts = [float(x) for x in opt["t"].split(",")] if "t" in opt else np.arange(float(opt.get("de", 0)), float(opt.get("a", duree)) + 1e-6, float(opt.get("pas", .05))); out = []
        for t in ts: im = ims[min(len(ims) - 1, int(round(t * 60)))]; q = image(im, h, opt.get("fond", "clair"), opt.get("couleur", "Base")); q = q[int(cad[1] * h):int(cad[3] * h), int(cad[0] * q.shape[1]):int(cad[2] * q.shape[1])].copy(); R.ecrit(q, 6, 6, "%.2f" % im["t"], (0, 0, 0)); out.append(q)
        A.ecrire(os.path.join(dos, "couteau_%s%s.png" % (nom, opt.get("suf", ""))), R.mosaique(out, int(opt.get("cols", 6)))); print("IMAGE", nom, flush=True)
