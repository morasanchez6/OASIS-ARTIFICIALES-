# Arma index.html (con imágenes aparte) y oasis-artificiales.html (todo en un archivo)
import base64, os
t = open('tools/template.html').read()
n = len([f for f in os.listdir('src/oa') if f.endswith('.png')])
cuadros = '\n'.join(f'        <img src="src/oa/{k:02d}.png" alt="" width="1600" height="770">' for k in range(1, n + 1))
hojas = '\n'.join(f'  <img class="hoja" src="src/intro-{i}.jpg" alt="" width="2000" height="963">' for i in range(1, 9))
mapa = open('src/intro-mapa.svg').read().strip()
out = t.replace('__CUADROS__', cuadros).replace('__HOJAS__', hojas).replace('__MAPA__', mapa)
open('index.html', 'w').write(out)
s = out
# archivo único: cada imagen que usa la landing va adentro (las de las secciones viejas, que ya no se muestran, quedan afuera)
import re, mimetypes
VIEJAS = ('src/bitacora/', 'src/pqm/', 'src/fichas/', 'src/paso-', 'src/mapa-previo', 'src/ciclo/', 'src/pradera-canteros')
TIPOS = {'webp': 'image/webp', 'png': 'image/png', 'jpg': 'image/jpeg', 'svg': 'image/svg+xml'}
cache = {}
def adentro(m):
    ruta = m.group(0)
    if ruta.startswith(VIEJAS) or not os.path.exists(ruta):
        return ruta
    if ruta not in cache:
        cache[ruta] = 'data:' + TIPOS[ruta.rsplit('.', 1)[1]] + ';base64,' + base64.b64encode(open(ruta, 'rb').read()).decode()
    return cache[ruta]
s = re.sub(r'src/[A-Za-z0-9_./-]+\.(?:webp|png|jpg|svg)', adentro, s)
open('oasis-artificiales.html', 'w').write(s)
print('listo', n, 'cuadros,', len(cache), 'imágenes adentro,', round(len(s) / 1e6, 1), 'MB')
