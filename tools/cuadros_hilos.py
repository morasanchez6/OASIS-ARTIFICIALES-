# Calado OA: líneas largas y onduladas de distintos grosores cruzan toda la hoja (como las del piso),
# después cada una se recoge sobre sí misma hacia un punto dentro de una letra y desde ahí el OA
# se llena como una mancha.  Uso: python3 tools/cuadros_hilos.py src/oa-naranja-original.webp [cuadros] [carpeta]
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
yy, xx = np.ogrid[:GH, :GW]

def punto_dentro(letra, fx, fy):
    ys, xs = np.where(lab == letra)
    tx, ty = xs.min() + fx * (xs.max() - xs.min()), ys.min() + fy * (ys.max() - ys.min())
    peso = dist_in * (lab == letra) - 0.02 * np.sqrt((xx - tx) ** 2 + (yy - ty) ** 2)
    y, x = np.unravel_index(np.argmax(peso), peso.shape)
    return np.array([x, y], float)

O, A = sorted(range(1, n + 1), key=lambda i: np.where(lab == i)[1].mean())[:2]
rng = np.random.default_rng(11)
metas = [(O, .25, .75), (A, .3, .65), (O, .75, .7), (A, .7, .3), (O, .35, .2), (A, .8, .8),
         (O, .8, .3), (A, .45, .4), (O, .2, .45)]
lineas = []
M = 1400
for k, (letra, fx, fy) in enumerate(metas):
    T = punto_dentro(letra, fx, fy)
    sentido = 1 if k % 3 else -1                       # la mayoría entra por la izquierda
    s = np.linspace(0, 1, M)
    x = (-0.12 + 1.24 * s) * GW
    if sentido < 0: x = x[::-1]
    lineas.append(dict(
        T=T, x=x,
        base=rng.uniform(0.15, 0.85) * GH, A=rng.uniform(0.10, 0.24) * GH,
        lam=rng.uniform(0.9, 1.7) * GW, fase=rng.uniform(0, 2 * math.pi),
        incl=rng.uniform(-0.12, 0.08) * GH,
        ancho=rng.uniform(0.35, 1.0) * 80,             # grosor máximo de cada línea (distintos)
        lamw=rng.uniform(0.5, 1.0), fasew=rng.uniform(0, 2 * math.pi),
        ret=rng.uniform(0, 0.12)))

def suave(a, b, t):
    t = min(1, max(0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)

def estado(L, t):
    x = L['x']
    y = L['base'] + L['A'] * np.sin(2 * math.pi * x / L['lam'] + L['fase'] + 1.5 * t) + L['incl'] * (x / GW - 0.5)
    P = np.stack([x, y], 1)
    d = np.argmin(np.hypot(P[:, 0] - L['T'][0], P[:, 1] - L['T'][1]))   # por donde la línea "desagota"
    tirar = suave(L['ret'] + 0.30, L['ret'] + 0.55, t)                  # la línea se acerca al punto
    i = np.arange(M)
    peso = np.exp(-((i - d) / (0.38 * M)) ** 2) * tirar
    P = P + (L['T'] - P[d])[None, :] * peso[:, None]
    return P, d

def dibujar(t):
    img = Image.new('L', (GW, GH), 0); dr = ImageDraw.Draw(img)
    for L in lineas:
        P, d = estado(L, t)
        cabeza = suave(L['ret'], L['ret'] + 0.38, t) * (M - 1)            # entra cruzando la hoja
        recoger = suave(L['ret'] + 0.36, L['ret'] + 0.80, t)              # se recoge hacia la letra
        a = int(recoger * d)
        b = int(min(cabeza, (M - 1) - recoger * (M - 1 - d)))
        if b - a < 3: continue
        for i in range(a, b + 1):
            u = i / M
            g = L['ancho'] * (0.5 + 0.5 * math.sin(2 * math.pi * u / L['lamw'] + L['fasew'])) ** 1.3
            punta = min(1, (i - a) / 70, (b - i) / 70)
            g = max(1.5, g * math.sin(math.pi / 2 * max(0, punta)) ** 0.6)
            x, y = P[i]
            dr.ellipse([x - g / 2, y - g / 2, x + g / 2, y + g / 2], fill=255)
    return np.array(img) > 127

def guardar(calado, p):
    g = Image.fromarray(((~calado) * 255).astype('uint8')).resize((W, H), Image.LANCZOS)
    rgba = Image.new('RGBA', (W, H), color + (255,)); rgba.putalpha(g)
    rgba.quantize(colors=16, method=Image.FASTOCTREE).save(p, optimize=True)

os.makedirs(destino, exist_ok=True)
for f in os.listdir(destino): os.remove(os.path.join(destino, f))
lleno = np.zeros((GH, GW), bool)
for k in range(1, N + 1):
    p = f'{destino}/{k:02d}.png'
    if k == N:
        final = Image.fromarray(src[..., 3].astype('uint8')).resize((W, H), Image.LANCZOS)
        rgba = Image.new('RGBA', (W, H), color + (255,)); rgba.putalpha(final)
        rgba.quantize(colors=16, method=Image.FASTOCTREE).save(p, optimize=True)
        continue
    t = k / N
    c = dibujar(t)
    llegadas = [L for L in lineas if suave(L['ret'] + 0.30, L['ret'] + 0.55, t) > 0.95]
    for L in llegadas:
        x, y = L['T']
        lleno |= oa & ((xx - x) ** 2 + (yy - y) ** 2 < (L['ancho'] * 0.5 + 10) ** 2)
    if llegadas:
        paso = 10 + 110 * suave(0.5, 0.88, t)
        lleno = oa & (ndimage.distance_transform_edt(~lleno) < paso)
    sig = 5 * (1 - suave(0.85, 0.99, t)) + 1
    guardar(ndimage.gaussian_filter((lleno | c).astype(np.float32), sig) > 0.5, p)
print(N, 'cuadros,', len(lineas), 'líneas, color', '#%02x%02x%02x' % color)
