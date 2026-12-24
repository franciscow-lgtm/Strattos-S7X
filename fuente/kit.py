"""Piezas propias del cuadro según el plano del manual de la Strattos (págs. 3 y 4):
1 fusible SRAM UDH · 3 y 4 abrazadera del desviador · 5, 6 y 7 cuña de la tija"""
from cambio import *
from geo import *
HB_=V(-419.3,0,47.5)
def udh_sdf(g=0.):
    """fusible: disco que entra por dentro de la puntera, cuello por fuera hasta el perno del cambio. g = holgura"""
    a=np.array([RA[0],RA[2]]);b=np.array([HB_[0],HB_[2]])
    def f(P):
        x,y,z=P[:,0],P[:,1],P[:,2]; ra=np.hypot(x-a[0],z-a[1]); rb=np.hypot(x-b[0],z-b[1]); q=np.stack([x,z],1)
        t=np.clip(((q-a)@(b-a))/((b-a)@(b-a)),0,1); eje=np.linalg.norm(q-a-t[:,None]*(b-a),axis=1); cuello=eje-(10.5-1.6*np.sin(np.pi*np.minimum(1,t*1.15))-1.0*t)
        capa=lambda y0,y1:np.abs(y-(y0+y1)/2)-abs(y1-y0)/2
        disco=smax(ra-13.2,capa(-74.4,-69.8),.5); brazo=smax(smax(cuello,capa(-79.1,-71.3),.7),15.2-ra,.6); une=smax(cuello,capa(-74.4,-71.3),.4)
        tope=box((-428.6,-75.4,52.4),(math.cos(.5),0,math.sin(.5)),(0,1,0),(3.4,2.9,2.8),.6)(P); barril=smax(ra-8.6,capa(-82.1,-73),.3)
        d=smin(smin(disco,une,.8),brazo,.8); d=smin(d,tope,1.2); d=np.minimum(d,barril)-g
        return d if g else smax(smax(d,5.1-rb,.4),6.2-ra,.4)
    return f
def piezas():
    M=MATS; k=inspect.getsource(udh_sdf); g='Frame'
    sdf('kit_udh',udh_sdf(),(-436,-85,34),(-392,-66,90),.35,14000,M['anod'],g,k)
    lathe('kit_udhp',[(0,-.6),(4.6,-.6),(4.7,1.5),(5.2,1.9),(9.6,1.9),(10.8,1.2),(11.2,.2),(11.2,0),(0,0)],M['anod'],g,V(RA[0],-82.3,RA[2]),V(0,-1,0),72,smooth=30)
    lathe('kit_udhp_h',[(0,-.4),(4.5,-.4),(4.6,1.7)],M['hole'],g,V(RA[0],-82.3,RA[2]),V(0,-1,0),6,smooth=5)
    # abrazadera del desviador: placa contra el tubo y ala con ranura
    u=SU; n=nrm(V(.42,-.9,0)-u*(V(.42,-.9,0)@u)); w=np.cross(n,u); w=w*np.sign(w[0]); c=V(-31,-15.4,126)+w*2.5
    def abr(P):
        base=box(c+n*.6,w,n,(9.6,2.3,21),1.1)(P); q=P-V(-31.7,-25.4,126); y=q[:,1]; h=q@u; x=q@SP
        ala=smax(smax(np.abs(x)-1.45,np.abs(h)-17+np.maximum(0,-y-3)*.35,.7),np.abs(y)-9.6,1.); d=smin(ala,base,2.2)
        ran=np.hypot(np.maximum(np.abs(h)-7.5,0),y+.6)-2.75; d=smax(d,-np.maximum(ran,np.abs(x)-4),.4)
        for s in(1,-1): r=P-(c+w*4.6+u*12*s); t=r@n; d=smax(d,-(np.linalg.norm(r-t[:,None]*n,axis=1)-np.where(t>1.2,4.3,2.7)),.3)
        return d
    sdf('kit_fdcl',abr,c-V(32,30,30),c+V(32,30,30),.4,12000,M['anod'],g,inspect.getsource(piezas))
    for i,s in enumerate((1,-1)): tornillo('kit_fdb%d'%i,c+w*4.6+u*12*s+n*1.2,n,4.1,2.1,M['steel'],1.75,11)
    # cuña de la tija, por delante del tubo
    a0=PP+PS*14.2-PU*9
    def blo(P):
        q=P-a0;a=q@PS;b=q@PU;y=q[:,1]; d=smax(smax(smax(-a,a-13+.16*(b+9),1.),np.abs(b)-9,1.),np.abs(y)-8.6-.05*a,1.2)
        d=smax(d,-(np.hypot((P-PP)@PS,y)-13.75),.5); d=smax(d,-(np.hypot(np.maximum(np.abs(a-6.5)-1.6,0),y)-2.9),.4); return smax(d,-(np.hypot(a-7.5,b+7.5)-5.6),.4)
    sdf('kit_c7',blo,a0-V(26,14,24),a0+V(28,14,24),.35,9000,M['anod'],g,inspect.getsource(piezas))
    e=a0+PS*7.5-PU*13; bar=lambda P:smax(smax(np.hypot((P-e)@PS,(P-e)@PU)-5.3,np.abs(P[:,1])-8,.6),-(np.hypot((P-e)@PS,P[:,1])-2.4),.3)
    sdf('kit_c6',bar,e-V(12,12,12),e+V(12,12,12),.3,5000,M['steel'],g,inspect.getsource(piezas))
    tornillo('kit_c5',a0+PS*7-PU*38,-PU,4.2,5,M['steel'],2.05,35)
