import bpy, numpy as np, os, math, hashlib
from mathutils import Vector, Matrix
from skimage.measure import marching_cubes
from scipy.interpolate import CubicSpline, PchipInterpolator
S=0.001
CACHE='salida/cache/'; GEOKEY=''
os.makedirs(CACHE,exist_ok=True)
V=lambda *a:np.array(a,float)
def nrm(v): v=np.asarray(v,float); return v/np.linalg.norm(v)
MATS={}
def mat(name,color,metal=0.,rough=.5,coat=0.,coat_rough=.03,**k):
    if name in MATS: return MATS[name]
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']
    c=color
    if isinstance(c,str):
        c=[int(c[i:i+2],16)/255 for i in (1,3,5)]
        c=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c]
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Metallic'].default_value=metal
    b.inputs['Roughness'].default_value=rough; b.inputs['Coat Weight'].default_value=coat
    b.inputs['Coat Roughness'].default_value=coat_rough
    MATS[name]=m; return m
def texmat(name,path,metal=0,rough=.5,coat=0,alpha=True,normal=None,nstr=1.):
    if name in MATS: return MATS[name]
    m=mat(name,'#ffffff',metal,rough,coat); nt=m.node_tree; b=nt.nodes['Principled BSDF']
    if path:
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(path); t.extension='CLIP' if alpha else 'REPEAT'
        nt.links.new(t.outputs['Color'],b.inputs['Base Color'])
        if alpha: nt.links.new(t.outputs['Alpha'],b.inputs['Alpha'])
    if normal:
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(normal); t.image.colorspace_settings.name='Non-Color'
        n=nt.nodes.new('ShaderNodeNormalMap'); n.inputs['Strength'].default_value=nstr
        nt.links.new(t.outputs['Color'],n.inputs['Color']); nt.links.new(n.outputs['Normal'],b.inputs['Normal'])
    return m
OBJ=[]
def mk(name,verts,faces,m,group='Frame',normals=None,uv=None,smooth=40):
    me=bpy.data.meshes.new(name); me.from_pydata((np.asarray(verts)*S).tolist(),[],[list(map(int,f)) for f in faces]); me.update()
    if uv is not None:
        l=me.uv_layers.new(name='UVMap'); idx=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',idx)
        l.data.foreach_set('uv',np.asarray(uv,np.float32)[idx].ravel())
    me.shade_smooth()
    if normals is not None: me.normals_split_custom_set_from_vertices(np.asarray(normals).tolist())
    elif smooth: me.set_sharp_from_angle(angle=math.radians(smooth))
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    me.materials.append(m); o['group']=group; OBJ.append(o); return o
def setuv_loops(o,uvl):
    l=o.data.uv_layers.get('UVMap') or o.data.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',np.asarray(uvl,np.float32).ravel())
def spline(pts,n=60,closed=False):
    pts=np.asarray(pts,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1)**.5)]
    cs=CubicSpline(d,pts); t=np.linspace(0,d[-1],n*4); q=cs(t)
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
    return np.stack([np.interp(np.linspace(0,s[-1],n),s,q[:,i]) for i in range(q.shape[1])],1)
def frames(C,up=None):
    C=np.asarray(C,float); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]
    N=np.zeros_like(T); u=V(0,1,0) if up is None else up
    if abs(T[0]@u)>.95: u=V(0,0,1)
    n=nrm(u-T[0]*(T[0]@u))
    for i in range(len(C)):
        n=nrm(n-T[i]*(T[i]@n)); N[i]=n
    return T,N,np.cross(T,N)
