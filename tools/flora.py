# Recorta la pradera y las plantas de la lámina "Flora nativa" (provisorio hasta tener los PNG finales):
# borra las líneas y marcadores naranjas de la pradera y deja el fondo transparente.
import sys, json
import numpy as np
from PIL import Image
from scipy import ndimage

a = np.array(Image.open(sys.argv[1]).convert('RGBA')).astype(float)

def sin_fondo(rgba):
    rgb = rgba[..., :3]
    m = rgb.min(2)
    alfa = np.clip((250 - m) / 10, 0, 1) * (rgba[..., 3] / 255)
    out = rgba.copy(); out[..., 3] = alfa * 255
    return out

# pradera
Y0, Y1 = 520, 1012
p = a[Y0:Y1].copy()
r, g, b = p[..., 0], p[..., 1], p[..., 2]
naranja = (r > 140) & (r - g > 35) & (r - b > 50)
naranja = ndimage.binary_dilation(naranja, iterations=2)
lab, n = ndimage.label(ndimage.binary_opening(naranja, iterations=3))
marcas = []
for i, s in enumerate(ndimage.find_objects(lab), 1):
    area = (lab[s] == i).sum()
    if area > 60:
        cy, cx = ndimage.center_of_mass(lab == i)
        marcas.append((round(cx), round(cy), int(area)))
# relleno por difusión (sin OpenCV)
rgb = p[..., :3].copy()
rgb[:62, 1140:] = 253; naranja[:62, 1140:] = False   # texto de la lámina que asoma arriba a la derecha
m = naranja.copy()
for _ in range(60):
    if not m.any(): break
    vecinos = ndimage.uniform_filter(np.where(m[..., None], 0, rgb), size=(5, 5, 1))
    peso = ndimage.uniform_filter((~m).astype(float), size=5)
    ok = m & (peso > 0.15)
    rgb[ok] = vecinos[ok] / peso[ok][:, None]
    m = m & ~ok
p[..., :3] = rgb
Image.fromarray(sin_fondo(p).astype('uint8')).save('src/flora/pradera.png', optimize=True)

# plantas sueltas (verbena, salvia, flechilla, cortaderita, lantana)
cajas = [(113, 1532, 265, 1733), (306, 1541, 471, 1733), (530, 1536, 664, 1767), (715, 1559, 891, 1743), (930, 1578, 1304, 1765)]
for k, (x0, y0, x1, y1) in enumerate(cajas, 1):
    Image.fromarray(sin_fondo(a[y0:y1, x0:x1]).astype('uint8')).save(f'src/flora/planta-{k}.png', optimize=True)
print(json.dumps({'pradera': [a.shape[1], Y1 - Y0], 'marcas': sorted(marcas)}))
