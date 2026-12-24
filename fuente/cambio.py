"""Cambio trasero RD-R7150 y desviador FD-R7150, medidos sobre las fotos de producto de Shimano y la foto oficial de la bici."""
from lib import *
import inspect
from scipy.spatial import ConvexHull

Y_=V(0,1,0)
_sdf=sdf
def sdf(n,f,a,b,*r): a,b=np.asarray(a,float),np.asarray(b,float); return _sdf(n,f,np.minimum(a,b),np.maximum(a,b),*r)
def hull(P,k=2.5,r=0.):
    """cuerpo facetado: envolvente convexa de puntos con cantos suavizados"""
    h=ConvexHull(np.asarray(P,float)); E=np.unique(np.round(h.equations,5),axis=0)
    def f(Q):
        d=None
        for e in E:
            x=Q@e[:3]+e[3]; d=x if d is None else smax(d,x,k)
        return d-r
    return f
def poly2(P):
    P=np.asarray(P,float);A=P;B=np.roll(P,-1,0)
    def f(x,y):
        d=np.full(len(x),1e9);s=np.ones(len(x))
        for a,b in zip(A,B):
            e=b-a;wx=x-a[0];wy=y-a[1];t=np.clip((wx*e[0]+wy*e[1])/(e@e),0,1);d=np.minimum(d,(wx-e[0]*t)**2+(wy-e[1]*t)**2)
            c1=y>=a[1];c2=y<b[1];c3=e[0]*wy>e[1]*wx; s=np.where((c1&c2&c3)|(~c1&~c2&~c3),-s,s)
        return s*np.sqrt(d)
    return f
def curva(P,n=3,t=.22):
    """suaviza un contorno cerrado cortando esquinas"""
    P=np.asarray(P,float)
    for _ in range(n): Q=np.roll(P,-1,0); P=np.stack([P*(1-t)+Q*t,P*t+Q*(1-t)],1).reshape(-1,2); t=.25
    return P
def tornillo(n,c,ax,r,h,m,hx,largo=0,mv=None):
    """allen de cabeza cilíndrica con su hilo"""
    ax=nrm(ax); lathe(n,[(0,h-hx*1.1),(hx*.98,h-hx*1.1),(hx,h-.15),(hx+.25,h),(r-.5,h),(r,h-.5),(r,.2),(r-.2,0),(0,0)],m,'Frame',c,ax,32)
    lathe(n+'_h',[(0,h-hx*1.05),(hx*1.0,h-hx*1.05),(hx*1.02,h-.05)],MATS['hole'],'Frame',c,ax,6,smooth=5)
    if largo:
        q=[(0,0)];z=0
        while z>-largo: q+=[(r*.56,z),(r*.62,z-.2),(r*.62,z-.35),(r*.56,z-.55)];z-=.7
        lathe(n+'_r',(q+[(0,z)]),mv or m,'Frame',c,ax,20,smooth=20)
def perno_plata(n,c,ax,r,m,hx,cono=1.8):
    """perno de aluminio torneado con cara cónica"""
    lathe(n,[(0,-hx*.9),(hx,-hx*.9),(hx+.05,-.2),(hx+.5,.1),(r-cono,.1),(r-cono+.25,.0),(r-.3,-cono*.75),(r,-cono*.9),(r,-3.2),(r-.4,-3.6),(0,-3.6)],m,'Frame',c,nrm(ax),72,smooth=28)
    lathe(n+'_h',[(0,-hx*.85),(hx*1.02,-hx*.85),(hx*1.03,-.02)],MATS['hole'],'Frame',c,nrm(ax),6,smooth=5)
