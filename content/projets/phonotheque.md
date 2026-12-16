---
title: "Phonothèque"
slug: "phonotheque"
# L'ancienne adresse redirige : un lien partagé ne doit pas casser
# parce qu'un titre a changé.
aliases: ["/projets/auto-downloader/"]
description: "Outil en ligne de commande qui récupère une bande originale de jeu sur un site d'archive communautaire. Python lit la page, curl fait les transferts : parallélisme, reprise et réessais ne sont pas réécrits."
date: 2026-05-24
image: "/images/uploads/projet-auto-downloader.png"
tags: ["Python", "CLI", "curl", "curl_cffi", "lxml"]
status: "Maintenu"
role: "Conception et développement solo"
period: "2024 à 2026"
draft: false
---

> Un outil en ligne de commande qui récupère une bande originale de jeu vidéo sur un site d'archive tenu par des fans, quand elle n'est vendue nulle part ailleurs. Python lit la page d'album et en tire titres, durées, tailles et adresses. Tout le reste, curl le fait déjà mieux que ce que j'écrirais.

La capture d'écran montre une version antérieure. Le principe tient, les commandes ont changé.

## Ce que le projet était

C'était mon premier outil complet, écrit en 2024, avant même que je me serve d'une IA pour coder. `requests` pour les pages, `BeautifulSoup` pour le HTML, une boucle qui téléchargeait les pistes l'une après l'autre. Il marchait. Il était aussi lent, fragile, plein de code que je n'aurais pas dû écrire.

Le détail qui résume le reste : j'avais écrit ma propre barre de progression, ma propre logique de reprise, mes propres réessais. Trois fonctionnalités que `curl` possède depuis vingt ans, que je réimplémentais mal, dont chaque cas limite me coûtait une soirée.

La réécriture de 2026 part de là.

## Python lit, curl transfère

La répartition tient en une phrase : **Python lit les pages, curl fait les transferts.**

Lire une page d'album demande du jugement, car il faut trouver la liste des pistes dans un tableau dont les entêtes changent, reconnaître une durée d'une taille, apparier les colonnes aux formats annoncés. C'est du travail sur la structure : Python y gagne.

Transférer 98 fichiers ne demande aucun jugement, seulement de bien le faire : en parallèle, en reprenant ce qui est tronqué, en réessayant ce qui échoue, en montrant où ça en est. `curl` sait tout cela. Lui écrire une liste d'adresses et de destinations coûte 2 lignes ; la réécrire en Python coûte 200 lignes et des bogues.

Le programme construit donc une configuration `curl`, la lui passe sur l'entrée standard, lit son compte rendu. L'option `--write-out` rend une ligne par transfert, avec le code de sortie, le statut HTTP et les octets reçus : c'est le bilan, il vient de l'outil qui a fait le travail.

Cette séparation a une conséquence qui m'a décidé : **l'option `-C` écrit la configuration sur la sortie standard et s'arrête.** On peut donc faire les transferts soi-même, sans le programme :

```
khinsider.py URL -C | curl -K -
```

Un outil qui sait rendre son travail à un autre outil n'a pas besoin qu'on lui fasse confiance.

## Une seule requête sur 98 a besoin d'un déguisement

Le site est derrière Cloudflare, d'où la réponse naïve : faire passer toutes les requêtes par une bibliothèque qui imite l'empreinte TLS d'un navigateur, ce qui est lent et lourd.

Mesuré : **la page d'album rend 403 à `curl` nu, les pages de piste rendent 200.** La protection ne garde donc qu'une porte sur 98. Une seule requête passe par `curl_cffi` avec une empreinte de Chrome ; les 97 autres partent en parallèle par `curl` ordinaire.

Deux autres mesures ont changé le code, l'une et l'autre invisibles sans essai :

```
Ce que je croyais                 Ce que la mesure a donné
──────────────────────            ──────────────────────────────────────
--parallel-max=3 suffit           curl 8.5.0 refuse la forme collée :
                                  seule « --parallel-max 3 » passe
--parallel suffit à paralléliser  sans --parallel-immediate, curl attend
                                  un multiplexage HTTP/2 et sert en
                                  HTTP/1.1, un fichier à la fois
```

## Reprendre sans poser de question

Relancer la même commande ne reprend que ce qui manque, alors que l'implémentation naïve interroge le serveur pour chaque fichier, par une requête `HEAD`, afin de comparer les tailles : 98 requêtes avant la première piste.

La page d'album annonce déjà la taille de chaque piste. Le programme compare donc à ce qui est sur le disque, avec une tolérance, parce que les étiquettes et la pochette posées ensuite font grossir le fichier. Pour le reste, `curl` et son `-C -` suffisent.

Mesuré : **`-C -` couvre à lui seul le fichier absent, le fichier complet et le fichier tronqué, sans une seule requête `HEAD`.** Un album déjà récupéré se relance en quelques secondes : l'essentiel du travail consiste à ne rien faire.

## Lire une page dont les entêtes changent

La première version repérait les colonnes par leur titre. Le site a depuis changé ses entêtes : l'outil a rendu des durées à la place des tailles sans rien signaler.

La version actuelle ne lit plus les entêtes : elle regarde le contenu des cellules. Une colonne dont la moitié des valeurs ressemble à `3:42` est la colonne des durées ; une colonne dont la moitié ressemble à `4.63 MB` est une colonne de tailles. Les entêtes servent encore, mais seulement à nommer le format d'une colonne déjà identifiée.

