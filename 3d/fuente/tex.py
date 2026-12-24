import numpy as np,os,glob
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from fontTools.ttLib import TTFont
O='salida/tex/';os.makedirs(O,exist_ok=True)
def font(n,s):
    p='salida/%s.ttf'%n
    if not os.path.exists(p):
        f=TTFont(glob.glob('node_modules/@fontsource/*/files/%s-normal.woff'%n)[0]);f.flavor=None;f.save(p)
    return ImageFont.truetype(p,s)
def nmap(h,st,path):
    h=np.asarray(h,float)/255; gx=(np.roll(h,-1,1)-np.roll(h,1,1))*st;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*st
    n=np.stack([-gx,gy,np.ones_like(h)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);Image.fromarray(((n*.5+.5)*255).astype(np.uint8)).save(path)
rng=np.random.default_rng(1)
# tyre: u = 1 tile (~19.6mm) around, v = profile
W,H=256,1024;h=Image.new('L',(W,H),200);d=ImageDraw.Draw(h);c=H/2
for s in(1,-1):
    for k in range(-1,3):
        x=k*W/2
        for a,b,w in((150,205,7),(215,262,6)): d.line([(x,c+s*a),(x+58,c+s*b)],fill=60,width=w)
h=h.filter(ImageFilter.GaussianBlur(1.2)); a=np.asarray(h,float)+rng.normal(0,5,(H,W)); nmap(np.clip(a,0,255),2.2,O+'tyre_n.png')
base=np.full((H,W,3),(19,19,20),np.uint8); Image.fromarray(base).save(O+'tyre.png')
def text(path,size,items):
    im=Image.new('RGBA',size,(0,0,0,0));
    for t,f,fs,xy,col,anc in items:
        l=Image.new('RGBA',size,(*col[:3],0)); ImageDraw.Draw(l).text(xy,t,font=font(f,fs),fill=col,anchor=anc); im=Image.alpha_composite(im,l)
    im.save(path)
# tyre label strip (1050 mm x 12 mm), two per side
g=(188,190,196,240)
im=Image.new('RGBA',(4096,46),(188,190,196,0)); d=ImageDraw.Draw(im); 
def wide(t,f,fs,x,sx,al=235):
    F=font(f,fs*4); w=int(F.getlength(t)); l=Image.new('L',(w,fs*6),0); ImageDraw.Draw(l).text((0,fs*3),t,font=F,fill=255,anchor='lm'); l=l.resize((int(w/4*sx),int(fs*1.5)),Image.LANCZOS); im.paste(Image.new('RGBA',l.size,(225,226,230,min(255,al+20))),(x,23-l.size[1]//2),l); return x+l.size[0]
x=wide('SCHWALBE',"montserrat-latin-700",26,1500,1.45); x=wide('PERFORMANCE LINE  ADDIX',"montserrat-latin-700",13,x+30,1.2); x=wide('ONE',"montserrat-latin-800",26,x+30,1.6); wide('30-622 (700x30C)  TLE',"montserrat-latin-400",12,x+60,1.1,190)
d.rectangle((1330,21,1470,24),fill=(188,190,196,120)); im.save(O+'label.png')
# tape
W=512;yy,xx=np.mgrid[0:W,0:W];t=np.full((W,W),190.);
for i in range(16):
    for j in range(16):
        cx,cy=(i+.5*(j%2))*32+8,j*32+16; t-=110*np.exp(-(((xx-cx+W/2)%W-W/2)**2+(yy-cy)**2)/18)
t+=rng.normal(0,7,(W,W)); nmap(np.clip(t,0,255),1.6,O+'tape_n.png'); Image.fromarray(np.full((8,8,3),(17,17,18),np.uint8)).save(O+'tape.png')
Image.fromarray(np.full((8,8,3),(15,15,16),np.uint8)).save(O+'saddle.png')

# POLYGON wordmark traced from the drive-side photo (units: photo px, 4 px = 1 mm)
S=2; X0=(178+1530)/2-696; Y0=181-72; W_,H_=1392,144
G=[ # outer polygons / holes
 [(178,122),(348,122),(348,210),(226,210),(226,240),(178,240)],[(226,149),(300,149),(300,184),(226,184)],
 [(378,122),(556,122),(556,240),(378,240)],[(426,149),(508,149),(508,212),(426,212)],
 [(586,122),(634,122),(634,212),(738,212),(730,240),(586,240)],None,
 [(734,122),(782,122),(796,160),(862,160),(862,122),(911,122),(911,236),(768,236),(757,210),(862,210),(862,188),(758,188)],None,
 [(940,119),(1115,119),(1110,146),(988,146),(988,206),(1066,206),(1066,188),(1040,188),(1026,162),(1115,162),(1115,234),(940,234)],None,
 [(1143,115),(1325,115),(1325,230),(1143,230)],[(1191,142),(1277,142),(1277,203),(1191,203)],
 [(1352,110),(1530,110),(1530,226),(1482,226),(1482,137),(1400,137),(1400,226),(1352,226)],None]
K=S*4; l=Image.new('L',(W_*K//2,H_*K//2),0); d=ImageDraw.Draw(l)
t=lambda p:[((x-X0)*K/2,(y-Y0+(x-854)*.0082)*K/2) for x,y in p]
for a,h in zip(G[::2],G[1::2]):
    d.polygon(t(a),fill=255)
    if h: d.polygon(t(h),fill=0)
l=l.filter(ImageFilter.GaussianBlur(3)).point(lambda v:0 if v<118 else 255 if v>138 else (v-118)*12).resize((W_*S,H_*S),Image.LANCZOS)
im=Image.new('RGBA',l.size,(247,68,14,0)); im.putalpha(l); im.save(O+'logo.png')
n=512; im=Image.new('L',(n*2,n*2),0); d=ImageDraw.Draw(im); d.ellipse((60,60,964,964),fill=255); d.ellipse((250,250,774,774),fill=0); d.ellipse((400,400,624,624),fill=255); l=im.resize((n,n),Image.LANCZOS); im=Image.new('RGBA',(n,n),(247,68,14,0)); im.putalpha(l); im.save(O+'badge.png')
im=Image.new('RGBA',(1024,256),(150,152,158,0)); l=Image.new('L',im.size,0); d=ImageDraw.Draw(l); d.text((60,138),'SHIMANO',font=font("montserrat-latin-800",44),fill=200,anchor='ls')
q=Image.new('L',(560,200),0); ImageDraw.Draw(q).text((10,170),'105',font=font("montserrat-latin-800",150),fill=255,anchor='ls'); q=q.transform((760,200),Image.AFFINE,(1/1.5,.25,-30,0,1.5,-60)); l.paste(255,(300,0),q); im.putalpha(l); im.save(O+'crank.png')
