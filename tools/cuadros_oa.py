# Genera la secuencia de cuadros del calado OA creciendo desde adentro de las letras.
# Uso: python3 tools/cuadros_oa.py src/oa-naranja-original.webp
import sys, os, math
import numpy as np
from PIL import Image
from scipy import ndimage
a = np.array(Image.open(sys.argv[1]).convert('RGBA')).astype(float)
alpha = a[..., 3] / 255.0
color = tuple(int(v) for v in np.median(a[a[..., 3] == 255][:, :3], axis=0))
hole = alpha < 0.5
W, H, N = 1600, 770, 90
big = Image.fromarray((hole * 255).astype('uint8')).resize((W * 2, H * 2), Image.BILINEAR)
hb = np.array(big) > 127
d = ndimage.gaussian_filter(ndimage.distance_transform_edt(hb), 2)
vals = np.sort(d[hb])[::-1]; total = len(vals)
os.makedirs('src/oa', exist_ok=True)
for f in os.listdir('src/oa'): os.remove(os.path.join('src/oa', f))
def guardar(g, p):
    rgba = Image.new('RGBA', (W, H), color + (255,)); rgba.putalpha(g)
    rgba.quantize(colors=16, method=Image.FASTOCTREE).save(p, optimize=True)
for k in range(1, N + 1):
    p = f'src/oa/{k:02d}.png'
    if k == N:
        guardar(Image.fromarray((alpha * 255).astype('uint8')).resize((W, H), Image.LANCZOS), p)
    else:
        f = max((1 - math.cos(math.pi * k / N)) / 2, 0.004)
        T = vals[min(total - 1, int(f * total))]
        guardar(Image.fromarray(((~(d > T)) * 255).astype('uint8')).resize((W, H), Image.LANCZOS), p)
print(N, 'cuadros, color', '#%02x%02x%02x' % color)
