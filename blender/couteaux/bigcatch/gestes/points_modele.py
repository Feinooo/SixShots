"""BIG CATCH : sommets du vrai modèle (Knife_BigCatch.fbx) -> points_modele.json, pour gestes.py et controler.py. À relancer si le FBX change :
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P points_modele.py"""
import bpy, json, os, numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=D+"Knife_BigCatch.fbx")
out={}
for o in bpy.data.objects:
    if o.type!="MESH" or o.name.startswith("Marqueur"): continue
    v=np.array([o.matrix_world@x.co for x in o.data.vertices]); print(o.name,len(v),v.min(0),v.max(0))
    # sommets, un par case de 0,035 (les extrÃªmes gardÃ©s)
    k=np.round(v/.035).astype(int); _,i=np.unique(k,axis=0,return_index=True); i=set(i.tolist())|{int(f) for a in range(3) for f in (v[:,a].argmin(),v[:,a].argmax())}|{int((v@np.array([0,np.cos(t),np.sin(t)])).argmax()) for t in np.linspace(0,6.28,48)}
    out[o.name]=np.round(v[sorted(i)],4).tolist()
json.dump(out,open(D+"gestes/points_modele.json","w"),separators=(",",":")); print({k:len(v) for k,v in out.items()})
