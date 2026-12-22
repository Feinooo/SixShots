# -*- coding: utf-8 -*-
# Relief (vide après le coup, facteur de crête, enveloppe) : python -I relief.py <wav...> ; émergence des sceaux du kill 4 : s:RK_Kill_4.wav
import sys; sys.dont_write_bytecode=True
import importlib.util, os, numpy as np
sp=importlib.util.spec_from_file_location("rk", os.path.join(os.path.dirname(os.path.abspath(__file__)),"reckoning_sons.py")); rk=importlib.util.module_from_spec(sp); sp.loader.exec_module(rk)
SR=rk.SR; bs=rk.bs; dB=lambda v:20*np.log10(v+1e-9); r=lambda x,a,b:dB(np.sqrt(np.mean(x[int(a*SR):int(b*SR)]**2)))
def relief(p):
    x=bs.lire_wav(p); n6=int(.6*SR); c=np.abs(x).max()
    print("== %s"%p); print("  crete %.1f RMS %.1f S400 %.1f pointe %.1f | crete/RMS sur 0-0,6 s : %.1f dB, fichier %.1f dB | ech. a moins de 1 dB du plafond, 0-1 s : %.2f %%"%(dB(c),r(x,0,9),rk.sonie(x[:int(.4*SR)]),rk.glissante(x),dB(np.abs(x[:n6]).max())-r(x,0,.6),dB(c)-r(x,0,9),100*np.mean(np.abs(x[:SR])>c*10**(-1/20))))
    print("  coup 0-30 ms %.1f | 30-150 ms %.1f (ecart %.1f) | pire tranche de 20 ms entre 40 et 140 ms %.1f"%(r(x,0,.03),r(x,.03,.15),r(x,0,.03)-r(x,.03,.15),max(r(x,a,a+.02) for a in np.arange(.04,.121,.01))))
    ref=r(x,0,.03); w=[(t,r(x,t,t+.01)) for t in np.arange(0,.4,.002)]; bas=[t for t,v in w if v<=ref-6]; k0=bas[0]; k1=next(t for t,v in w if t>k0+.02 and v>ref-6)
    print("  sous le coup - 6 dB sans interruption de %.3f a %.3f s (%.0f ms), moyenne %.1f dB sous le coup"%(k0,k1,1000*(k1-k0)+10,ref-r(x,k0,k1)))
    print("  par 50 ms :"," ".join("%.0f"%r(x,a,a+.05) for a in np.arange(0,min(len(x)/SR,2.4)-.049,.05)))
def sceaux(p):
    x=bs.lire_wav(p); y=rk.bande(x,1000,6000,.15); f=lambda a,b:10*np.log10(np.mean(y[max(int(round(a*SR)),0):int(round(b*SR))]**2)+1e-12)
    print("== %s"%p); a=[];b=[]
    for t in rk.KILL[4]["sceaux"]:
        v=f(t,t+.01); a.append(v-f(t-.013,t-.003)); aut=[f(t+k,t+k+.01) for k in (-.043,-.033,-.023,-.013,.03,.04,.05)]; b.append(v-10*np.log10(np.mean(10**(np.array(aut)/10))))
    print("  10 ms, 1-6 kHz : / les 10 ms d'avant :"," ".join("%+.1f"%v for v in a)); print("                  / le voisinage (-43..-3, +30..+60 ms) :"," ".join("%+.1f"%v for v in b))
    e=np.array([f(k*.002,k*.002+.01) for k in range(int(.75/.002))]); dv=[(k*.002,e[k]-f(k*.002-.013,k*.002-.003)) for k in range(10,len(e))]; pics=[]
    for t,v in dv:
        if v>=6:
            if pics and t-pics[-1][0]<.03:
                if v>pics[-1][1]: pics[-1]=(pics[-1][0],v)
            else: pics.append((t,v))
    print("  toutes les montees >= 6 dB de 0,02 a 0,75 s :"," ".join("%.3f(%+.0f)"%q for q in pics))
if __name__=="__main__":
    A=sys.argv[1:]
    for p in A:
        if p.startswith("s:"): sceaux(p[2:])
        else: relief(p)
