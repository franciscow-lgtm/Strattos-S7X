from geo import *
import inspect
from frame import *
X_,Y_,Z_=V(1,0,0),V(0,1,0),V(0,0,1)
def XZ(o): return basis(o,(1,0,0),(0,0,1))   # local z -> -Y (drive side out)
PITCH=12.7
def sprocket_outline(N,phase,tip=3.6,root=3.95):
    R=PITCH/2/math.sin(math.pi/N); pts=[]
    for i in range(N):
        a=phase+2*math.pi*i/N   # tooth centre
        h=math.pi/N
        # flank from roller seat to tip
        for da,r in [(-h,R-root),(-h*.62,R-root*.86),(-h*.44,R-root*.25),(-h*.33,R+tip*.35),(-h*.16,R+tip*.9),(h*.16,R+tip*.9),(h*.33,R+tip*.35),(h*.44,R-root*.25),(h*.62,R-root*.86)]:
            pts.append((r*math.cos(a+da),r*math.sin(a+da)))
    return np.array(pts)
def sector(r0,r1,a0,a1,n=10,rr=2):
    t=np.linspace(a0,a1,n); o=np.stack([r1*np.cos(t),r1*np.sin(t)],1); i=np.stack([r0*np.cos(t[::-1]),r0*np.sin(t[::-1])],1)
    return rpoly(np.r_[o,i],rr,4)
# ---------------- wheels
def wheel(front):
    C=FA if front else RA; g='FrontWheel' if front else 'RearWheel'; M=MATS; n=g
    c=C
    rim=[(311,9.4),(316.4,10.2),(316.9,11.2),(316.2,12),(308,12.4),(299,12),(291.5,9.6),(287.4,5.6),(286.2,0),(287.4,-5.6),(291.5,-9.6),(299,-12),(308,-12.4),(316.2,-12),(316.9,-11.2),(316.4,-10.2),(311,-9.4),(309.8,0)]
    lathe(n+'_rim',rim,M['rim'],g,c,(0,1,0),144,closed=True,smooth=50)
    R0=RT-15.6; a=np.linspace(math.radians(-52),math.radians(232),41); pf=[]
    for t in a:
        k=1+.018*max(0,math.sin(t))**6; pf.append((R0+15.6*k*math.sin(t),15.7*math.cos(t)))
    lathe(n+'_tyre',pf,M['tyre'],g,c,(0,1,0),180,uvrep=(110,1),smooth=60)
    for s in(1,-1):   # side label
        aa=np.linspace(math.radians(-24),math.radians(20),9); q=[(R0+15.82*math.sin(t),s*15.92*math.cos(t)) for t in aa]
        o=lathe(n+'_label%d'%s,q,M['tyre_label'],g,c,(0,1,0),180,uvrep=(3,1),smooth=80)
        l=o.data.uv_layers['UVMap'].data
        P=[v.co.copy() for v in o.data.vertices]
        import numpy as _n
        k=9; uv=[]
        for lo in o.data.loops:
            i,j=divmod(lo.vertex_index,k); uv.append((-s*i/180*2,j/(k-1)))
        setuv_loops(o,uv)
        # outward normals
        me=o.data; nn=[]
        cc=c*S
        for lo in me.loops:
            v=_n.array(me.vertices[lo.vertex_index].co)-cc; rd=_n.array([v[0],0,v[2]]);rd=rd/_n.linalg.norm(rd); w=v-rd*R0*S; nn.append((w/_n.linalg.norm(w)).tolist())
        f0=me.polygons[0]; 
        if f0.normal.dot(Vector(nn[0]))<0: me.flip_normals(); nn=[]; 
        if not nn:
            for lo in me.loops:
                v=_n.array(me.vertices[lo.vertex_index].co)-cc; rd=_n.array([v[0],0,v[2]]);rd=rd/_n.linalg.norm(rd); w=v-rd*R0*S; nn.append((w/_n.linalg.norm(w)).tolist())
        me.normals_split_custom_set(nn)
    # hub
    if front: E=50;fl=[(-34,20),(23.5,21)];ry=35
    else: E=71;fl=[(-20,23),(35,22)];ry=55.3
    b=11.5 if front else 14
    p=[(6.2,-E),(9.5,-E),(9.8,-E+1),(9.8,fl[0][0]-7),(b+2.5,fl[0][0]-5),(b+4,fl[0][0]-3),(fl[0][1]+3.6,fl[0][0]-1.7),(fl[0][1]+4,fl[0][0]),(fl[0][1]+3.6,fl[0][0]+1.7),(b+4,fl[0][0]+3),(b,fl[0][0]+12),(b,fl[1][0]-12),(b+4,fl[1][0]-3),(fl[1][1]+3.6,fl[1][0]-1.7),(fl[1][1]+4,fl[1][0]),(fl[1][1]+3.6,fl[1][0]+1.7),(17.5,fl[1][0]+3),(17.5,ry-3),(16.6,ry-2),(16.6,ry+3),(9.8,ry+3.2),(9.8,E-1),(9.5,E),(6.2,E)]
    lathe(n+'_hub',p[::-1],M['hub'],g,c,(0,1,0),64,smooth=30)
    ring(n+'_cap1',c+V(0,-E+3,0),Y_,6.3,10.4,6,M['alu_d'],g); ring(n+'_cap2',c+V(0,E-3,0),Y_,6.3,10.4,6,M['alu_d'],g)
    k=0; ph=.13
    for si,(fy,fr) in enumerate(fl):
        for j in range(12):
            rim_a=math.radians(30*j+15*si)+ph; hub_a=rim_a+math.radians(60 if j%2==0 else -60)
            e=(1 if j%2==0 else -1)*1.9*(1 if fy>0 else -1)
            h=c+V(fr*math.cos(hub_a),fy+e,fr*math.sin(hub_a)); r=c+V(286*math.cos(rim_a),math.copysign(1.6,fy),286*math.sin(rim_a)); d=nrm(r-h)
            h0=c+V(fr*math.cos(hub_a),fy-e,fr*math.sin(hub_a))
            L=np.linalg.norm(r-h)
            C_=np.array([h0,h0+(h-h0)*.75,h+d*1.2,h+d*12,h+d*30,h+d*45,r-d*40,r-d*25,r-d*1])
            sweep(n+'_spoke',C_,[1,1,1,1,1,.62,.62,1,1],M['spoke'],g,seg=8,r2=[1,1,1,1,1,1.15,1.15,1,1],smooth=80,up=Y_)
            cyl(n+'_nip',r+d*2,r-d*11,1.9,M['nipple'],g,8,.3); cyl(n+'_head',h0,h0+nrm(h0-h)*1.0,2.1,M['spoke'],g,8,.4)
    # valve opposite
    va=ph+math.radians(7.5)+math.pi*1.5; vd=V(math.cos(va),0,math.sin(va)); vo=c+vd*286
    cyl(n+'_v1',vo+vd*2,vo-vd*34,3,M['hub'],g,12);cyl(n+'_v2',vo-vd*1,vo-vd*4.5,6,M['hub'],g,20);cyl(n+'_v3',vo-vd*33,vo-vd*42,2.2,M['brass'],g,10);cyl(n+'_v4',vo-vd*20,vo-vd*44,3.7,M['hub'],g,12)
    # rotor 160 centre-lock
    m=basis(c+V(0,ry,0),(1,0,0),(0,0,-1)); K=36
    wave=[]
    for t in np.linspace(0,2*np.pi,240,endpoint=False): wave.append(((80-.55*(1+math.cos(24*t)))*math.cos(t),(80-.55*(1+math.cos(24*t)))*math.sin(t)))
    holes=[circ(64.8+.8*math.cos(0),96)]
    for i in range(24):
        a0=2*np.pi*i/24
        for (r,da,rr) in[(75.3,0.02,1.9),(71.5,.09,2.3),(68.2,.16,1.7)]: 
            holes.append(circ(rr,12,(r*math.cos(a0+da),r*math.sin(a0+da))))
        sl=np.array([(73.2,-.075),(76.6,-.105),(70.0,-.02),(67.4,-.05)])
    plate(n+'_rotor',[wave]+holes,1.8,M['rotor'],g,m,.12)
    for i in range(8):
        t=2*np.pi*i/8; cl=np.array([(r*math.cos(t+.55*((r-20)/48)**1.4),r*math.sin(t+.55*((r-20)/48)**1.4)) for r in np.linspace(20,68,9)]); T_=np.gradient(cl,axis=0);T_/=np.linalg.norm(T_,axis=1)[:,None];N_=np.stack([-T_[:,1],T_[:,0]],1); hw=np.interp(np.linspace(0,1,9),[0,.25,.8,1],[4.5,2.4,2.3,4.2])[:,None]
        plate(n+'_rarm',[np.r_[cl+N_*hw,(cl-N_*hw)[::-1]]],1.8,M['rotor'],g,m,.12)
    ring(n+'_rc',c+V(0,ry,0),Y_,15,23,4,M['rotor_arm'],g); 
    lathe(n+'_lock',[(11.5,ry+1.5),(20.5,ry+1.5),(21.5,ry+2.6),(21.5,ry+4.0),(19.5,ry+5),(11.5,ry+5)],M['lockring'],g,c,Y_,48,closed=True,mod=lambda t,p:np.where(p[:,0]>21,-.35*(math.sin(48*t/2)>0),0))
    # thru axle
    gg='Steer' if front else 'Frame'
    cyl(n+'_axle',c+V(0,-E-9,0),c+V(0,E+9.6,0),6,M['alu_d'],gg,24); bolt(n+'_axh',c+V(0,E+8.8,0),Y_,9.5,2.6,M['alu_d'],gg,hexr=3.4)
    if front: bolt(n+'_axh2',c-V(0,E+8.6,0),-Y_,6,.6,M['alu_d'],gg,hexr=3.4)
