from PIL import Image,ImageFilter
import numpy as np
a=np.asarray(Image.open('salida/shadow_raw.png').convert('L').filter(ImageFilter.GaussianBlur(2)),float)/255
al=np.clip(np.clip((1-a)*1.25,0,1)-.012,0,1); o=np.zeros((*al.shape,4),np.uint8);o[...,3]=al*255; Image.fromarray(o).save('../sombra.png')
