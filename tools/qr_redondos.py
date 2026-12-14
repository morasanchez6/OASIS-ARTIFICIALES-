# QR redonditos: puntos en vez de cuadrados y ojos con esquinas redondeadas. Mismas direcciones de siempre.
# El de la landing ya existía (qr-landing-redondo) y no se toca, para que coincida con lo impreso.
import qrcode
from PIL import Image, ImageDraw
BASE = 'https://morasanchez6.github.io/OASIS-ARTIFICIALES-/'
QRS = {'qr-flora-redondo': BASE + 'flora.html', 'qr-parque-redondo': BASE + 'parque.html'}
for k, f in enumerate(['verbena', 'salvia', 'flechilla', 'cortaderita', 'lantana'], 1):
    QRS[f'qr-flora-{k}-{f}-redondo'] = BASE + f'flora.html#{f}'
S = 40
for nombre, url in QRS.items():
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=4); q.add_data(url); q.make(fit=True)
    m = q.get_matrix(); n = len(m); b = 4
    ojos = [(b, b), (b, n - b - 7), (n - b - 7, b)]
    en_ojo = lambda r, c: any(r0 <= r < r0 + 7 and c0 <= c < c0 + 7 for r0, c0 in ojos)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n} {n}" width="1000" height="1000">', f'<rect width="{n}" height="{n}" fill="#ffffff"/>', '<g fill="#000000">']
    im = Image.new('RGB', (n * S, n * S), 'white'); d = ImageDraw.Draw(im)
    for r in range(n):
        for c in range(n):
            if m[r][c] and not en_ojo(r, c):
                svg.append(f'<circle cx="{c + .5}" cy="{r + .5}" r=".45"/>')
                d.ellipse([c * S + 2, r * S + 2, (c + 1) * S - 2, (r + 1) * S - 2], fill='black')
    for r0, c0 in ojos:
        svg.append(f'<path fill-rule="evenodd" d="M{c0+.7},{r0} h5.6 a.7,.7 0 0 1 .7,.7 v5.6 a.7,.7 0 0 1 -.7,.7 h-5.6 a.7,.7 0 0 1 -.7,-.7 v-5.6 a.7,.7 0 0 1 .7,-.7 Z M{c0+1.3},{r0+1} h4.4 a.3,.3 0 0 1 .3,.3 v4.4 a.3,.3 0 0 1 -.3,.3 h-4.4 a.3,.3 0 0 1 -.3,-.3 v-4.4 a.3,.3 0 0 1 .3,-.3 Z"/>')
        svg.append(f'<rect x="{c0+2}" y="{r0+2}" width="3" height="3" rx=".6"/>')
        d.rounded_rectangle([c0 * S, r0 * S, (c0 + 7) * S - 1, (r0 + 7) * S - 1], radius=int(.7 * S), fill='black')
        d.rounded_rectangle([(c0 + 1) * S, (r0 + 1) * S, (c0 + 6) * S - 1, (r0 + 6) * S - 1], radius=int(.3 * S), fill='white')
        d.rounded_rectangle([(c0 + 2) * S, (r0 + 2) * S, (c0 + 5) * S - 1, (r0 + 5) * S - 1], radius=int(.6 * S), fill='black')
    svg.append('</g></svg>')
    open(f'qr/{nombre}.svg', 'w').write('\n'.join(svg))
    im.save(f'qr/{nombre}.png', optimize=True)
    print(nombre, url)