def rd(yc,G2,T2,NG,NT):
    M=MATS; K=1/6.6; O=V(-419.3,-79.1,47.5)
    p=lambda x,y:((x-442)*K,-(y-118)*K)            # pixel de la foto lateral -> mm desde el perno de montaje
    W=lambda a,u,v:O+V(a,-u,v)                      # a adelante, u hacia afuera, v arriba
    L=lambda x,y,u:W(*[p(x,y)[0],u,p(x,y)[1]])
    key=inspect.getsource(rd)+inspect.getsource(hull)
    part=lambda s:hashlib.md5(s.encode()).hexdigest()
    ux=lambda P:(P[:,0]-O[0],-(P[:,1]-O[1]),P[:,2]-O[2])
    # --- pieza que une la patilla con el cambio
    o2=poly2([p(*q) for q in((205,140),(213,82),(330,88),(395,62),(470,60),(508,118),(480,172),(400,176),(330,180),(300,215),(235,235),(200,200))])
    ca=cylS(W(0,.2,0),W(0,7.6,0),10.2,1.2); cb=cylS(L(257,193,.5),L(257,193,6.2),9.2,1)
    def fb(P):
        a,u,v=ux(P); d=smax(o2(a,v),np.abs(u-3.1)-2.7,1.4); rb=smax(o2(a,v)+3.2,-(u-4.4),.8)
        return smax(smin(smin(d,ca(P),1.6),cb(P),1.2),-rb,.8)
    sdf('rdbracket',fb,W(-46,-3,-24),W(14,11,14),.45,16000,M['rd'],'Frame',part(key[key.index('# --- pieza'):key.index('# --- cuerpo')]))
    perno_plata('rdb',W(0,9.4,0),-Y_,8.6,M['alu'],3.1); ring('rdb_c',W(0,8.6,0),Y_,8.2,10.1,1.4,M['anod'],'Frame',64,.4)
    # --- cuerpo principal, negro brillante
    B=L(257,193,0); cu=lambda *Q:hull([L(*q) for q in Q],2.2)
    boss=cylS(B-Y_*7.2,B-Y_*17.6,10.8,1.6)
    ala=cu((205,150,8),(205,150,16.5),(300,240,17.6),(300,240,8),(362,290,8),(362,290,15),(340,398,15),(340,398,3),(262,392,16.8),(262,392,2),(160,250,8),(160,250,14.5))
    atras=cu((203,122,-9),(203,122,9),(160,132,-8),(160,132,8),(124,205,-9),(124,205,11.5),(150,300,-9),(150,300,11),(230,300,-9),(230,300,9))
    base=cu((120,240,-8),(120,240,10.5),(95,300,-12),(95,330,9.5),(82,378,-12),(82,378,7.5),(262,400,12),(262,400,-10),(345,405,12.5),(345,405,-6),(300,490,8.5),(300,490,-7),(250,478,8),(250,478,-8),(330,300,9),(330,300,-8))
    cb2=cylS(B-Y_*14.6,B-Y_*40,8.3,.3)
    hueco=cu((228,60,-4.4),(228,60,7),(345,60,-4.4),(345,60,7),(350,262,-4.4),(350,262,7),(215,262,-4.4),(215,262,7),(200,170,-4.4),(200,170,7))
    hue2=cu((196,380,10),(196,380,30),(262,384,10.5),(262,384,30),(270,470,6),(270,470,30),(192,460,5),(192,460,30))
    hue3=cu((140,262,9.4),(140,262,30),(215,300,11),(215,300,30),(225,350,12.5),(225,350,30),(128,320,8.8),(128,320,30))
    def fc(P):
        d=smin(smin(ala(P),boss(P),3.2),smin(atras(P),base(P),4),3)
        d=smax(d,-cb2(P),.4); d=smax(d,-hueco(P),1.4); d=smax(d,-hue2(P),1.6); return smax(d,-hue3(P),2)
    sdf('RD',fc,W(-62,-16,-62),W(-8,21,4),.42,44000,M['rd'],'Frame',part(key[key.index('# --- cuerpo'):key.index('perno_plata(\'rdb2')]))
    perno_plata('rdb2',B-Y_*18.3,-Y_,7.6,M['alu'],2.9)
    e=nrm(V(-.38,-1,.12))
    for k,(x,y,u) in enumerate(((205,405,5.5),(208,447,4.5))): tornillo('rdlim%d'%k,L(x,y,u)+e*5.2,e,2.7,3.6,M['tor'],1.3,7)
    tornillo('rdlim2',L(172,312,7.5)+e*5.4,e,2.9,3.8,M['tor'],1.35,8)
    # --- motor, plástico mate, inclinado hacia adentro
    ang=math.radians(-38); eu=V(0,-math.cos(ang),math.sin(ang)); ev=V(0,-math.sin(ang)*-1,math.cos(ang)); ev=nrm(np.cross(V(1,0,0),eu)); ev=ev if ev[2]>0 else -ev
    C=W(0,-22,-41)
    mw=lambda a,s,t:V(O[0]+a,C[1],C[2])+eu*s+ev*t
    def bl(a0,a1,s0,s1,t0,t1,k=1.4,c=3,ct=.0):
        Q=[]
        for a,m in((a0,1),(a0+c,0),(a1-c*.2,0),(a1,ct)):
            for s in(s0+m*c*.7,s1-m*c*.7):
                for t in(t0+m*c*.7,t1-m*c*.7):Q.append(mw(a,s,t))
        return hull(Q,k)
    m0=bl(-54,-17,-19,15,-14,11,1.6,5); m1=bl(-52,-19,-17,13,9,15,1.2,4); m2=bl(-58,-45,-14,10,-10,7,1.2,5); m3=bl(-46,-22,-14,8,-18.5,-12,1,3)
    costilla=[bl(-60,-50,s-.7,s+.7,-8,5,.3,.5) for s in(-9,-3,3,8)]
    tapas=[cylS(mw(a,s,-17),mw(a,s,-20.3),r,.5) for a,s,r in((-41,-8,2.9),(-33,-9,3.2),(-27,-2,2.6),(-38,2,3.4),(-29,5,2.2))]
    jun=box(mw(-36,-2,9.4),(1,0,0),eu,(24,22,.32),.05); ju2=box(mw(-46.5,-2,0),(1,0,0),eu,(.3,30,30),.05)
    def fm(P):
        d=smin(np.minimum(m0(P),m1(P)),smin(m2(P),m3(P),.8),.8)
        for z in tapas:d=smin(d,z(P),.5)
        for z in costilla:d=smax(d,-z(P),.4)
        return smax(smax(d,-smax(jun(P),-(m0(P)+1.1),.2),.3),-smax(ju2(P),-(m0(P)+.9),.2),.3)
    a_=[mw(x,y,z) for x in(-62,-12) for y in(-24,20) for z in(-24,19)]
    sdf('RDmotor',fm,np.min(a_,0),np.max(a_,0),.42,34000,M['mate'],'Frame',part(key[key.index('# --- motor'):key.index('for i,(a,s,r) in')]))
    for i,(a,s,r) in enumerate(((-24,-11,1.7),(-49,-11,1.7),(-49,7,1.7),(-24,9,1.7))): bolt('rdmt%d'%i,mw(a,s,14.6),ev,r,1,M['tor'],'Frame',hexr=.75)
    # --- bieleta exterior con el logo
    o1=poly2([p(*q) for q in((400,206),(470,203),(740,212),(752,226),(750,372),(700,372),(560,408),(430,462),(385,488),(335,492),(318,476),(338,440),(362,428),(392,372),(418,300),(434,240),(404,228))])
    o1i=poly2([p(*q) for q in((470,226),(722,236),(722,352),(560,386),(452,430),(398,452),(412,392),(440,310),(456,250))])
    def top(a,v): # superficie exterior: dos planos con una arista suave que baja hacia atrás
        ar=-18.5-.05*(a-25); sal=20.5+.10*(a-20); return smin(sal-.62*(v-ar)*1.0+0,sal+.38*(v-ar),5)-(np.clip((8-a)/22,0,1)**2)*7
    def fl(P):
        a,u,v=ux(P); t=top(a,v); d=smax(o1(a,v),smax((u-t)*.86,1.5-u,1.),2.4); c=smax(o1i(a,v),(u-(t-3.4))*.86,1.5); return smax(d,-c,.8)
    pv=nrm(V(.05,-.28,-1)); pin=[]
    for x,y,u,l in((372,478,9.5,10),(728,362,14.5,10)):
        c=L(x,y,u); pin.append(c); 
    pc=[cylS(c-pv*3.4,c+pv*2.6,5.1,1) for c in pin]; ph=[cylS(c+pv*1.3,c+pv*9,3.3,.2) for c in pin]
    ve=hull([L(520,398,-3),L(520,398,16),L(590,376,-3),L(590,376,16),L(588,420,-3),L(588,420,16),L(540,430,-3),L(540,430,16)],1.5)
    def fl2(P):
        d=smin(fl(P),smin(pc[0](P),pc[1](P),.5),2.2); return smax(smax(d,-smin(ph[0](P),ph[1](P),.1),.4),-ve(P),1)
    sl=sdf('RDlink',fl2,W(-24,-4,-64),W(52,30,-8),.42,40000,M['rd'],'Frame',part(key[key.index('# --- bieleta'):key.index("for i,c in enumerate(pin)")]))
    for i,c in enumerate(pin): cyl('rdpin%d'%i,c-pv*3,c+pv*1.9,3.2,M['tor'],'Frame',28,.35); cyl('rdpinb%d'%i,c-pv*(31,14)[i],c-pv*4,2.5,M['steel'],'Frame',20,.3)
    n=nrm(V(-.03,-1,.56)); decal('deco_rd',sl,L(572,318,17),V(1,0,.0),V(0,-.36,1),44,11,M['crank_txt'],facing=.45,depth=12)
    # --- bieleta interior y resorte
    li=poly2([p(*q) for q in((352,452),(420,428),(690,396),(742,398),(742,428),(690,440),(520,458),(420,486),(352,480))])
    v0=[poly2([p(*q) for q in((468,440),(530,430),(538,446),(472,455))]),poly2([p(*q) for q in((580,420),(640,412),(632,430),(588,438))])]
    fi=lambda P:(lambda a,u,v:smax(smax(li(a,v),np.abs(u-.2)-1.6,1),-np.minimum(v0[0](a,v),v0[1](a,v)),.6))(*ux(P))
    sdf('RDlink2',fi,W(-18,-4,-60),W(50,5,-38),.4,9000,M['tor'],'Frame',part(key[key.index('# --- bieleta int'):key.index("t=np.linspace(0,2*np.pi*7")]))
    t=np.linspace(0,2*np.pi*7,170); r0=L(640,330,6); sweep('rdresorte',np.stack([r0[0]+3.3*np.cos(t),r0[1]+3.3*np.sin(t)*.9,r0[2]-9+t/t[-1]*13],1),.65,M['steel'],'Frame',8)
    # --- nudillo que sostiene la jaula
    P0=V(G2[0],O[1],G2[1]); uo=-(yc-7.2-O[1])  # cara de la placa exterior de la jaula, en u
    c1=cylS(P0-Y_*(uo+1.6),P0-Y_*14.5,19.5,5); c1b=cylS(P0-Y_*(uo+2),P0-Y_*(uo+7),22.5,1.6)
    kn=hull([L(*q) for q in((716,232,-3),(716,232,19),(720,392,-3),(720,392,15),(800,236,-3),(800,236,20),(905,300,-4),(905,300,16),(912,372,-4),(912,372,14),(840,250,-4),(780,440,-4),(780,440,12),(880,430,-4),(880,430,12))],3)
    dom=ell(L(806,428,8),(1,0,-.12),Y_,(17.5,11.5,9.5)); mu=[cu((690,236,-2),(690,236,40),(731,236,-2),(731,236,40),(731,360,-2),(731,360,40),(690,360,-2),(690,360,40))]
    cort=box(L(812,366,16),(1,0,.0),(0,-1,0),(20,9,.35),.1)
    def fk(P):
        d=smin(smin(c1(P),kn(P),4),dom(P),2.2); d=smin(d,c1b(P),1.2); return smax(smax(d,-mu[0](P),1),-smax(cort(P),-(d+.9),.2),.4)
    sdf('RDnudo',fk,V(P0[0]-34,-114,P0[2]-32),V(P0[0]+30,-46,P0[2]+30),.45,26000,M['mate'],'Frame',part(key[key.index('# --- nudillo'):key.index("ring('rdnudo_a'")]+repr((G2,yc))))
    ring('rdnudo_a',P0-Y_*(uo+.9),Y_,17,21.5,1.2,M['steel'],'Frame',72,.3)
    tornillo('rdtope',L(672,452,uo+4.5),-Y_,2.4,3.4,M['tor'],1.1,4)
    # --- jaula: el contorno sale de la foto y se lleva al eje guía-tensora
    a0=np.array([820.,350.]);a1=np.array([308.,895.]); g=np.asarray(G2,float);h=np.asarray(T2,float)
    za=complex(a1[0]-a0[0],-(a1[1]-a0[1]));zb=complex(*(h-g));q=zb/za
    def T(Q):
        z=np.array([complex(x-a0[0],-(y-a0[1])) for x,y in Q])*q; return np.stack([z.real,z.imag],1)
    cm=lambda y:XZr(V(g[0],y,g[1]))
    ext=[(700,300),(690,440),(676,540),(655,575),(630,596),(470,650),(300,712),(165,775),(118,832),(36,884),(38,940),(128,1000),(215,1036),(330,1052),(352,985),(358,915),(372,850),(410,790),(500,737),(640,700),(752,662),(802,625),(870,545),(932,455),(966,365),(968,300),(932,236),(880,205),(820,193),(750,205)]
    v1=[(150,850),(188,812),(270,787),(404,748),(396,772),(318,848)]; v2=[(84,914),(110,880),(236,876),(256,935),(303,985),(294,1010),(232,1000),(118,950)]
    v3=[(778,232),(832,226),(888,256),(918,306),(922,362),(898,340),(872,290),(826,262)]
    X=[curva(T(z)*[1,-1]) for z in(ext,v1,v2,v3)]
    plate('cageO',X,3.0,M['mate'],'Frame',cm(yc-7.2),.75,smooth=40,res=3)
    # nervio en relieve de la placa exterior
    ner=[(684,560),(640,612),(480,668),(300,728),(190,785),(200,792),(410,735),(520,705),(700,650),(780,600),(850,520),(840,505),(770,560)]
    plate('cageO_n',[curva(T(ner)*[1,-1])],.9,M['mate'],'Frame',cm(yc-8.9),.42,smooth=40,res=2)
    inn=[(700,300),(660,430),(560,560),(470,640),(170,780),(70,838),(34,890),(40,945),(130,985),(250,1004),(310,985),(352,930),(372,866),(430,790),(560,726),(700,640),(800,560),(900,470),(955,360),(950,290),(900,225),(820,196),(740,215)]
    w1=[(600,585),(690,470),(740,440),(770,470),(700,570),(560,655),(470,690),(500,655)]; w2=[(180,850),(210,815),(400,745),(400,775),(330,845)]; w3=[(100,908),(130,882),(240,890),(262,945),(240,972),(130,950)]
    plate('cageI',[curva(T(z)*[1,-1]) for z in(inn,w1,w2,w3)],1.9,M['tor'],'Frame',cm(yc+6.6),.5,smooth=40,res=2)
    # puente trasero que une las placas y evita que se salga la cadena
    pu=T([(52,862),(128,820),(140,836),(66,878)]); z=T([(48,905)])[0]; dr=nrm(np.append(pu[1]-pu[0],0)); 
    plate('cageI_p',[rpoly(pu*[1,-1],.6,3)],11.6,M['mate'],'Frame',cm(yc-.2),.35,res=2)
    z=T([(640,470),(676,452),(684,474),(650,492)]); plate('cageI_q',[rpoly(z*[1,-1],.6,3)],11.6,M['mate'],'Frame',cm(yc-.2),.35,res=2)
    # --- roldanas
    return dict(G=g,T=h)