def sweep(name,C,r,m,group,seg=16,caps=True,rfun=None,r2=None,uvrep=(1,1),smooth=50,up=None):
    """circular / elliptical sweep. r scalar or per-point; r2 = second half axis; rfun(i,s,theta)->offset"""
    C=np.asarray(C,float); n=len(C); T,N,B=frames(C,up); r=np.broadcast_to(r,n); r2=r if r2 is None else np.broadcast_to(r2,n)
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
    th=np.linspace(0,2*np.pi,seg+1); vs=[];uv=[]
    for i in range(n):
        o=rfun(i,s[i],th) if rfun else 0
        vs.append(C[i]+np.outer(np.cos(th)*(r[i]+o),N[i])+np.outer(np.sin(th)*(r2[i]+o),B[i]))
        uv.append(np.stack([np.full(seg+1,s[i]*uvrep[0]),th/2/np.pi*uvrep[1]],1))
    vs=np.concatenate(vs); uv=np.concatenate(uv); f=[]
    k=seg+1
    for i in range(n-1):
        for j in range(seg): f.append((i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j))
    if caps:
        f.append([j for j in range(seg)][::-1]); f.append([(n-1)*k+j for j in range(seg)])
    # weld seam normals: compute smooth normals explicitly
    P=vs.reshape(n,k,3); dth=np.empty_like(P); dth[:,1:-1]=P[:,2:]-P[:,:-2]; dth[:,0]=dth[:,-1]=P[:,1]-P[:,-2]
    ds=np.gradient(P,axis=0); nn=np.cross(dth,ds); nn/=np.linalg.norm(nn,axis=2)[...,None]+1e-12
    if ((P-C[:,None])*nn).sum()<0: nn=-nn
    o=mk(name,vs,f,m,group,normals=None if caps else nn.reshape(-1,3),uv=uv,smooth=smooth)
    if caps:
        ln=np.empty(len(o.data.loops),int); o.data.loops.foreach_get('vertex_index',ln); L=nn.reshape(-1,3)[ln]
        for p in list(o.data.polygons)[-2:]:
            c=vs[list(p.vertices)].mean(0); s0=nrm(T[0])*-1 if p.index==len(o.data.polygons)-2 else T[-1]
            for li in p.loop_indices: L[li]=s0
        o.data.normals_split_custom_set(L.tolist())
    fix(o,vs.reshape(n,k,3).mean(1)); return o
def fix(o,_=None):
    import bmesh
    bm=bmesh.new(); bm.from_mesh(o.data)
    # orientation check via signed volume
    v=sum(f.verts[0].co.dot(f.verts[1].co.cross(f.verts[2].co)) for f in bm.faces)
    bm.free()
def lathe(name,prof,m,group,center,axis=(0,1,0),seg=64,uvrep=(1,1),smooth=35,closed=False,mod=None):
    """prof: list (radius, axial). closed -> profile is a loop"""
    p=np.asarray(prof,float); ax=nrm(axis); u=nrm(np.cross(ax,V(0,0,1) if abs(ax[2])<.9 else V(1,0,0))); w=np.cross(ax,u)
    if closed: p=np.r_[p,p[:1]]
    k=len(p); th=np.linspace(0,2*np.pi,seg+1); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; L/=L[-1]
    vs=[];uv=[]
    for t in th:
        R=p[:,0]+(mod(t,p) if mod else 0)
        vs.append(np.asarray(center)+np.outer(R*math.cos(t),u)+np.outer(R*math.sin(t),w)+np.outer(p[:,1],ax)); uv.append(np.stack([np.full(k,t/2/np.pi*uvrep[0]),L*uvrep[1]],1))
    vs=np.concatenate(vs);uv=np.concatenate(uv); a=.5*np.sum(np.r_[p[:-1,0]*p[1:,1]-p[1:,0]*p[:-1,1]])+.5*(p[-1,0]*p[0,1]-p[0,0]*p[-1,1])
    f=[]
    for i in range(seg):
        for j in range(k-1):
            q=[i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j]
            if a>0:q=q[::-1]
            if p[j,0]<1e-6:q=[x for x in q if x!=((i+1)*k+j)]
            elif p[j+1,0]<1e-6:q=[x for x in q if x!=((i+1)*k+j+1)]
            f.append(q)
    o=mk(name,vs,f,m,group,uv=uv,smooth=None)
    # normals: per profile segment smoothing, analytic
    seg_n=[]; d=np.diff(p,axis=0)
    ln=[]
    for j in range(k-1):
        t=d[j]/(np.linalg.norm(d[j])+1e-12); nn=np.array([t[1],-t[0]])*(1 if a>0 else -1); seg_n.append(nn)
    seg_n=np.array(seg_n); cs=math.cos(math.radians(smooth))
    def vn(j,e): # normal at end e(0/1) of segment j
        o_=j-1 if e==0 else j+1
        if closed:o_%=(k-1)
        if 0<=o_<k-1 and seg_n[j]@seg_n[o_]>cs: return nrm(seg_n[j]+seg_n[o_])
        return seg_n[j]
    N=[[vn(j,0),vn(j,1)] for j in range(k-1)]
    L3=[None]*len(o.data.loops)
    for fi,pl in enumerate(o.data.polygons):
        i,j=divmod(fi,k-1)
        for li in pl.loop_indices:
            vi=o.data.loops[li].vertex_index; ii,jj=divmod(vi,k); n2=N[j][jj-j]; t=th[ii]
            L3[li]=(n2[0]*(math.cos(t)*u+math.sin(t)*w)+n2[1]*ax).tolist()
    o.data.normals_split_custom_set(L3); return o
