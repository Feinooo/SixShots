# -*- coding: utf-8 -*-
"""Recolle le module : tete.lua + ce que la v3 garde tel quel de la v2 (sons, étoiles, recharge, éclat du tir), puis les clés déjà écrites par gestes.py.
   python -I -B assembler.py <dossier sheriff>   (puis gestes.py)"""
import sys,re
D=sys.argv[1]; V2=D+"/../../../../skins_v2/gestes/andromeda/AnimsSheriffAndromeda.lua"
v=open(V2,encoding="utf-8").read()
def bloc(a,b,fin=0): i=v.index(a); return v[i:v.index(b,i)+fin]
import os
def sons():
    """la table des sons : celle du jeu si elle est déjà celle de la v3 (identifiants posés par le pilote), sinon celle du module livré, sinon celle de la v2"""
    for f in (os.path.join(D,*[".."]*5,"src","ReplicatedStorage","AnimsSheriffAndromeda.lua"),os.path.join(D,"AnimsSheriffAndromeda.lua")):
        if os.path.exists(f):
            t=open(f,encoding="utf-8").read()
            if "attenteTour =" in t: i=t.index("M.SONS = {"); return t[i:t.index("\n}\n",i)+3]
    t=bloc("M.SONS = {","\n}\n",3)
    for a,b in (("attenteRonde","attenteTour"),("attenteAlignement","attenteGriffe"),("(0,85 s)","(0,60 s)"),("(4,80 s)","(3,00 s)"),("(2,40 s)","(1,30 s)"),("SA_Attente_B (2,00 s)","SA_Attente_B (1,20 s)")): t=t.replace(a,b)
    return t
ids=sons()
etoiles=bloc("local function focale(camera)","-- deux bras de n étoiles s'ouvrent")
recharge=bloc("function M.recharge(p)","\nend\n",5)
i=etoiles.index("	if s.rayon then"); j=etoiles.index("	elseif s.libre then"); etoiles=etoiles[:i]+"	if s.libre then"+etoiles[j+len("	elseif s.libre then"):]   # (la spirale de la v2 n'existe plus)
etoiles=etoiles.replace("teinte 1 à 5","teinte 1 à 4").replace(" ; rayon, angle, tourne, px, py = spirale","")
tir=v[v.index("local RESERVE = {}\nlocal DOSSIER"):]
T=open(D+"/banc/tete.lua",encoding="utf-8").read()
import json
F=json.load(open(D+"/../../../../../blender/skins_v3/andromeda/sheriff/fiche.json",encoding="utf-8"))   # les pivots : toujours ceux du dernier export
vec=lambda p: "Vector3.new(%s)"%", ".join("%.6g"%c for c in (p[0],p[2],p[1]))
T,n=re.subn(r"local REF_GRIFFE, REF_ANNEAU = Vector3\.new\([^)]*\), Vector3\.new\([^)]*\)","local REF_GRIFFE, REF_ANNEAU = "+vec(F["reperes"]["AxeGriffe"])+", "+vec(F["reperes"]["AxeAnneau"]),T); assert n==1
T,n=re.subn(r"local POINTE = Vector3\.new\([^)]*\)","local POINTE = "+vec(F["griffe"]["pointe"]),T); assert n==1
for k,x in (("--@SONS@\n",ids),("--@ETOILES@\n",etoiles),("--@RECHARGE@\n",recharge),("--@TIR@\n",tir)):
    assert k in T,k; T=T.replace(k,x)
import os
f=D+"/AnimsSheriffAndromeda.lua"
if os.path.exists(f):
    o=open(f,encoding="utf-8").read(); a,b="--<GESTES écrit par gestes.py>","	--</GESTES>"
    if a in o: g=o[o.index(a):o.index(b)]; T=T[:T.index(a)]+g+T[T.index(b):]
open(f,"w",encoding="utf-8",newline="\n").write(T); print("écrit",f,T.count("\n"))