# ---------------- drivetrain
COGS=[11,12,13,14,15,17,19,21,24,27,30,34]; COGY=lambda i:-63.6+i*3.52
CI=5; RY,CY0=-48.4,-41.0
rp=lambda N:N*PITCH/2/math.pi
G2=np.array([-383.,-14.]); CAGE=81.; NG=11;NT=13
def tang(c1,r1,s1,c2,r2,s2):
    D=c2-c1;L=np.linalg.norm(D);th=math.atan2(D[1],D[0])+math.asin((s1*r1-s2*r2)/L);d=np.array([math.cos(th),math.sin(th)]);n=np.array([d[1],-d[0]])
    return c1+s1*r1*n,c2+s2*r2*n
def chain_path(phi):
    T2=G2+CAGE*np.array([math.cos(phi),math.sin(phi)])
    cs=[(np.zeros(2),rp(50),-1,RY),(T2,rp(NT),-1,COGY(CI)),(G2,rp(NG),1,COGY(CI)),(np.array([RA[0],RA[2]]),rp(COGS[CI]),-1,COGY(CI))]
    pts=[];ent=[];tot=0
    tg=[tang(*cs[i][:3],*cs[(i+1)%4][:3]) for i in range(4)]
    for i in range(4):
        c,r,s,y=cs[i]; p_in=tg[i-1][1];p_out=tg[i][0]; a0=math.atan2(*(p_in-c)[::-1]);a1=math.atan2(*(p_out-c)[::-1]); da=(s*(a1-a0))%(2*math.pi)
        ent.append((tot,a0,s,c,r)); ns=max(4,int(da*r/1.0))
        for t in np.linspace(0,1,ns): pts.append((*(c+r*np.array([math.cos(a0+s*da*t),math.sin(a0+s*da*t)])),y,tot+da*r*t))
        tot+=da*r; q=tg[i][1]; L=np.linalg.norm(q-p_out); y2=cs[(i+1)%4][3]
        for t in np.linspace(0,1,30)[1:-1]: pts.append((*(p_out+(q-p_out)*t),y+(y2-y)*t,tot+L*t))
        tot+=L
    return np.array(pts),tot,ent,T2
