"""Atril HardPro H04 y cosas de la limpieza (balde, cepillos, lubricante, paños, espuma). Sale a ../atril.glb.
Medidas del atril estimadas a partir de su foto; lo que toca la bici se calza sobre el modelo real."""
import bpy;bpy.ops.wm.open_mainfile(filepath='salida/bike.blend')
from cambio import *
from geo import *
from mathutils.bvhtree import BVHTree
import time
for o in list(bpy.data.objects):
    if o.type!='MESH': continue
MATS.clear(); OBJ.clear(); rng=np.random.default_rng(4)
def bvh(*n):
    V_,F_=[],[];k=0
    for o in bpy.data.objects:
        if o.type=='MESH' and o.name.split('.')[0] in n:
            me=o.data;a=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',a);V_+=[tuple(x) for x in a.reshape(-1,3)/S];F_+=[tuple(v+k for v in p.vertices) for p in me.polygons];k+=len(me.vertices)
    return BVHTree.FromPolygons(V_,F_),np.array(V_)
TC,VC=bvh('Frame'); TT,VT=bvh('FrontWheel_tyre')
viejos=list(bpy.data.objects)
mat('hole','#040404',0,.9)
mat('negro','#0e0f10',.15,.42,.25); mat('goma','#121212',0,.75); mat('rojo','#b3140f',0,.36,.3); mat('zinc','#b9bcc0',1,.3); mat('bandeja','#141516',0,.55)
mat('balde','#1656a8',0,.34,.25); mat('morado','#3c1fb0',0,.3,.4); mat('cerda','#15151a',0,.55); mat('naranjo','#e8820c',0,.32,.4); mat('cerda_a','#1b4fd0',0,.5); mat('cerda_g','#8d949c',0,.6)
mat('tapa','#c4120d',0,.3,.4); mat('frasco','#0b0b0c',0,.22,.6); mat('aceite','#d79a28',0,.05,1.); mat('espuma','#f4f8fb',0,.18,.8)
mat('pano_y','#d9a91c',0,.95); mat('pano_g','#5d6268',0,.95); mat('pano_v','#2f9350',0,.95); mat('esponja','#e6b52a',0,.95); mat('manguera_v','#1d7a3a',0,.45,.2)
texmat('etiqueta','etiqueta.png',0,.3,.5,alpha=False)
A=lambda o,g:(o.__setitem__('group',g),o)[1]
PISO=-569.
# ---------- atril
g='atril'; Z=V(0,0,1); C=PP+PU*98; X0=C[0]; YM=292.; B=V(X0,YM,PISO)
at=lambda x,y,z:B+V(x,y,z); ZT=C[2]-PISO
ring('mastil_b',at(0,0,205),Z,15.6,18.5,345,M:=MATS['negro'],g,48,1); cyl('mastil',at(0,0,300),at(0,0,ZT+12),15.2,MATS['negro'],g,48,.8)
ring('collar',at(0,0,352),Z,18.2,23,62,MATS['negro'],g,48,2); ring('collar2',at(0,0,583),Z,15.4,20.5,58,MATS['negro'],g,48,2)
def perilla(z,ang):
    d=V(math.cos(ang),math.sin(ang),0); p=at(0,0,z)+d*20; t=np.linspace(0,2*np.pi,120,endpoint=False); r=17+2.2*np.cos(8*t)
    cyl('perno_p',p-d*4,p+d*20,3.6,MATS['zinc'],g,20); plate('perilla',[np.stack([r*np.cos(t),r*np.sin(t)],1)],17,MATS['rojo'],g,basis(p+d*20,np.cross(d,Z),Z),3.2,res=4); cyl('perilla2',p+d*28,p+d*31,8.5,MATS['rojo'],g,32,1.2)
