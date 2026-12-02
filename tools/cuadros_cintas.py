# Calado OA orgánico: pocas cintas gruesas fluyen sobre la hoja, se acercan al OA
# y las letras se van "llenando" desde donde pasan las cintas, como una mancha que se expande.
# Uso: python3 tools/cuadros_cintas.py src/oa-naranja-original.webp [cuadros] [carpeta]
import sys, os, math
import numpy as np
from PIL import Image
from scipy import ndimage

src = np.array(Image.open(sys.argv[1]).convert('RGBA')).astype(float)
color = tuple(int(v) for v in np.median(src[src[..., 3] == 255][:, :3], axis=0))
N = int(sys.argv[2]) if len(sys.argv) > 2 else 96
destino = sys.argv[3] if len(sys.argv) > 3 else 'src/oa'
W, H, S = 1600, 770, 2
GW, GH = W * S, H * S
oa = np.array(Image.fromarray(((src[..., 3] < 128) * 255).astype('uint8')).resize((GW, GH), Image.BILINEAR)) > 127
ys = np.where(oa.any(1))[0]; y0, y1 = ys.min(), ys.max()

rng = np.random.default_rng(5)
K = 7
cintas = []
for k in range(K):
    cintas.append(dict(
        y=y0 + (k + 0.5) / K * (y1 - y0),          # fila por donde termina pasando (dentro del OA)
        A=rng.uniform(0.16, 0.34) * GH,            # ondulación al principio
        A2=rng.uniform(0.03, 0.06) * GH,           # ondulación suave al final (nunca rectas)
        lam=rng.uniform(1.0, 1.8) * GW,
        fase=rng.uniform(0, 2 * math.pi),
        incl=rng.uniform(-0.4, -0.15) * GH,        # suben hacia la derecha, como en el piso
        retraso=rng.uniform(0, 0.14),
        ancho=rng.uniform(0.55, 1.0) * 70,         # grosor (px de trabajo)
        lamw=rng.uniform(0.5, 1.1) * GW,
        fasew=rng.uniform(0, 2 * math.pi),
    ))
X = np.arange(GW, dtype=np.float32)
Y = np.arange(GH, dtype=np.float32)[:, None]

def suave(a, b, t):
    t = min(1, max(0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)

def cintas_en(t, escala=1.0):
    m = np.zeros((GH, GW), bool)
    juntar = suave(0.15, 0.7, t)
    for C in cintas:
        entrada = suave(C['retraso'], C['retraso'] + 0.32, t)
        cabeza = -0.15 * GW + entrada * 1.4 * GW
        if cabeza <= 0: continue
        u = X / GW
        suelta = C['A'] * np.sin(2 * math.pi * X / C['lam'] + C['fase'] + 4.0 * t) + C['incl'] * (u - 0.5)
        junta = C['A2'] * np.sin(2 * math.pi * X / C['lam'] + C['fase'] + 4.0 * t)
        cy = C['y'] + suelta * (1 - juntar) + junta * juntar
        punta = np.clip(np.minimum(X, cabeza - X) / (0.22 * GW), 0, 1)
        g = escala * C['ancho'] * (0.5 + 0.5 * np.sin(2 * math.pi * X / C['lamw'] + C['fasew'])) * np.sin(np.pi / 2 * punta) ** 0.6
        m |= (np.abs(Y - cy[None, :]) < (g / 2)[None, :]) & (X < cabeza)[None, :]
    return m

def guardar(calado, p):
    g = Image.fromarray(((~calado) * 255).astype('uint8')).resize((W, H), Image.LANCZOS)
    rgba = Image.new('RGBA', (W, H), color + (255,)); rgba.putalpha(g)
    rgba.quantize(colors=16, method=Image.FASTOCTREE).save(p, optimize=True)

os.makedirs(destino, exist_ok=True)
for f in os.listdir(destino): os.remove(os.path.join(destino, f))
lleno = np.zeros((GH, GW), bool)            # lo que ya se caló dentro del OA (nunca retrocede)
radio_max = ndimage.distance_transform_edt(oa).max() * 2.2
for k in range(1, N + 1):
    p = f'{destino}/{k:02d}.png'
    if k == N:
        final = Image.fromarray(src[..., 3].astype('uint8')).resize((W, H), Image.LANCZOS)
        rgba = Image.new('RGBA', (W, H), color + (255,)); rgba.putalpha(final)
        rgba.quantize(colors=16, method=Image.FASTOCTREE).save(p, optimize=True)
        continue
    t = k / N
    c = cintas_en(t)
    semilla = c & oa
    r = radio_max * suave(0.48, 0.97, t) ** 1.6
    if r > 0 and semilla.any():               # las letras se llenan desde donde pasan las cintas
        lleno |= oa & (ndimage.distance_transform_edt(~semilla) < r)
    apagar = suave(0.55, 0.92, t)             # afuera, las cintas se afinan hasta desaparecer
    afuera = (cintas_en(t, 1 - apagar) & ~oa) if apagar < 1 else np.zeros_like(oa)
    adentro = lleno | semilla
    if lleno.any():                           # bordes redondeados, sin astillas
        adentro = (ndimage.gaussian_filter(adentro.astype(np.float32), 7) > 0.5) & oa | semilla
    guardar(adentro | afuera, p)
print(N, 'cuadros,', K, 'cintas, color', '#%02x%02x%02x' % color)
