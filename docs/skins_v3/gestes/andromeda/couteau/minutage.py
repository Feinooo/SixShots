"""ANDROMEDA v3 : LE MINUTAGE. Apparie image par image la vidéo à VRAIE vitesse et le ralenti complet, et en tire le rapport ralenti / réel.
  ffmpeg -i <vidéo à vraie vitesse> -vf "crop=1280:620:0:100,scale=256:124" -pix_fmt rgb24 -f rawvideo <dossier>/reel.rgb      (30 images/s)
  ffmpeg -i <ralenti complet>       -vf "crop=1280:620:0:100,scale=256:124" -pix_fmt rgb24 -f rawvideo <dossier>/lent.rgb
  python -I -B minutage.py <dossier>
Ce qu'il fait : il ne regarde que la peau, le gant et le noir du couteau (le ciel et le bandeau sont effacés), cale l'échelle et le décalage entre les deux
vidéos, puis cherche le chemin le moins coûteux d'une vidéo dans l'autre (programmation dynamique).
RÉSULTAT (2 janvier 2027), repris dans choregraphie.py (VRAI = 85,7 images du relevé par seconde réelle) :
  sortie : ralenti x2,844 ; début de l'inspection : x2,881 ; fin de l'inspection : x2,859 ; résidus 0,3 à 0,4 image -> ralenti à 35 %, soit x2,857.
  Les coups n'existent qu'au ralenti : même rapport. Vidéo à vraie vitesse : la sortie commence à 0,029 s, l'inspection à 1,148 s ; sa pose dure 1,145 s de plus
  que dans le relevé (c'est elle qu'on raccourcit)."""
import numpy as np, sys
D=sys.argv[1]
def lire(n): return np.fromfile(f"{D}/{n}.rgb",np.uint8).reshape(-1,124,256,3).astype(np.float32)
A,B=lire("reel"),lire("lent")
def mk(a):
    r,g,b=a[...,0],a[...,1],a[...,2]; m=np.clip((r-b+5)/25,0,1); k=np.clip((95-a.max(-1))/30,0,1); f=np.stack([m,k],-1); f[:,:22,:130]=0; return f  # bandeau
A,B=mk(A),mk(B); H,W=124,256; cx,cy=128,(360-100)/5
def warp(F,s,tx,ty):
    # reel(x,y) = lent((x-cx-tx)/s+cx, ...)
    x=(np.arange(W)-cx-tx)/s+cx; y=(np.arange(H)-cy-ty)/s+cy; x0=np.floor(x).astype(int); y0=np.floor(y).astype(int); u=(x-x0)[None,None,:,None]; v=(y-y0)[None,:,None,None]
    okx=(x0>=0)&(x0<W-1); oky=(y0>=0)&(y0<H-1); xi=np.clip(x0,0,W-2); yi=np.clip(y0,0,H-2)
    G=F[:,yi][:,:,xi]*(1-u)*(1-v)+F[:,yi][:,:,xi+1]*u*(1-v)+F[:,yi+1][:,:,xi]*(1-u)*v+F[:,yi+1][:,:,xi+1]*u*v
    G[:,:,~okx]=0; G[:,~oky]=0; G[:,:22,:130]=0; return G
def bas(f): n,h,w,c=f.shape; return f.reshape(n,h//4,4,w//4,4,c).mean((2,4)).reshape(n,-1)
# repos : reel 28 (idx 27) ~ lent 110 (109), pose : reel 90 (89) ~ lent 260 (259)
pa=[(27,109),(99,290),(89,259),(18,54),(160,397)]
best=None
for it in range(3):
    R=A[[p[0] for p in pa]]; L=B[[p[1] for p in pa]]
    def cout(p): return ((R-warp(L,*p))**2).mean()
    p=best if best is not None else np.array([1.17,0.,0.]); st=np.array([.05,4,4]); c=cout(p)
    while st[0]>.0015:
        am=False
        for k in range(3):
            for s in (1,-1):
                q=p.copy(); q[k]+=s*st[k]; e=cout(q)
                if e<c: p,c,am=q,e,True
        if not am: st=st/2
    best=p; print("échelle %.3f décalage %.1f %.1f (px 1280)"%(p[0],p[1]*5,p[2]*5),"coût",c)
    Fa,Fb=bas(A),bas(warp(B,*p)); n,m=len(Fa),len(Fb); d=np.sqrt(((Fa[:,None]-Fb[None])**2).sum(-1)); w=np.sqrt(np.maximum(np.maximum(Fa.sum(1)[:,None],Fb.sum(1)[None]),6)); c_=d/w
    C=np.full((n,m),1e9); P=np.zeros((n,m),int); C[0]=c_[0]
    for i in range(1,n):
        for s in range(0,11):
            x=np.full(m,1e9); x[s:]=C[i-1][:m-s]+0.004*abs(s-3); k=x<C[i]; C[i][k]=x[k]; P[i][k]=s
        C[i]+=c_[i]
    j=int(C[-1].argmin()); J=[j]
    for i in range(n-1,0,-1): j-=P[i][j]; J.append(j)
    J=J[::-1]; pa=[(i,J[i]) for i in range(4,204,6)]
J=np.array(J); u=np.array([J[i] if not 0<J[i]<m-1 else J[i]+np.clip(.5*(d[i,J[i]-1]-d[i,J[i]+1])/max(d[i,J[i]-1]-2*d[i,J[i]]+d[i,J[i]+1],1e-6),-.5,.5) for i in range(n)])+1
i=np.arange(n)
for nom,a,b,o in (("sortie",4,26,12),("inspection, début",41,80,138),("inspection, fin",143,170,138)):      # (o : l'image 1 du relevé dans le ralenti complet, moins un)
    k=(i>=a)&(i<=b); p=np.polyfit(i[k],u[k],1); print(nom,": ralenti x%.3f"%p[0],"; l'image 0 du relevé tombe à %.3f s"%((o-p[1])/p[0]/30),"; résidu %.2f image"%(u[k]-np.polyval(p,i[k])).std())
