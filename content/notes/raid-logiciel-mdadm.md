---
title: "RAID logiciel : grappes, surveillance, remplacement"
description: "Référence d'exploitation du RAID logiciel Linux avec mdadm : création d'une grappe, enregistrement pour le démarrage, vérification périodique (scrub), remplacement d'un disque défaillant, remontage d'une grappe qui ne s'assemble plus."
tags: ["linux", "cli", "mdadm", "raid", "md", "runbook", "disques", "stockage"]
# Partie du livre des notes et rang dans cette partie : la table des
# chapitres les lit, le classement par année ne voulait rien dire pour
# des fiches de référence.
partie: "Système"
weight: 32
updated: 2026-12-16
validated: 2026-12-16
owner: "opérateur du système"
target: "Linux, mdadm 4.x, sysfs ; démarrage géré par systemd ou OpenRC"
---

_Référence d'exploitation du RAID logiciel Linux avec mdadm : création d'une grappe, enregistrement pour le démarrage, vérification périodique, remplacement d'un disque défaillant, remontage d'une grappe qui refuse de s'assembler. Couvre le RAID logiciel du noyau (pilote md), à l'exclusion du RAID matériel et des grappes intégrées aux systèmes de fichiers (ZFS, Btrfs)._

## Choisir le bon niveau

```
Niveau     Disques   Perte tolérée   Capacité utile   Pour quoi
────────   ───────   ─────────────   ──────────────   ──────────────────────
RAID 1     2 ou +    tous sauf 1     celle d'un seul  un système qui doit
                                                      rester debout
RAID 5     3 ou +    1 disque        n − 1 disques    du volume, avec une
                                                      reconstruction longue
RAID 6     4 ou +    2 disques       n − 2 disques    des disques de grande
                                                      taille, où une 2e panne
                                                      survient pendant la
                                                      reconstruction
RAID 10    4 ou +    1 par miroir    la moitié        de la vitesse et une
                                                      reconstruction courte
RAID 0     2 ou +    aucune          la somme         du scratch, jamais
                                                      une donnée qui compte
```

Le choix se fait sur la panne acceptée, pas sur la capacité. Sur des disques de plusieurs téraoctets, une reconstruction de RAID 5 dure des heures pendant lesquelles la grappe n'a plus aucune redondance : c'est précisément la fenêtre où un second disque lâche, parce qu'il a le même âge et le même usage que le premier.

## Principes fondamentaux

> **Une grappe RAID n'est pas une sauvegarde.** Elle protège de la panne d'un disque, de rien d'autre. Une suppression, un chiffrement par rançongiciel ou un `rm` malheureux sont répliqués instantanément sur tous les membres. La sauvegarde est un autre sujet, sur un autre support.

**Le noyau tient la grappe, mdadm la pilote.** Une fois assemblée, la grappe vit dans le pilote md du noyau : `mdadm` sert à la créer, à l'interroger et à la modifier, jamais à la faire fonctionner. L'état courant se lit donc dans `/proc/mdstat` et sous `/sys/block/mdX/md/`, pas dans un démon.

**Chaque membre porte son superbloc.** Le niveau, le rang du disque dans la grappe, l'identifiant et l'horodatage d'événement sont écrits sur le disque lui-même. Une grappe se reconstitue donc depuis les disques seuls, même sans fichier de configuration : c'est ce que fait `mdadm --assemble --scan`.

**La position du superbloc dépend de la version de métadonnées.** En 1.2, la valeur par défaut depuis des années, le superbloc est à 4 Ko du début du membre. En 0.90 il est à la fin. Une grappe en 0.90 peut donc être prise pour un système de fichiers ordinaire par un outil qui lit le début du disque ; l'inverse vaut également.

**L'état dégradé est silencieux.** Une grappe à qui il manque un disque continue de servir les lectures et les écritures sans ralentir notablement. Rien ne le signale à l'usage : sans surveillance active, une grappe reste dégradée jusqu'à ce que le disque suivant lâche : là, tout part d'un coup.

**Une erreur de lecture latente ne se découvre qu'à la lecture.** Un secteur devenu illisible sur un membre jamais relu reste invisible jusqu'au jour où la reconstruction doit le lire. C'est la raison d'être de la vérification périodique : elle lit tout, régulièrement, pendant que la redondance est encore là pour réparer.

## Opérations standard

### Identifier les grappes et leur état (préalable obligatoire)

```bash
cat /proc/mdstat                      # toutes les grappes, en une vue
sudo mdadm --detail /dev/md0          # le détail d'une grappe
sudo mdadm --examine /dev/sda1        # le superbloc d'un membre
lsblk -o NAME,SIZE,TYPE,FSTYPE,MOUNTPOINT
```