> Les entêtes d'un site changent, le contenu de ses cellules non. Quand les deux peuvent servir d'indice, prendre celui qui ne bouge pas.

La taille elle-même a demandé une mesure, puisque `4.63 MB` vaut 4 854 906 octets sur ce site, donc des mébioctets, pas des mégaoctets décimaux : 4,63 % d'écart, assez pour qu'une reprise retélécharge un fichier déjà complet.

## Ce que l'affichage a coûté

Le programme aligne les titres en colonnes, où une troncature naïve à 46 caractères fonctionne jusqu'au premier album japonais : mesuré, **14 caractères y occupent 24 colonnes** : la ligne passe à la suivante.

La troncature compte donc en colonnes et non en caractères, un signe large valant double. C'est 10 lignes de code pour un détail que personne ne remarque quand il marche.

Dans le même esprit, les pistes sont numérotées sur le nombre de chiffres de l'album : au-delà de 99 pistes, `100` se trierait avant `11`. Les albums récupérés par une version antérieure, numérotés sur 2 chiffres, sont renommés au passage plutôt que retéléchargés.

## Un aperçu qui se rappelle lui-même

La recherche ouvre `fzf`, où une touche affiche les pistes de l'album survolé : cet aperçu relance alors le programme en mode liste : il n'y a qu'un endroit qui sache lire une page d'album ; il est déjà écrit.

Ce raccourci a un coût de sécurité qu'il faut voir. **`fzf` substitue la valeur dans une commande shell** : une adresse hostile s'y exécuterait. Elle est donc réduite aux caractères d'une URL avant tout usage ; le chemin du programme est protégé par `shlex.quote`.

C'est le seul endroit du projet où une donnée venue du réseau approche d'un interpréteur. Il méritait un commentaire dans le code, une ligne ici.

## Les conventions d'une commande

L'outil respecte ce qu'on attend d'une commande Unix, parce que c'est ce qui permet de l'enchaîner :

```
Flux                 Ce qui y passe
──────────────       ──────────────────────────────────────────────
sortie standard      le chemin du dossier, rien d'autre
sortie d'erreur      le récit, la barre de progression, les alertes
code de sortie       0 fait, 1 échec, 2 usage, 127 dépendance absente
```

D'où `cd "$(khinsider.py URL)"`, qui marche parce que rien d'autre ne pollue la sortie standard. Les couleurs s'éteignent sur `NO_COLOR` sans éteindre le reste du récit : la norme ne parle que de couleur.

Un détail de forme qui a sa raison : `--version` et `--help` répondent **avant** les imports de bibliothèques tierces. Un utilisateur à qui il manque une dépendance peut encore lire l'aide pour savoir laquelle installer.

## Le rôle de l'IA

La version de 2024 est écrite à la main, avant que j'utilise une IA pour coder. La réécriture de 2026 est faite avec. L'écart entre les deux ne tient pas à la vitesse de frappe.

Ce que l'IA a apporté : une revue qui ne se fatigue pas. Chaque mesure citée plus haut vient d'une question posée à voix haute, vérifiée dans un terminal. Elle propose un essai, je le lance, le résultat tranche.

Ce qu'elle n'a pas apporté : la décision de déléguer les transferts à `curl`. Elle venait d'une soirée passée à déboguer ma propre reprise sur fichier tronqué, de la constatation que je réécrivais mal un outil que j'avais déjà installé.

## Ce qui est délibérément absent

**Aucune interface graphique.** L'outil s'enchaîne, il ne se clique pas.

**Aucune base de données.** L'état tient dans le système de fichiers : un fichier à la bonne taille est un fichier fait.

**Aucune bibliothèque de téléchargement.** `curl` est déjà là, sur toutes les machines qui m'intéressent ; il fait mieux.

**Aucun partage public du code.** Ce que l'outil récupère est protégé par le droit d'auteur ; un outil clé en main donnerait à n'importe qui le moyen de solliciter ce site à grande échelle. Les sites d'archives tenus par des bénévoles ferment quand on les traite en ressource gratuite.

## Ce que le projet m'a appris

**Le code qu'on n'écrit pas ne casse pas.** Mes 200 lignes de parallélisme, de reprise et de réessais ont disparu dans 2 lignes de configuration `curl`. Rien n'a été perdu : le programme a cessé d'avoir des bogues à cet endroit.

**Une mesure vaut mieux qu'une architecture.** La découverte que la protection ne garde qu'une requête sur 98 a plus changé le programme que n'importe quelle décision de conception. Elle a coûté un après-midi de comptage.

**Un indice stable bat un indice lisible.** Les entêtes d'un tableau se lisent mieux que ses cellules ; ce sont pourtant les cellules qu'il faut croire, parce qu'elles ne changent pas.

Cette répartition est devenue ma manière de bâtir un outil, que les 2 suivants reprennent. [Bibliothèque de guides](/projets/bibliotheque-de-guides/) laisse `curl` prendre les pages et `pandoc` produire les formats ; [Archivage automatisé](/projets/archivage-automatise/) laisse `wget` écrire le WARC et ne garde que le jugement. À chaque fois, la question posée en premier est la même : qu'est-ce qui existe déjà et fait mieux que ce que j'écrirais ?
