# Arma las versiones en un solo archivo (con las imágenes adentro) de las páginas de la plaza:
# parque.html -> parque-oasis.html (la landing del QR) y flora.html -> flora-oasis.html (las fichas de las flores).
import base64, re
tipos = {'webp': 'image/webp', 'png': 'image/png', 'svg': 'image/svg+xml', 'jpg': 'image/jpeg'}
for origen, destino in [('parque.html', 'parque-oasis.html'), ('flora.html', 'flora-oasis.html')]:
    s = open(origen, encoding='utf-8').read()
    for ruta in sorted(set(re.findall(r'src/[\w/.-]+\.(?:webp|png|svg|jpg)', s))):
        datos = base64.b64encode(open(ruta, 'rb').read()).decode()
        s = s.replace(ruta, 'data:%s;base64,%s' % (tipos[ruta.rsplit('.', 1)[1]], datos))
    open(destino, 'w', encoding='utf-8').write(s)
    print(destino, len(s) // 1024, 'KB')
