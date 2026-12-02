# Convierte las ilustraciones planas y el calado OA a SVG nítido (potrace).
import sys, subprocess, json, re
import numpy as np
from PIL import Image
SRC = sys.argv[1]; OUT = sys.argv[2]
# (archivo, recorte (x0,y0,x1,y1) o None)
ILL = [('3.png',None),('4.png',None),('5.png',None),('6.png',None),
       ('7.png',None),('8.png',None),('9.png',(0,5,580,432)),('10.png',None)]

def trace(mask, scale):
    h, w = mask.shape
    im = Image.fromarray((mask*255).astype('uint8')).resize((w*scale, h*scale), Image.BICUBIC)
    bw = (np.array(im) > 127)
    Image.fromarray(((~bw)*255).astype('uint8')).convert('1').save('/tmp/_t.pbm')
    subprocess.run(['potrace','/tmp/_t.pbm','-s','-o','/tmp/_t.svg','--flat','-a','1.0','-O','0.2','-t','4'], check=True)
    svg = open('/tmp/_t.svg').read()
    g = re.search(r'<g transform="([^"]+)"', svg).group(1)
    d = ' '.join(re.findall(r'<path d="([^"]+)"', svg))
    # potrace usa unidades de pt con escala; ajustamos la transformación al tamaño original
    return g, d, scale

meta = {}
for i, (f, crop) in enumerate(ILL, 1):
    im = Image.open(f'{SRC}/{f}').convert('RGB')
    if crop: im = im.crop(crop)
    a = np.array(im).astype(int)
    lum = a.sum(2)
    ink = lum < 600
    color = '#%02x%02x%02x' % tuple(np.median(a[lum < 450] if (lum<450).sum()>100 else a[ink], axis=0).astype(int))
    # cobertura: distancia al blanco normalizada respecto del color
    c = np.median(a[ink], axis=0)
    cov = np.clip((765 - lum) / max(765 - c.sum(), 1), 0, 1)
    scale = 4 if im.width < 800 else 2
    g, d, s = trace(cov > 0.5 if False else cov, scale)
    w, h = im.size
    open(f'{OUT}/hoja-{i}.svg','w').write(
      f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"><g transform="scale({1/s})"><g transform="{g}" fill="{color}"><path d="{d}"/></g></g></svg>')
    meta[f'hoja-{i}'] = dict(w=w, h=h, color=color)

# Calado OA: el lila es la hoja, lo que no es lila son las letras (huecos)
im = Image.open(f'{SRC}/1.png').convert('RGB').crop((0,0,560,406))
a = np.array(im).astype(int)
lil = np.array([178,171,223])
dist = np.sqrt(((a - lil)**2).sum(2))
hole = np.clip(dist / 60.0, 0, 1)
g, d, s = trace(hole, 8)
open(f'{OUT}/calado-oa.json','w').write(json.dumps(dict(w=560, h=406, transform=f'scale({1/s}) {g}', d=d, lilac='#b2abdf')))
meta['lilac'] = '#b2abdf'
print(json.dumps(meta, indent=1))