`/proc/mdstat` donne l'essentiel en quelques lignes : le niveau, les membres, une carte d'occupation entre crochets.

```
md0 : active raid1 sdb1[1] sda1[0]
      976630464 blocks super 1.2 [2/2] [UU]
                                   │     └── un U par membre présent, _ sinon
                                   └── membres attendus / membres présents
```

État correct : autant de `U` que de membres attendus, les 2 nombres entre crochets égaux. Un `_` ou un `(F)` derrière un nom de membre signale un disque en défaut.

### Créer une grappe

Vérifier la cible avant toute chose : `mdadm --create` écrit un superbloc sur chaque membre et détruit ce qui s'y trouvait.

```bash
lsblk -o NAME,SIZE,SERIAL                 # identifier par le numéro de série
sudo wipefs -n /dev/sdb1                  # -n : montre sans rien effacer
sudo mdadm --create /dev/md0 --level=1 --raid-devices=2 \
     --bitmap=internal /dev/sda1 /dev/sdb1
```

La grappe existe immédiatement et se synchronise en arrière-plan : elle est utilisable pendant ce temps, avec des performances réduites. `cat /proc/mdstat` affiche une ligne de progression tant que la synchronisation dure.

`--bitmap=internal` écrit une carte d'intention sur les membres. Après une coupure de courant ou un retrait bref, la resynchronisation ne porte alors que sur les blocs marqués, au lieu de relire la grappe entière : des secondes au lieu d'heures, contre un léger coût en écriture.

### Enregistrer la grappe pour le démarrage

Sans cette étape la grappe s'assemble souvent quand même, par détection, sous un nom qui peut changer. L'écrire fige le nom.

```bash
sudo mdadm --detail --scan | sudo tee -a /etc/mdadm.conf
```

Sur Arch le fichier est `/etc/mdadm.conf` ; d'autres distributions le placent sous `/etc/mdadm/mdadm.conf`. Vérifier avec `pacman -Ql mdadm | grep etc` plutôt que de supposer.

Si la racine ou un volume nécessaire au démarrage est sur la grappe, l'image de démarrage doit savoir l'assembler. Sous Arch, ajouter le crochet `mdadm_udev` dans `/etc/mkinitcpio.conf`, avant `filesystems` ; régénérer ensuite l'image.

### Vérifier l'intégrité sans attendre la panne

La vérification lit tous les membres et compare. Elle se déclenche par sysfs, pas par mdadm.

```bash
echo check | sudo tee /sys/block/md0/md/sync_action    # lit et compte
cat /proc/mdstat                                        # progression
cat /sys/block/md0/md/mismatch_cnt                      # écarts trouvés
```

Pendant la vérification `/proc/mdstat` affiche une ligne `check` avec un pourcentage. À la fin, `mismatch_cnt` donne le nombre de secteurs discordants.

Arch livre des minuteurs pour cela : `mdcheck_start.timer` lance la vérification, `mdcheck_continue.timer` la reprend si elle n'a pas fini dans sa fenêtre. Les activer vaut mieux qu'écrire une tâche planifiée à la main.

```bash
sudo systemctl enable --now mdcheck_start.timer
```

Sous OpenRC ces unités n'existent pas : la vérification se planifie par cron ou par un script de service, avec la même écriture dans `sync_action`.

### Remplacer un disque défaillant

L'ordre compte : marquer, retirer, remplacer physiquement, ajouter.

```bash
sudo mdadm --detail /dev/md0                   # quel membre est en défaut
sudo mdadm /dev/md0 --fail /dev/sdb1           # marquer, même s'il est mort
sudo mdadm /dev/md0 --remove /dev/sdb1            # sortir de la grappe
# remplacement physique du disque
sudo mdadm /dev/md0 --add /dev/sdb1               # le nouveau membre
cat /proc/mdstat                                  # la reconstruction démarre
```

Après l'ajout, `/proc/mdstat` affiche une ligne `recovery` avec un pourcentage et une estimation de durée. La grappe redevient `[UU]` à la fin.

Marquer un disque déjà mort par `--fail` paraît superflu : le pilote refuse pourtant de retirer un membre qu'il considère encore actif : l'étape coûte une commande.

Le numéro de série relevé avant le retrait est ce qui garantit qu'on débranche le bon disque dans la machine. Les noms `/dev/sdX` changent d'un démarrage à l'autre, le numéro de série non.

### Être averti sans surveiller

Une grappe dégradée ne se signale pas : il faut que quelque chose le dise.

```bash
sudo mdadm --monitor --scan --test --oneshot   # essai : envoie tout de suite
```

