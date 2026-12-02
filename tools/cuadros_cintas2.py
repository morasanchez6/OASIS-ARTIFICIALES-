# Calado OA: las cintas onduladas de antes entran por la izquierda y, como en cuadros_rios.py,
# cada una desemboca dentro de una letra; desde ahí el OA se llena como una mancha que se expande.
# Uso: python3 tools/cuadros_cintas2.py src/oa-naranja-original.webp [cuadros] [carpeta]
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

src = np.array(Image.open(sys.argv[1]).convert('RGBA')).astype(float)
color = tuple(int(v) for v in np.median(src[src[..., 3] == 255][:, :3], axis=0))
N = int(sys.argv[2]) if len(sys.argv) > 2 else 96
destino = sys.argv[3] if len(sys.argv) > 3 else 'src/oa'
W, H, S = 1600, 770, 2
GW, GH = W * S, H * S
oa = np.array(Image.fromarray(((src[..., 3] < 128) * 255).astype('uint8')).resize((GW, GH), Image.BILINEAR)) > 127
dist_in = ndimage.distance_transform_edt(oa)
lab, n = ndimage.label(oa)

def punto_dentro(letra, fx, fy):
    """punto bien adentro de la letra, cerca de la posición relativa (fx, fy) de su caja"""
    ys, xs = np.where(lab == letra)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    tx, ty = x0 + fx * (x1 - x0), y0 + fy * (y1 - y0)
    peso = dist_in * (lab == letra) - 0.02 * np.hypot(*np.meshgrid(np.arange(GW) - tx, np.arange(GH) - ty))
    y, x = np.unravel_index(np.argmax(peso), peso.shape)
    return np.array([x, y], float)

# letras ordenadas de izquierda a derecha
orden = sorted(range(1, n + 1), key=lambda i: np.where(lab == i)[1].mean())[:2]
O, A = orden
# (origen fuera de la hoja, dos puntos de control, destino dentro de una letra, grosor, retraso, ondas)
R = [   # todas entran por la izquierda, onduladas y subiendo hacia la derecha, como las del piso
    ((-0.10, 0.95), (0.35, 0.70), (0.95, 0.95), punto_dentro(A, 0.80, 0.80), 70, 0.00, 2.2),
    ((-0.10, 0.80), (0.30, 0.95), (0.20, 0.75), punto_dentro(O, 0.25, 0.75), 58, 0.05, 2.6),
    ((-0.10, 0.62), (0.40, 0.40), (0.80, 0.75), punto_dentro(A, 0.30, 0.65), 66, 0.02, 2.0),
    ((-0.10, 0.45), (0.30, 0.30), (0.50, 0.75), punto_dentro(O, 0.75, 0.70), 52, 0.08, 2.4),
    ((-0.10, 0.30), (0.50, 0.05), (1.00, 0.30), punto_dentro(A, 0.60, 0.25), 74, 0.04, 1.8),
    ((-0.10, 0.15), (0.25, 0.05), (0.30, 0.25), punto_dentro(O, 0.35, 0.20), 60, 0.10, 2.8),
    ((-0.10, 0.05), (0.60, -0.05), (0.75, 0.30), punto_dentro(O, 0.80, 0.30), 48, 0.13, 2.2),
]
rios = []
for (p0, c1, c2, p3, ancho, ret, ondas) in R:
    P = np.array([[p0[0] * GW, p0[1] * GH], [c1[0] * GW, c1[1] * GH], [c2[0] * GW, c2[1] * GH], p3])
    s = np.linspace(0, 1, 900)[:, None]
    curva = (1 - s) ** 3 * P[0] + 3 * (1 - s) ** 2 * s * P[1] + 3 * (1 - s) * s ** 2 * P[2] + s ** 3 * P[3]
    d = np.gradient(curva, axis=0); nrm = np.stack([-d[:, 1], d[:, 0]], 1); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-9
    rios.append(dict(meta=p3, curva=curva, nrm=nrm, ancho=ancho * S / 2 * 1.4, ret=ret, ondas=ondas, fase=len(rios) * 1.7))

def suave(a, b, t):
    t = min(1, max(0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)

def dibujar_rios(t):
    img = Image.new('L', (GW, GH), 0); dr = ImageDraw.Draw(img)
    for r in rios:
        cabeza = suave(r['ret'], r['ret'] + 0.5, t)          # la punta avanza hasta la letra
        cola = suave(r['ret'] + 0.32, r['ret'] + 0.82, t)    # la cola la sigue y se mete adentro
        if cabeza <= cola: continue
        m = len(r['curva'])
        i0, i1 = int(cola * (m - 1)), int(cabeza * (m - 1))
        largo = max(1, i1 - i0)
        for i in range(i0, i1 + 1, 2):
            u = (i - i0) / largo                              # 0 en la cola, 1 en la punta
            forma = max(0.0, math.sin(math.pi * min(1, u * 1.15))) ** 0.7 if u < 0.87 else max(0.0, math.sin(math.pi * 0.87 * 1.15)) ** 0.7 * max(0.0, 1 - (u - 0.87) / 0.13) ** 0.5
            g = r['ancho'] * (0.25 + 0.75 * forma) * (0.4 + 0.6 * (0.5 + 0.5 * math.sin(i / m * 2 * math.pi * 1.6 + r['fase'])))
            onda = 0.075 * GH * math.sin(i / m * 2 * math.pi * r['ondas'] + r['fase'] + 3 * t) * (1 - i / m) ** 0.8
            x, y = r['curva'][i] + r['nrm'][i] * onda
            dr.ellipse([x - g / 2, y - g / 2, x + g / 2, y + g / 2], fill=255)
    return np.array(img) > 127

def guardar(calado, p):
    g = Image.fromarray(((~calado) * 255).astype('uint8')).resize((W, H), Image.LANCZOS)
    rgba = Image.new('RGBA', (W, H), color + (255,)); rgba.putalpha(g)
    rgba.quantize(colors=16, method=Image.FASTOCTREE).save(p, optimize=True)

os.makedirs(destino, exist_ok=True)
for f in os.listdir(destino): os.remove(os.path.join(destino, f))
lleno = np.zeros((GH, GW), bool)
avance = 0.0
for k in range(1, N + 1):
    p = f'{destino}/{k:02d}.png'
    if k == N:
        final = Image.fromarray(src[..., 3].astype('uint8')).resize((W, H), Image.LANCZOS)
        rgba = Image.new('RGBA', (W, H), color + (255,)); rgba.putalpha(final)
        rgba.quantize(colors=16, method=Image.FASTOCTREE).save(p, optimize=True)
        continue
    t = k / N
    c = dibujar_rios(t)
    # las cintas que ya llegaron siembran su letra; antes solo pasan por encima
    llegadas = [r for r in rios if suave(r['ret'], r['ret'] + 0.5, t) > 0.97]
    if llegadas:
        for r in llegadas:
            x, y = r['meta']; yy, xx = np.ogrid[:GH, :GW]
            lleno |= oa & ((xx - x) ** 2 + (yy - y) ** 2 < (r['ancho'] * 0.6) ** 2)
        # crecimiento como mancha que fluye dentro de la letra (paso a paso, nunca retrocede)
        paso = 12 + 120 * suave(0.45, 0.85, t)
        lleno = oa & (ndimage.distance_transform_edt(~lleno) < paso)
    m = (lleno | c).astype(np.float32)
    sig = 6 * (1 - suave(0.85, 0.99, t)) + 1
    guardar(ndimage.gaussian_filter(m, sig) > 0.5, p)
print(N, 'cuadros,', len(rios), 'cintas, color', '#%02x%02x%02x' % color)