perilla(358,-1.2); perilla(590,-1.35)
# cabezal de las patas y patas plegables con tirantes
plate('cabezal',[rpoly([(33*math.cos(a+s*.42),33*math.sin(a+s*.42)) for a in(math.pi/4+k*math.pi/2 for k in range(4)) for s in(-1,1)],6,5)],36,MATS['negro'],g,basis(at(0,0,316),(1,0,0),(0,1,0)),2.5,res=3)
plate('cubo',[rpoly([(29*math.cos(a+s*.45),29*math.sin(a+s*.45)) for a in(math.pi/4+k*math.pi/2 for k in range(4)) for s in(-1,1)],5,5)],28,MATS['negro'],g,basis(at(0,0,118),(1,0,0),(0,1,0)),2,res=3); cyl('tapon',at(0,0,92),at(0,0,108),17,MATS['goma'],g,40,2)
def tubo(n,a,b,w,h,lado,m):
    x=nrm(b-a); plate(n,[rpoly([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],2.4,4),rpoly([(-w/2+1.6,-h/2+1.6),(w/2-1.6,-h/2+1.6),(w/2-1.6,h/2-1.6),(-w/2+1.6,h/2-1.6)],1.4,3)],np.linalg.norm(b-a),m,g,basis((a+b)/2,lado,np.cross(x,lado)),.25)
for k in range(4):
    a=math.pi/4+k*math.pi/2; d=V(math.cos(a),math.sin(a),0); l=V(-math.sin(a),math.cos(a),0); p0=at(0,0,316)+d*36; p1=at(0,0,24)+d*505; tubo('pata',p0,p1,18,32,l,MATS['negro'])
    pm=p0+(p1-p0)*.43; q=at(0,0,118)+d*30
    for s in(1,-1): 
        u=nrm(pm-q); plate('tirante',[rpoly([(-9,-6),(np.linalg.norm(pm-q)+9,-6),(np.linalg.norm(pm-q)+9,6),(-9,6)],5.8,6)],2.6,MATS['negro'],g,basis(q+l*s*11.4,u,np.cross(l,u)),.5)
    for p,w in((pm,14.5),(q,14.5),(p0+(p1-p0)*.02,13)):
        for s in(1,-1): lathe('remache',[(0,0),(5.4,0),(5.2,1.2),(3.4,2.6),(0,3.1)][::-1],MATS['zinc'],g,p+l*s*(w-1.8),l*s,28)
    sdf('pie',lambda P,p1=p1,d=d,l=l:smax(smin(box(p1-V(0,0,14)+d*4,d,l,(34,17,7),4)(P),box(p1-V(0,0,2)+d*2,nrm(p1-p0),l,(20,13,20),4)(P),7),-(P[:,2]-PISO-1.2),1),p1-V(60,60,40),p1+V(60,60,40),1.3,3500,MATS['goma'],g,'pie3%d'%k); cyl('pie_p',p1-l*16,p1+l*16,4.2,MATS['zinc'],g,24)
# bandeja de herramientas
bz=530.; bd=lambda w,h,r:rpoly([(-w,-h),(w,-h),(w,h),(-w,h)],r,6); bm=lambda z:basis(at(0,0,z),(1,0,0),(0,1,0))
plate('bandeja',[bd(118,72,16),circ(16,40)],3,MATS['bandeja'],g,bm(bz),1,res=2); plate('bandeja_b',[bd(112,66,14),bd(107.5,61.5,11)],24,MATS['bandeja'],g,bm(bz+12),1.6,res=2)
for x in(-38,40): plate('bandeja_d',[rpoly([(-1.4,-61),(1.4,-61),(1.4,61),(-1.4,61)],.6,2)],17,MATS['bandeja'],g,basis(at(x,0,bz+9),(1,0,0),(0,1,0)),.5)
ring('bandeja_c',at(0,0,bz+7),Z,15.5,22,34,MATS['bandeja'],g,48,2)
# brazo, discos dentados y mordaza sobre la tija
A0=at(0,0,ZT); 
sdf('codo',lambda P:smin(cylS(at(0,0,ZT-34),at(0,0,ZT+23),20,3)(P),cylS(A0+V(0,26,0),A0-V(0,52,0),20,3)(P),9),A0-V(30,66,40),A0+V(30,34,32),1.1,9000,MATS['negro'],g,'codo2')
def dentado(y,h):
    t=np.linspace(0,2*np.pi,240,endpoint=False); r=30+1.3*np.sign(np.sin(36*t)); plate('disco_d',[np.stack([r*np.cos(t),r*np.sin(t)],1)],h,MATS['negro'],g,basis(V(X0,y,C[2]),(1,0,0),(0,0,1)),.7)
