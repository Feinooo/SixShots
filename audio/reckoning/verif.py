# -*- coding: utf-8 -*-
"""Vérifications (hors livraison), sur les .wav finis : enveloppes ms par ms, justesse, sauts aux moments, vie du chœur et des cuivres,
bords, aigus, comparaison avec le Requiem et le Seraph. python -I verif.py"""
import sys; sys.dont_write_bytecode = True
import importlib.util, os, numpy as np
sp=importlib.util.spec_from_file_location("rk", os.path.join(os.path.dirname(os.path.abspath(__file__)),"reckoning_sons.py")); rk=importlib.util.module_from_spec(sp); sp.loader.exec_module(rk)
bs = rk.bs
print("== enveloppe (RMS 10 ms, dBFS)")
SR=rk.SR; T=[0,5,10,20,40,60,80,120,160,240,320,480,640,800,1000,1300,1700,2100]
print("%-24s"%"ms"," ".join("%4d"%t for t in T))
for a in ['reckoning/%s.wav' % n for n in rk.SONS]:
    x=rk.bs.lire_wav(os.path.join(rk.AUDIO,a)); 
    def lv(t,w=0.010):
        i=int(t*SR/1000); y=x[i:i+int(w*SR)]; return 20*np.log10(np.sqrt(np.mean(y**2))+1e-6) if len(y)>50 else -99
    pk=int(np.argmax(np.abs(x)))/SR*1000
    print("%-24s"%os.path.basename(a)[:-4]," ".join("%4d"%lv(t) for t in T)," pic a %.1f ms ; 1re ms : %.1f dBFS"%(pk,20*np.log10(np.max(np.abs(x[:44])))))

print("== justesse")
SR=rk.SR
def note(x,a,b,f):
    y=x[int(a*SR):int(b*SR)]; y=y*np.hanning(len(y)); M=1<<18; S=np.abs(np.fft.rfft(y,M))**2; fr=np.arange(len(S))*SR/M
    best=[]
    for h in (1,2,3):
        sel=(fr>h*f*2**(-45/1200))&(fr<h*f*2**(45/1200)); w=S[sel]
        c=1200*np.log2((w*fr[sel]).sum()/w.sum()/(h*f)); best.append("%+5.1f (%4.0f dB)"%(c,10*np.log10(w.max()/S.max())))
    return "  ".join(best)
J={"RK_Kill_3":[(.29,.48,("D4","A4")),(.52,.95,("E4","B4"))],"RK_Kill_4":[(.15,.36,("D4","A4")),(.40,.62,("F4","C5")),(.66,1.15,("G4","B4","D5"))],
 "RK_Kill_5":[(.2,1.4,("D2","A2","D3","A3","D4","F#4","A4","D5","F#5"))],"RK_Finisher":[(1.9,2.6,("D3","A3","D4","F#4","A4","D5","F#5"))],
 "RK_Finisher_Special":[(.63,.80,("D4",)),(.83,1.0,("E4",)),(1.03,1.18,("F4",)),(1.21,1.34,("G4",)),(1.37,1.48,("A4",)),(1.52,1.9,("B4",)),(2.4,3.3,("D3","A3","D4","F#4","A4","D5","F#5"))],
 "RK_Inspect":[(1.55,2.2,("D3","A3","D4","E4","A4")),(2.55,3.0,("D4","A4","D5"))],"RK_Attente_Oeil":[(1.6,2.3,("D3","A3","E4","F4","A4"))]}
for n,l in J.items():
    x=rk.bs.lire_wav(os.path.join(rk.ICI,n+".wav"))
    for a,b,ns in l:
        for q in ns: print("%-20s %.2f-%.2f %-3s %7.1f Hz : harm. 1,2,3 en cents : %s"%(n,a,b,q,rk.hz(q),note(x,a,b,rk.hz(q))))

print("== sauts et vie des timbres")
SR=rk.SR; bs=rk.bs
def saut(n,ts,b,w=.012):
    x=rk.bande(bs.lire_wav(os.path.join(rk.ICI,n+".wav")),b[0],b[1],.2); f=lambda a,c:10*np.log10(np.mean(x[max(int(a*SR),0):int(c*SR)]**2)+1e-12)
    print("%-22s %s-%s Hz : saut (dB) a chaque instant :"%(n,*b)," ".join("%.2f:%+.0f"%(t,f(t,t+w)-f(t-w-.002,t-.002)) for t in ts))
