nav: Odoo sur un NAS Synology
title: Odoo sur NAS Synology : installer avec Container Manager
description: Installer Odoo sur un NAS Synology avec Container Manager : modèles adaptés, RAM, commandes SSH, ports, DNS rebinding, sauvegardes et limites à connaître.
keywords: Odoo NAS Synology, Odoo Container Manager, Odoo Docker Synology, Odoo à la maison, Odoo DSM
h1: Odoo sur un NAS Synology.
intro: Un NAS déjà allumé au bureau peut héberger Odoo pour des essais, du développement ou une petite entreprise en réseau local. Voici quels modèles conviennent, comment l'installer et où sont les limites.

## Votre NAS convient-il ?
- **Un processeur 64 bits**, x86_64 ou ARM. L'image officielle d'Odoo 19 existe pour les deux.
- **Container Manager** disponible dans le Centre de paquets de DSM. Si vous ne le trouvez pas, votre modèle ne le prend pas en charge.
- **Au moins 4 Go de RAM**, mieux 8. Une petite instance utilise de 300 à 600 Mo de RAM et 1 ou 2 Go de disque ; avec 4 Go, gardez deux ou trois instances actives.
- Un utilisateur DSM **administrateur**.

## Méthode 1 : Forgia sur le NAS
[Forgia](page:index) installe Odoo et PostgreSQL et vous donne une console web pour les projets, les environnements de test et les sauvegardes. Il est gratuit et open source.
1. Dans DSM, installez **Container Manager** depuis le Centre de paquets. Vérifiez que le dossier partagé `docker` existe.
2. Activez SSH dans **Panneau de configuration → Terminal & SNMP**.
3. Depuis le terminal de votre ordinateur, lancez les commandes ci-dessous. La dernière demande le mot de passe de l'utilisateur DSM.
4. Ouvrez `http://IP-DEL-NAS:8000` et connectez-vous avec le jeton affiché à la fin.
5. Cliquez sur **Nouveau projet**, choisissez le nom et la version d'Odoo, puis **Créer et démarrer**.
{{code:nas-forgia}}
DSM garde pour lui les ports 80 et 443 : la console est donc sur le 8000 et les instances sur le 8080, avec une adresse comme `http://projet.192-168-1-50.sslip.io:8080`. Une fois l'installation finie, vous pouvez désactiver SSH.

## Méthode 2 : une seule instance avec Container Manager
S'il vous suffit d'un Odoo à essayer, ouvrez **Projet → Créer** dans Container Manager, choisissez un dossier dans `docker` et collez ce fichier, avec le même mot de passe aux deux endroits :
{{code:nas-compose}}
Quand le projet tourne, ouvrez `http://IP-DEL-NAS:8069`, choisissez un long mot de passe principal et créez la base. Ici, mises à jour et sauvegardes restent manuelles.

## Problèmes typiques du NAS
- **La console s'ouvre, pas les instances.** Beaucoup de routeurs bloquent les noms publics qui pointent vers des adresses privées (DNS rebinding). Ajoutez `sslip.io` aux exceptions du routeur, ou une ligne par instance dans le fichier hosts de l'ordinateur.
- **Rien ne répond depuis les autres PC.** Si le pare-feu de DSM est actif, ouvrez les ports 8000 et 8080 pour le réseau local.
- **Le push sur GitHub ne lance pas le build.** GitHub ne peut pas atteindre un NAS derrière votre routeur. Après le push, cliquez sur **Reconstruire** dans la console.
- **C'est lent.** Sur le NAS, Odoo tourne sans worker pour économiser la mémoire. Supprimez les branches de développement inutiles ou ajoutez de la RAM.

> warn N'ouvrez pas le NAS sur Internet | Cette installation répond en simple HTTP et est prévue pour le réseau local. S'il vous la faut de l'extérieur, passez par un VPN ou utilisez [un VPS avec HTTPS](page:guida-vps).

## Le RAID n'est pas une sauvegarde
Le RAID protège d'un disque en panne, pas d'un vol, d'un rançongiciel ou d'une suppression par erreur. Envoyez aussi des copies hors du NAS : Forgia le fait vers [un bucket S3](page:guida-s3) ou vers un second NAS en SFTP.

## NAS ou VPS ?
| Situation | Choix |
| Essais, formation, développement | NAS |
| Peu d'utilisateurs, tous au bureau | NAS, avec copies externes |
| Site, e-commerce, accès de l'extérieur | VPS |
| Déploiement automatique à chaque push | VPS |

Les détails sont dans la [section du manuel sur le NAS](man:2.4).
