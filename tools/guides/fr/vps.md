nav: Installer Odoo sur un VPS avec Docker
title: Installer Odoo sur un VPS avec Docker : guide complet
description: Installer Odoo 19 sur un VPS Ubuntu avec Docker Compose, PostgreSQL et HTTPS automatique : prérequis, fichiers prêts, commandes testées, erreurs courantes.
keywords: installer Odoo VPS, Odoo Docker, Odoo docker compose, Odoo 19 Ubuntu, Odoo HTTPS
h1: Installer Odoo sur un VPS avec Docker.
intro: D'un VPS vide à Odoo 19 avec PostgreSQL et HTTPS. D'abord à la main avec Docker Compose, puis avec Forgia s'il vous faut aussi du staging, des déploiements depuis GitHub et des sauvegardes.

## Ce qu'il faut
- Un VPS sous Ubuntu 24.04, un accès root et une IP publique. Pour une seule instance, partez de 2 CPU, 4 Go de RAM et 40 Go de disque ; 4 CPU, 8 Go et 80 Go sont confortables.
- Un nom de domaine, par exemple `odoo.tuodominio.it`, avec un enregistrement DNS de type A vers l'IP du VPS. Créez-le d'abord : le certificat HTTPS en a besoin.
- Les ports 22, 80 et 443 ouverts, y compris dans le pare-feu du panneau de votre hébergeur s'il en a un.

> note Community ou Enterprise ? | L'image Docker officielle contient Odoo Community, qui est gratuit. Les modules Enterprise demandent un abonnement Odoo, même sur votre serveur.

## Méthode 1 : Docker Compose à la main
Elle convient à une seule instance que vous gérez vous-même. Elle utilise les images officielles d'Odoo et de PostgreSQL, plus Caddy, qui obtient et renouvelle seul le certificat HTTPS.

### 1. Installez Docker
{{code:vps-docker}}

### 2. Préparez le dossier et le mot de passe de la base
{{code:vps-folder}}
Le fichier `.env` contient un mot de passe aléatoire : ne le mettez pas dans un dépôt public. Vos modules vont dans le dossier `addons`.

### 3. Créez compose.yaml
Enregistrez ce texte dans `/opt/odoo/compose.yaml`. `azienda` est le nom de la base : si vous le changez, changez-le dans toutes les commandes.
{{code:vps-compose}}
Odoo et PostgreSQL ne publient aucun port : depuis Internet, on n'atteint que Caddy. L'option `--no-database-list` désactive la page qui permet de créer, télécharger et supprimer les bases.

### 4. Créez le Caddyfile
Dans le même dossier, un fichier nommé `Caddyfile` avec votre domaine :
{{code:vps-caddy}}

### 5. Créez la base et démarrez
Écrivez un vrai mot de passe à la place de `UNA-PASSWORD-LUNGA`. Ainsi, l'utilisateur `admin` n'est jamais en ligne avec le mot de passe par défaut.
{{code:vps-start}}
Ouvrez `https://odoo.tuodominio.it` et connectez-vous en tant que `admin`. Les langues s'ajoutent dans les Paramètres d'Odoo, les applications depuis le menu Applications.

> warn Le pare-feu d'Ubuntu ne suffit pas | Docker ouvre les ports que vous publiez même si ufw les bloque. C'est pourquoi le fichier ne publie que 80 et 443 : n'ajoutez pas `ports` à `db`.

## Méthode 2 : Forgia, en une commande
La méthode manuelle vous laisse les environnements de test, les déploiements, les sauvegardes et les mises à jour. [Forgia](page:index) est gratuit et open source et les gère depuis une console web, avec un flux proche de celui d'Odoo.sh. Sur un VPS neuf :
{{code:forgia-vps}}
Le script installe Docker s'il manque, prépare PostgreSQL, HTTPS et le pare-feu, puis affiche l'adresse de la console et le jeton de connexion. Sans domaine, il utilise un nom sslip.io avec l'IP du VPS, toujours en HTTPS. Dans la console, cliquez ensuite sur **Nouveau projet**, choisissez la version d'Odoo de 16.0 à 20.0 et, si vous voulez, un dépôt GitHub.

> warn Utilisez un VPS dédié | Pour libérer les ports 80 et 443, le script peut arrêter Apache, nginx ou des conteneurs déjà présents. Ne le lancez pas sur le VPS de la méthode 1 sans avoir lu le [chapitre sur l'installation](man:2.1).

| Quoi | Compose à la main | Forgia |
| Odoo et PostgreSQL | Oui | Oui |
| HTTPS | Avec Caddy | Automatique |
| Plusieurs instances sur le même VPS | À configurer | Depuis la console |
| Staging avec copie neutralisée des données | À la main | Depuis la console |
| Déploiement à chaque push sur GitHub | Non | Oui |
| Sauvegardes et copies externes | Avec un script | Depuis la console |

## En cas de problème
- **Le certificat n'arrive pas.** Le DNS ne pointe pas encore vers le VPS, ou le port 80 est fermé. Regardez `docker compose logs caddy`.
- **Erreur de mot de passe vers la base.** PostgreSQL n'utilise le mot de passe que la première fois, quand il crée le volume. Si vous avez modifié `.env` ensuite, remettez l'ancien.
- **Le VPS se bloque pendant l'installation des applications.** C'est presque toujours la RAM : 2 Go ne suffisent pas.
- **Votre module n'apparaît pas.** Il doit être dans `addons` ; redémarrez ensuite Odoo et mettez à jour la liste des applications en mode développeur.

## Avant de vous en servir vraiment
Avec Odoo sur votre serveur, les mises à jour et les sauvegardes sont à votre charge. L'étape suivante est [la sauvegarde sur S3](page:guida-s3) : faites-la avant de saisir de vraies données.