def cyl(name,a,b,r,m,group,seg=24,bev=.4):
    a=np.asarray(a,float);b=np.asarray(b,float);h=np.linalg.norm(b-a);bev=min(bev,h/3,r/3)
    return lathe(name,[(0,0),(r-bev,0),(r,bev),(r,h-bev),(r-bev,h),(0,h)],m,group,a,b-a,seg)
def ring(name,c,axis,r0,r1,h,m,group,seg=48,bev=.4):
    return lathe(name,[(r0,-h/2),(r1-bev,-h/2),(r1,-h/2+bev),(r1,h/2-bev),(r1-bev,h/2),(r0,h/2)],m,group,c,axis,seg,closed=True)
def bolt(name,c,axis,r,h,m,group,hexr=None,mb=None):
    c=np.asarray(c,float); ax=nrm(axis); hexr=hexr or r*.55
    o=lathe(name,[(hexr,h-hexr*.9),(hexr*1.05,h),(r*.85,h),(r,h*.75),(r,0),(0,0)],m,group,c,ax,20)
    lathe(name+'_h',[(0,h-hexr*.9),(hexr*1.0,h-hexr*.9),(hexr*1.02,h-.02)],mb or MATS['hole'],group,c,ax,6,smooth=5); return o
def plate(name,outlines,thick,m,group,M,bev=.3,smooth=35,res=1):
    """2D outlines (list of Nx2 arrays; first outer, others holes) extruded, transformed by M(4x4 numpy: local XY -> world mm)"""
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=max(thick/2-bev,0); cu.bevel_depth=bev; cu.bevel_resolution=res; cu.offset=-bev
    for q in outlines:
        q=np.asarray(q,float); s=cu.splines.new('POLY'); s.points.add(len(q)-1); s.use_cyclic_u=True
        s.points.foreach_set('co',np.c_[q,np.zeros(len(q)),np.ones(len(q))].astype(np.float32).ravel())
    ob=bpy.data.objects.new('t',cu); bpy.context.collection.objects.link(ob); dg=bpy.context.evaluated_depsgraph_get()
    me=bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)
    co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
    M=np.asarray(M,float); w=co@M[:3,:3].T+M[:3,3]; fs=[tuple(p.vertices) for p in me.polygons]
    if np.linalg.det(M[:3,:3])<0: fs=[f[::-1] for f in fs]
    bpy.data.meshes.remove(me)
    # weld
    key=np.round(w,3); _,idx,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel()
    f2=[]
    for f in fs:
        g=[]
        for x in f:
            y=int(inv[x])
            if y not in g:g.append(y)
        if len(g)>2:f2.append(g)
    return mk(name,w[idx],f2,m,group,smooth=smooth)
def basis(o,x,y):
    x=nrm(x);y=np.asarray(y,float);y=nrm(y-x*(x@y));M=np.eye(4);M[:3,0]=x;M[:3,1]=y;M[:3,2]=np.cross(x,y);M[:3,3]=o;return M
def circ(r,n=48,c=(0,0),ph=0): t=np.linspace(0,2*np.pi,n,endpoint=False)+ph; return np.stack([c[0]+r*np.cos(t),c[1]+r*np.sin(t)],1)
def rpoly(P,r,n=5):
    """round polygon corners"""
    P=np.asarray(P,float);out=[];N=len(P); r=np.broadcast_to(r,N)
    for i in range(N):
        a,b,c=P[i-1],P[i],P[(i+1)%N]; u=a-b;v=c-b;lu,lv=np.linalg.norm(u),np.linalg.norm(v);u/=lu;v/=lv
        ang=math.acos(np.clip(u@v,-1,1)); 
        if abs(ang-np.pi)<.02: out.append(b);continue
        d=min(r[i]/math.tan(ang/2),lu*.49,lv*.49); p0=b+u*d;p1=b+v*d
        for t in np.linspace(0,1,n): out.append((1-t)**2*p0+2*t*(1-t)*b+t*t*p1)
    return np.array(out)