dentado(YM-58,11); dentado(YM-71,11); cyl('brazo',V(X0,YM-76,C[2]),V(X0,62,C[2]),15.5,MATS['negro'],g,48,1); cyl('brazo_e',V(X0,YM+22,C[2]),V(X0,YM+44,C[2]),5,MATS['zinc'],g,24)
pl=V(X0,YM+46,C[2]); sweep('palanca',spline([pl,pl+V(18,5,-14),pl+V(46,8,-34),pl+V(86,6,-62)],24),lambda t:0,MATS['negro'],g) if False else sdf('palanca',lambda P:smin(cylS(pl-V(0,7,0),pl+V(0,9,0),12,3)(P),cap(pl+V(4,2,-3),pl+V(88,8,-60),7,9)(P),6),pl-V(20,20,84),pl+V(110,26,20),1.,4000,MATS['rojo'],g,'pal')
K=basis(C,PS,PU); W=lambda a,b,c:C+PS*a+PU*b+V(0,c,0)   # a: abre la mordaza, b: a lo largo de la tija, c: hacia el atril
R=13.6
for s in(1,-1):
    def jaw(P,s=s):
        q=P-C; a=q@PS*s;b=q@PU;c=q[:,1]; cuerpo=smax(smax(np.abs(b)-34,np.abs(c-6)-27,4),smax(-(a-R-7.5),a-R-32+.35*np.abs(c-6),3),3)
        costillas=np.abs((b+80)%9.6-4.8)-1.9; hu=smax(cuerpo+3.4,-(costillas),.8); hu=smax(hu,-(a-R-12),.8); return smax(cuerpo,-hu,.7)
    sdf('mandibula%d'%s,jaw,C-V(75,45,75),C+V(75,45,75),.9,14000,MATS['negro'],g,'jaw7%d'%s)
    def vv(P,s=s,r=0):
        q=P-C;a=q@PS*s;b=q@PU;c=q[:,1]; blo=smax(smax(np.abs(b)-r,np.abs(c-3)-21,3.5),smax(-(a-1.8),a-R-13,2.5),3); return smax(blo,-(np.hypot(a,c)-R-.15),.9)
    sdf('goma_m%d'%s,lambda P:vv(P,r=36),C-V(75,45,75),C+V(75,45,75),.9,7000,MATS['goma'],g,'gom7%d'%s)
    for e in(1,-1): sdf('punta%d%d'%(s,e),lambda P,e=e,s=s:(lambda a,b,c:smax(smax(smax(np.abs(b-e*48)-13.5,np.abs(c-3)-24,4.5),smax(-(a-1.5),a-R-18,4),4),-(np.hypot(a,c)-R-.1),1))((P-C)@PS*s,(P-C)@PU,(P-C)[:,1]),C-V(75,45,85),C+V(75,45,85),.9,6000,MATS['rojo'],g,'pun7%d%d'%(s,e))
cyl('tornillo_m',W(-R-46,0,37),W(R+62,0,37),4.6,MATS['zinc'],g,28,.6); cyl('puente',W(-R-30,0,44),W(R+30,0,44),11,MATS['negro'],g,40,2); cyl('puente2',W(0,0,40),W(0,0,64),17,MATS['negro'],g,44,2)
t=np.linspace(0,2*np.pi,120,endpoint=False); r=19+2.4*np.cos(7*t); plate('perilla_m',[np.stack([r*np.cos(t),r*np.sin(t)],1)],18,MATS['rojo'],g,basis(W(R+58,0,37),V(0,1,0),PU),3.4,res=4)
# ---------- cerdas
def cerdas(n,a,b,r,m,g):
    a=np.asarray(a,float);b=np.asarray(b,float);d=b-a;L=np.linalg.norm(d,axis=1)[:,None];d=d/L; u=np.cross(d,np.where(np.abs(d[:,2:])<.9,[[0,0,1.]],[[1.,0,0]]));u/=np.linalg.norm(u,axis=1)[:,None];v=np.cross(d,u);k=len(a);P=[];F=[]
    for j in range(3):
        t=2*np.pi*j/3;o=u*math.cos(t)+v*math.sin(t);P.append(a+o*r);P.append(b+o*r*.75)
    P=np.stack(P,1).reshape(-1,3); q=np.array([[0,2,3],[0,3,1],[2,4,5],[2,5,3],[4,0,1],[4,1,5],[1,3,5]]); F=(q[None]+np.arange(k)[:,None,None]*6).reshape(-1,3); return mk(n,P,F.tolist(),m,g,smooth=70)
