import lib
from lib import *
# ---- geometría oficial (mm). Origen = eje pedalier, +X adelante, +Z arriba, +Y izquierda (transmisión = -Y)
# La forma se calcó de la foto lateral oficial, que es una talla M; TALLA lleva ese calco a la geometría pedida.
GEO={'S':dict(STACK=544.3,REACH=369,HTA=71.5,STA=74,HTL=125,STL=470,WB=989.3,STEM=100,BAR=380,CRANK=165,SH=690),
     'M':dict(STACK=555,REACH=378,HTA=72,STA=73.5,HTL=136,STL=520,WB=995.2,STEM=110,BAR=400,CRANK=172.5,SH=741)}
TALLA='S'
BBD,CS,RT=74,415,343.; GROUND=BBD-RT
class Puntos:
    """puntos característicos de una talla"""
    def __init__(s,g):
        s.RA=V(-math.sqrt(CS**2-BBD**2),0,BBD); s.FA=V(s.RA[0]+g['WB'],0,BBD)
        a=math.radians(g['HTA']); s.HU=V(-math.cos(a),0,math.sin(a)); s.HP=V(math.sin(a),0,math.cos(a))   # eje de dirección y su perpendicular hacia adelante
        s.HT=V(g['REACH'],0,g['STACK']); s.HB=s.HT-s.HU*g['HTL']
        b=math.radians(g['STA']); s.SU=V(-math.cos(b),0,math.sin(b)); s.SP=V(math.sin(b),0,math.cos(b)); s.ST=s.SU*g['STL']
_m,_t=Puntos(GEO['M']),Puntos(GEO[TALLA]); G_=GEO[TALLA]
RA,FA,HU,HP,HT,HB,SU,SP,ST=(getattr(_t,k) for k in('RA','FA','HU','HP','HT','HB','SU','SP','ST'))
STEM,BAR,CRANK=G_['STEM'],G_['BAR'],G_['CRANK']
# eje de la tija: medido en la foto (más vertical que el ángulo virtual) y corregido por el ángulo de cada talla
_PPm=V(-156.,0,495.); _sl=.2278-(math.tan(math.radians(90-73.5))-math.tan(math.radians(90-G_['STA'])))
PU=nrm(V(-_sl,0,1)); _z=495*G_['STL']/520.; _zs=G_['SH']*SU[2]
PP=_PPm.copy() if TALLA=='M' else V(G_['SH']*SU[0]+_sl*(_zs-_z),0,_z); PS=V(PU[2],0,-PU[0])
_N=[(V(0,0,0),V(0,0,0)),(_m.HB,HB-_m.HB),(_m.HT,HT-_m.HT),(_PPm,PP-_PPm)]
if TALLA!='M': PP=PP+PS*3.6   # centra la tija en el tubo ya acortado
def w(x,z):
    """lleva un punto (x,z) del calco talla M a la talla actual: cada tubo se desplaza a lo largo sin cambiar de grosor"""
    p=np.array([x,z],float);W=0;D=np.zeros(2)
    for i,j in((0,1),(1,2),(3,2),(0,3)):
        a,b=_N[i][0][[0,2]],_N[j][0][[0,2]];e=b-a;t=np.clip((p-a)@e/(e@e),0,1);k=1/(np.sum((p-a-e*t)**2)+80)**2
        D+=k*(_N[i][1][[0,2]]*(1-t)+_N[j][1][[0,2]]*t);W+=k
    return tuple(p+D/W)
def wv(x,y,z): q=w(x,z);return V(q[0],y,q[1])
def fk(x,z):
    """lo mismo para la horquilla: gira con la dirección y ajusta el largo hasta el eje"""
    L=lambda P,g:np.array([-(P-g.HB)@g.HU,(P-g.HB)@g.HP]); am,at=L(_m.FA,_m),L(_t.FA,_t); u,v=L(V(x,0,z),_m); t=np.clip(u/am[0],0,1.2)
    q=HB-HU*(u+(at[0]-am[0])*t)+HP*(v+(at[1]-am[1])*t); return q[0],q[2]
lib.GEOKEY=TALLA+repr(sorted(G_.items()))
