---
title: "Chacun son fork"
date: 2026-10-19
draft: false
description: "Porter un jeu en 2 jours m'a convaincu que le coût du logiciel sur mesure s'est effondré. Ce que le libre y gagne, ce qu'il risque d'y perdre et ce que cela ouvre à n'importe quelle entreprise."
tags: ["logiciel libre", "FOSS", "portage", "méthode", "IA"]
categories: ["méthode"]
---

Depuis des mois, mon fil d'actualité me répète qu'une IA peut ouvrir n'importe quel programme comme une boîte de conserve. Décompilé, porté, cloné, craqué : les mots circulent sans qu'on prenne la peine de les distinguer. Plus le sujet chauffe, moins on en parle précisément. J'ai préféré aller voir par moi-même. Le matériau était sous la main : un jeu que j'avais acheté, vendu pour Windows seulement, alors que je joue sur un PC Linux et sur une console portable Android.

Il a tourné sur les 2 machines au bout de 2 jours. Ce chiffre m'a appris davantage que tout ce que j'avais lu sur le sujet. Ce qu'il annonce dépasse largement les jeux vidéo.

## Un droit peu connu se démocratise

Le logiciel libre repose sur une promesse simple : quand une décision ne me convient pas, je prends les sources et je pars de mon côté. Ce droit a 40 ans. La plupart de ceux qui en bénéficient tous les jours ignorent pourtant qu'ils le détiennent.

Ceux qui le savaient butaient sur la facture, qui ne se trouve pas là où on la cherche. La copie du dépôt est gratuite : ce qui vient après coûte. Un fork se corrige en effet et se porte sur chaque version suivante, de sorte que cette charge courante faisait le tri.

La décompilation de *Super Mario Galaxy* donne la mesure de ce prix : le projet Petari l'a menée à 100 % fin septembre 2026, après près de 7 ans et demi de travail bénévole. Ses auteurs précisent n'avoir employé aucune IA, puisque leur règlement l'interdit.

Mon portage, lui, a demandé 2 jours.

S'il existe, c'est que personne d'autre n'allait le faire : aucun comité à convaincre, aucun vote qui glisse de trimestre en trimestre, aucune politique de dépôt à faire évoluer. Le besoin était le mien, le travail aussi. Il m'aurait néanmoins fallu des semaines il y a encore peu.

Le cas n'est pas isolé. Hakan Seven voulait ouvrir des plans DWG sous Linux : il a écrit Open CAD Studio en Rust, sous licence GPL ; il poursuit le développement tant que les dons couvrent le coût de l'IA. Le fork a changé d'unité de mesure : il se comptait en années d'un bénévole, il se compte maintenant en facture mensuelle. C'est le fait marquant de l'année.

## Tout le monde libre et chacun dans son coin

Cette liberté retrouvée a son prix, masqué par les questions de droit qui occupent toutes les discussions.

Ce qui me trouble, c'est l'atomisation : le même programme se fractionne en milliers de variantes privées, chacune avec ses propres défauts, tandis que les correctifs ne remontent plus vers l'amont. Le modèle qui a bâti l'écosystème ouvert reposait sur l'inverse : la rareté de l'effort forçait la mise en commun. Quand maintenir coûtait cher, contribuer en amont restait la seule voie raisonnable.

Cette contrainte disparaît : chacun régénère son outil pour lui-même, sans que rien ne l'oblige à le rendre utilisable par d'autres. Un correctif qui dort dans un dépôt privé ne sert jamais qu'une personne.

Un portage macOS non officiel de Notepad++, écrit avec des agents en avril 2026, a déjà valu à son auteur une plainte pour marque. Don Ho, créateur du programme, l'a désavoué publiquement ; le projet s'appelle depuis Nextpad++.

## Où sont passées ces 2 journées ?

Pas dans l'écriture. Celle-ci a pris quelques heures ; le reste est parti dans une chaîne d'outils et dans une architecture qui tienne juridiquement.

