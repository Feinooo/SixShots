# -*- coding: utf-8 -*-
"""Lit SheriffWingbeat_Effets.fbx sans ouvrir Blender (avec son lecteur de FBX) et écrit mailles.npz, pour croquis.py et couverture.py."""
import sys, importlib.util, numpy as np
A=r"C:\Program Files\Blender Foundation\Blender 5.3\5.3\scripts\addons_core\io_scene_fbx"
import types
pk=types.ModuleType("io_scene_fbx"); pk.__path__=[A]; sys.modules["io_scene_fbx"]=pk
import importlib
pf=importlib.import_module("io_scene_fbx.parse_fbx")
root,ver=pf.parse(sys.argv[1])
g=lambda e,n:[x for x in e.elems if x.id==n]
ob=g(root,b"Objects")[0]
con=g(root,b"Connections")[0]
models={m.props[0]:m.props[1].split(b"\0")[0].decode() for m in g(ob,b"Model")}
lien={c.props[1]:c.props[2] for c in con.elems if c.props[0]==b"OO"}
out={}
for m in g(ob,b"Geometry"):
    nom=models.get(lien.get(m.props[0]))
    if not nom or nom.startswith("Marqueur"): continue
    v=np.array(g(m,b"Vertices")[0].props[0]).reshape(-1,3)
    idx=np.array(g(m,b"PolygonVertexIndex")[0].props[0])
    lc=g(m,b"LayerElementColor")[0]
    cols=np.array(g(lc,b"Colors")[0].props[0]).reshape(-1,4)[:,:3]
    ci=g(lc,b"ColorIndex"); ci=np.array(ci[0].props[0]) if ci else np.arange(len(cols))
    v=np.stack([-v[:,0],v[:,2],v[:,1]],1)
    mi,ma=v.min(0),v.max(0); v=(v-(mi+ma)/2)/np.maximum(ma-mi,1e-4)
    T=[];C=[];deb=0
    for k,i in enumerate(idx):
        if i<0:
            p=[*idx[deb:k],~i]; l=list(range(deb,k+1))
            for j in range(1,len(p)-1):
                T.append((p[0],p[j],p[j+1])); C.append((l[0],l[j],l[j+1]))
            deb=k+1
    out[nom+"|p"]=v[np.array(T)]; out[nom+"|c"]=cols[ci[np.array(C)]]
    print(nom,len(T),v.shape, cols.min(0),cols.max(0))
np.savez_compressed(sys.argv[2],**out)