Le destinataire se déclare par `MAILADDR` dans `/etc/mdadm.conf`, ou par un programme appelé à chaque événement avec `PROGRAM`. Sur une machine personnelle sans courrier sortant, `PROGRAM` pointant sur un script qui lève une notification de bureau est plus sûr qu'une adresse qui ne sera jamais relevée.

Sur Arch, `mdmonitor.service` fait tourner ce surveillant en continu ; `mdmonitor-oneshot.timer` le réveille périodiquement. Sous OpenRC, lancer `mdadm --monitor --scan --daemonise` depuis un script de service.

## Dépannage par symptôme

### La grappe n'apparaît pas après un redémarrage

Symptôme : `/proc/mdstat` ne montre rien, ou montre une grappe sous un nom inattendu comme `/dev/md127`.

Cause probable : la grappe n'est pas déclarée dans `/etc/mdadm.conf`, donc le noyau l'a assemblée par détection et numérotée en partant du haut.

```bash
sudo mdadm --assemble --scan                   # assembler par les superblocs
sudo mdadm --detail --scan | sudo tee -a /etc/mdadm.conf
```

Vérifier ensuite que le fichier ne contient pas 2 lignes `ARRAY` pour la même grappe : une ligne ancienne avec un autre nom suffit à reproduire le problème au démarrage suivant.

### Un membre porte (F) dans /proc/mdstat

Symptôme : la carte affiche `[U_]` au lieu de `[UU]`, un membre portant `(F)`.

Cause probable : le pilote a écarté ce membre après une erreur d'écriture ou un dépassement de délai. Le disque est en panne, ou son câble, ou son port.

```bash
sudo smartctl -a /dev/sdb | grep -iE 'reallocated|pending|health'
sudo journalctl -k | grep -iE 'md/raid|I/O error|ata[0-9]'
```

Des secteurs réalloués ou en attente qui augmentent désignent le disque : le remplacer. Un disque sain avec des erreurs ATA dans le journal désigne plutôt le câble ou le port : essayer un autre port avant de jeter le disque.

### mismatch_cnt n'est pas à zéro après une vérification

Symptôme : `cat /sys/block/md0/md/mismatch_cnt` rend une valeur non nulle.

Cause probable : des écarts réels entre membres, ou un artefact connu. Sur RAID 1 et RAID 10, les blocs d'une partition d'échange ou d'un fichier creux produisent des écarts sans conséquence. Sur RAID 5 et RAID 6, une valeur non nulle est toujours à instruire.

```bash
echo repair | sudo tee /sys/block/md0/md/sync_action   # réécrit la parité
cat /sys/block/md0/md/mismatch_cnt                     # doit retomber à 0
```

Une valeur qui remonte après chaque `repair` désigne un membre qui écrit mal : chercher le coupable dans le journal du noyau avant de relancer.

### mdadm refuse de créer la grappe : « Device or resource busy »

Symptôme : `mdadm --create` s'arrête sur ce message pour un membre.

Cause probable : le périphérique est monté, utilisé par un autre md, ou revendiqué par LVM ou par un ancien superbloc.

```bash
lsblk /dev/sdb                                    # qui tient le périphérique
sudo umount /dev/sdb1                             # s'il est monté
sudo mdadm --stop /dev/md127                   # pris par une grappe fantôme
sudo mdadm --zero-superblock /dev/sdb1         # dernier recours, destructif
```

`--zero-superblock` efface la trace d'appartenance du membre : ne l'employer qu'après avoir vérifié que la grappe à laquelle il appartenait n'est plus voulue.

### La reconstruction avance très lentement

Symptôme : `/proc/mdstat` annonce une durée de plusieurs jours.

Cause probable : les bornes de vitesse du pilote, ou un disque qui ralentit par réessais internes.

```bash
cat /proc/sys/dev/raid/speed_limit_min            # Kio/s, plancher par disque
cat /proc/sys/dev/raid/speed_limit_max            # plafond
```

Relever le plancher accélère au prix de la réactivité du système ; le réglage ne survit pas au redémarrage. Si la lenteur persiste malgré un plafond large, c'est le disque qui réessaye : le journal du noyau le montre : le remplacer est la vraie réponse.

## Sécurité et précautions

**Identifier par le numéro de série, pas par /dev/sdX.** Les lettres sont attribuées dans l'ordre de détection, qui change. `lsblk -o NAME,SIZE,SERIAL` avant toute intervention physique.

**`--create` sur une grappe existante la détruit.** Pour remonter une grappe connue, la commande est `--assemble`, jamais `--create`.

**`--zero-superblock` est définitif.** Un membre dont le superbloc est effacé ne peut plus servir à reconstituer sa grappe d'origine.

