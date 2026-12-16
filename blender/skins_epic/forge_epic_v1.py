"""
SIX SHOTS — Forge modulaire V1 des Sheriffs ÉPIQUES (Tier 4 Violet — Réacteur Cinétique & Noyau Rotatif, 2026-12-15).

Monte nettement en complexité et présence visuelle par rapport au Tier 3 RARE :
  - 2 ailes/boucliers latéraux cinétiques (Corps_Mobile_G/D + Corps_Mobile_Lueur_G/D sur Marqueur_AxeMobile_G/D)
  - 1 glissière fendue / double-rail cinétique (Corps_Glissiere + Corps_Glissiere_Lueur) révélant la chambre réacteur
  - NOUVEAU TIER 4 : 1 noyau gyroscopique / cristal rotatif en continu (Corps_Noyau + Corps_Noyau_Lueur)
    centré sur Marqueur_AxeNoyau, qui tourne en permanence, accélère au tir/inspection et monte avec les kills !
  - 6 ensembles Néon réactifs (LUEURS_EPIC) + 11 marqueurs mécaniques + budget vérifié 4000-8500 tris.
"""
import os
import sys
import json
import math
import bpy
import bmesh
from mathutils import Vector, Matrix

sys.path.insert(0, r"C:\Users\User\Documents\SixShots\blender\skins_rare")
import forge_rare_v2 as FR
from forge_rare_v2 import (
    ForgeRare, ZB, ZC, YC, R_CYL, R_FL, CY0, CY1, Y_BOUCHE, TOP, STRAP, FEN_BAS, DEMI, CHANF,
    ZM_BAS, ZM_HAUT, DEMI_M, CT_M, PRISE, AXE_CHIEN, AXE_DET, AXE_GRUE, VISEE_Z, Y_VISEE, Z_POINTS,
    bm_prisme, bm_loft, bm_boite, bm_cyl, bm_vis_hex, sec8, octogone, trig,
)

RACINE_EPIC = r"C:\Users\User\Documents\SixShots\blender\skins_epic"

LUEURS_EPIC = (
    "Corps_Lueur",
    "Barillet_Lueur",
    "Corps_Mobile_Lueur_G",
    "Corps_Mobile_Lueur_D",
    "Corps_Glissiere_Lueur",
    "Corps_Noyau_Lueur",
)

AXE_NOYAU_DEFAUT = (0.0, -0.1280, 0.0790)


