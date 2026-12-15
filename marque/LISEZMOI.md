# La marque

Lendormi, le caméléon panthère, refermé en ouroboros. Le dessin d'origine est
dans `source/`, les fichiers livrables à la racine de ce dossier.

Ce dossier n'est pas publié : il vit à la racine du dépôt et non dans
`static/`, donc Hugo ne le recopie pas dans le site construit.

**Le site ne porte plus la rosace.** Depuis décembre 2026 ses icônes sont
l'invite d'un terminal, produite par `outils/invite.py` : un chevron et un
curseur, écrits avec `silkscreen` plutôt que dessinés à la main. Lendormi
reste la marque personnelle, pour YouTube et le reste. Les fichiers servis
sont dans `static/` : `favicon.png`, `favicon-192.png`, `apple-touch-icon.png`,
`logo-pied.png` et `apercu-social.png`.

## Les fichiers

| Fichier | Taille | Pour quoi |
|---|---|---|
| `lendormi.png` | 100 × 100 | le mandala entier, fond transparent, à poser sur n'importe quoi |
| `lendormi-noir-512.png` | 512 × 512 | le même sur champ noir |
| `lendormi-noir-1024.png` | 1024 × 1024 | idem, pour l'impression ou un fond d'écran |
| `youtube-rosace-800.png` | 800 × 800 | l'avatar YouTube : la rosace seule, qui tient encore à 20 px |
| `youtube-mandala-800.png` | 800 × 800 | le mandala entier au même format, pour un affichage qui ne rogne pas en rond |
| `source/ouroboros-origine.png` | 1024 × 1024 | le dessin d'origine, avant recolorage |

## Deux règles qui gouvernent tout

**Un agrandissement se fait par un facteur entier.** 800 = 100 × 8 pour le
mandala, 800 = 50 × 16 pour la rosace. Un facteur fractionnaire fabrique des
pixels de largeurs inégales : c'est le défaut le plus visible sur un dessin
en pixels.

**Chaque petite taille est un dessin, pas une réduction.** Le mandala ramené
à 32 pixels devient une pastille : l'anneau tressé se referme, les rayons
disparaissent. La rosace est donc redessinée à 32, 45 et 48 pour les icônes
du site, à 50 pour l'avatar.

## Refaire les fichiers

Depuis la racine du dépôt :

```bash
python3 -c "
import sys; sys.path.insert(0, 'marque/outils')
from recolorer import recolore
im, avant, apres = recolore()
im.save('/tmp/mandala-100.png')
"
```

`outils/recolorer.py` reprend le dessin d'origine, le ramène à sa grille réelle
de 100 × 100 — mesurée en comparant chaque réduction de 40 à 110 à l'original,
la meilleure l'emporte largement — et ne change que les couleurs. Le
recolorage passe par OKLCH et **ne touche qu'à l'angle de teinte** : chaque
couleur garde sa clarté et sa saturation, sans quoi les écarts de valeur du
dessin s'effondrent et des trous clairs percent les aplats.

`outils/rosace.py` dessine la rosace seule à la taille voulue, `marge`
resserrant le motif pour un recadrage circulaire.
