# Calado OA formado por líneas que fluyen sobre la hoja (como las cintas del piso de la plaza)
# y se van juntando hasta formar el OA.  Uso: python3 tools/cuadros_lineas.py src/oa-naranja-original.webp
import sys, os, math
import numpy as np
from PIL import Image

src = np.array(Image.open(sys.argv[1]).convert('RGBA')).astype(float)
color = tuple(int(v) for v in np.median(src[src[..., 3] == 255][:, :3], axis=0))
W, H = 1600, 770            # tamaño de cada cuadro
S = 2                       # sobremuestreo para bordes suaves
GW, GH = W * S, H * S
N = int(sys.argv[2]) if len(sys.argv) > 2 else 96

# máscara del OA (1 = calado) a la resolución de trabajo
oa = np.array(Image.fromarray(((src[..., 3] < 128) * 255).astype('uint8')).resize((GW, GH), Image.BILINEAR)) > 127
ys = np.where(oa.any(1))[0]
y0, y1 = ys.min(), ys.max()

rng = np.random.default_rng(11)
ESP = 78                          # separación entre cintas al final (px de trabajo)
filas = np.arange(y0 - ESP / 2, y1 + ESP, ESP)
K = len(filas)
lineas = []
for k, yk in enumerate(filas):
    lineas.append(dict(
        y=yk,
        A=rng.uniform(0.12, 0.30) * GH,            # amplitud inicial de la onda
        lam=rng.uniform(0.9, 1.7) * GW,            # largo de la onda
        fase=rng.uniform(0, 2 * math.pi),
        incl=rng.uniform(-0.35, -0.12) * GH,       # cintas que suben hacia la derecha, como en el piso
        retraso=rng.uniform(0, 0.12),              # entran de a una
        ancho=rng.uniform(0.45, 0.95) * ESP,       # grosor de la cinta mientras fluye
        lamw=rng.uniform(0.5, 1.1) * GW,           # cada cinta se ensancha y afina a lo largo
        fasew=rng.uniform(0, 2 * math.pi),
    ))

X = np.arange(GW, dtype=np.float32)
Y = np.arange(GH, dtype=np.float32)[:, None]

def suave(a, b, t):
    t = min(1, max(0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)

def cuadro(t):
    m = np.zeros((GH, GW), bool)
    juntar = suave(0.18, 0.82, t)                  # 0 = ondas sueltas, 1 = líneas rectas en su fila
    rellenar = suave(0.55, 1.0, t)                 # las líneas engordan dentro del OA
    soltar = suave(0.6, 0.95, t)                   # y se apagan fuera del OA
    for L in lineas:
        entrada = suave(L['retraso'], L['retraso'] + 0.3, t)   # la cinta entra desde la izquierda
        cabeza = -0.15 * GW + entrada * 1.35 * GW
        if cabeza <= 0: continue
        u = X / GW
        onda = L['A'] * np.sin(2 * math.pi * X / L['lam'] + L['fase'] + 5.0 * t) + L['incl'] * (u - 0.5)
        cy = L['y'] + (1 - juntar) * onda
        # grosor: cinta afinada en las puntas (forma de hoja) que se vuelve una banda pareja
        punta = np.clip(np.minimum(X, cabeza - X) / (0.25 * GW), 0, 1)
        fino = L['ancho'] * (0.45 + 0.55 * np.sin(2 * math.pi * X / L['lamw'] + L['fasew'])) * np.sin(np.pi / 2 * punta) ** 0.6
        grueso = ESP * 1.12
        g_in = fino + (grueso - fino) * rellenar
        g_out = fino * (1 - soltar)
        visible = X < cabeza
        dist = np.abs(Y - cy[None, :])
        dentro = dist < (g_in / 2)[None, :]
        fuera = dist < (g_out / 2)[None, :]
        m |= ((dentro & oa) | (fuera & ~oa)) & visible[None, :]
    return m

def guardar(calado, p):
    g = Image.fromarray(((~calado) * 255).astype('uint8')).resize((W, H), Image.LANCZOS)
    rgba = Image.new('RGBA', (W, H), color + (255,)); rgba.putalpha(g)
    rgba.quantize(colors=16, method=Image.FASTOCTREE).save(p, optimize=True)

if __name__ == '__main__':
    destino = sys.argv[3] if len(sys.argv) > 3 else 'src/oa'
    os.makedirs(destino, exist_ok=True)
    for f in os.listdir(destino): os.remove(os.path.join(destino, f))
    final = Image.fromarray((src[..., 3]).astype('uint8')).resize((W, H), Image.LANCZOS)
    for k in range(1, N + 1):
        p = f'{destino}/{k:02d}.png' if N < 100 else f'{destino}/{k:03d}.png'
        if k == N:
            rgba = Image.new('RGBA', (W, H), color + (255,)); rgba.putalpha(final)
            rgba.quantize(colors=16, method=Image.FASTOCTREE).save(p, optimize=True)
        else:
            guardar(cuadro(k / N), p)
    print(N, 'cuadros,', K, 'líneas, color', '#%02x%02x%02x' % color)
