# Arma parque-oasis.html: la guía del parque en un solo archivo, con las imágenes adentro.
import base64, re
s = open('parque.html', encoding='utf-8').read()
tipos = {'webp': 'image/webp', 'png': 'image/png', 'svg': 'image/svg+xml'}
for ruta in sorted(set(re.findall(r'src/[\w/.-]+\.(?:webp|png|svg)', s))):
    datos = base64.b64encode(open(ruta, 'rb').read()).decode()
    s = s.replace(ruta, 'data:%s;base64,%s' % (tipos[ruta.rsplit('.', 1)[1]], datos))
open('parque-oasis.html', 'w', encoding='utf-8').write(s)
print('parque-oasis.html', len(s) // 1024, 'KB')
