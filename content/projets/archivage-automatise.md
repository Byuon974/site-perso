---
title: "Archivage automatisé"
description: "Trois outils qui archivent une page web et la rendent lisible hors ligne. Le premier capture en WARC sans rien savoir du site, le deuxième en tire un document sans réseau, le troisième traite le cas simple en une commande."
date: 2026-09-21
image: "/images/uploads/projet-archivage-automatise.png"
tags: ["Bash", "Python", "CLI", "WARC", "Pandoc", "lxml"]
status: "Maintenu"
role: "Conception et développement solo"
period: "2026"
draft: false
---

> Trois commandes pour un seul geste : garder une page web et pouvoir la relire quand elle aura disparu. `aspirer` capture, `rendre` convertit, `lire` traite le cas où rien de tout cela n'est nécessaire. Elles ne partagent aucune bibliothèque, seulement un format de fichier et une convention de sortie.

Elles sont nées du découpage de [Bibliothèque de guides](/projets/bibliotheque-de-guides/), qui savait archiver un guide de jeu sur 2 sites précis. La question qui a produit cette famille tenait en une phrase : que faut-il savoir d'un site, à quel moment faut-il le savoir ?

---

## Trois outils pour un seul geste

La réponse sépare la prise de la lecture, parce que les 2 n'ont ni le même coût ni les mêmes contraintes.

```
aspirer URL                    rendre capture.warc.gz
     │                                  │
     ▼                                  ▼
  le réseau                        le disque seul
  une fois                         autant de fois qu'on veut
  rien à comprendre                tout le jugement est ici
     │                                  │
     └────> capture.warc.gz <───────────┘
                 le contrat
```

`aspirer URL | rendre` enchaîne les 2 : le premier écrit le chemin de l'archive sur sa sortie standard, le second le lit sur son entrée. Rien d'autre ne les relie.

Ce contrat a une conséquence pratique qui vaut l'effort : quand un rendu sort mal, on corrige `rendre` et on rejoue, sans toucher au site. Une page capturée en 2026 se rendra encore dans 5 ans, avec un meilleur outil, sans que le site ait besoin d'exister.

---

## Pourquoi un WARC et pas un dossier de fichiers

Un dossier de fichiers garde ce que le serveur a envoyé. Un WARC garde aussi **comment il l'a envoyé** : la requête, les en-têtes de réponse, le code HTTP, l'empreinte sha1 de chaque ressource, l'adresse IP qui a répondu, l'horodatage.

Cette différence paraît théorique jusqu'au premier échec, où une page qui rend 200 avec un corps de 12 kilo-octets et 14 scripts n'est pas une page vide : c'est une page de défi qui attend un navigateur. Sans les en-têtes, les 2 cas se ressemblent et l'on soupçonne son propre lecteur.

Le format a aussi un coût, que la mesure a imposé de traiter. **Un WARC garde la réponse telle quelle, compression comprise.** Un site peut servir en gzip sans qu'on le demande ; le document reste alors illisible dans l'archive tant qu'on ne décompresse pas à la lecture. `rendre` lit donc l'en-tête `Content-Encoding` de chaque enregistrement avant de décoder.

Un détail d'interopérabilité du même ordre : **wget écrit l'adresse cible entre chevrons** dans ses enregistrements. Un lecteur qui prend la valeur telle quelle ne retrouve jamais ses ressources. Deux caractères, une heure perdue.

---

## Ce que wget ne demande pas

`aspirer` s'appuie sur wget, qui sait écrire du WARC. Une seconde passe lui donne ce qu'il ne voit pas.

wget suit les attributs qu'une page déclare normalement : `src`, `href`, `srcset`. Or le web moderne cache ses adresses ailleurs :

- dans des attributs `data-*`, pour les images chargées à la demande ;
- dans un `srcset` dont wget ne prend qu'un candidat, pas tous ;
- dans un `<use href>` de SVG, qui pointe vers un fichier de symboles ;
- dans un `<source>` de `<picture>` ou de `<video>`.

La seconde passe lit le CDX que wget a produit, reparcourt les pages HTML capturées, liste les adresses absentes de la capture. Elle ne suit ni `<a>` ni `<iframe>` : **ce sont des pages ; les suivre ferait de la capture une exploration.** Un archiveur qui décide seul de visiter la page suivante finit par aspirer un site entier.

Trois réglages viennent d'échecs, chacun payé une fois :

- **`--span-hosts`** : sans lui, wget jette toute ressource servie par un autre
  hôte, donc les images de tout site derrière un CDN ;