# ---------- cepillo morado en la cadena
g='morado'; c0=V(-215,-47,-108.5); H=nrm(V(.30,-.42,-.86)); cx=nrm(V(1,0,.02)-H*(V(1,0,.02)@H)); cw=np.cross(H,cx); w=lambda x,h,y:c0+cx*x+H*h+cw*y
def cab(P):
    q=P-c0;x=q@cx;h=q@H;y=q@cw; ext=smax(np.abs(x)-24,smax(np.abs(y)-25,smax(h-30,-h-22,3),4),4); inn=smax(np.abs(y)-20.5,smax(h-24,-h-60,2),2); d=smax(ext,-inn,1.2)
    m1=Loftm(P); return smin(d,m1,7)
Loftm=Loft([[*w(0,28,0),17,13,13,2.6],[*w(0,46,0),9.5,8.5,8.5,2.3],[*w(0,85,0),10.5,9,9,2.2],[*w(0,150,1),9,8,8,2.2],[*w(0,205,0),8.5,8,8,2.2]],n=24,side=cx)
e=[w(x,h,y) for x in(-40,40) for h in(-34,214) for y in(-40,40)]
sdf('cepillo',cab,np.min(e,0),np.max(e,0),.9,22000,MATS['morado'],g,'cep5'); 
a=[];b=[]
for x in np.arange(-19,19.5,3.8):
    for h in np.arange(-15,20,3.8):
        for s in(1,-1):
            for _ in range(7): p=rng.normal(0,.7,3); z=w(x,h,s*21)+p; a.append(z);b.append(w(x,h,s*rng.uniform(5.5,8))+p*1.4)
    for y in np.arange(-15,16,3.8):
        for _ in range(7): p=rng.normal(0,.7,3);a.append(w(x,24.5,y)+p);b.append(w(x,rng.uniform(5,8),y)+p*1.4)
cerdas('cep_c',a,b,.36,MATS['cerda'],g); cyl('cep_an',w(0,204,0),w(0,215,0),13,MATS['morado'],g,40,2)
a=[];b=[]
for _ in range(620): t=rng.uniform(0,2*np.pi);r=9.5*math.sqrt(rng.uniform());p=cx*r*math.cos(t)+cw*r*math.sin(t);a.append(w(0,213,0)+p);b.append(w(0,rng.uniform(262,267),0)+p*rng.uniform(1.05,1.35))
cerdas('cep_l',a,b,.42,MATS['cerda'],g)
# ---------- cepillo ancho en el neumático delantero
g='ancho'; th=math.radians(52); e=V(math.cos(th),0,math.sin(th)); tg=V(-math.sin(th),0,math.cos(th)); RT=max(np.linalg.norm((VT-FA)[:,[0,2]],axis=1)); w=lambda t,r,y:FA+(e*math.cos(t/RT)+tg*math.sin(t/RT))*(RT+r)+V(0,y,0)
a=[];b=[];ag=[];bg=[]
for x in np.arange(-74,75,5.2):
    for y in np.arange(-31,32,5.2):
        lado=abs(x)>50
        for _ in range(12):
            p=rng.normal(0,.95,2); caer=max(0,abs(y)-9)*.75; z0=w(x+p[0],46,y+p[1]);z1=w(x*1.04+p[0]*2,rng.uniform(1,4)-caer,y*1.14+p[1]*2); (ag if lado else a).append(z0);(bg if lado else b).append(z1)
cerdas('an_a',a,b,.42,MATS['cerda_a'],g);cerdas('an_g',ag,bg,.42,MATS['cerda_g'],g)
def anc(P):
    q=P-FA;y=q[:,1];r=np.hypot(q[:,0],q[:,2])-RT;t=np.arctan2(q@tg,q@e)*RT
    base=smax(np.maximum(np.abs(t)-80,np.abs(y)-36),np.abs(r-51)-6,3.5); base=smax(base,np.hypot(np.maximum(np.abs(t)-46,0),np.maximum(np.abs(y)-2,0))-34.5,4)
    asa=np.hypot(np.hypot(t/66,(r-55)/40)*0+0,0); k=np.hypot(t/62,(r-54)/42); d=np.abs(k-1)*46-8.5; asa=smax(smax(d,np.abs(y)-13,5),-(r-50),2); return smin(base,asa,7)
