from geo import *
import inspect
def poly2d(pts):
    """signed distance to a closed polygon in (x,z)"""
    A=np.asarray(pts,float);B=np.roll(A,-1,0)
    def f(x,z):
        d=np.full(len(x),1e18);ins=np.zeros(len(x),bool)
        for a,b in zip(A,B):
            e=b-a;wx=x-a[0];wz=z-a[1];t=np.clip((wx*e[0]+wz*e[1])/(e@e),0,1);dx=wx-e[0]*t;dz=wz-e[1]*t;d=np.minimum(d,dx*dx+dz*dz)
            c=((a[1]>z)!=(b[1]>z)); 
            if abs(e[1])>1e-9: ins^=c&(x<e[0]*(z-a[1])/e[1]+a[0])
        return np.where(ins,-1,1)*np.sqrt(d)
    return f
p2=lambda v:(v[0],v[2]); from geo import _m
OUT=[(*p2(_m.HT+_m.HP*22.5),3),(*p2(_m.HT-_m.HP*22),6),(320,546.5,60),(200,536,300),(100,522.5,300),(0,509,300),(-100,500,200),(-173,491.8,1.5),(-155,428,24),(-129,372,30),(-70,190,300),(-43,92,40),(-30,20,25),(-22,-15,12),(0,-26.5,20),(22,-19,20),(44,8,60),(81,55,300),(200,198,300),(300,330,300),(343,386,60),(368,411,22),(*p2(_m.HB-_m.HP*27),4),(*p2(_m.HB+_m.HP*26),3)]
INN=[(330,520.5,22),(200,516,300),(100,505,300),(0,494,300),(-84,481.5,45),(-117,452,30),(-122,430,28),(-102,386,200),(-44,190,300),(-14,88,60),(4,45,14),(20,46,12),(50,83,60),(200,268,300),(300,393,300),(336,438,50),(350,463,22),(341,505,25)]
OUT=[(*w(x,z),r) for x,z,r in OUT]; INN=[(*w(x,z),r) for x,z,r in INN]
def outline(L):
    a=np.array(L,float);return rpoly(a[:,:2],a[:,2],14)
AX=[ # axis segments: x0,z0,x1,z1, half-width0,1, edge radius0,1
 (*p2(_m.HB),*p2(_m.HT),27,23,24,21),(60,58,345,412,24.5,22,11,11),(330,532,-120,488,17,14.5,8.4,8.4),(-10,35,-60,200,21,15,12,10),(-60,200,-128,400,15,16,10,10),(-128,400,-156,492,16,17.6,10,15)]
AX=[(*w(*a[:2]),*w(*a[2:4]),*a[4:]) for a in AX]
_J=V(-112,0,390); _DJ=(wv(*_J)-_J)
def stay(L): return [[p[0]+_DJ[0]*max(0,(p[2]-98)/292),p[1],p[2]+_DJ[2]*max(0,(p[2]-98)/292),*p[3:]] for p in L]
def frame_sdf():
    fo,fi=poly2d(outline(OUT)),poly2d(outline(INN))
    BB=cylS((0,-43.2,0),(0,43.2,0),24,4)
    def side(s):
        CSt=Loft([[-6,s*31,4,11,21,20,3.4],[-45,s*31,7,9.5,18.5,18.5,4],[-95,s*30.5,14,8.2,17,17,4.5],[-170,s*37,29,7.6,12.5,12.5,4.5],[-270,s*53,48,7.2,9,9,4],[-350,s*66,63,7,7.8,7.8,3.6],[-396,s*74,72,5.4,8.5,8.5,3]],n=26)
        SSt=Loft(stay([[-112,s*7,390,9,15,14,3.4],[-146,s*16,384,8.6,11.5,10,3.6],[-170,s*23,377,7.4,9.3,9,3.6],[-204,s*29.5,346,6.4,7.8,7.6,3.8],[-262,s*41,280,6,7.4,7.4,4],[-338,s*58,190,6,7.3,7.3,4],[-390,s*70,127,5.6,7.4,7.4,3.6],[-407,s*74.8,98,5.2,8.5,8.5,3],[-409.5,s*75.2,74,4.6,9.5,9.5,2.6]]),n=34)
        drop=cylS((RA[0]-1,s*71,RA[2]-1),(RA[0]-1,s*79.5,RA[2]-1),14.6,1.2)
        return CSt,SSt,drop
    L,R=side(1),side(-1)
    boss=box((-338,61,74),(math.cos(.19),0,math.sin(.19)*-1),(0,1,0),(35,8,8.5),3)
    from kit import udh_sdf; hueco=udh_sdf(.25)   # el fusible del cambio es otra pieza
    def f(P):
        x,y,z=P[:,0],np.abs(P[:,1]),P[:,2]
        far=np.zeros(len(P)); d2=np.maximum(fo(x,z),-fi(x,z))
        W=np.zeros(len(P));w=np.zeros(len(P));r=np.zeros(len(P))
        for x0,z0,x1,z1,w0,w1,r0,r1 in AX:
            ex,ez=x1-x0,z1-z0;t=np.clip(((x-x0)*ex+(z-z0)*ez)/(ex*ex+ez*ez),0,1);q=(x-x0-ex*t)**2+(z-z0-ez*t)**2;k=1/(q+60)**2;W+=k;w+=k*(w0+(w1-w0)*t);r+=k*(r0+(r1-r0)*t)
        w/=W;r/=W
        qx=d2+r;qy=y-w+r; d=np.minimum(np.maximum(qx,qy),0)+np.hypot(np.maximum(qx,0),np.maximum(qy,0))-r
        d=smin(d,BB(P),16)
        for C_,S_,D_ in (L,R):
            q=smin(S_(P),D_(P),9); q=smin(C_(P),q,9); d=smin(d,q,12)
        d=smin(d,boss(P),6);
        wh=np.hypot(P[:,0]-RA[0],P[:,2]-RA[2])
        d=smax(d,-np.maximum(y-21,wh-(RT+8)),4); d=smax(d,-np.maximum(y-71,wh-20),1)
        rr=lambda A,U:np.linalg.norm(np.cross(P-A,U),axis=1)
        ra0=rr(HT,HU)
        d=smax(d,-np.where((P-PP)@PU>-62,rr(PP,PU)-13.8,9.),.6)
        d=smax(d,-np.where((np.abs(x)<40)&(np.abs(z)<40),np.hypot(x,z)-20.4,9),.6)
        h=(P-HB)@HU; lh=np.linalg.norm(HT-HB); d=smax(d,-np.where((ra0<40)&(h>-20)&(h<lh+20),ra0-np.where(h<9,22.6,np.where(h>lh-8,20.2,16.8)),9),.4)
        d=smax(d,-np.where(y>30,np.hypot(x,z)-19.5,9),.6)
        ra=rr(HT,HU); d=np.where((ra<44)&((P-HT)@HU>-60),smax(d,(P-HT)@HU,.8),d); d=np.where((ra<36)&((P-HB)@HU<60),smax(d,-((P-HB)@HU),.8),d)
        d=smax(d,-np.where(P[:,1]<-60,np.hypot(x-RA[0],z-RA[2])-8.9,9),.4)
        cer=(P[:,1]<-60)&(z<100)&(x<-380); d=np.where(cer,smax(d,-hueco(P),.3),d)
        return d
    return f
