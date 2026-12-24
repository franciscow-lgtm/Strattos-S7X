from lib import *
# ---- official size M geometry (mm), BB = origin, +X forward, +Z up, +Y left (drive side = -Y)
BBD,CS,WB,HTA,STA,STACK,REACH,HTL,STL=74,415,995.2,72,73.5,555,378,136,520
RA=V(-math.sqrt(CS**2-BBD**2),0,BBD); FA=V(RA[0]+WB,0,BBD)
ch,sh=math.cos(math.radians(HTA)),math.sin(math.radians(HTA))
HU=V(-ch,0,sh)          # steering axis up
HP=V(sh,0,ch)           # perpendicular forward
HT=V(REACH,0,STACK); HB=HT-HU*HTL
cs_,ss_=math.cos(math.radians(STA)),math.sin(math.radians(STA)); SU=V(-cs_,0,ss_); SP=V(ss_,0,cs_)
ST=SU*STL
RT=343.; GROUND=BBD-RT

PU=nrm(V(-.2278,0,1)); PP=V(-156.,0,495.); PS=V(PU[2],0,-PU[0])   # seatpost axis measured on the photo (steeper than the virtual seat angle)
