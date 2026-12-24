import bpy;bpy.ops.wm.open_mainfile(filepath='salida/bike.blend')
from geo import *
from piezas import pieza
import json,time
cj=json.load(open('salida/chain.json'))
piv={'Frame':V(0,0,0),'Steer':HT,'FrontWheel':FA,'RearWheel':RA,'Cassette':RA,'Crank':V(0,0,0),'Chain':V(0,0,0),'PulleyG':V(cj['G2'][0],-46,cj['G2'][1]),'PulleyT':V(cj['T2'][0],-46,cj['T2'][1])}
PADRE={'FrontWheel':'Steer','Cassette':'RearWheel'}
root=bpy.data.objects.new('Strattos',None);bpy.context.collection.objects.link(root); em={}
for k,p in piv.items():
    e=bpy.data.objects.new(k,None);bpy.context.collection.objects.link(e);e.location=Vector(p*S);em[k]=e
bpy.context.view_layer.update()
for k,e in em.items():
    par=em[PADRE[k]] if k in PADRE else root; e.parent=par;e.matrix_parent_inverse=par.matrix_world.inverted()
bpy.context.view_layer.update()
G={}
for o in list(bpy.data.objects):
    if o.type!='MESH':continue
    g=o['group']
    if g=='Chain': o.parent=em['Chain'];continue
    G.setdefault((g,*pieza(o.name,g)),[]).append(o)
for (g,c,p),L in G.items():
    for o in L:
        if o.data.uv_layers.get('UVMap') is None: o.data.uv_layers.new(name='UVMap')
    bpy.ops.object.select_all(action='DESELECT')
    for o in L:o.select_set(True)
    bpy.context.view_layer.objects.active=L[0]
    if len(L)>1: bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active;o.name='%s__%s__%s'%(c,p,g);o.parent=em[g];o.matrix_parent_inverse=em[g].matrix_world.inverted()
print('piezas',len(G))
# oclusión por vértice, dos veces: R = bici armada, G = cada pieza sola (para el despiece)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=24
w=bpy.data.worlds.new('w');sc.world=w;w.light_settings.distance=.07
Obs=[o for o in bpy.data.objects if o.type=='MESH' and '__' in o.name]
sc.render.bake.target='VERTEX_COLORS'
def hornea():
    t0=time.time()
    for o in Obs:
        at=o.data.color_attributes.get('Col') or o.data.color_attributes.new('Col','FLOAT_COLOR','POINT'); o.data.color_attributes.active_color=at; o.data.color_attributes.render_color_index=0
    bpy.ops.object.select_all(action='DESELECT')
    for o in Obs:o.select_set(True)
    bpy.context.view_layer.objects.active=Obs[0]
    bpy.ops.object.bake(type='AO'); R=[]
    for o in Obs:
        at=o.data.color_attributes['Col'];n=len(at.data);x=np.empty(n*4,np.float32);at.data.foreach_get('color',x);v=np.clip(x.reshape(-1,4)[:,0],0,1)
        e=np.empty(len(o.data.edges)*2,int);o.data.edges.foreach_get('vertices',e);e=e.reshape(-1,2)
        for _ in range(3):   # suaviza el ruido por las aristas
            s_=v.copy();k=np.ones(n);np.add.at(s_,e[:,0],v[e[:,1]]);np.add.at(s_,e[:,1],v[e[:,0]]);np.add.at(k,e.ravel(),1);v=s_/k
        R.append(.12+.88*np.clip(v*1.12,0,1)**1.25)
    print('AO',round(time.time()-t0)); return R
def pon(A,B):
    for o,a,b in zip(Obs,A,B):
        x=np.ones((len(a),4),np.float32);x[:,0]=a;x[:,1]=b;x[:,2]=a;o.data.color_attributes['Col'].data.foreach_set('color',x.ravel())
def glb(f): bpy.ops.export_scene.gltf(filepath=f,export_format='GLB',export_apply=False,export_yup=True,export_extras=False,export_image_format='AUTO',export_vertex_color='ACTIVE',export_active_vertex_color_when_no_material=True)
A=hornea()
base=[o.location.copy() for o in Obs]
for i,o in enumerate(Obs): o.location=o.location+Vector((i%14*3.,i//14*3.,0))
bpy.context.view_layer.update(); B=hornea()
for o,l in zip(Obs,base): o.location=l
bpy.context.view_layer.update()
pon(A,A);glb('salida/gris.glb');pon(A,B);glb('salida/raw.glb')
# sombra de contacto en el piso
bpy.ops.mesh.primitive_plane_add(size=1,location=(.09,0,GROUND*S-.0005));pl=bpy.context.object;pl.scale=(2.4,1.2,1)
sc.render.bake.target='IMAGE_TEXTURES';sc.cycles.samples=96;w.light_settings.distance=.55
im=bpy.data.images.new('sh',1024,512);m=bpy.data.materials.new('sh');m.use_nodes=True;t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=im;m.node_tree.nodes.active=t;pl.data.materials.append(m)
bpy.ops.object.select_all(action='DESELECT');pl.select_set(True);bpy.context.view_layer.objects.active=pl
bpy.ops.object.bake(type='AO',margin=0);im.filepath_raw='salida/shadow_raw.png';im.file_format='PNG';im.save()