saut("RK_Kill_4",rk.KILL[4]["sceaux"],(2500,8000)); saut("RK_Finisher_Special",rk.FIN_S["sceaux"],(2500,8000))
saut("RK_Recharge",rk.RECH["sceaux"]+(1.36,),(300,8000)); saut("RK_Finisher",(.75,1.0,1.25,1.75),(100,8000)); saut("RK_Sortie",(.3,.36,.4,.5),(1000,8000))
x=bs.lire_wav(os.path.join(rk.ICI,"RK_Recharge.wav"))
print("recharge, crete / energie des sceaux :"," ".join("%.1f/%.1f"%(20*np.log10(np.abs(x[int(t*SR):int((t+.05)*SR)]).max()),10*np.log10(np.mean(x[int(t*SR):int((t+.05)*SR)]**2))) for t in rk.RECH["sceaux"]+(1.36,)))
# choeur / orgue : largeur des raies (vibrato) et fluctuation d'amplitude de l'harmonique 3
def suivi(y,f,F=4096,H=512):
    w=np.hanning(F); fr=np.arange(F*4//2+1)*SR/(F*4); c=[];a=[]
    for i in range(0,len(y)-F,H):
        S=np.abs(np.fft.rfft(y[i:i+F]*w,F*4)); s=(fr>f*.955)&(fr<f*1.045); c.append(1200*np.log2((S[s]**2*fr[s]).sum()/(S[s]**2).sum()/f)); a.append(20*np.log10(S[s].max()))
    return np.std(c),np.ptp(c),np.std(a)
print("1 chanteur A3, harm 3 : hauteur ecart-type %.0f c, etendue %.0f c, amplitude ecart-type %.1f dB"%suivi(rk.chanteur(5,220,1.6)[8000:],660))
print("1 chanteur A3, harm 5 : hauteur ecart-type %.0f c, etendue %.0f c, amplitude ecart-type %.1f dB"%suivi(rk.chanteur(5,220,1.6)[8000:],1100))
print("1 trompette A4, harm 3 : ecart-type %.0f c, etendue %.0f c, amplitude ecart-type %.1f dB"%suivi(rk.instrumentiste(5,440,1.4)[8000:-6000],1320))

SR=rk.SR; bs=rk.bs
print("== bords, continu, > 10 kHz")
for n in rk.SONS:
    x=bs.lire_wav(os.path.join(rk.ICI,n+".wav")); X=np.abs(np.fft.rfft(x))**2; f=np.fft.rfftfreq(len(x),1/SR)
    print("%-20s 1er ech %.4f dernier %.4f continu %.5f >9k %.3f%% >10k %.4f%% crete %.2f duree %.3f"%(n,x[0],x[-1],x.mean(),100*X[f>9000].sum()/X.sum(),100*X[f>10000].sum()/X.sum(),20*np.log10(np.abs(x).max()),len(x)/SR))
print("== chroma (part d'energie 60-2000 Hz par note) et emergence du plus fort partiel (dB au-dessus de la mediane du tiers d'octave)")
N12="C C# D Eb E F F# G Ab A Bb B".split()
def ch(p,a,b):
    x=bs.lire_wav(os.path.join(rk.AUDIO,p)); y=x[int(a*SR):int(b*SR)]; S=np.abs(np.fft.rfft(y*np.hanning(len(y)),1<<17))**2; f=np.arange(len(S))*SR/(1<<17)
    s=(f>60)&(f<2000); k=np.round(12*np.log2(f[s]/440)+9).astype(int)%12; c=np.bincount(k,S[s],12); c/=c.sum()
    d=10*np.log10(S+1e-12); em=max(d[q].max()-np.median(d[q]) for q in ((f>u/2**(1/6))&(f<u*2**(1/6)) for u in 150*2**(np.arange(14)/3)))
    return " ".join("%s%2.0f"%(n,100*v) for n,v in sorted(zip(N12,c),key=lambda z:-z[1])[:4]), em
for p,a,b in (("reckoning/RK_Kill_1.wav",.1,.4),("requiem/RQ_Kill_1.wav",.1,.4),("epic_v2/E_Seraph_Kill_1.wav",.1,.4),("reckoning/RK_Kill_3.wav",.55,1.0),("requiem/RQ_Kill_3.wav",.55,1.0),("reckoning/RK_Kill_5.wav",.2,1.4),("requiem/RQ_Kill_5.wav",.2,1.4),("epic_v2/E_Seraph_Kill_5.wav",.2,1.4),("reckoning/RK_Finisher.wav",1.85,2.6),("requiem/RQ_Finisher.wav",1.15,2.0),("epic_v2/E_Seraph_Finisher.wav",.95,2.0)):
    c,e=ch(p,a,b); print("%-34s %s   emergence %.0f dB"%(p,c,e))

print("== moments : sensibilite a l'option de mesure (seulement si un ecart > 10 ms) et debordement des plages")
SR=rk.SR; bs=rk.bs; P=441
for n,evs in rk.evenements().items():
    x=bs.lire_wav(os.path.join(rk.ICI,n+".wav")); xp=np.concatenate([np.zeros(P),x])
    for ev in evs:
        if ev[0]=="A":
            _,lib,t,b,c,av,ap,pr=ev
            if not c: continue
            e=rk.env_bande(xp,b); m=[max(bs.attaque(xp,e,t+P/SR,av2,ap2,q)[0]-P/SR,0) for q in (True,False) for av2,ap2 in ((av,ap),(.02,.025))]
            d=[1000*(v-t) for v in m]
            if max(abs(v) for v in d)>10: print("A %-20s %-42s ecarts ms (1re, 1re large, plus forte, plus forte large) : %s"%(n,lib," ".join("%+.0f"%v for v in d)), "  retenue:",pr)
        else:
            _,lib,t0,t1,b,_m=ev
            e=rk.lisse(rk.env_bande(x,b),.02); i0,i1=max(int((t0-.2)*SR),0),min(int((t1+.4)*SR),len(e)-1); s=e[i0:i1]; ref=e[int(t0*SR):min(int(t1*SR),len(e)-1)].max()
            k=np.nonzero(s>.25*ref)[0]; f=lambda t: 20*np.log10(e[min(int(t*SR),len(e)-1)]/ref+1e-6)
            print("Z %-20s %-42s %.2f->%.2f : >-12 dB de %.2f a %.2f ; max %.2f ; niveau 50 ms avant %.0f dB, 50 ms apres %.0f dB, 150 apres %.0f"%(n,lib,t0,t1,(i0+k[0])/SR,(i0+k[-1])/SR,(i0+s.argmax())/SR,f(max(t0-.05,0)),f(t1+.05),f(t1+.15)))