pc=w(0,50,0); sdf('ancho',anc,pc-V(110,45,110),pc+V(110,45,110),1.3,20000,MATS['naranjo'],g,'anc5')
# ---------- cepillo negro largo contra los rayos y la llanta
g='negro'; p0=FA+V(math.cos(-.95)*252,-38,math.sin(-.95)*252); dd=nrm(V(.80,-.36,.30)); u=nrm(np.cross(dd,Z)); v=np.cross(dd,u); a=[];b=[]
for k in range(5200):
    h=rng.uniform(-75,75); t=rng.uniform(0,2*np.pi); o=u*math.cos(t)+v*math.sin(t); rr=(23+3*rng.uniform())*math.sqrt(max(.05,1-max(0,(-h-48)/30)**2)); a.append(p0+dd*h);b.append(p0+dd*(h-2+rng.normal(0,1.3))+o*rr)
cerdas('neg_c',a,b,.3,MATS['cerda'],g); cyl('neg_a',p0-dd*74,p0+dd*90,3,MATS['zinc'],g,14)
sdf('neg_m',Loft([[*(p0+dd*78),6,6,6,2],[*(p0+dd*88),11,11,11,2],[*(p0+dd*120),10,9,9,2.2],[*(p0+dd*165),12,10,10,2.2],[*(p0+dd*205),11,9,9,2.2],[*(p0+dd*214),8,7,7,2]],n=20,side=u),p0+dd*145-V(95,60,60),p0+dd*145+V(95,60,60),1.1,9000,MATS['naranjo'],g,'neg3')
# ---------- lubricante seco sobre la cadena
g='dry'; tip=V(-215,-47.5,-88); ax=nrm(V(.10,-.42,.90)); pr=[(0,0),(1.1,0),(1.6,8),(6.5,33),(7.2,35),(7.2,40),(12.4,41),(12.8,43),(12.8,60),(11.6,61)]
lathe('dry_t',(pr+[(0,61)])[::-1],MATS['tapa'],g,tip,ax,64,smooth=30,mod=lambda t,p:np.where((p[:,0]>12)&(p[:,1]>42),.35*np.sign(np.sin(t*40)),0))
cu=[(11,60),(11,64),(16,68),(20.5,74),(21.4,79),(21.4,150),(20,154),(16,155.5),(0,155.5)]; lathe('dry_f',cu[::-1],MATS['frasco'],g,tip,ax,72,smooth=30)
fr=nrm(V(.25,-1,0)-ax*(V(.25,-1,0)@ax)); sd=np.cross(ax,fr); n=48;Pv=[];Uv=[];F=[]
for i in range(n+1):
    t=(i/n-.5)*2.5
    for j,h in enumerate((80,149)): Pv.append(tip+ax*h+(fr*math.cos(t)+sd*math.sin(t))*21.75); Uv.append(((math.sin(t)/math.sin(1.25)*.5+.5),j))
