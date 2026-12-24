from lib import *
def paint():
    # iridescent paint: slate diffuse pigment + copper-pink metallic flake + clear coat
    m=mat('paint','#484b5a',0,.36,1.,.03); b=m.node_tree.nodes['Principled BSDF']; b.inputs['IOR'].default_value=1.8; b.inputs['Specular Tint'].default_value=(3.1,1.28,1.36,1)
def materials():
    paint(); mat('hole','#040404',0,.9)
    mat('rim','#0d0d0f',.2,.36);mat('hub','#101011',.7,.35);mat('spoke','#151516',.85,.32);mat('nipple','#111111',.6,.4);mat('brass','#b8965a',1,.35)
    mat('alu','#c9cacc',1,.32);mat('alu_d','#3a3b3e',.9,.38);mat('steel','#8f9194',1,.28);mat('rotor','#b9babc',1,.27);mat('rotor_arm','#3b3c3e',.8,.4);mat('lockring','#1c1c1d',.8,.35)
    mat('chain_o','#a59c93',1,.3);mat('chain_i','#6f6d6a',1,.34);mat('cassette','#a39c93',1,.3)
    mat('ring','#26272a',.85,.36);mat('ring_in','#5c5d60',.95,.36);mat('crank','#111214',.55,.26,.7);mat('rd','#0d0e10',.4,.27,.6);mat('cage','#b4b6ba',1,.24);mat('cal','#111214',.5,.3,.4)
    mat('plastic','#0d0d0e',0,.48);mat('rubber','#0b0b0b',0,.6);mat('hose','#0c0c0c',0,.38);mat('anod','#0e0e10',.6,.4);mat('tapeend','#0a0a0b',0,.5);mat('hood','#111112',0,.68);mat('lever','#0f1012',.5,.28,.6)
    mat('mate','#141516',0,.5);mat('tor','#1b1b1d',.75,.36);mat('cromo','#d3d5d8',1,.13)
    mat('butyl','#17171a',0,.5);mat('rimtape','#1f4f8f',0,.45);mat('ceram','#2b2a29',0,.35);mat('pad','#4a3f38',.35,.75)
    mat('rail','#1c1c1e',.8,.35)
    T='salida/tex/'
    texmat('tyre',T+'tyre.png',0,.78,alpha=False,normal=T+'tyre_n.png',nstr=1); texmat('tyre_label',T+'label.png',0,.6)
    texmat('tape',T+'tape.png',0,.62,alpha=False,normal=T+'tape_n.png',nstr=.6)
    texmat('saddle',None or T+'saddle.png',0,.55,alpha=False)
    texmat('logo',T+'logo.png',0,.38,coat=1.); texmat('badge',T+'badge.png',0,.38,coat=1.); texmat('crank_txt',T+'crank.png',.3,.4); texmat('crank_txt_d',T+'crank.png',.3,.4)
    for n in MATS['tyre_label'].node_tree.nodes:
        if n.type=='TEX_IMAGE': n.extension='REPEAT'