def solve_chain():
    best=None
    for phi in np.linspace(math.radians(-112),math.radians(-55),500):
        L=chain_path(phi)[1]/PITCH; k=2*round(L/2); e=abs(L-k)
        tgt=abs(phi-math.radians(-82)); 
        if e<.03 and (best is None or tgt<best[0]): best=(tgt,phi,k)
    phi,k=best[1:]
    from scipy.optimize import brentq
    phi=brentq(lambda p:chain_path(p)[1]/PITCH-k,phi-.03,phi+.03); return phi,k
def drivetrain():
    M=MATS; phi,NL=solve_chain(); P,L,ent,T2=chain_path(phi); print('chain links',NL,'cage angle',math.degrees(phi))
    # tooth phases: teeth centred between pins
    def phase(i,N):
        s0,a0,s,c,r=ent[i]; k=math.ceil(s0/PITCH)*PITCH-s0; return a0+s*(k/r+math.pi/N)
    # chain
    f=lambda s:np.stack([np.interp(s%L,np.r_[P[:,3],L],np.r_[P[:,i],P[0,i]]) for i in (0,2,1)],-1)
    def pea(h,r,w,off=0):
        a=[];t0=math.acos((r-w/2)/r) if False else .9
        for t in np.linspace(t0,2*math.pi-t0,14): a.append((-h/2-r*math.cos(t)*1.0+0,0+r*math.sin(t)))
        L_=np.array([(-h/2-r*math.cos(t)*-1*-1,r*math.sin(t)) for t in np.linspace(-(math.pi-t0),math.pi-t0,14)])
        left=[(-h/2+r*math.cos(t),r*math.sin(t)) for t in np.linspace(t0,2*math.pi-t0,14)]
        right=[(h/2-r*math.cos(t),-r*math.sin(t)) for t in np.linspace(t0,2*math.pi-t0,14)]
        return rpoly(np.r_[left[:1],left[1:-1],left[-1:],[(0,-w/2)],right,[(0,w/2)]],.8,2)
    protos=[]
    for kind in(0,1):
        obs=[]; y=(2.55,1.0) if kind else (1.62,.95)
        for sg in(1,-1):
            obs.append(plate('l',[pea(PITCH,4.15 if kind else 4.3,5.6)],y[1],M['chain_o'] if kind else M['chain_i'],'x',basis(V(0,sg*y[0],0),(1,0,0),(0,0,1)),.22,res=0))
        for e in(-.5,.5):
            if kind: obs.append(cyl('l',V(e*PITCH,-3.15,0),V(e*PITCH,3.15,0),1.85,M['chain_i'],'x',10,.2))
            else: obs.append(cyl('l',V(e*PITCH,-1.2,0),V(e*PITCH,1.2,0),3.85,M['chain_i'],'x',14,.1))
        for o in obs: OBJ.remove(o)
        bpy.ops.object.select_all(action='DESELECT')
        for o in obs:o.select_set(True)
        bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();protos.append(obs[0].data);bpy.data.objects.remove(obs[0]) 
    for i in range(NL):
        a,b=f(np.array([i*PITCH]))[0],f(np.array([(i+1)*PITCH]))[0]; m=basis((a+b)/2,b-a,Y_)
        # local X along chain, local Y = +Y
        me=protos[i%2]; o=bpy.data.objects.new('link_%03d'%i,me);bpy.context.collection.objects.link(o)
        o.matrix_world=Matrix([[*m[0,:3],m[0,3]*S],[*m[1,:3],m[1,3]*S],[*m[2,:3],m[2,3]*S],[0,0,0,1]]); o['group']='Chain'; OBJ.append(o)
    np.savez('salida/chain.npz',P=P,L=L,N=NL)
    import json; json.dump({'L':L,'n':NL,'path':np.round(P[::2],2).tolist(),'teeth':{'ring':50,'cog':COGS[CI],'guide':NG,'tension':NT},'T2':T2.tolist(),'G2':G2.tolist()},open('salida/chain.json','w'))
    # cassette
    ph=phase(3,COGS[CI])
    for i,N in enumerate(COGS):
        y=COGY(i); R=rp(N); holes=[]
        if N>=19:
            holes=[circ(17.5,40)]; k=6 if N<27 else 9; r1=R-9.5; r0=22.5
            if r1-r0>4: holes+=[sector(r0,r1,2*np.pi*j/k+.16+i*.12,2*np.pi*(j+1)/k-.16+i*.12,8,2.5) for j in range(k)]
        else: holes=[circ(min(17.5,R-7.5),40)]
        m=XZ(RA+V(0,y,0)); plate('cog%d'%N,[sprocket_outline(N,ph+(0 if N==COGS[CI] else i*.21),2.9)]+holes,1.65,M['cassette'],'RearWheel',m,.2,smooth=18)
        if i<11: ring('cogsp%d'%N,RA+V(0,y+1.76,0),Y_,16,min(R-6.6,20.5),1.9,M['alu_d'],'RearWheel',40,.1)
    cyl('freehub',RA+V(0,-61,0),RA+V(0,-22,0),16.6,M['alu_d'],'RearWheel',48)
    lathe('cass_lock',[(10.6,-66.8),(16.5,-66.8),(17.3,-66),(17.3,-64.6),(10.6,-64.6)],M['alu'],'RearWheel',RA,Y_,48,closed=True,mod=lambda t,p:np.where(p[:,0]<11,.5*(math.sin(12*t)>0),0))
    # chainrings (bolt spider at 110 BCD)
    AR=math.radians(-12.5); bolts=[AR+math.radians(q) for q in(57,128,-128,-57)]
    ph=phase(0,50); R=rp(50)
    m=XZ(V(0,RY,0)); inner=[]
    for t in np.linspace(0,2*np.pi,360,endpoint=False):
        d=min(abs((t-b+np.pi)%(2*np.pi)-np.pi) for b in bolts); r=81-31*np.clip(1-(d/.34)**3,0,1) if d<.34 else 81; inner.append((r*math.cos(t),r*math.sin(t)))
    plate('ring50',[sprocket_outline(50,ph,3.0),rpoly(inner,.1,1)],2.4,M['ring'],'Crank',m,.35)
    # outer cosmetic web of the big ring
    prof=[(72,-RY-1.2),(93.5,-RY+1.1),(94.4,-RY+1.7),(93,-RY+3.9),(89.5,-RY+4.5),(87.2,-RY+4.0),(72,-RY+.6),(70.8,-RY-.3)]
    lathe('ring50_web',[(r,h) for r,h in prof],M['crank'],'Crank',V(0,0,0),(0,-1,0),180,closed=True,smooth=45)
    m=XZ(V(0,CY0,0)); inn=[]
    for t in np.linspace(0,2*np.pi,360,endpoint=False):
        d=min(abs((t-b+np.pi)%(2*np.pi)-np.pi) for b in bolts); r=58-9*np.clip(1-(d/.2)**3,0,1) if d<.2 else 58; inn.append((r*math.cos(t),r*math.sin(t)))
    plate('ring34',[sprocket_outline(34,.05,3.0),inn],2.2,M['ring_in'],'Crank',m,.3)
    # crank arms (SDF)
    def arm(sgn,ang):
        d=V(math.cos(ang),0,math.sin(ang)); y=lambda v:V(0,sgn*v,0)
        body=Loft([[*(y(58)-d*2),9.5,19.5,19.5,2.6],[*(y(58.5)+d*22),9.4,20,20,3.4],[*(y(61)+d*70),8.4,18,18,4],[*(y(64.5)+d*130),7.4,15.6,15.6,4.2],[*(y(66)+d*166),6.8,14.6,14.6,3.6],[*(y(66)+d*174),6.6,14,14,2.4]],n=16)
        end=cylS(y(59.6)+d*172.5,y(72.6)+d*172.5,14.2,2); hub=cylS(y(46.5),y(67),20.5,2.5); hole=cylS(y(50)+d*172.5,y(80)+d*172.5,7.1,.3); bore=cylS(y(63.5),y(80),12.3 if sgn<0 else 11,.3)
        sp=[]
        if sgn<0:
            for b in bolts:
                e=V(math.cos(b),0,math.sin(b)); sp.append(Loft([[*(y(54)+e*4),9.5,17,17,1.7],[*(y(53)+e*30),8,14.5,14.5,1.45],[*(y(51)+e*58),5.4,19,19,1.3],[*(y(50)+e*98),4.2,33,33,1.25]],n=10))
        def f(P):
            q=smin(body(P),hub(P),6);q=smin(q,end(P),3)
            for z in sp:q=smin(q,z(P),9)
            if sgn<0:
                q=smax(q,-(np.abs(P[:,1])-48.6),.8); rr=np.hypot(P[:,0],P[:,2]); al=(P@d>40)&(np.abs(np.cross(P,d)[:,1])<22)&(np.abs(P[:,1])>52); q=np.where(al,q,smax(q,rr-88,1.2))
            q=smax(q,-hole(P),.5);return smax(q,-bore(P),.5)
        return f
    src=inspect.getsource(drivetrain)
    h=100
    a=sdf('ArmR',arm(-1,AR),(-95,-76,-95),(180,-44,95),.8,26000,M['crank'],'Crank',src[src.index('def arm'):src.index("src=")])
    b=sdf('ArmL',arm(1,AR+math.pi),(-185,44,-25),(25,76,95),.8,12000,M['crank'],'Crank',src[src.index('def arm'):src.index("src=")])
    cyl('spindle',V(0,-64,0),V(0,68.5,0),12,M['alu_d'],'Crank',40); bolt('crcap',V(0,-63.4,0),-Y_,12,1.2,M['alu_d'],'Crank',hexr=4)
    lathe('crcapL',[(0,64.5),(9.6,64.5),(10.4,65.3),(10.4,66.8),(8,67.6),(5,66.6),(0,66.6)][::-1],M['plastic'],'Crank',V(0,0,0),Y_,32)
    dL=V(math.cos(AR+math.pi),0,math.sin(AR+math.pi))
    for t in(1,-1): cyl('pinch',V(0,54+7*0,0)+V(0,6*t,0)-dL*17+V(-dL[2],0,dL[0])*-19,V(0,54,0)+V(0,6*t,0)-dL*17+V(-dL[2],0,dL[0])*-5,2.7,M['steel'],'Crank',12)
    for b_ in bolts:
        e=V(math.cos(b_),0,math.sin(b_)); cyl('rb',V(0,-42.6,0)+e*55,V(0,-38.2,0)+e*55,4.6,M['steel'],'Crank',20)
        cyl('rb2',V(0,-49.6,0)+e*55,V(0,-40,0)+e*55,5.4,M['crank'],'Crank',20)
    for s in(1,-1): ring('bbcup%d'%s,V(0,s*44.6,0),Y_,12,21.5,3.2,M['plastic'],'Frame',48)
    # pulleys
    for nm,N,c2,i in(('G',NG,G2,2),('T',NT,T2,1)):
        c=V(c2[0],COGY(CI),c2[1]); g='Pulley'+nm
        k=5; hs=[circ(5.4,24)]+[sector(8.2,rp(N)-6.3,2*np.pi*j/k+.22,2*np.pi*(j+1)/k-.22,6,1.6) for j in range(k)]
        plate('pul'+nm,[sprocket_outline(N,phase(i,N),2.6)]+hs,2.3,M['plastic'],g,XZ(c),.3)
        ring('pulb'+nm,c,Y_,2.5,5.6,5.2,M['steel'],g,24)
        for s in(1,-1): bolt('pulx%s%d'%(nm,s),c+V(0,s*4.8,0),V(0,s,0),4.3 if s<0 else 3.4,1.6,M['steel'],'Frame',hexr=1.6)
    # RD (R7150 shape)
    yc=COGY(CI); g3=V(G2[0],yc,G2[1]);t3=V(T2[0],yc,T2[1]);d=nrm(t3-g3);n=nrm(np.cross(d,Y_)); n=n if n[0]>0 else -n
    q=lambda a,b,y:g3+d*a+n*b+V(0,y,0)
    plate('cageI',[rpoly([(-9,-7),(-2,-11),(14,-8),(CAGE-12,-8),(CAGE+4,-11),(CAGE+11,-3),(CAGE+9,9),(CAGE-2,11),(CAGE-14,3),(16,5),(0,11),(-9,7)],4,4)],1.8,M['cage'],'Frame',basis(q(0,0,4.0),d,n),.5)
    foot=rpoly([(CAGE-26,-7),(CAGE-10,-10),(CAGE+12,-24),(CAGE+24,-22),(CAGE+26,-14),(CAGE+20,12),(CAGE+8,17),(CAGE-6,12),(CAGE-22,4)],[6,8,5,4,4,5,8,8,6],5); win=rpoly([(CAGE-4,-8),(CAGE+13,-17),(CAGE+18,-14),(CAGE+13,8),(CAGE+9.5,-5)],3,4)
    plate('cageO',[foot,win],2.4,M['rd'],'Frame',basis(q(0,0,-4.8),d,n),.7)
    H=V(-430,-79.5,43)
    def rdf():
        arm=Loft([[*q(-20,-6,-19),7,9,9,2.6],[*q(-6,14,-17),7,12,11,2.8],[*q(18,20,-13),6,11,10,2.8],[*q(42,8,-9.5),4.6,8.5,8.5,2.8],[*q(CAGE-14,0,-6.6),3,8,8,2.8],[*q(CAGE+6,3,-5.2),1.8,7,7,2.6]],n=22)
        pk=cylS(q(0,0,-7),q(0,0,-26),14.5,3.5)
        link=Loft([[-441,-86,22,9.5,15,15,3],[-420,-84,22,9,13,13,3],[-398,-78,19,9.5,12,12,3],[-380,-72,8,10,13,13,2.8]],n=14)
        blk=box((-450,-84,12),(math.cos(.12),0,math.sin(.12)),Y_,(24,13,21),6); cov=box((-452,-97,10),(math.cos(.12),0,math.sin(.12)),Y_,(15,3,12),3)
        bk=cylS(H+V(0,3,0),H+V(0,-9,0),10.5,2.5); bk2=cylS(V(-457,-74,33),V(-457,-90,33),10,2.5); br=box((-444,-79,39),(1,0,.36),Y_,(17,5.5,8.5),3)
        def f(P):
            b=smin(blk(P),smin(link(P),br(P),5),4); b=smin(b,smin(bk(P),bk2(P),2),3); b=smin(b,cov(P),1.5); b=smin(b,smin(arm(P),pk(P),7),4); return b
        return f
    sdf('RD',rdf(),(-485,-112,-140),(-345,-44,62),1.0,10**7,M['rd'],'Frame',inspect.getsource(drivetrain).split('def rdf')[1][:1700]+str(phi))
    bolt('rdb',H+V(0,-8.8,0),-Y_,7,1.6,M['alu'],'Frame',hexr=2.6); bolt('rdb2',V(-457,-89.8,33),-Y_,6.2,1.6,M['alu'],'Frame',hexr=2.4)
    # Di2 wire
    sweep('rdwire',spline([(-398,-70,66),(-408,-66,50),(-420,-66,34),(-434,-70,22)],24),1.35,M['rubber'],'Frame',8)
    # FD
    fa=[math.radians(q) for q in np.linspace(88,147,18)]
    for y,r0,r1 in((RY-6.8,rp(50)+3.2,rp(50)+13.5),(RY+7.4,rp(50)-9,rp(50)+13.5)):
        o_=[(r1*math.cos(t),r1*math.sin(t)) for t in fa]; i_=[(r0*math.cos(t),r0*math.sin(t)) for t in fa[::-1]]
        plate('fdcage',[rpoly(np.r_[o_,i_],3.5,4)],1.4,M['cage'],'Frame',XZ(V(0,y,0)),.35)
    for t in(fa[0]+.05,fa[-1]-.05):
        e=V(math.cos(t),0,math.sin(t)); pc=e*(rp(50)+11)+V(0,RY+.3,0); mm=basis(pc,(0,1,0),V(-math.sin(t),0,math.cos(t))); plate('fdbr',[rpoly([(-7.6,-4),(7.6,-4),(7.6,4),(-7.6,4)],1,3)],1.4,M['cage'],'Frame',mm,.3)
    q=SU*158
    def fdf():
        b=box(q+V(-6,-31,2),SU,(0,1,0),(27,12,18),6); arm_=Loft([[*(q+V(3,-33,-8)),8,7,7,3],[*(q+V(5,-41,-18)),6,6,6,3],[*(V(-26,RY+6,rp(50)+9)),4,5,5,3]],n=8); mt=box(q+V(-2,-20,-6),SU,(0,1,0),(17,5,9),2.5)
        nose=box(q+V(-3,-40,6),SU,(0,1,0),(17,7,11),4)
        return lambda P:smin(smin(smin(b(P),nose(P),2.5),arm_(P),4),mt(P),3)
    sdf('FD',fdf(),(-105,-64,90),(8,-12,200),.95,10**7,M['rd'],'Frame',inspect.getsource(drivetrain).split('def fdf')[1][:700])
    bolt('fdbolt',q+V(-8,-41.6,-2),-Y_,3.6,1,M['steel'],'Frame',hexr=1.7)
