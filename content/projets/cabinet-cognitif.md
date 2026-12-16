---
title: "Cabinet cognitif"
description: "12 exercices de calcul et d'attention dans une page web autonome, conçue pour des enfants de primaire : aucun compte à créer, rien à installer, fonctionne hors ligne."
date: 2026-08-20
image: "/images/uploads/projet-cabinet-cognitif.png"
tags: ["HTML", "CSS", "JavaScript", "Accessibilité", "Sans dépendance"]
status: "Terminé"
role: "Conception et développement solo"
period: "2026"
draft: false
---

## Le projet en une phrase

Une page web unique qui rassemble 12 exercices de calcul et d'attention, écrite pour un membre de ma famille qui cherchait un support utilisable par des enfants de primaire.

La demande tenait en peu de mots : quelque chose qui marche tout de suite, qu'on n'ait ni compte à créer ni application à installer et où aucune publicité ne vienne s'intercaler. J'ai donc livré un fichier HTML unique qu'on ouvre d'un double-clic et qui fonctionne hors ligne.

<p class="actions-outil">
  <a class="btn-primary" href="/cabinet-cognitif/" target="_blank" rel="noopener">Ouvrir l'outil</a>
  <a class="btn-secondary" href="/cabinet-cognitif/index.html" download="cabinet-cognitif.html">Télécharger le fichier</a>
</p>


## La contrainte qui a tout décidé

Un enfant de 8 ans devant un écran ne lit pas les instructions. Il clique. Si ce premier clic ne produit rien de compréhensible, il va voir ailleurs.

Cette réalité a écarté d'emblée les 3 solutions qui auraient été plus confortables pour moi :

- une application React aurait demandé un chargement avant une installation ;
- un site avec des comptes aurait imposé une inscription parentale ;
- un outil en ligne aurait supposé une connexion stable, ce qui n'est pas acquis
  partout.

Le fichier unique répond à ces 3 problèmes d'un coup. On le copie sur une clé. On l'envoie par mail. On le pose sur un bureau : il s'ouvre.

## Les 12 exercices

8 travaillent le calcul : addition, soustraction, multiplication, division, fractions, pourcentages, prix, géométrie. Chacun propose plusieurs niveaux, du très accessible à l'exigeant, pour qu'un même outil serve à un enfant de CE1 comme à un adulte qui veut s'entretenir.

4 travaillent l'attention et la vitesse de traitement. Ils viennent de protocoles de neuropsychologie, adaptés en versions courtes et sans enjeu : la grille reprend la table de Schulte, les couleurs le test de Stroop, le parcours le Trail Making, la mémoire le N-back.

Leurs noms cliniques ont disparu de l'interface, parce qu'un enfant de 8 ans à qui on annonce un « test de Stroop » comprend qu'on l'évalue. « Les couleurs » se lance en revanche sans arrière-pensée.

Chaque exercice porte un rappel de technique, consultable à tout moment. L'enfant qui bloque sur une division y apprend la méthode, si bien qu'il cesse de deviner.

## Ce que j'ai appris sur l'accessibilité

Concevoir pour des enfants m'a obligé à traiter l'accessibilité comme une contrainte de conception plutôt que comme une case à cocher en fin de projet.

Les exercices sont chronométrés et le score change en cours de partie, or sans annonce vocale, un enfant qui utilise un lecteur d'écran ne sait jamais où il en est. D'où 17 régions `aria-live` pour que chaque changement d'état soit énoncé au moment où il se produit.

La navigation clavier fonctionne partout, sans exception, car certains enfants tiennent mal une souris quand d'autres travaillent sur un poste au pavé tactile capricieux. La touche Échap interrompt n'importe quel exercice en cours, ce qui évite le sentiment d'être piégé dans un chronomètre qui tourne.

Les animations se coupent dès que le système le demande, de sorte qu'un enfant sensible aux mouvements rapides utilise l'outil sans que l'écran s'agite.

## Les choix techniques

Aucune dépendance externe. Ni framework, ni CDN, ni étape de compilation. Le fichier se lit par conséquent dans un éditeur de texte et se modifie sans installer quoi que ce soit.

Les records sont enregistrés dans le stockage local du navigateur, avec un numéro de version dans la structure pour pouvoir faire évoluer le format plus tard sans perdre les données existantes. Si le stockage est bloqué, l'outil continue de fonctionner et garde les scores de la session en cours.

Le thème clair ou sombre suit le réglage du système et se change d'un bouton. Le chronomètre, lui, utilise `performance.now()` plutôt que `Date.now()` : il est plus précis ; il ne bouge pas quand l'horloge du système se recale au milieu d'un exercice.

## Ce que j'en retiens

Un projet pour enfants ressemble à un projet simple, alors que toute imprécision qu'un adulte compenserait par déduction y devient un blocage. Un libellé ambigu, un bouton qui ne réagit pas visiblement, un score qui apparaît sans explication : chacun de ces détails suffit à faire décrocher.

Cette exigence de clarté m'a servi ailleurs. Depuis, je teste mes interfaces en me demandant ce que ferait quelqu'un qui ne lit pas les instructions. La réponse révèle presque toujours un défaut de conception que j'avais laissé passer, alors même que je le croyais réglé.