# ---------- SDF ----------
def smin(a,b,k):
    h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
class Loft:
    """stations rows: x,y,z,a(side),b+(up),b-(down),n"""
    def __init__(s,st,n=28,side=(0,1,0),curved=True,ends=True):
        st=np.asarray(st,float); c=st[:,:3]; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]
        t=np.linspace(0,d[-1],n)
        s.C=(CubicSpline(d,c)(t) if curved and len(st)>2 else np.stack([np.interp(t,d,c[:,i]) for i in range(3)],1))
        s.Q=PchipInterpolator(d,st[:,3:])(t) if len(st)>2 else np.stack([np.interp(t,d,st[:,3+i]) for i in range(st.shape[1]-3)],1)
        T=np.gradient(s.C,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]; sd=np.asarray(side,float)
        s.N=np.array([nrm(sd-x*(x@sd)) for x in T]); s.T=T; s.B=np.cross(T,s.N); s.ends=ends
    def __call__(s,P):
        best=np.full(len(P),1e9,np.float32); I=np.zeros(len(P),np.int32); W=np.zeros(len(P),np.float32)
        M=len(s.C)
        for i in range(M-1):
            a=s.C[i];ab=s.C[i+1]-a; t=np.clip(((P-a)@ab)/(ab@ab),0,1); q=P-a-t[:,None]*ab; d=(q*q).sum(1)
            m=d<best; best[m]=d[m];I[m]=i;W[m]=t[m]
        w=W[:,None]; lerp=lambda A:A[I]*(1-w)+A[I+1]*w
        q=P-lerp(s.C); N=lerp(s.N);B=lerp(s.B);T=lerp(s.T); pr=lerp(s.Q)
        u=(q*N).sum(1);v=(q*B).sum(1); a=pr[:,0]; b=np.where(v>0,pr[:,1],pr[:,2]); n=pr[:,3]
        U=np.abs(u)/a+1e-6;Vv=np.abs(v)/b+1e-6; k=(U**n+Vv**n)**(1/n)
        g=np.sqrt((U**(n-1)/a)**2+(Vv**(n-1)/b)**2)*k**(1-n); d=(k-1)/g
        if s.ends:
            e=np.where((I==0)&(W==0),-(q*s.T[0]).sum(1),np.where((I==M-2)&(W==1),(q*s.T[-1]).sum(1),-1e3)); d=np.where(e>-500,smax(d,e,2.),d)
        return d
def cylS(a,b,r,k=1.5):
    a=np.asarray(a,float);b=np.asarray(b,float);L=np.linalg.norm(b-a);t=(b-a)/L
    def f(P):
        q=P-a;h=q@t;rad=np.linalg.norm(q-h[:,None]*t,axis=1)-r;e=np.abs(h-L/2)-L/2
        return np.minimum(np.maximum(rad+k,e+k),0)+np.sqrt(np.maximum(rad+k,0)**2+np.maximum(e+k,0)**2)-k
    return f
def box(c,X,Y,h,r):
    M=basis(c,X,Y)[:3,:3];c=np.asarray(c,float);h=np.asarray(h,float)
    def f(P):
        q=np.abs((P-c)@M)-h+r; return np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0)-r
    return f
def ell(c,X,Y,h):
    M=basis(c,X,Y)[:3,:3];c=np.asarray(c,float);h=np.asarray(h,float)
    def f(P):
        q=(P-c)@M;k0=np.linalg.norm(q/h,axis=1);k1=np.linalg.norm(q/h/h,axis=1)+1e-9;return k0*(k0-1)/k1
    return f
def cap(a,b,r1,r2):
    a=np.asarray(a,float);ab=np.asarray(b,float)-a
    def f(P):
        t=np.clip(((P-a)@ab)/(ab@ab),0,1);return np.linalg.norm(P-a-t[:,None]*ab,axis=1)-(r1*(1-t)+r2*t)
    return f