- **`--reject-regex '%5C'`** : une adresse tirée d'un attribut JSON arrive
  échappée à contre-oblique ; wget enregistre alors une page d'erreur sous ce nom ;
- **des en-têtes de navigateur complets**, derrière `--navigateur` : un site qui
  rend 403 ne regarde pas que l'agent utilisateur, il attend les `Sec-Fetch-*`
  qu'un navigateur envoie toujours.

Ce dernier réglage reste désactivé par défaut, car se présenter comme un navigateur quand on n'en est pas un relève du contournement : l'option existe, elle se demande, l'en-tête `warcinfo` de l'archive consigne qu'elle a servi.

---

## Trouver le texte sans connaître le site

C'est le cœur de `rendre`, la raison pour laquelle il n'a aucun sélecteur à maintenir.

Le bloc à garder est **celui qui porte presque tout le texte**, d'où la méthode : l'outil mesure la longueur du texte de chaque conteneur, prend le plus gros, descend tant qu'un enfant en porte au moins 90 % sans perdre de tableau ni d'image. La descente s'arrête dès qu'elle coûterait un élément : un `<div>` qui contient 95 % du texte mais pas le tableau de données n'est pas le bon bloc.

Avant cette mesure, le chrome du site part. Retirer `<nav>`, `<header>`, `<footer>` et `<aside>` ne suffit pas : **les sites bâtissent leur chrome en div nommées** : un `<div class="commentthread_area">` survit à tous les retraits sémantiques. L'outil retire donc aussi les blocs dont la classe ou l'identifiant contient un mot de chrome, avec un garde-fou : un bloc qui porte plus du quart du texte de la page n'est pas du chrome, quel que soit son nom.

Les images paresseuses demandent le même genre de recherche, puisqu'une `<img>` moderne n'a souvent pas de `src` utile : l'adresse est dans un `data-src`, un `data-srcset`, ou dans le `<source>` du `<picture>` qui l'entoure. Quand plusieurs tailles sont proposées, `rendre` prend la plus grande : c'est une archive, pas un affichage.

---

## Les div qui jouent au tableau

Un tableau de données écrit en `<div>` est fréquent et il résiste à toute conversion : Pandoc rend une suite de paragraphes là où il y avait une grille.

`rendre` les rétablit avant extraction, par 2 indices : le rôle ARIA déclaré (`role="table"`, `role="row"`, `role="cell"`), à défaut le dernier mot de la classe (`data-table`, `grid-row`, `col-cell`). Un conteneur qui porte le rôle de tableau et dont les descendants portent des rôles de ligne et de cellule redevient un vrai tableau.

Les tableaux que le site sert lui-même passent par le même nettoyage, parce que rien ne dit qu'ils sont mieux formés. C'est sur eux qu'une mesure a changé le code.

---

## Un bogue de Pandoc qui tronque sans rien dire

Un navigateur déplace de lui-même, avant le tableau, ce qui traîne entre 2 lignes : un `<div>` oublié, un `<u>` vide, un commentaire. Les convertisseurs ne s'accordent pas là-dessus.

```
Pandoc 3.1      ignore l'intrus, le document est complet
Pandoc 3.8      s'arrête à cet endroit et rend un document tronqué,
                sans message, sans code d'erreur
```

Un document tronqué qui sort avec un code de sortie zéro est le pire cas possible : rien ne le signale, on ne s'en aperçoit qu'en relisant. `rendre` fait donc le déplacement lui-même, avant d'appeler Pandoc, compte les intrus sortis. Un contenu réel est remonté avant le tableau ; une coquille vide est supprimée.

> Un outil en aval qui change de comportement d'une version à l'autre n'est pas une dépendance, c'est un pari. Faire soi-même le travail dont dépend la correction du résultat coûte 20 lignes et supprime le pari.

---

## Échouer en nommant ce qu'on a reçu

Quand l'extraction rend moins de 200 caractères, `rendre` dit plutôt ce qu'il a lu :

```
✗ https://exemple.invalid/page : moins de 200 caractères à rendre
    HTTP 200, 12436 octets reçus, 14 script(s), 0 image(s)
    page de défi (« just a moment ») : le site attend un navigateur,
    la capture ne porte pas le document
```

La liste des signatures de défi est courte et explicite : les formules des services de protection les plus répandus, plus les mots qu'une page de vérification affiche. Quand l'une apparaît, le diagnostic est donné avec sa suite : réaspirer avec `--navigateur`.

Le même principe gouverne `aspirer`, qui traduit chaque code HTTP en cause et en remède :