Un joueur fantôme venu de l'accéléromètre de la console, un écran noir dont la cause m'échappe encore (je n'ai pas renoncé, j'ai seulement arrêté de chercher), un écran de configuration dont la correction consistait à ne rien corriger. Ces 3 pannes ne se déduisaient d'aucune lecture des sources : aucun agent ne me les aurait signalées avant que je branche l'appareil.

Les licences ont pesé autant que les lignes. Une seule bibliothèque propriétaire au cœur du son fermait d'avance toute distribution ouverte. Ce genre de vérification se fait au début d'un chantier, faute de quoi elle se paie à la fin.

Le jugement reste entier, lui aussi : décider qu'un programme mérite d'être maintenu avant de tenir le dépôt sur la durée. Ces 2 jours tiennent en une phrase : le goulot d'étranglement a quitté la production.

## Ce que cela ouvre à une entreprise

Un particulier qui porte un programme devine tout : les sources lui manquent, la documentation aussi et les ingénieurs qui l'ont écrit ne répondront pas. À l'inverse, l'entreprise qui détient ces 3 ressources part de bien plus haut, à outils égaux.

Depuis l'automne 2026, Brandon Thomas a publié ArtCraft, une suite graphique écrite en Rust avec un assistant, qu'il présente lui-même comme très préliminaire ; il l'a doublée depuis de CADCraft, annoncé comme une réimplémentation d'AutoCAD en salle blanche. Rick Brewster, de son côté, a fait écrire environ 180 000 lignes de Direct2D selon la même méthode, pour que Paint.NET tourne sous Wine.

Ces résultats restent certes grossiers : les programmes tombent en panne, certains fichiers DWG produits demeurent illisibles par les outils d'Autodesk. La demande, elle, est ancienne : les forums d'Autodesk réclament Fusion sous Linux depuis des années, quelques utilisateurs se disant même prêts à rendre leur licence pour l'obtenir. La capacité manquait, pas l'envie.

Une entreprise dont toute la valeur repose sur la difficulté de programmer son produit se retrouve exposée : cette difficulté est son seul fossé. Celle dont la valeur tient à ses serveurs, à son catalogue ou à sa communauté l'est beaucoup moins. Réécrire une interface de streaming ne donne accès à aucun catalogue. Les accords signés avec les ayants droit ne se clonent pas.

La question se pose alors : un produit tient-il à la difficulté de le refaire ou à ce qu'un clone n'aurait pas ?

## Ceux qui ont choisi l'inverse

On peut jouer autre chose que le verrouillage : Mojang a annoncé en octobre 2025 cesser d'obscurcir le code de *Minecraft: Java Edition*, précisément pour faciliter la vie des moddeurs. Gabe Newell, lui, répète depuis 2011 que le piratage relève du service avant de relever du prix. Steam a prospéré en rendant l'achat plus simple que le téléchargement illégal, autrement dit en traitant le symptôme par le service.

Le raisonnement vaut au-delà du jeu, me semble-t-il : les mêmes outils qui menacent une entreprise abaissent ses propres coûts. Elle avance, elle, avec ses sources et ses droits, que personne d'autre ne possède.

## Le plus dur commence après

Ce portage m'a montré un métier où produire cesse d'être le facteur limitant. J'y vois une invitation à viser plus haut, car les chantiers qu'on écartait d'un revers de main pour leur coût méritent désormais un second examen.

La responsabilité change de place en même temps. Produire du jetable n'a jamais été aussi facile. Or un dépôt abandonné au bout d'un mois rend un moins bon service qu'un outil qui n'aurait jamais existé. Le maintenir en le rendant réutilisable par d'autres devient le vrai marqueur de sérieux.

Pour le libre, l'enjeu se déplace vers ce qu'on met en commun. Les spécifications et les tests, les formats de fichiers, les listes de compatibilité qu'on tient à jour pendant des années : tout cela vaut désormais plus que les sources elles-mêmes, puisque celles-ci se régénèrent à la demande. Ce patrimoine partagé décide si la régénération vaut quelque chose.

La difficulté de programmer protégeait beaucoup de monde. À partir de quand un outil qu'on garde pour soi devient-il un outil qu'on doit aux autres ?