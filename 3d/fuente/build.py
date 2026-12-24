import bpy,sys,time;bpy.ops.wm.read_factory_settings(use_empty=True)
from parts import *; from mats import materials; import frame, kit
materials()
t=time.time()
fr,fk=frame.build_frame(); 
for f in(lambda:wheel(True),lambda:wheel(False),drivetrain,brakes,cockpit,seat,misc,crankdecals,kit.piezas): f();print(f,round(time.time()-t))
bpy.ops.wm.save_as_mainfile(filepath='salida/bike.blend')
print('tris',sum(len(p.vertices)-2 for o in OBJ for p in o.data.polygons),len(OBJ))

from collections import Counter
c=Counter()
for o in OBJ: c[o['group']+':'+o.name.split('.')[0][:12]]+=sum(len(p.vertices)-2 for p in o.data.polygons)
print(c.most_common(28))