# ---------------- brakes
def caliper(nm,c,ax,up,g,ln):
    """c centre on rotor plane, ax = long axis, up = away from mount"""
    M=MATS; c=np.asarray(c,float); ax=nrm(ax);up=nrm(np.asarray(up,float)-ax*(np.asarray(up)@ax))
    def f(P):
        q=smin(b1(P),b2(P),6);q=smin(q,foot(P),4);q=smin(q,p1(P),3);q=smin(q,p2(P),3)
        return smax(q,-slot(P),.8)
    b1=box(c+V(0,10,0),ax,Y_,(26,9,15),5);b2=box(c-V(0,10,0),ax,Y_,(26,9,15),5);foot=box(c-up*15.5+V(0,3,0),ax,Y_,(36,12,4.5),3)
    p1=cylS(c+V(0,12,0),c+V(0,21,0),12.5,2);p2=cylS(c-V(0,12,0),c-V(0,20.5,0),12.5,2);slot=box(c-up*0,ax,Y_,(60,2.1,40),.5)
    e=V(44,30,44); o=sdf(nm,f,c-e,c+e,.6,9000,M['cal'],g,inspect.getsource(caliper)+ln)
    for s in(1,-1): box_=plate(nm+'_fin',[rpoly([(-15,-2),(15,-2),(15,14),(-15,14)],2,4)],1.6,M['alu'],g,basis(c+up*10+V(0,s*3.3,0),ax,up),.3)
    for k in range(4): plate(nm+'_f%d'%k,[rpoly([(-14,-6),(14,-6),(14,6),(-14,6)],1.5,3)],.9,M['alu'],g,basis(c+up*(16.5+k*2.1),ax,Y_),.2)
    for s in(1,-1): bolt(nm+'_b%d'%s,c+ax*s*31.5-up*11.2+V(0,3,0),up,4.6,3.2,M['steel'],g,hexr=2.2)
    cyl(nm+'_banjo',c-ax*26+up*6+V(0,9,0),c-ax*37+up*6+V(0,9,0),4.2,M['steel'],g,16); bolt(nm+'_bleed',c+ax*18+up*14+V(0,12,0),up,3,2.5,M['steel'],g,hexr=1.2)
    return c-ax*37+up*6+V(0,9,0)