```
Code         Ce qui est dit                      Ce qui est proposé
──────       ────────────────────────────        ─────────────────────────
aucun        pas de réponse                      robots.txt a pu l'interdire
401, 403     accès refusé                        réessayer avec --navigateur
429, 503     débit refusé                        --delai 2, ou plus tard
2xx          la réponse n'est pas un document    voir le fichier CDX
```

Et quand une capture est interrompue, le dossier part avec elle. Un dossier sans `capture.warc.gz` tromperait celui qui le trouvera dans 6 mois.

---

## lire, pour le cas où rien de tout cela n'est nécessaire

Une documentation technique sert souvent déjà du markdown, à qui le demande, si bien que mobiliser une capture WARC pour l'obtenir serait absurde.

`lire` essaie donc 3 portes avant de convertir quoi que ce soit : l'adresse suffixée en `.md`, un en-tête `Accept: text/markdown`, enfin un `<link type="text/markdown">` déclaré par la page. Faute des 3, il convertit l'article par Pandoc.

Un contrôle mérite sa ligne : **il refuse du HTML servi sous un nom `.md`.** Un site qui répond à `/api.md` par sa page d'accueil est fréquent ; la réponse porte alors un `<!doctype html>` que rien d'autre ne trahit. Les 200 premiers octets suffisent à le voir.

```bash
lire https://exemple.invalid/docs/api          # le markdown sur stdout
lire -o pages/ liste.txt                       # un .md par URL
```

---

## Le rôle de l'IA

Le travail s'est partagé de la même façon que sur les projets précédents : la frontière n'a pas bougé.

L'IA a servi sur ce qui se documente : la structure d'un fichier WARC, les subtilités de `--write-out`, la forme d'un filtre Lua. Elle lit une spécification plus vite que moi.

Elle n'a rien pu faire sur ce qui s'observe. Que Pandoc 3.8 tronque là où 3.1 ignorait, je l'ai découvert sur un document rendu court sans raison, en comparant 2 machines. Que la seconde passe soit nécessaire, je l'ai su en comptant les images manquantes d'une capture qui paraissait complète. Ces choses-là ne se demandent pas, elles se constatent.

---

## Ce qui est délibérément absent

**Aucun moteur JavaScript.** Une page qui n'existe qu'après exécution n'est pas capturée : l'archive le déclare dans son en-tête `warcinfo` plutôt que de laisser croire le contraire.

**Aucun suivi des liens.** `aspirer` prend la page qu'on lui donne et ses ressources, jamais la page suivante. La limite est un choix : un archiveur qui explore devient un robot d'indexation, avec la charge que cela met sur le site d'en face.

**Aucune base de données.** L'état tient dans les fichiers : une archive est un fichier, un rendu est un dossier.

**Aucun code publié.** Comme pour les autres outils de cette famille, montrer les choix me paraît compatible avec le respect des sites concernés ; en distribuer le binaire ne l'est pas.

---

## Ce que le projet m'a appris

**Un format commun vaut mieux qu'une bibliothèque commune.** Les 3 outils ne partagent aucun code. Ils partagent un fichier WARC et une convention de sortie standard, ce qui suffit à les enchaîner et laisse chacun évoluer seul. C'est la leçon Unix ; elle se vérifie à chaque fois qu'on en remplace un.

**L'ignorance est parfois la bonne architecture.** `rendre` ne connaît aucun site et n'a donc rien à mettre à jour quand une classe CSS change. La version qui connaissait 2 sites demandait une correction à chaque refonte de l'un des 2.

**Séparer selon ce qui coûte, pas selon les étapes.** Le réseau coûte, au site d'en face autant qu'à soi. Le disque ne coûte rien. Tout ce qui demande du jugement est passé du côté qui ne coûte rien, ce qui le rend reprenable à volonté.

**Un échec muet coûte plus cher qu'un arrêt net.** Un document tronqué par Pandoc sans message, une capture vide prise pour une page vide, une image jamais demandée faute d'avoir lu le bon attribut : ces 3 défauts ont en commun de ne rien signaler. Le travail a consisté autant à les faire parler qu'à les corriger.

Reste ce que le découpage rend possible et que je n'ai pas encore fait. Une archive prise aujourd'hui porte les octets, les en-têtes et les empreintes : elle se rendra dans 5 ans avec un meilleur extracteur, sur une page dont le site aura fermé. Le format a été choisi pour ça, la question ouverte est de savoir ce que je capture pendant qu'il en est encore temps.
