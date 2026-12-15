# -*- coding: utf-8 -*-
"""La rosace seule : étoile à 8 branches autour de l'œil fendu.

Le mandala complet ne tient pas en favicon — l'anneau tressé se referme en
pastille dès 24 pixels. La rosace, elle, est une figure simple : des
triangles qui rayonnent autour d'un œil. Elle est donc redessinée à chaque
petite taille plutôt que réduite, et c'est elle qui sert d'icône.

Teintes relevées sur le mandala recoloré.
"""
import numpy as np

TEINTES = ['#030202',   # 0 champ sombre
           '#00423d',   # 1 lagon profond
           '#00867c',   # 2 lagon
           '#009f94',   # 3 lagon clair
           '#036862',   # 4 lagon d'ombre
           '#659734',   # 5 canne
           '#6b9940',   # 6 canne claire
           '#e79f00',   # 7 or
           '#ffc62e']   # 8 or clair
FOND, LAGON_P, LAGON, LAGON_C, LAGON_O, CANNE, CANNE_C, OR, OR_C = range(9)

def rosace(n, marge=1.0):
    """`marge` resserre le dessin : à 0.88 il tient dans le cercle inscrit
    avec du jeu, ce qu'exige une plateforme qui recadre en rond."""
    ys, xs = np.mgrid[0:n, 0:n]
    x, y = ((xs + .5)/n - .5)/marge, ((ys + .5)/n - .5)/marge
    r = np.hypot(x, y)
    deg = np.degrees(np.arctan2(-y, x)) % 360
    c = np.full((n, n), FOND, int)

    a8 = np.abs(((deg % 45)/45) - .5)*2          # 0 au centre d'un secteur
    a4 = np.abs(((deg % 90)/90) - .5)*2

    # les grandes branches, en lagon, jusqu'aux bords
    c = np.where(r < 0.500 - 0.190*a8, LAGON, c)
    c = np.where(r < 0.465 - 0.185*a8, LAGON_C, c)
    # les branches intercalées, en canne, plus courtes
    c = np.where(r < 0.420 - 0.160*a4, CANNE, c)
    c = np.where(r < 0.330 - 0.120*a4, CANNE_C, c)
    # le disque d'ombre qui porte l'œil
    c = np.where(r < 0.300, LAGON_P, c)
    c = np.where(r < 0.265, LAGON_O, c)
    c = np.where(r < 0.225, FOND, c)

    # l'œil : amande d'or, pupille fendue à la verticale
    amande = (x/0.205)**2 + (y/0.115)**2 <= 1
    c = np.where(amande, OR, c)
    c = np.where(((x/0.150)**2 + (y/0.075)**2 <= 1), OR_C, c)
    # la pupille : une fente verticale, étroite, comme chez le reptile
    fente = (np.abs(x) < 0.032) & (np.abs(y) < 0.100)
    c = np.where(fente & amande, FOND, c)
    return c
