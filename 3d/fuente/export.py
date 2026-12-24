import bpy;bpy.ops.wm.open_mainfile(filepath='salida/bike.blend')
from geo import *
import json,re
piv={'Frame':V(0,0,0),'Steer':HT,'FrontWheel':FA,'RearWheel':RA,'Crank':V(0,0,0),'Chain':V(0,0,0)}
cj=json.load(open('salida/chain.json')); piv['PulleyG']=V(cj['G2'][0],-46,cj['G2'][1]);piv['PulleyT']=V(cj['T2'][0],-46,cj['T2'][1])
def part(n,g):
    T=[('cuadro',r'^(Frame|bb|bb2|deco_fr)(\.|_h|$)'),('horquilla',r'^(Fork|deco_fk)'),('ejes',r'_ax'),('cubierta',r'_(tyre|label)'),('rotor',r'_(rotor|rarm|rivet|rc|lock)'),('llanta',r'_(rim|v\d|spoke|nip|head|deco)'),('buje',r'Wheel_(hub|cap)'),('cassette',r'^(cog|freehub|cass)'),('pedalier',r'^bbcup'),('bielas',r'^(Arm|spindle|crcap|pinch|deco_crank)'),('platos',r'^(ring\d|rb)'),('cambio',r'^(pul|cage|RD|rd|deco_rd)'),('desviador',r'^(FD|fd)'),('freno',r'^(Cal|hoseR|hoseF)'),('manillas',r'^(Hood|Lever|Btn|deco_hood|hose)'),('potencia',r'^(Stem|st|topcap|tcb|spacer|hs_top|deco_stem)'),('manubrio',r'^(bar|tape|plug)'),('tija',r'^(collar|post|Post|clb)'),('sillin',r'^(Saddle|rail|deco_sad)')]
    for k,r in T:
        if re.search(r,n): return k
    print('??',n); return 'cuadro'
em={}
root=bpy.data.objects.new('Strattos',None);bpy.context.collection.objects.link(root)
for k,p in piv.items():
    e=bpy.data.objects.new(k,None);bpy.context.collection.objects.link(e);e.location=Vector(p*S);em[k]=e
bpy.context.view_layer.update()
for k,e in em.items():
    par=em['Steer'] if k=='FrontWheel' else root; e.parent=par;e.matrix_parent_inverse=par.matrix_world.inverted()
G={}
for o in list(bpy.data.objects):
    if o.type!='MESH':continue
    g=o['group']
    if g=='Chain': o.parent=em['Chain'];continue
    G.setdefault((g,part(o.name,g)),[]).append(o)
for (g,p),L in G.items():
    for o in L:
        if o.data.uv_layers.get('UVMap') is None: o.data.uv_layers.new(name='UVMap')
        bpy.context.view_layer.objects.active=o
    bpy.ops.object.select_all(action='DESELECT')
    for o in L:o.select_set(True)
    bpy.context.view_layer.objects.active=L[0]
    if len(L)>1: bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active;o.name=p+'__'+g;o.parent=em[g];o.matrix_parent_inverse=em[g].matrix_world.inverted()
# vertex AO
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=24
w=bpy.data.worlds.new('w');sc.world=w;w.light_settings.distance=.07
import numpy as np,time;t0=time.time()
Obs=[o for o in bpy.data.objects if o.type=='MESH' and '__' in o.name]
for o in Obs: 
    at=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT'); o.data.color_attributes.active_color=at; o.data.color_attributes.render_color_index=0
bpy.ops.object.select_all(action='DESELECT')
for o in Obs:o.select_set(True)
bpy.context.view_layer.objects.active=Obs[0]
sc.render.bake.target='VERTEX_COLORS'
bpy.ops.object.bake(type='AO')
for o in Obs:
    at=o.data.color_attributes['Col'];n=len(at.data);x=np.empty(n*4,np.float32);at.data.foreach_get('color',x);x=x.reshape(-1,4)
    v=np.clip(x[:,0],0,1); 
    # denoise over edges
    e=np.empty(len(o.data.edges)*2,int);o.data.edges.foreach_get('vertices',e);e=e.reshape(-1,2)
    for _ in range(3):
        s_=v.copy();k=np.ones(n);np.add.at(s_,e[:,0],v[e[:,1]]);np.add.at(s_,e[:,1],v[e[:,0]]);np.add.at(k,e.ravel(),1);v=s_/k
    v=.12+.88*np.clip(v*1.12,0,1)**1.25; x[:,:3]=v[:,None];x[:,3]=1;at.data.foreach_set('color',x.ravel())
print('AO',time.time()-t0)
bpy.ops.export_scene.gltf(filepath='salida/raw.glb',export_format='GLB',export_apply=False,export_yup=True,export_extras=False,export_image_format='AUTO',export_vertex_color='ACTIVE',export_active_vertex_color_when_no_material=True)
# floor contact shadow bake
bpy.ops.mesh.primitive_plane_add(size=1,location=(.09,0,GROUND*S-.0005));pl=bpy.context.object;pl.scale=(2.4,1.2,1)
sc.render.bake.target='IMAGE_TEXTURES';sc.cycles.samples=96;w.light_settings.distance=.55
im=bpy.data.images.new('sh',1024,512);m=bpy.data.materials.new('sh');m.use_nodes=True;t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=im;m.node_tree.nodes.active=t;pl.data.materials.append(m)
bpy.ops.object.select_all(action='DESELECT');pl.select_set(True);bpy.context.view_layer.objects.active=pl
bpy.ops.object.bake(type='AO',margin=0);im.filepath_raw='salida/shadow_raw.png';im.file_format='PNG';im.save()