class ForgeEpic(ForgeRare):
    """Contexte de construction autonome pour un skin ÉPIQUE Tier 4 (double cinétique + noyau rotatif)."""

    def __init__(self, id_skin, nom_affiche, dossier=None):
        super().__init__(id_skin, nom_affiche, dossier=dossier or os.path.join(RACINE_EPIC, id_skin))

    # --------------------------------------------------------------- NOYAU ROTATIF TIER 4
    def ajouter_noyau_rotatif(self, centre=AXE_NOYAU_DEFAUT, style="prisme", mat_cadre="Trim"):
        """Construit le noyau gyroscopique (Corps_Noyau PBR + Corps_Noyau_Lueur Neon) centré sur AxeNoyau.
        Reste strictement sous Z_CRAN (0.0924) et au-dessus de l'alésage canon (0.0645)."""
        cx, cy, cz = centre

        if style == "anneau":
            # Anneau astrolabe octogonal métallique + noyau bipyramidal lumineux interne
            def _cadre(bm):
                R_out, R_in, ep = 0.0056, 0.0040, 0.0018
                for k in range(8):
                    a0 = math.radians(45.0 * k)
                    a1 = math.radians(45.0 * (k + 1))
                    # Petit segment d'anneau dans le plan XZ autour de Y
                    p0 = Vector((cx + R_out * math.cos(a0), cy, cz + R_out * math.sin(a0)))
                    p1 = Vector((cx + R_out * math.cos(a1), cy, cz + R_out * math.sin(a1)))
                    q0 = Vector((cx + R_in * math.cos(a0), cy, cz + R_in * math.sin(a0)))
                    q1 = Vector((cx + R_in * math.cos(a1), cy, cz + R_in * math.sin(a1)))
                    d = Vector((0.0, ep, 0.0))
                    vs = [bm.verts.new(v) for v in (p0 - d, p1 - d, q1 - d, q0 - d, p0 + d, p1 + d, q1 + d, q0 + d)]
                    bm.faces.new((vs[0], vs[1], vs[2], vs[3]))
                    bm.faces.new((vs[7], vs[6], vs[5], vs[4]))
                    bm.faces.new((vs[0], vs[4], vs[5], vs[1]))
                    bm.faces.new((vs[2], vs[6], vs[7], vs[3]))
                # 2 plots d'ancrage axiaux
                bm_boite(bm, (cx - 0.0011, cy - 0.0092, cz - 0.0011), (cx + 0.0011, cy + 0.0092, cz + 0.0011))

            def _coeur(bm):
                # Diamant allongé selon Y
                v_av = bm.verts.new(Vector((cx, cy - 0.0076, cz)))
                v_ar = bm.verts.new(Vector((cx, cy + 0.0076, cz)))
                ring = [bm.verts.new(Vector((cx + 0.0032 * math.cos(math.radians(90 * k + 45)),
                                             cy,
                                             cz + 0.0032 * math.sin(math.radians(90 * k + 45))))) for k in range(4)]
                for i in range(4):
                    j = (i + 1) % 4
                    bm.faces.new((v_av, ring[j], ring[i]))
                    bm.faces.new((v_ar, ring[i], ring[j]))

            self.piece("Noyau_Cadre", _cadre, "Corps_Noyau", [mat_cadre], lisse=False)
            self.piece("Noyau_Cristal", _coeur, "Corps_Noyau_Lueur", ["Lueur"], lisse=False)

        elif style == "bobine":
            # Bobine réacteur : 2 flasques octogonaux métalliques + 3 ailettes + cœur cylindrique néon
            def _cadre(bm):
                bm_cyl(bm, 0.0054, cy - 0.0085, cy - 0.0062, (cx, cz), seg=8, axe="Y", rot=math.radians(22.5))
                bm_cyl(bm, 0.0054, cy + 0.0062, cy + 0.0085, (cx, cz), seg=8, axe="Y", rot=math.radians(22.5))
                for k in range(3):
                    M = Matrix.Translation((cx, cy, cz)) @ Matrix.Rotation(math.radians(120.0 * k), 4, "Y")
                    bm_boite(bm, (-0.0010, -0.0068, 0.0036), (0.0010, 0.0068, 0.0056), xform=M)

            def _coeur(bm):
                bm_cyl(bm, 0.0034, cy - 0.0066, cy + 0.0066, (cx, cz), seg=8, axe="Y")

            self.piece("Noyau_Bobine", _cadre, "Corps_Noyau", [mat_cadre], lisse=False)
            self.piece("Noyau_Core", _coeur, "Corps_Noyau_Lueur", ["Lueur"], lisse=False)

        elif style == "talisman":
            # Prisme hexagonal plat en double couronne + lame néon cruciforme
            def _cadre(bm):
                bm_cyl(bm, 0.0052, cy - 0.0090, cy - 0.0058, (cx, cz), seg=6, axe="Y")
                bm_cyl(bm, 0.0052, cy + 0.0058, cy + 0.0090, (cx, cz), seg=6, axe="Y")
                for k in range(2):
                    M = Matrix.Translation((cx, cy, cz)) @ Matrix.Rotation(math.radians(90.0 * k + 45.0), 4, "Y")
                    bm_boite(bm, (-0.0009, -0.0072, -0.0054), (0.0009, 0.0072, 0.0054), xform=M)

            def _coeur(bm):
                bm_cyl(bm, 0.0038, cy - 0.0062, cy + 0.0062, (cx, cz), seg=6, axe="Y", rot=math.radians(30.0))

            self.piece("Noyau_Talisman", _cadre, "Corps_Noyau", [mat_cadre], lisse=False)
            self.piece("Noyau_Sceau", _coeur, "Corps_Noyau_Lueur", ["Lueur"], lisse=False)

        else:
            # "prisme" : Cristal bipyramidal 6 faces serti dans 2 griffes métalliques avant/arrière
            def _cadre(bm):
                bm_cyl(bm, 0.0046, cy - 0.0096, cy - 0.0064, (cx, cz), seg=6, axe="Y", r2=0.0022)
                bm_cyl(bm, 0.0022, cy + 0.0064, cy + 0.0096, (cx, cz), seg=6, axe="Y", r2=0.0046)
                for k in range(3):
                    M = Matrix.Translation((cx, cy, cz)) @ Matrix.Rotation(math.radians(120.0 * k), 4, "Y")
                    bm_boite(bm, (-0.0009, -0.0072, 0.0038), (0.0009, 0.0072, 0.0055), xform=M)

            def _coeur(bm):
                v_av = bm.verts.new(Vector((cx, cy - 0.0080, cz)))
                v_ar = bm.verts.new(Vector((cx, cy + 0.0080, cz)))
                ring = [bm.verts.new(Vector((cx + 0.0040 * math.cos(math.radians(60 * k)),
                                             cy,
                                             cz + 0.0040 * math.sin(math.radians(60 * k))))) for k in range(6)]
                for i in range(6):
                    j = (i + 1) % 6
                    bm.faces.new((v_av, ring[j], ring[i]))
                    bm.faces.new((v_ar, ring[i], ring[j]))

            self.piece("Noyau_Griffe", _cadre, "Corps_Noyau", [mat_cadre], lisse=False)
            self.piece("Noyau_Cristal", _coeur, "Corps_Noyau_Lueur", ["Lueur"], lisse=False)

    # --------------------------------------------------------------- POSE CINÉTIQUE TIER 4
    def poser_kinetique(self, objs, flare_deg=42.0, gliss_y=0.0105, gliss_z=0.0030, ecart_x=0.0022):
        sauve = {o.name: o.matrix_world.copy() for o in objs.values()}
        rad = math.radians(flare_deg)
        if "Marqueur_AxeMobile_G" in objs:
            hg = self.B["pos"](objs["Marqueur_AxeMobile_G"])
            mg = Matrix.Translation((ecart_x, 0.0, 0.0)) @ Matrix.Translation(hg) @ Matrix.Rotation(-rad, 4, "Y") @ Matrix.Translation(-hg)
            for nom in ("Corps_Mobile_G", "Corps_Mobile_Lueur_G"):
                if nom in objs:
                    objs[nom].matrix_world = mg @ objs[nom].matrix_world
        if "Marqueur_AxeMobile_D" in objs:
            hd = self.B["pos"](objs["Marqueur_AxeMobile_D"])
            md = Matrix.Translation((-ecart_x, 0.0, 0.0)) @ Matrix.Translation(hd) @ Matrix.Rotation(rad, 4, "Y") @ Matrix.Translation(-hd)
            for nom in ("Corps_Mobile_D", "Corps_Mobile_Lueur_D"):
                if nom in objs:
                    objs[nom].matrix_world = md @ objs[nom].matrix_world
        mt = Matrix.Translation((0.0, gliss_y, gliss_z))
        for nom in ("Corps_Glissiere", "Corps_Glissiere_Lueur"):
            if nom in objs:
                objs[nom].matrix_world = mt @ objs[nom].matrix_world
        if "Marqueur_AxeNoyau" in objs:
            hn = self.B["pos"](objs["Marqueur_AxeNoyau"])
            mn = Matrix.Translation((0.0, 0.0, 0.0036)) @ Matrix.Translation(hn) @ Matrix.Rotation(math.radians(45.0), 4, "Y") @ Matrix.Translation(-hn)
            for nom in ("Corps_Noyau", "Corps_Noyau_Lueur"):
                if nom in objs:
                    objs[nom].matrix_world = mn @ objs[nom].matrix_world

        def remettre():
            for o in objs.values():
                if o.name in sauve:
                    o.matrix_world = sauve[o.name]
        return remettre

    # --------------------------------------------------------------- FINALISATION & EXPORT TIER 4
    def figer_et_marquer(self, axe_mobile=(0.0110, -0.1300, 0.0725), axe_noyau=AXE_NOYAU_DEFAUT):
        objs = super().figer_et_marquer(axe_mobile=axe_mobile)
        self.B["marqueur"]("AxeNoyau", tuple(axe_noyau))
        return self.B["objets"]()

    def livrer(self, objs, meta, rendus_rapides=True):
        err = self.B["verifier"](objs)
        self.B["compter"](objs)
        if self.EN_DIRECT:
            self.B["montrer"]()
            return err
        if err:
            raise RuntimeError(f"[{self.id}] Vérification échouée : " + "; ".join(err))
        os.makedirs(self.REN, exist_ok=True)
        pbr = {k: o for k, o in objs.items() if o.type == "MESH" and not k.startswith("Marqueur") and k not in LUEURS_EPIC}
        self.B["uv_atlas"](pbr, angle=55, marge=0.004)
        lueurs = {k: objs[k] for k in LUEURS_EPIC if k in objs}
        if lueurs:
            self.B["uv_atlas"](lueurs, angle=66, marge=0.01)
        self.B["CS"]["cuire"](objs, self.D, self.id, res=1024, cibles=list(pbr.values()))
        m_cuit = self.B["CS"]["mat_cuit"]("SKE_Cuit_" + self.id, self.D, self.id)
        for o in pbr.values():
            o.data.materials.clear()
            o.data.materials.append(m_cuit)
        err_uv = self.B["verifier"](objs, uv=True)
        t = self.B["compter"](objs, afficher=False)
        lignes = [f"Sheriff EPIC Tier 4 « {self.id} » — triangles par pièce"]
        for k, n in sorted(t.items(), key=lambda kv: -kv[1]):
            lignes.append(f"   {k:<26s} {n:6d}")
        lignes.append(f"   {'TOTAL':<26s} {sum(t.values()):6d}  (budget 4000-8500)")
        lignes.append(f"\nVERIFICATION : {len(err_uv)} erreur(s), {sum(t.values())} triangles")
        with open(os.path.join(self.D, "triangles.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(lignes) + "\n")

        ech_jeu = 24 if rendus_rapides else 64
        ech_vit = 40 if rendus_rapides else 96
        self.B["rendu_jeu"](objs, os.path.join(self.REN, "vue_jeu.png"), mode="hanche", echantillons=ech_jeu)
        self.B["rendu_jeu"](objs, os.path.join(self.REN, "vue_ads.png"), mode="ads", echantillons=ech_jeu)
        self.B["rendu_vitrine"](objs, self.REN, plans=("hero",), echantillons=ech_vit)

        G = {"__name__": "studio"}
        exec(compile(open(self.B["STUDIO"], encoding="utf-8").read(), self.B["STUDIO"], "exec"), G)
        arme = [o for k, o in objs.items() if o.type == "MESH" and not k.startswith("Marqueur")]

        # Contrôle ouverture barillet 80°
        rem_ouv = self.B["poser"](objs, chien=0.42, ouverture=math.radians(80))
        G["studio"](cibles=[o.name for o in arme], ambiance="doux")
        G["rendre"](self.REN, plans=["hero"], echantillons=18, prefixe="meca_ouvert", resolution=(1280, 720))
        G["demonter"]()
        rem_ouv()

        # Contrôle cinétique Tier 4 : ailes 42° + glissière reculée/soulevée + noyau en lévitation/rotation
        rem_ch = self.B["poser"](objs, chien=0.42)
        rem_kin = self.poser_kinetique(objs)
        G["studio"](cibles=[o.name for o in arme], ambiance="studio")
        G["rendre"](self.REN, plans=["hero"], echantillons=26, prefixe="meca_kinetique", resolution=(1280, 720))
        G["demonter"]()
        rem_kin()
        rem_ch()

        self.B["exporter_fbx"](objs, os.path.join(self.D, f"Sheriff_{self.id}.fbx"))
        fiche = {
            "id": self.id, "nom": self.nom, "prix": 3000, "niveau": 1, "famille": self.id,
            "profil": "Epic", "finisher": "Epic", "couteauBase": True, "rarete": "EPIC",
            "modele": "SheriffMesh_" + self.id,
            "corps": list(meta["corps"]), "matCorps": meta.get("matCorps", "Metal"),
            "crosse": list(meta["crosse"]), "matCrosse": meta.get("matCrosse", "SmoothPlastic"),
            "detail": list(meta["detail"]), "accent": list(meta["lueur"]),
            "lueurs": [k for k in LUEURS_EPIC if k in objs], "couleurLueur": list(meta["lueur"]),
            "textures": {
                "couleur": f"{self.id}_Couleur.png", "metal": f"{self.id}_Metal.png",
                "rugosite": f"{self.id}_Rugosite.png", "normale": f"{self.id}_Normale.png",
            },
        }
        with open(os.path.join(self.D, "fiche.json"), "w", encoding="utf-8") as f:
            json.dump(fiche, f, indent=2, ensure_ascii=False)
        print(f"TERMINE : {self.id} ({sum(t.values())} tris)")
        return err_uv