fkp=lambda p:(lambda q:(q[0],p[1],q[1]))(fk(p[0],p[2]))
def fork_sdf():
    crown=Loft([[*(HB-HU*1.2),27,26.5,26.5,2.1],[*(HB-HU*10),26,25,25,2.3],[*(HB-HU*22),20,17,17,2.4]],n=8)
    def bl(s):
        return Loft([[*fkp(p[:3]),*p[3:]] for p in [[424,s*12,421,15,22,24,2.8],[431,s*24,398,11.5,21,21.5,3.3],[447,s*31.5,357,9.2,20.3,20.3,3.8],[486,s*38,280,8.4,18.6,18.6,4],[524,s*44,201,7.8,16.4,16.4,4],[557,s*50,136,7,14,14,4],[580,s*54.5,90,5.6,12.2,12.2,3.6],[590,s*56,68,5,11.5,11.5,3]]],n=30)
    A,B=bl(1),bl(-1); D1=cylS(FA+V(0,50,0),FA+V(0,60.5,0),12.5,1.5);D2=cylS(FA-V(0,50,0),FA-V(0,60.5,0),12.5,1.5)
    p=HB-HU*326+HP*30; bossb=box(p-HP*11+V(0,46,0),HU,(0,1,0),(37,8.5,7),3)
    def f(P):
        d=smin(A(P),B(P),12); d=smin(d,crown(P),12); d=smin(d,D1(P),4);d=smin(d,D2(P),4);d=smin(d,bossb(P),6)
        wh=np.hypot(P[:,0]-FA[0],P[:,2]-FA[2])
        d=smax(d,-np.maximum(np.abs(P[:,1])-21.5,wh-(RT+7)),6)
        d=smax(d,-np.maximum(np.abs(P[:,1])-50,wh-18),1)
        d=smax(d,(P-HB)@HU+1,.6)
        return smax(d,-np.where(np.abs(P[:,1])>45,wh-6.3,9),.5)
    return f
def build_frame():
    k=inspect.getsource(frame_sdf)+inspect.getsource(stay)+repr((OUT,INN,AX)); p=MATS['paint']
    fr=sdf('Frame',frame_sdf(),(-446,-90,-32),(452,90,576),2.0,10**7,p,'Frame',k+'b',ne=1.8)
    fk=sdf('Fork',fork_sdf(),(392,-70,48),(620,70,440),1.7,10**7,p,'Steer',inspect.getsource(fork_sdf),ne=1.6)
    M=MATS; d=nrm(wv(350,0,428)-wv(86,0,102)); n=V(-d[2],0,d[0])
    # POLYGON wordmark: baseline runs along the down tube
    a0=wv(86,0,102); wc=lambda u,v:a0+d*u+n*v
    W,H=348.,36.; cc=wc((178+1530)/8,40-181/4)
    decal('deco_fr_R',fr,cc-V(0,30,0),d,n,W,H,M['logo'],off=.12,facing=.05,depth=40)
    decal('deco_fr_L',fr,cc+V(0,30,0),-d,n,W,H,M['logo'],off=.12,facing=.05,depth=40)
    decal('deco_fr_hb',fr,HT-HU*48+HP*24,V(0,1,0),HU,24,24,M['badge'],off=.12,facing=.3,depth=30)
    for s in(1,-1): decal('deco_fk%d'%s,fk,V(*fkp((456,s*42,339))),V(s*-1,0,0),V(0,0,1),14,14,M['badge'],off=.12,facing=.3,depth=20)
    return fr,fk