def brakes():
    M=MATS; a=V(math.cos(.2),0,math.sin(.2))*-1
    c=V(-337,55.3,101.5); e=caliper('CalR',c,V(-math.cos(.19),0,math.sin(.19)),V(math.sin(.19),0,math.cos(.19)),'Frame','r')
    sweep('hoseR',spline([e,e+V(16,3,-1),e+V(36,5,-20),(-258,55,54)],20),2.5,M['hose'],'Frame',12)
    c=HB-HU*330+HP*(30-30); c[1]=35; e=caliper('CalF',c,-HU,-HP,'Steer','f')
    sweep('hoseF',spline([e,e+HU*16+V(0,2,0),e+HU*38+V(0,7,0)+HP*10,e+HU*56+V(0,8,0)+HP*22],20),2.5,M['hose'],'Steer',12)
# ---------------- cockpit
BARC=HT+HU*46+(HP*math.cos(math.radians(-7))+HU*math.sin(math.radians(7)))*0
_a=math.radians(18-7); SD=V(math.cos(_a),0,math.sin(_a)); SC=HT+HU*46.5; BARC=SC+SD*110
def bar_curve(s,n=170):
    p=[(0,0,0),(0,60,2),(1,120,5),(4,158,7),(14,182,9),(32,194,9),(54,198,6),(72,200,-4),(81,201,-22),(75,202,-50),(59,203.5,-75),(34,205,-98),(3,207,-117),(-46,209,-138)]
    return np.array([BARC+V(x,s*y,z) for x,y,z in spline(p,n)])
