"""Logo « invite » : le chevron et le curseur, écrits avec une police pixel.

Le modèle est un terminal sous i3 : pas de barre de titre, pas de pastilles
rondes, rien que l'invite. Le glyphe n'est pas dessiné à la main, il sort de
`silkscreen` en graisse 700, rendu sans anticrénelage puis seuillé pour que
les pixels restent francs.

Mesure qui a décidé de la forme : « >TVS_ » fait 5 signes, soit 6 pixels par
signe dans un carré de 32. Le nom ne tient donc pas dans l'icône ; il tiendrait
dans un bandeau, que `large()` sait composer si le besoin revient.

La police n'est pas versionnée ici. Pour refaire les fichiers :

    npm pack @fontsource/silkscreen
    tar -xzf fontsource-silkscreen-*.tgz
    python3 -c "from fontTools.ttLib.woff2 import decompress; \
        decompress('package/files/silkscreen-latin-700-normal.woff2', \
                   'polices/ttf/silkscreen-latin-700-normal.ttf')"
    python3 invite.py
"""
from PIL import Image, ImageFont, ImageDraw

# Les 4 teintes viennent de static/css/tokens.css : l'icône et la page
# doivent dire la même chose. Mises au bleu en décembre 2026.
ENCRE_100 = (0x09,0x15,0x22); ENCRE_1000=(0xeb,0xf3,0xfb)
BLEUET_500 = (0x3e,0x67,0x94); BLEUET_700=(0x75,0xa2,0xd5)
BRAISE_700 = (0xeb,0xac,0x6b)
TTF = 'polices/ttf/%s-latin-%s-normal.ttf'

def rnd(x): return max(1, int(round(x)))

def police_pour(nom, poids, segs, ecarts, cible):
    """Corps le plus grand dont la ligne complète tient dans `cible` pixels."""
    chemin = TTF % (nom, poids); garde=None
    for t in range(4, 400):
        f = ImageFont.truetype(chemin, t)
        l = sum(f.getlength(s) for s in segs) + sum(ecarts)*t/10
        if l > cible: break
        garde = (t, f)
    return garde

def masque(S, f, txt, x, y):
    im = Image.new('L', S, 0)
    ImageDraw.Draw(im).text((x,y), txt, font=f, fill=255)
    return im.point(lambda v: 255 if v>127 else 0)

def poser(taille, nom, poids, segs, couleurs, ecarts, part_large, fond):
    W,H = taille
    t, f = police_pour(nom, poids, segs, ecarts, W*part_large)
    larg = sum(f.getlength(s) for s in segs) + sum(ecarts)*t/10
    bb = f.getbbox(''.join(segs))
    x = round((W-larg)/2); y = round((H-(bb[3]+bb[1]))/2)
    # On compose d'abord sur un calque vide ; on recentre ensuite sur l'encre
    # réellement posée : les métriques d'une police donnent un cadre théorique
    # qui déborde du dessin : le logo paraîtrait décalé en haut à gauche.
    calque = Image.new('RGBA', taille, (0,0,0,0)); cp = calque.load()
    dx = 0
    for i,(s,c) in enumerate(zip(segs, couleurs)):
        m = masque(taille, f, s, x+dx, y); mp = m.load()
        for jj in range(H):
            for ii in range(W):
                if mp[ii,jj] > 127: cp[ii,jj] = (*c,255)
        dx += f.getlength(s) + (ecarts[i]*t/10 if i < len(ecarts) else 0)
    bb = calque.getbbox()
    im = Image.new('RGBA', taille, (*fond,255))
    if bb:
        encre = calque.crop(bb)
        im.paste(encre, ((W-encre.width)//2, (H-encre.height)//2), encre)
    return im

def carre(S, nom='silkscreen', poids='700', c1=ENCRE_1000, c2=BRAISE_700, fond=ENCRE_100):
    """L'invite nue : chevron et curseur. Le dessin des favicons."""
    return poser((S,S), nom, poids, ['>','_'], [c1,c2], [1.6], 0.84, fond)

def large(W, H, nom='silkscreen', poids='700', mot='TVS',
          c1=ENCRE_1000, c2=ENCRE_1000, c3=BRAISE_700, fond=ENCRE_100):
    """L'invite avec le nom : aperçu social, pied de page."""
    return poser((W,H), nom, poids, ['>',mot,'_'], [c1,c2,c3], [2.2,2.2], 0.76, fond)

def agrandir(im,k): return im.resize((im.width*k,im.height*k), Image.NEAREST)


if __name__ == '__main__':
    import os
    S = os.environ.get('CIBLE', '../../static/') + '/'
    # Chaque petite taille est un dessin ; les grandes sont un multiple
    # entier de l'une d'elles, jamais un redimensionnement fractionnaire.
    for nom, grille, k in (('favicon.png', 32, 1), ('favicon-192.png', 48, 4),
                           ('apple-touch-icon.png', 45, 4), ('logo-pied.png', 24, 1)):
        im = carre(grille)
        if k > 1: im = agrandir(im, k)
        im.convert('RGB').save(S + nom)
        print('%-22s grille %3d x%d -> %dx%d' % (nom, grille, k, im.width, im.height))
    og = poser((1200, 630), 'silkscreen', '700', ['>', '_'],
               [ENCRE_1000, BRAISE_700], [1.6], 0.56, ENCRE_100)
    og.convert('RGB').save(S + 'apercu-social.png')
    print('apercu-social.png      1200x630')