def sdfmesh(name,f,lo,hi,h,tris,key='',ne=None):
    """returns verts, faces, normals (cached)"""
    import inspect,pickle
    fn=CACHE+name+'_'+hashlib.md5((GEOKEY+key+repr((list(lo),list(hi),h,tris,ne) if ne else (list(lo),list(hi),h,tris))).encode()).hexdigest()[:12]+'.npz'
    if os.path.exists(fn): z=np.load(fn); return z['v'],z['f'],z['n']
    B=5; lo=np.asarray(lo,float); nb=np.ceil((np.asarray(hi)-lo)/(B*h)).astype(int); n=nb*B
    g=[lo[i]+(np.arange(nb[i])+.5)*B*h-.5*h for i in range(3)]
    def ev(P): 
        out=np.empty(len(P),np.float32)
        for i in range(0,len(P),400000): out[i:i+400000]=f(P[i:i+400000])
        return out
    G=np.stack(np.meshgrid(*g,indexing='ij'),-1).reshape(-1,3); c=ev(G).reshape(nb)
    act=np.abs(c)<B*h*1.75
    D=c
    for a in range(3): D=np.repeat(D,B,axis=a);act=np.repeat(act,B,axis=a)
    D=D.astype(np.float32); ix=np.argwhere(act); D[act]=ev(lo+ix*h)
    vs,fs,_,_=marching_cubes(D,0); vs=lo+vs*h
    def grad(P,e=.05*max(h,.3)):
        g=np.stack([ev(P+e*np.eye(3)[i])-ev(P-e*np.eye(3)[i]) for i in range(3)],1)/(2*e); return g
    me=bpy.data.meshes.new('t');me.from_pydata(vs.tolist(),[],fs[:,::-1].tolist());me.update()
    ob=bpy.data.objects.new('t',me);bpy.context.collection.objects.link(ob)
    if len(fs)>tris:
        md=ob.modifiers.new('d','DECIMATE');md.ratio=tris/len(fs)
    m2=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()));m2.calc_loop_triangles()
    vs=np.empty(len(m2.vertices)*3,np.float32);m2.vertices.foreach_get('co',vs);vs=vs.reshape(-1,3).astype(float)
    F=np.empty(len(m2.loop_triangles)*3,int);m2.loop_triangles.foreach_get('vertices',F);F=F.reshape(-1,3)
    bpy.data.objects.remove(ob)
    for _ in range(2):
        g=grad(vs);d=ev(vs); vs=vs-np.clip(d/((g*g).sum(1)+1e-6),-h/2,h/2)[:,None]*g
    nn=grad(vs,ne or .4*h);nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9
    # orientation
    A=vs[F];fnn=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0])
    if (fnn*nn[F].mean(1)).sum()<0:F=F[:,::-1]
    np.savez(fn,v=vs,f=F,n=nn);print(name,len(fs),'->',len(F));return vs,F,nn
def sdf(name,f,lo,hi,h,tris,m,group,key='',ne=None):
    v,F,n=sdfmesh(name,f,lo,hi,h,tris,key,ne); return mk(name,v,F,m,group,normals=n)
def decal(name,o,c,X,Y,w,h,m,off=.12,facing=.15,depth=60):
    """conforming decal: copies faces of object o under the rect centred c with axes X,Y"""
    M=basis(c,X,Y);me=o.data;n=len(me.vertices);co=np.empty(n*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3)/S
    me.calc_loop_triangles();F=np.empty(len(me.loop_triangles)*3,int);me.loop_triangles.foreach_get('vertices',F);F=F.reshape(-1,3)
    nn=np.zeros((n,3)); ln=np.empty(len(me.loops)*3,np.float32);me.corner_normals.foreach_get('vector',ln);ln=ln.reshape(-1,3);vi=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',vi);np.add.at(nn,vi,ln);nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9
    q=(co-M[:3,3])@M[:3,:3]; uv=np.stack([q[:,0]/w+.5,q[:,1]/h+.5],1)
    T=uv[F];ok=(T[...,0].max(1)>0)&(T[...,0].min(1)<1)&(T[...,1].max(1)>0)&(T[...,1].min(1)<1)&((nn[F].mean(1)@M[:3,2])>facing)&(np.abs(q[F][...,2]).max(1)<depth)
    F=F[ok]; 
    if not len(F): print('EMPTY decal',name);return
    u,inv=np.unique(F,return_inverse=True)
    return mk(name,co[u]+nn[u]*off,inv.reshape(-1,3),m,o['group'],normals=nn[u],uv=uv[u])