def cockpit():
    M=MATS; g='Steer'
    lathe('hs_top',[(15,0),(22.4,0),(22.7,1),(22.4,6),(20.5,11),(19.6,13.6),(15,13.6)],M['anod'],g,HT+HU*.6,HU,64,closed=True)
    for i in range(2): ring('spacer%d'%i,HT+HU*(17.0+6.1*i),HU,14.4,19.2,5.9,M['anod'],g,48,.5)
    cyl('steerer',HT-HU*10,HT+HU*67,14.2,M['plastic'],g,40); lathe('topcap',[(0,68.5),(3.6,68.5),(4.6,72.6),(15.5,72.6),(16.8,71.4),(16.8,69),(0,69)][::-1] and [(0,69),(16.8,69),(16.8,71.4),(15.5,72.6),(4.6,72.6),(3.6,69.6),(0,69.6)],M['anod'],g,HT,HU,48)
    cyl('tcb',HT+HU*69.5,HT+HU*72,3.4,M['steel'],g,6,.2)
    N=nrm(np.cross(SD,Y_))*-1; N=N if N[2]>0 else -N
    def sf():
        cl=cylS(SC-HU*18.5,SC+HU*18.5,19.4,2); body=Loft([[*(SC+SD*4),18,18,17,3.4],[*(SC+SD*30),17,17,16.5,4],[*(SC+SD*75),16.5,16,16,4],[*(BARC-SD*6),19.5,18,18,3.6]],n=12)
        bc=cylS(BARC-V(0,21,0),BARC+V(0,21,0),20.5,2); hb=cylS(BARC-V(0,40,0),BARC+V(0,40,0),15.9,.2); hs=cylS(SC-HU*60,SC+HU*60,14.3,.2)
        fl=box(BARC+SD*4,SD,Y_,(9,19.5,23),3)
        gap=box(BARC+SD*3.0,SD,Y_,(.7,40,40),.2); gb=box(SC-SD*20,SD,Y_,(9,1,30),.2)
        def f(P):
            q=smin(cl(P),body(P),6);q=smin(q,smin(bc(P),fl(P),3),5)
            for w in(hb,hs,gb):q=smax(q,-w(P),.5)
            return smax(q,-np.where(((P-BARC)@SD)<20,gap(P),9),.4)
        return f
    sdf('Stem',sf(),(330,-28,560),(505,28,650),.7,15000,M['anod'],g,inspect.getsource(sf))
    for a in(1,-1):
        for b in(1,-1): bolt('stb',BARC+SD*12.4+V(0,a*13.5,0)+N*b*18.2,SD,3.6,2.2,M['steel'],g,hexr=1.8)
    for b in(1,-1): bolt('stp',SC-SD*17+HU*b*10-V(0,8.5,0),-Y_,3.4,2,M['steel'],g,hexr=1.8)
    # bar
    for s in(1,-1):
        C=bar_curve(s); d=np.abs(C[:,1]); r=np.interp(d,[0,34,75,95],[15.9,15.9,12.2,11.9]); sweep('bar%d'%s,C,r,M['anod'],g,28)
        i0=int(np.argmax(d>72)); T=spline(C[i0:],420); 
        P_=21.
        def lap(i,s_,th):
            x=((s_/P_*1.0+ (th/(2*np.pi) if s>0 else 1-th/(2*np.pi)))%1); return 1.55*np.clip(x/.93,0,1)*np.clip((1-x)/.07,0,1)**.5-.2+np.where(s_<16,-.9,0)
        sweep('tape%d'%s,T,14.3,M['tape'],g,40,rfun=lap,uvrep=(1/24,3),smooth=70)
        F=T[:6]; sweep('tapef%d'%s,spline(C[i0-6:i0+14],12),14.9,M['tapeend'],g,32)
        e=T[-1];t=nrm(T[-1]-T[-3]); lathe('plug%d'%s,[(0,0),(15.8,0),(16,1),(15.6,3),(12,4.4),(0,4.9)],M['plastic'],g,e,t,32)
        # shifter
        o=BARC+V(62,s*199,2); f_=nrm(V(1,s*-.05,0)); u=nrm(np.cross(f_,V(0,1,0)))*1.; u=u if u[2]>0 else -u; l=V(0,s,0)
        Q=lambda a,b,c=0:o+f_*a+u*b+l*c
        def hood():
            H=Loft([[*Q(-17,2),16.4,16,17,2.4],[*Q(8,4),17,18,19,2.6],[*Q(38,9),15.8,19,19,2.7],[*Q(62,18),15.2,21,20,2.8],[*Q(80,34),14.6,19,18,2.8],[*Q(90,52),13.6,16.5,16.5,2.8],[*Q(94,62),12.4,14.5,14.5,2.6]],n=24,side=l)
            clampc=cylS(Q(-2,-14),Q(10,16),15.5,3)
            tip=ell(Q(94.5,60),f_,u,(14,12,11.5))
            def f(P): return smin(H(P),tip(P),5)
            return f
        def lever():
            br=Loft([[*Q(84,14),11,11,11,2.8],[*Q(93,2),10,7,8,2.8],[*Q(96,-20),9.5,4.4,4.8,2.8],[*Q(94.5,-50,2),9,3.6,4,2.6],[*Q(92.5,-76,5),8.4,3.2,3.4,2.5],[*Q(95,-94,8),7.4,3,3,2.4],[*Q(101,-107,10),5.5,2.4,2.4,2.2]],n=26,side=l)
            return br
        def btn():
            pd=poly2d(rpoly([(88,-14),(80,-22),(66,-38),(66,-56),(75,-78),(90,-97),(91,-60)],[4,8,9,12,14,3,8],5)); gp=poly2d([(60,-55.6),(96,-55.6),(96,-56.6),(60,-56.6)])
            def f(P):
                q=P-o;a_=q@f_;b_=q@u;c_=q@l; h=np.abs(c_-4.5)-5.2; e=pd(a_,b_)+3; return np.maximum(np.minimum(np.maximum(e,h+3),0)+np.hypot(np.maximum(e,0),np.maximum(h+3,0))-3,-gp(a_,b_))
            return f
        c0=Q(45,-15); e_=V(82,34,104); k=inspect.getsource(cockpit).split('def hood')[1][:3000]+str(s)
        lo=c0-e_;hi=c0+e_
        sdf('Hood%d'%s,hood(),lo,hi,.8,12000,M['hood'],g,k); sdf('Lever%d'%s,lever(),lo,hi,.7,8000,M['lever'],g,k); sdf('Btn%d'%s,btn(),lo,hi,.7,3000,M['plastic'],g,k)
        # hoses from tape to headset under stem
        a=C[i0-2]; h0=[a+V(-3,0,-12),a+V(-4,-s*18,-15),V(BARC[0]-6,s*30,BARC[2]-24),V(BARC[0]-36,s*13,BARC[2]-37),*( [HT+HP*30+HU*15+V(0,s*6,0),HT+HP*17+HU*6+V(0,s*5,0)])]
        sweep('hose%d'%s,spline(h0,40),2.5,M['hose'],g,12)
