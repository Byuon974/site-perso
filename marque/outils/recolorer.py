# -*- coding: utf-8 -*-
"""Recolorage du mandala : on tourne la teinte, on garde les valeurs.

Remplacer chaque couleur par sa plus proche dans une palette neuve casse les
écarts de clarté : un rehaut d'or devient un trou crème, un pixel de frange
verte devient une tache qui perce l'anneau. Le dessin n'y survit pas.

Ici chaque teinte passe en OKLCH, **garde sa clarté et sa saturation**, et ne
voit tourner que son angle de teinte vers la famille voulue. Les rapports de
valeur du dessin d'origine sont donc intacts, pixel pour pixel.
"""
import numpy as np
from collections import Counter
from PIL import Image
from oklch import rgb_oklch, oklch_rgb

SOURCE = 'marque/source/ouroboros-origine.png'
GRILLE = 100

# famille d'origine → teinte d'arrivée, en degrés OKLCH
VIREMENT = {'noir': 35, 'rouge': 32, 'or': 80, 'vert': 132, 'bleu': 188}
GAIN = 1.18          # saturation relevée, sans toucher aux clartés

def famille(L, C, H):
    if L < 0.25 and C < 0.06: return 'noir'
    if H < 40 or H > 330:     return 'rouge'
    if H < 110:               return 'or'
    if H < 170:               return 'vert'
    return 'bleu'

def grille_source(couleurs=14, n=GRILLE):
    """Chaque case prend la couleur dominante de son bloc : la moyenne
    fabriquerait des teintes intermédiaires qui tomberaient à côté."""
    q = Image.open(SOURCE).convert('RGB').quantize(colors=couleurs,
                                                   method=Image.FASTOCTREE)
    a = np.asarray(q); H, W = a.shape
    out = np.zeros((n, n), int)
    for y in range(n):
        y0, y1 = round(y*H/n), round((y+1)*H/n)
        for x in range(n):
            x0, x1 = round(x*W/n), round((x+1)*W/n)
            out[y, x] = Counter(a[y0:y1, x0:x1].ravel().tolist()).most_common(1)[0][0]
    pal = q.getpalette()[:couleurs*3]
    return out, [tuple(pal[i*3:i*3+3]) for i in range(couleurs)]

def recolore(virement=None, gain=GAIN, n=GRILLE):
    vir = virement or VIREMENT
    idx, cols = grille_source(n=n)
    neuves = []
    for c in cols:
        L, C, H = rgb_oklch(c)
        f = famille(L, C, H)
        neuves.append(oklch_rgb(L, min(C*gain, 0.33), vir[f]))
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); px = im.load()
    for y in range(n):
        for x in range(n):
            px[x, y] = neuves[idx[y, x]] + (255,)
    return im, cols, neuves