def XZr(o): return basis(o,(1,0,0),(0,0,1)) if False else basis(o,(1,0,0),(0,0,-1))
def fd(RY,r50,r34):
    M=MATS; key=inspect.getsource(fd)+inspect.getsource(hull); part=lambda a,b:hashlib.md5(key[key.index(a):key.index(b)].encode()).hexdigest()
    gi=lambda t:math.radians(107+(t-97.5)*.93); pol=lambda A:np.array([(r*math.cos(gi(t)),r*math.sin(gi(t))) for t,r in A]); XZ=lambda y:basis(V(0,y,0),(1,0,0),(0,0,1))
    suave=lambda A,m=6:(lambda P:np.array([P[0]]+[x for a,b in zip(P[:-1],P[1:]) for x in(a+(b-a)*np.linspace(0,1,m+1)[1:,None])]))(np.array(A,float))
    c=r50+2.6
    # placa exterior: sigue al plato de 50, alta adelante y afinada hacia atrás
    ab=suave([(100,c),(110,c),(120,c),(130,c),(139,c+.4),(147,c+3)]); ar=suave([(149,c+7),(143,c+10.5),(134,c+15),(124,c+19),(116,c+22),(112.5,c+24),(112,c+29),(103,c+30),(98.5,c+27),(97.5,c+10)])
    R=lambda a0,a1,r0,r1:rpoly(pol([(a0,r0),((a0+a1)/2,r0),(a1,r0),(a1,r1),((a0+a1)/2,r1),(a0,r1)]),1.1,4)
    out=rpoly(pol(np.r_[ab,ar]),2.2,4); y0=RY-7.6
    plate('fdcage',[out,R(110,116.5,c+5,c+8.6),R(119.5,125,c+4.6,c+8),rpoly(pol([(141,c+3.6),(145.5,c+5.6),(140.5,c+8)]),.8,4)],1.5,M['cromo'],'Frame',XZ(y0),.5,smooth=40,res=3)
    # relieve estampado
    plate('fdcage_r',[rpoly(pol(np.r_[suave([(103,c+12),(112,c+10.8),(124,c+9.4),(138,c+9.6)]),suave([(140,c+10.4),(132,c+14.2),(122,c+18),(114,c+20.6),(104,c+25)])]),2.4,4)],1.6,M['cromo'],'Frame',XZ(y0-.7),.7,smooth=40,res=3)
    plate('fdcage_l',[rpoly(pol(np.r_[suave([(100.5,c+.3),(112,c+.3),(125,c+.3),(140,c+.8)]),suave([(140,c+2.4),(125,c+1.9),(112,c+1.9),(100.5,c+1.9)])]),.6,3)],2.4,M['cromo'],'Frame',XZ(y0),.7,smooth=40,res=3)
    # placa interior, más profunda para empujar desde el plato chico
    ib=suave([(98,c-8),(108,c-9.5),(120,c-9.5),(132,c-8),(143,c-3),(149,c+2)]); ir=suave([(150,c+7),(140,c+11),(126,c+14),(112,c+16),(98,c+17)])
    plate('fdcage',[rpoly(pol(np.r_[ib,ir]),2.2,4),R(108,119,c-3.4,c+4),R(123,133,c-2.6,c+4)],1.4,M['cromo'],'Frame',XZ(RY+7.0),.45,smooth=40,res=3)
    def pu(a,r,w,n): # puentes entre placas
        t=gi(a);e=V(math.cos(t),0,math.sin(t)); plate(n,[rpoly([(-7.4,-w/2),(7.4,-w/2),(7.4,w/2),(-7.4,w/2)],.8,3)],1.4,M['cromo'],'Frame',basis(e*r+V(0,RY-.3,0),Y_,V(-math.sin(t),0,math.cos(t))),.4,res=2); return e*r
    pu(104,c+16.6,9,'fdbr'); z=pu(146.5,c+6.4,7,'fdbr2'); t=gi(144.5); q=V(math.cos(t),0,math.sin(t))*(c+7.6); tornillo('fdbr3',q+V(0,y0-.4,0),-Y_,2.6,1.5,M['steel'],1.15)
    plate('fdcage_s',[rpoly([(-60,-16),(-41,-16),(-41,3),(-46,5),(-55,5),(-60,3)],1.5,4)],1.6,M['cromo'],'Frame',basis(V(0,-41,116.6),(1,0,0),Y_),.4,res=2)
    for x in(-60.4,-41): plate('fdcage_s2',[rpoly([(-4.6,-12),(4.6,-12),(4.6,4),(-4.6,4)],3,5)],1.5,M['cromo'],'Frame',basis(V(x,-38.4,113.5),Y_,(0,0,1)),.4,res=2)
    # cuerpo motor facetado
    W=lambda x,y,z:V(x,y,z); hy=lambda A,k:hull(A,k)
    b0=hy([(-78,-47,136),(-78,-24,136),(-75,-49.5,146),(-73,-24,170),(-73,-45,170),(-66,-24,178),(-66,-42,178),(-49,-24,178),(-49,-40,176),(-46,-48,164),(-45,-50,140),(-45,-24,140),(-47,-48,133),(-74,-47,132),(-74,-24,131),(-47,-24,131)],1.8)
    b1=hy([(-70,-33,132),(-70,-17,132),(-43,-33,132),(-43,-17.5,132),(-70,-33,172),(-70,-19,172),(-45,-33,176),(-45,-20,176),(-62,-33,179),(-62,-19,177)],1.5)
    sol=hy([(-60,-34,108),(-60,-20,108),(-42,-34,108),(-42,-20,108),(-62,-36,135),(-62,-19,135),(-41,-34,135),(-41,-19,135)],1.5)
    ju=box((-60,-32.6,156),(1,0,0),(0,0,1),(60,60,.35),.05); jm=box((-52,-36,152),(0,0,1),(0,1,0),(60,60,.3),.05); hue=hy([(-54,-60,104),(-54,-10,104),(-47,-60,104),(-47,-10,104),(-54,-60,122),(-54,-10,122),(-47,-60,122),(-47,-10,122)],2)
    def fb(P):
        d=smin(np.minimum(b0(P),b1(P)),sol(P),.9); g=np.abs(P[:,1]+33.4+(P[:,2]-150)*.02)-.35; d=smax(d,-smax(smax(g,129-P[:,2],.1),-(d+1.),.2),.3)
        g2=np.abs(P[:,0]+68)-.3; return smax(smax(d,-smax(smax(g2,P[:,1]+36,.1),-(d+.8),.2),.3),-hue(P),1)
    sdf('FD',fb,(-84,-56,100),(-34,-10,184),.42,40000,M['mate'],'Frame',part('# cuerpo motor','# bieletas'))
    # bieletas, ejes y resortes
    for k,(x0,x1) in enumerate(((-61,-57.5),(-43.5,-40))):
        x=(x0+x1)/2; plate('fdlk%d'%k,[rpoly([(-4.4,-4),(4.4,-4),(5,8),(4.2,20),(-4.2,20),(-5,8)],3,5)],2.4,M['steel'],'Frame',basis(V(x,-38,107),(0,1,.0),(0,.18,1)),.4,res=2)
    plate('fdlk2',[rpoly([(-5.6,-5),(5.6,-5),(6.6,6),(5.6,21),(-5.6,21),(-6.6,6)],2.5,5)],8,M['mate'],'Frame',basis(V(-50.5,-45,106),(1,0,0),(0,.1,1)),.9,res=3)
    for z,y in((108,-38.2),(123,-35.4)):
        cyl('fdeje',V(-64.5,y,z),V(-37.5,y,z),1.9,M['steel'],'Frame',20,.3)
        for x in(-64.8,-37.2): cyl('fdeje',V(x-.9,y,z),V(x+.9,y,z),3,M['steel'],'Frame',24,.4)
        t=np.linspace(0,2*np.pi*5,130); sweep('fdres',np.stack([-56+t/t[-1]*8,y+3.5*np.cos(t),z+3.5*np.sin(t)],1),.7,M['tor'],'Frame',8)
    # perno de fijación al tubo
    perno=V(-37,-26,126); ring('fdfix',perno,(1,0,0),2.2,5.2,3.4,M['steel'],'Frame',6,.4); cyl('fdfix2',perno-V(6,0,0),perno+V(8,0,0),3.1,M['alu'],'Frame',28,.5); bolt('fdbolt',perno+V(8,0,0),(1,0,0),3.1,.3,M['alu'],'Frame',hexr=1.5)
    plate('fdapoyo',[rpoly([(-6,-9),(6,-9),(6,12),(-6,12)],2,4)],2.4,M['alu_d'],'Frame',basis(perno+V(-4,2,2),Y_,(0,0,1)),.5)
    o=[x for x in OBJ if x.name.startswith('fdcage_r')][0]; t=gi(119.5); e=V(math.cos(t),0,math.sin(t)); decal('deco_fd',o,e*(c+14.6)+V(0,y0-1.4,0),V(math.sin(t),0,-math.cos(t)),e,24,6,M['crank_txt_d'],facing=.6,depth=2)