# ---------------- seat
SH=741.
def seat():
    M=MATS; g='Frame'
    top=PP+PU*186; cyl('post',PP-PU*10,top,13.6,M['anod'],g,48)
    c=top+PU*8-V(6,0,0); K=c+V(0,0,6)
    def h():
        L=Loft([[*(top-PU*28),13.6,13.6,13.6,2],[*(top-PU*8),13.6,14,14.5,2.1],[*(top+PU*3-V(3,0,0)),16,15,15,2.6],[*(c+V(0,0,1)),20,17,17,3]],n=10); B=box(K-V(0,0,2),X_,Y_,(20,26.5,6),3); r1=[cylS(K+V(-40,s*22,3.6),K+V(40,s*22,3.6),3.7,.2) for s in(1,-1)]
        def f(P):
            q=smin(L(P),B(P),6)
            for r in r1:q=smax(q,-r(P),.4)
            return q
        return f
    sdf('PostHead',h(),K-V(42,34,62),K+V(42,34,22),.7,7000,M['anod'],g,inspect.getsource(h))
    cl=lambda P:box(K+V(0,0,8.4),X_,Y_,(17,27,4.6),2.5)(P); 
    r1=[cylS(K+V(-40,s*22,3.6),K+V(40,s*22,3.6),3.7,.2) for s in(1,-1)]
    sdf('PostClamp',lambda P:smax(smax(cl(P),-r1[0](P),.4),-r1[1](P),.4),K-V(24,34,2),K+V(24,34,20),.7,3000,M['anod'],g,'c1')
    for s in(1,-1): cyl('clb',K+V(s*13.5,0,-20),K+V(s*13.5,0,15.5),2.6,M['steel'],g,14)
    O=K+V(-6,0,46)   # saddle origin (top surface, mid)
    def sd():
        xs=np.array([-140,-100,-80,-55,-25,5,40,80,118,140.]); ws=PchipInterpolator(xs,[71,71.5,69,60,45,33.5,25,20.5,18.5,18.5])
        zs=CubicSpline([-140,-100,-50,0,60,110,140],[7,8.5,4.5,0,-1.2,-3.5,-9]); sk=PchipInterpolator([-140,-110,-60,0,60,140],[17,27,33,31,28,20])
        XR,XF=-137.,137.
        def plan(P,ins):
            x=P[:,0]-O[0];y=np.abs(P[:,1]); xc=np.clip(x,-140,140); w=ws(xc); 
            rb=np.clip((-88-x)/(-88-XR),0,None); w1=np.where(x<-88,w*np.clip(1-rb**2.5,0,None)**(1/2.2),w)   # rounded tail
            fr=np.clip((x-115)/(XF-115),0,None); w1=np.where(x>115,w*np.clip(1-fr**2.1,0,None)**.5,w1)
            sl=np.clip(np.abs(np.where(x<-88,.5*rb**2,np.where(x>115,1.2*fr,.35))),.1,3)
            d=(y-w1+ins)/np.sqrt(1+sl**2); d=np.maximum(d,np.maximum(XR+ins-x,x-XF+ins)); return d,x,y,w
        def f(P):
            d,x,y,w=plan(P,0); z=P[:,2]-O[2]; xc=np.clip(x,-140,140); top=zs(xc)-9*(y/np.maximum(w,18))**2.4
            q=smax(d,z-top,17); q=smax(q,-(z-zs(xc)+sk(xc)-6*np.exp(-((x+137)/30)**2)),2)
            d2,_,_,_=plan(P,3.2); q=smax(q,-np.maximum(d2,z-top+13),1.5)
            c=np.hypot(y/(4.2+5.5*np.exp(-((x+45)/60)**2)),np.clip(np.maximum(-95-x,x-75),0,None)/22)      # relief channel
            return q+6.5*np.exp(-(c**2.6))*np.clip((z-top+12)/6,0,1)
        return f
    sdf('Saddle',sd(),O-V(146,78,46),O+V(146,78,18),.9,28000,M['saddle'],g,inspect.getsource(sd))
    for s in(1,-1):
        sweep('rail%d'%s,spline([O+V(112,s*7,-18),O+V(92,s*10,-26),O+V(66,s*17,-37),O+V(38,s*22,K[2]+3.6-O[2]),O+V(0,s*22,K[2]+3.6-O[2]),O+V(-42,s*22,K[2]+3.6-O[2]),O+V(-72,s*27,-36),O+V(-100,s*35,-24),O+V(-116,s*40,-15)],70),3.5,M['rail'],g,14)
    return O
def misc():
    M=MATS
    # bottle bosses
    d=nrm(V(150,0,187.5)); n=V(-d[2],0,d[0])
    for x,z in((128,177),(168.5,227.6)): bolt('bb',V(x,0,z)-n*1.5,n,4.8,8.5,M['plastic'],'Frame',hexr=2)
    for t in(187,251): bolt('bb2',SU*t+SP*12.6,SP,4.8,7,M['plastic'],'Frame',hexr=2)

def crankdecals():
    M=MATS; o=[x for x in OBJ if x.name.startswith('ArmR')][0]; L=[x for x in OBJ if x.name.startswith('ArmL')][0]; AR=math.radians(-12.5); d=V(math.cos(AR),0,math.sin(AR)); n=V(-d[2],0,d[0])
    decal('deco_crankR',o,V(0,-68,0)+d*62,d,n,78,19.5,M['crank_txt'],facing=.6,depth=20); decal('deco_crankL',L,V(0,68,0)-d*62,-d,n,78,19.5,M['crank_txt'],facing=.6,depth=20)
