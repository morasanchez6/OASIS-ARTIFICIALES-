# Arma index.html (con imágenes aparte) y oasis-artificiales.html (todo en un archivo)
import base64, os
t = open('tools/template.html').read()
n = len([f for f in os.listdir('src/oa') if f.endswith('.png')])
cuadros = '\n'.join(f'        <img src="src/oa/{k:02d}.png" alt="" width="1600" height="770">' for k in range(1, n + 1))
hojas = '\n'.join(f'  <img class="hoja" src="src/intro-{i}.jpg" alt="" width="2000" height="963">' for i in range(1, 9))
out = t.replace('__CUADROS__', cuadros).replace('__HOJAS__', hojas)
open('index.html', 'w').write(out)
s = out
for i in range(1, 9):
    s = s.replace(f'src="src/intro-{i}.jpg"', 'src="data:image/jpeg;base64,' + base64.b64encode(open(f'src/intro-{i}.jpg', 'rb').read()).decode() + '"')
s = s.replace('src="src/plano.webp"', 'src="data:image/webp;base64,' + base64.b64encode(open('src/plano.webp', 'rb').read()).decode() + '"')
s = s.replace('src="src/render.webp"', 'src="data:image/webp;base64,' + base64.b64encode(open('src/render.webp', 'rb').read()).decode() + '"')
for i in range(1, 7):
    s = s.replace(f'src/seccion-{i}-lamina.webp', 'data:image/webp;base64,' + base64.b64encode(open(f'src/seccion-{i}-lamina.webp', 'rb').read()).decode())
    s = s.replace(f'src/seccion-{i}.jpg', 'data:image/jpeg;base64,' + base64.b64encode(open(f'src/seccion-{i}.jpg', 'rb').read()).decode())
for f in ['pradera'] + [f'planta-{k}' for k in range(1, 6)]:
    s = s.replace(f'src/flora/{f}.webp', 'data:image/webp;base64,' + base64.b64encode(open(f'src/flora/{f}.webp', 'rb').read()).decode())
s = s.replace('src/mapa-previo.webp', 'data:image/webp;base64,' + base64.b64encode(open('src/mapa-previo.webp', 'rb').read()).decode())
for f in ['paso-puente', 'paso-plaza']:
    s = s.replace(f'src/{f}.webp', 'data:image/webp;base64,' + base64.b64encode(open(f'src/{f}.webp', 'rb').read()).decode())
for f in ['semilla', 'brote', 'arbol', 'flor', 'fruto-abierto', 'fruto-cerrado', 'implantacion']:
    s = s.replace(f'src/ciclo/{f}.webp', 'data:image/webp;base64,' + base64.b64encode(open(f'src/ciclo/{f}.webp', 'rb').read()).decode())
for f in ['semilla', 'brote', 'arbol', 'flor', 'fruto-abierto', 'fruto-cerrado']:
    s = s.replace(f'src/ciclo-anim/{f}.webp', 'data:image/webp;base64,' + base64.b64encode(open(f'src/ciclo-anim/{f}.webp', 'rb').read()).decode())
for f in ['caminos', 'bancos', 'gradas', 'luz', 'flor-aerea', 'cubierta-ola', 'semillas', 'petalo-calado', 'columna-grada']:
    s = s.replace(f'src/pqm/{f}.webp', 'data:image/webp;base64,' + base64.b64encode(open(f'src/pqm/{f}.webp', 'rb').read()).decode())
for k in range(1, 6):
    s = s.replace(f'src/fichas/ficha-{k}.webp', 'data:image/webp;base64,' + base64.b64encode(open(f'src/fichas/ficha-{k}.webp', 'rb').read()).decode())
# la bitácora: en el archivo único las páginas van adentro
for k in range(1, len(os.listdir('src/bitacora')) + 1):
    s = s.replace(f'src/bitacora/pag-{k:02d}.webp', 'data:image/webp;base64,' + base64.b64encode(open(f'src/bitacora/pag-{k:02d}.webp', 'rb').read()).decode())
s = s.replace('src/pradera-canteros.webp', 'data:image/webp;base64,' + base64.b64encode(open('src/pradera-canteros.webp', 'rb').read()).decode())
s = s.replace('src/oa-letras.png', 'data:image/png;base64,' + base64.b64encode(open('src/oa-letras.png', 'rb').read()).decode())
s = s.replace('src/kit/jacaranda-3.svg', 'data:image/svg+xml;base64,' + base64.b64encode(open('src/kit/jacaranda-3.svg', 'rb').read()).decode())   # la hoja junto al calado
s = s.replace("'src/kit/jacaranda-' + k + '.svg'", "JACARANDA_SVG[k]", 1)   # en el archivo único los íconos van adentro
s = s.replace('var JACARANDA = [', 'var JACARANDA_SVG = {' + ', '.join(f"{k}: 'data:image/svg+xml;base64," + base64.b64encode(open(f'src/kit/jacaranda-{k}.svg', 'rb').read()).decode() + "'" for k in range(1, 9)) + '};\nvar JACARANDA = [', 1)
for k in range(1, n + 1):
    s = s.replace(f'src="src/oa/{k:02d}.png"', 'src="data:image/png;base64,' + base64.b64encode(open(f'src/oa/{k:02d}.png', 'rb').read()).decode() + '"')
open('oasis-artificiales.html', 'w').write(s)
print('listo', n, 'cuadros')