for i in range(n): F.append((2*i,2*i+1,2*i+3,2*i+2))
Uv=np.array(Uv); o=mk('dry_e',Pv,F,MATS['etiqueta'],g,uv=np.array([[1-x,y] for x,y in Uv]) if False else None,smooth=70); setuv_loops(o,np.array([[x if True else 1-x,1-y] for f in [list(p.vertices) for p in o.data.polygons] for x,y in Uv[f]]))
lathe('gota',[(0,2.4),(.5,1.2),(1.5,-1.2),(1.9,-2.8),(1.4,-4.3),(0,-4.9)],MATS['aceite'],g,tip-V(0,0,5),Z,24)
# ---------- paños
def pano(n,m,g,eje,A,B_,RF,sube,largo,fold,sem,NU=90,NV=150):
    """tela puesta a caballo sobre un tubo: RF(u,phi) radio del apoyo; largo a cada lado"""
    A=np.asarray(A,float);B_=np.asarray(B_,float);t=nrm(B_-A);lat=nrm(np.cross(Z,t));up=np.cross(t,lat);r2=np.random.default_rng(sem);f1,f2,f3=r2.uniform(0,6.28,3);Pt=np.zeros((NU+1,NV+1,3))
    for i in range(NU+1):
        u=i/NU; ph=np.radians(np.linspace(-90,90,41)); rr=RF(A+(B_-A)*u,ph,lat,up); cy=rr*np.sin(ph);cz=rr*np.cos(ph); arc=np.r_[0,np.cumsum(np.hypot(np.diff(cy),np.diff(cz)))]; mid=arc[-1]/2
        for j in range(NV+1):
            s=(j/NV-.5)*2; sg=np.sign(s) or 1; L_=largo[0 if s<0 else 1]*(1+.05*math.sin(5*u+f1)); d=abs(s)*(mid+L_); 
            if d<=mid: y=np.interp(mid+sg*d,arc,cy);z=np.interp(mid+sg*d,arc,cz);k=0
            else:
                k=d-mid; y=cy[-1 if sg>0 else 0];z=cz[-1 if sg>0 else 0]-k
            q=min(1,k/70); am=fold*q*(1-.25*q); on=math.sin(2*np.pi*(2.6*u+.18*sg)+f2+.6*math.sin(k/60))+.45*math.sin(2*np.pi*(5.3*u)+f3+k/55); y+=sg*(abs(am)*(on*.5+.62)); du=math.cos(2*np.pi*(2.6*u)+f2)*am*.25
            Pt[i,j]=A+(B_-A)*u+t*(du-(u-.5)*k*.12)+lat*y+Z*0+up*max(z,-1e9)
    ii=lambda i,j:i*(NV+1)+j; F=[(ii(i,j),ii(i+1,j),ii(i+1,j+1),ii(i,j+1)) for i in range(NU) for j in range(NV)]
    du=np.gradient(Pt,axis=0);dv=np.gradient(Pt,axis=1);N=np.cross(du,dv);N/=np.linalg.norm(N,axis=2)[...,None]+1e-9
    if (N[:,NV//2]@up).mean()<0: N=-N; F=[f[::-1] for f in F]
    x=.9*np.sin(np.arange(NU+1)*2.1)[:,None]*0; V1=(Pt+N*.7).reshape(-1,3);V2=(Pt-N*.7).reshape(-1,3);k=len(V1); G=F+[tuple(q+k for q in f[::-1]) for f in F]
    bo=[ii(i,0) for i in range(NU+1)]+[ii(NU,j) for j in range(1,NV+1)]+[ii(i,NV) for i in range(NU-1,-1,-1)]+[ii(0,j) for j in range(NV-1,0,-1)]
    G+=[(bo[i],bo[(i+1)%len(bo)],bo[(i+1)%len(bo)]+k,bo[i]+k) for i in range(len(bo))]; return mk(n,np.r_[V1,V2],G,m,g,smooth=70)
def sobre(tree,rmin,hol):
    def f(c,ph,lat,up):
        r=[]
        for p in ph:
            d=lat*math.sin(p)+up*math.cos(p); h=tree.ray_cast(Vector(c+d*80),Vector(-d),80); r.append(80-h[3] if h[0] else rmin)
        r=np.array(r); r=np.maximum(r,rmin); y=r*np.sin(ph);z=r*np.cos(ph)
        for _ in range(1): 
            h=ConvexHull(np.r_[np.c_[y,z],[[y.min(),-30],[y.max(),-30]]]); E=h.equations; r=np.array([min(-e[2]/(e[0]*math.sin(p)+e[1]*math.cos(p)) for e in E if e[0]*math.sin(p)+e[1]*math.cos(p)>1e-6) for p in ph])
        return r+hol
    return f
z0=lambda x:float(np.median(VC[(np.abs(VC[:,0]-x)<6)&(np.abs(VC[:,1])<6)&(VC[:,2]>430)][:,2]))
xa,xb=150,300; pano('pano1',MATS['pano_y'],'pano_cuadro',None,V(xa,0,z0(xa)),V(xb,0,z0(xb)),sobre(TC,12,2.2),0,(95,120),13,3)
cte=lambda r:(lambda c,ph,l,u:np.full(len(ph),float(r)))
pano('pano2',MATS['pano_g'],'pano_cadena',None,V(-255,-47,-110),V(-165,-46.5,-107.5),cte(8),0,(80,92),9,5,70,120)
rr=80.6; an=[math.radians(x) for x in(104,146)]; p=[RA+V(rr*math.cos(x),56.8,rr*math.sin(x)) for x in an]; pano('pano3',MATS['pano_v'],'pano_disco',None,p[0]-V(0,0,1),p[1]-V(0,0,1),cte(2.6),0,(40,80),6,8,70,110)
# ---------- esponja
g='esponja'; ec=V(70,0,z0(70)+26); por=[(rng.uniform([-60,-40,-24],[60,40,24]),rng.uniform(1.6,4.2)) for _ in range(150)]
def esp(P):
    q=P-ec; d=box(ec,V(1,0,.15),V(0,1,0),(56,36,20),9)(P)
    for c,r in por: d=smax(d,-(np.linalg.norm(q-c,axis=1)-r),.8)
    return d
sdf('esponja',esp,ec-V(75,50,45),ec+V(75,50,45),1.2,24000,MATS['esponja'],g,'esp2')
# ---------- espuma: burbujas
ESP={}
def burbujas(n,C_,r,g): ESP[g]=[int(round(x*20)) for c,q in zip(C_,r) for x in(*c,q)]   # se dibujan como instancias en el visor
def pega(VV,tree,mask,n,sem,rm=5.):
    """montones de espuma: cada foco junta muchas burbujas chicas y unas pocas grandes"""
    r3=np.random.default_rng(sem);I=np.flatnonzero(mask);I=r3.choice(I,n,replace=False);c=[];r=[]
    for i in I:
        R_=r3.uniform(3,9); k=int(10+R_*R_*.55)
        for _ in range(k):
            d=r3.normal(0,1,3)*V(1,.8,.8)*R_*.62; h=tree.find_nearest(Vector(VV[i]+d)); q=.5+rm*r3.beta(1.1,6); al=max(0,R_*.75*(1-np.dot(d,d)/(2.2*R_*R_)))
            c.append(np.array(h[0])+np.array(h[1])*(q*.4+al*r3.uniform(0,1)));r.append(q)
    return c,r
ruido=lambda P,k,s:np.sin(P[:,0]/k+s)*np.cos(P[:,2]/k*1.3+s*2)+.5*np.sin(P[:,0]/k*2.7+P[:,1]/9+s)
m1=(VC[:,0]>-60)&(VC[:,0]<350)&(VC[:,2]>200)&(VC[:,1]<6)&(ruido(VC,30,1.)>.35); burbujas('esp_c',*pega(VC,TC,m1,120,1,6),'espuma_cuadro')
q=VT-FA; r_=np.hypot(q[:,0],q[:,2]); an_=np.arctan2(q[:,2],q[:,0]); m2=(an_>.45)&(an_<1.75)&(ruido(VT,16,2.)>.0); burbujas('esp_r',*pega(VT,TT,m2,60,2,5),'espuma_rueda')
# ---------- balde con agua y espuma
g='balde'; bc=V(420,390,PISO); lathe('balde',[(0,2),(103,2),(106,0),(110,4),(141,252),(146,254),(148,259),(146,264),(139,264),(137.5,258),(107,8),(0,8)][::-1],MATS['balde'],g,bc,Z,96,smooth=30)
for z_ in(236,): lathe('balde_a',[(139.5,z_-4),(143.5,z_-4),(144.5,z_+4),(140,z_+4)],MATS['balde'],g,bc,Z,96,closed=True)
t=np.linspace(math.radians(12),math.radians(168),40); sweep('asa',np.stack([bc[0]+147*np.cos(t),np.full(40,bc[1])-60*np.sin(t),bc[2]+240-118*np.sin(t)],1),2.2,MATS['zinc'],g,10)
def esp_bal(P):
    q=P-bc; rr=np.hypot(q[:,0],q[:,1]); al=238+24*(1-(rr/136)**2)+5*np.sin(q[:,0]/17+1)*np.cos(q[:,1]/14)+3*np.sin(q[:,0]/7.3)*np.sin(q[:,1]/8.1+2); return smax(smax((q[:,2]-al)*.8,rr-134.5,5),215-q[:,2],1)
sdf('espuma_b',esp_bal,bc+V(-140,-140,212),bc+V(140,140,280),2.2,9000,MATS['espuma'],g,'eb1')
c=[];r=[]
for _ in range(4200):
    rr=133*math.sqrt(rng.uniform());t_=rng.uniform(0,6.283);x_,y_=rr*math.cos(t_),rr*math.sin(t_);q_=.9+9*rng.beta(1.05,5.5);al=238+24*(1-(rr/136)**2)+5*math.sin(x_/17+1)*math.cos(y_/14)+3*math.sin(x_/7.3)*math.sin(y_/8.1+2); c.append(bc+V(x_,y_,al-q_*.1+rng.uniform(-.5,1.5)));r.append(min(q_,max(1,136-rr)))
burbujas('esp_b',c,r,g)
import json; json.dump(ESP,open('../espuma.json','w'),separators=(',',':'))
# ---------- pistola de riego: apunta hacia abajo desde el origen
g='pistola'; o_=V(0,0,0); lathe('pis',[(0,-2),(13,-2),(16,2),(17,8),(17,16),(12,24),(10.5,34),(12.5,48),(13.5,80),(13,112),(11,120),(0,120)][::-1],MATS['naranjo'],g,o_,Z,56,smooth=30)
ring('pis_a',V(0,0,9),Z,16.6,19,14,MATS['goma'],g,56,1.5); ring('pis_b',V(0,0,121),Z,8,13.8,16,MATS['negro'],g,48,1.5); plate('pis_r',[circ(12.6,48)]+[circ(.9,8,(a*math.cos(t),a*math.sin(t))) for a,k in((4,6),(8.4,12)) for t in np.linspace(0,2*np.pi,k,endpoint=False)],1.2,MATS['zinc'],g,basis(V(0,0,-2.4),(1,0,0),(0,1,0)),.2)
sweep('pis_m',spline([V(0,0,126),V(0,0,190),V(6,30,300),V(30,140,460),V(60,320,620),V(90,620,760)],60),8.2,MATS['manguera_v'],g,20)
# ---------- hornear oclusión, juntar y exportar
nuevos=[o for o in bpy.data.objects if o not in viejos]; 
for o in viejos: bpy.data.objects.remove(o)
Gx={}
for o in nuevos:
    if o.type=='MESH': Gx.setdefault(o['group'],[]).append(o)
Ob=[]
for k,L in Gx.items():
    for o in L:
        if o.data.uv_layers.get('UVMap') is None: o.data.uv_layers.new(name='UVMap')
    bpy.ops.object.select_all(action='DESELECT')
    for o in L:o.select_set(True)
    bpy.context.view_layer.objects.active=L[0]
    if len(L)>1:bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active;o.name=k;Ob.append(o);print(k,len(o.data.polygons))
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=20;w=bpy.data.worlds.new('w');sc.world=w;w.light_settings.distance=.06;sc.render.bake.target='VERTEX_COLORS'
base=[o.location.copy() for o in Ob]
for i,o in enumerate(Ob):
    o.location=Vector((i*4.,0,0)); at_=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT');o.data.color_attributes.active_color=at_;o.data.color_attributes.render_color_index=0
bpy.ops.object.select_all(action='SELECT');bpy.context.view_layer.objects.active=Ob[0];bpy.ops.object.bake(type='AO')
for o,l in zip(Ob,base):
    o.location=l;at_=o.data.color_attributes['Col'];n=len(at_.data);x=np.empty(n*4,np.float32);at_.data.foreach_get('color',x);v=.15+.85*np.clip(x.reshape(-1,4)[:,0]*1.1,0,1)**1.2;y=np.ones((n,4),np.float32);y[:,:3]=v[:,None];at_.data.foreach_set('color',y.ravel())
bpy.ops.export_scene.gltf(filepath='salida/atril_raw.glb',export_format='GLB',export_yup=True,export_extras=False,export_image_format='JPEG',export_vertex_color='ACTIVE',export_active_vertex_color_when_no_material=True)