**Un disque de rechange vaut mieux qu'une commande rapide.** Un membre déclaré en réserve avec `--add-spare` entre en reconstruction tout seul au moment de la panne, sans attendre qu'on la découvre.

**Vérifier la grappe avant de la croire sur parole.** Une grappe créée puis jamais vérifiée n'a prouvé qu'une chose : qu'elle se monte.

## Protocole d'urgence

À appliquer quand une grappe ne s'assemble plus ou qu'un second disque lâche pendant une reconstruction.

1. **Arrêter.** Ne pas relancer `--create`, ne pas réécrire de superbloc, ne pas formater.
2. **Préserver.** Relever l'état avant toute action : `cat /proc/mdstat`, `mdadm --examine` sur chaque membre, `journalctl -k` dans un fichier.
3. **Observer.** Comparer les compteurs d'événement rendus par `--examine` : le membre dont le compteur est le plus bas est celui qui a décroché en premier.
4. **Isoler.** Monter en lecture seule, ou travailler sur des images prises par `ddrescue` quand les disques sont douteux.
5. **Escalader.** Au-delà de 2 membres perdus sur un RAID 6, ou d'un doute sur l'ordre des membres, arrêter et faire appel à quelqu'un dont c'est le métier.

## Processus de récupération

### Prérequis

Tous les membres présents et détectés par `lsblk`. Un relevé `mdadm --examine` de chacun. De la place ailleurs pour copier ce qu'on récupérera. Si un membre n'est pas détecté du tout, s'arrêter là : le problème est matériel.

### Étapes

1. Tenter l'assemblage normal : `sudo mdadm --assemble --scan`. Vérifier avec `cat /proc/mdstat`.
2. Si l'assemblage échoue faute de membres, forcer : `sudo mdadm --assemble --force /dev/md0 /dev/sd[ab]1`. Cette commande accepte des compteurs d'événement discordants et réintègre le membre en retard. Vérifier que la grappe apparaît.
3. Monter en lecture seule : `sudo mount -o ro /dev/md0 /mnt`. Vérifier que les données sont là.
4. Copier ce qui compte ailleurs avant toute réparation. Vérifier le volume copié.
5. Seulement ensuite, remettre la grappe en état : remplacer le membre fautif, lancer la reconstruction.

### Validation d'état

```bash
cat /proc/mdstat                            # [UU], aucune progression
sudo mdadm --detail /dev/md0 | grep -E 'State|Failed|Active'
echo check | sudo tee /sys/block/md0/md/sync_action
cat /sys/block/md0/md/mismatch_cnt                # 0 attendu
```

L'état est cohérent quand la carte est pleine, qu'aucun membre n'est en défaut, qu'une vérification complète rend `mismatch_cnt` à zéro.

## Pipelines utiles

```bash
# Les grappes dégradées, une ligne chacune, rien si tout va bien
grep -E '\[[U_]+\]' /proc/mdstat | grep '_'

# Les numéros de série des membres d'une grappe, pour l'intervention physique
sudo mdadm --detail /dev/md0 | awk '/\/dev\/sd/ {print $NF}' |
  xargs -r -n1 sudo lsblk -no SERIAL

# Compteurs d'événement de tous les membres : le plus bas a décroché en premier
for d in /dev/sd[a-z]1; do
  printf '%s %s\n' "$d" "$(sudo mdadm --examine "$d" 2>/dev/null |
    awk '/Events/ {print $3}')"
done | sort -k2 -n
```

## Sources amont

- `man 8 mdadm` et `man 5 mdadm.conf`, la référence qui suit la version installée.
- `Documentation/admin-guide/md.rst` dans l'arbre du noyau, pour les fichiers sous `/sys/block/mdX/md/`.
- Le wiki RAID du noyau, pour la vérification par `sync_action`.
- La liste des fichiers du paquet de la distribution, pour savoir où est `mdadm.conf` et quelles unités sont livrées.

## Points clés à retenir

- Une grappe protège d'une panne de disque : elle ne remplace aucune sauvegarde.
- Un état dégradé ne se voit pas à l'usage : sans surveillance déclarée, il dure jusqu'à la panne suivante.
- Avant une intervention physique, identifier le disque par son numéro de série : les lettres `/dev/sdX` changent au redémarrage.
- Pour remonter une grappe existante, la commande est `--assemble` : `--create` écrit de nouveaux superblocs et détruit la grappe.
- Une vérification périodique lit les secteurs qu'on ne lit jamais : elle trouve les erreurs latentes pendant que la redondance peut encore les réparer.
- Sur des disques de grande taille, le RAID 5 laisse une longue fenêtre sans redondance pendant la reconstruction : le RAID 6 existe pour cette raison.
- `--zero-superblock` est définitif : il efface l'appartenance d'un membre à sa grappe.
