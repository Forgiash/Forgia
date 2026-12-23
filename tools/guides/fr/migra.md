nav: Passer d'Odoo.sh à son propre serveur
title: Passer d'Odoo.sh à son propre serveur : guide pas à pas
description: Déplacer Odoo d'Odoo.sh vers votre serveur : télécharger la sauvegarde, importer base et pièces jointes, vérifier, et ce qui reste à faire à la main.
keywords: migrer depuis Odoo.sh, quitter Odoo.sh, Odoo.sh auto-hébergé, importer sauvegarde Odoo.sh, alternative à Odoo.sh
h1: Passer d'Odoo.sh à son propre serveur.
intro: Le code est déjà à vous sur GitHub et la sauvegarde se télécharge depuis Odoo.sh. Voici comment tout amener sur votre serveur avec Forgia, ce que fait le logiciel et ce qui reste à votre charge.

## Est-ce possible ?
Oui. La [FAQ d'Odoo.sh](https://www.odoo.sh/faq) indique que vous pouvez arrêter à tout moment, télécharger un dump de la base et l'importer sur votre serveur. Vérifiez trois choses avant de commencer :
- **Les licences.** Si vous utilisez des modules Enterprise, l'abonnement Odoo est nécessaire aussi sur votre serveur. Sur la [page des tarifs](https://www.odoo.com/pricing) vue d'Italie le 23 décembre 2026, l'installation sur site figure dans l'offre Personnalisé avec paiement annuel. Sans abonnement, vous ne pouvez utiliser que Community, et cette procédure ne transforme pas une base Enterprise en base Community.
- **La version.** Le serveur doit avoir la même version d'Odoo. Changer de version est un travail séparé : déplacez d'abord, mettez à niveau ensuite.
- **Le travail en plus.** Serveur, mises à jour, sécurité et astreinte deviennent votre affaire.

## 1. Préparez le serveur
Sur un VPS neuf sous Ubuntu 24.04, installez Forgia. Comme espace libre, comptez au moins deux fois et demie la taille du zip, en plus de la place pour les données et les sauvegardes.
{{code:forgia-vps}}
Dans la console, cliquez sur **Nouveau projet** et choisissez **le même dépôt GitHub** et **la même version** que sur Odoo.sh, en édition Enterprise si vous l'utilisez. Les sous-modules et `requirements.txt` fonctionnent comme avant.

## 2. Téléchargez la sauvegarde depuis Odoo.sh
Ouvrez l'onglet **Backups** de la production, choisissez une sauvegarde et cliquez sur **Download**, avec l'option de test (For testing purposes). Vous obtenez un zip avec la base et les pièces jointes.

## 3. Importez-la dans une branche de test
Créez une branche de développement ou de staging, puis :
1. ouvrez **Système → Importer depuis Odoo.sh** et choisissez le projet et la branche ;
2. cliquez sur **Envoyer un zip et importer…**. Si la connexion tombe, l'envoi reprend là où il s'était arrêté ;
3. suivez le build : Forgia vérifie le zip, restaure la base et les pièces jointes, met à jour les modules et démarre Odoo.

> warn L'import remplace la destination | La base et les fichiers de la branche choisie sont remplacés. Vérifiez la branche deux fois avant de confirmer.

## 4. Vérifiez la copie
- Connectez-vous avec votre utilisateur et ouvrez des clients, commandes et factures récents.
- Ouvrez quelques pièces jointes et imprimez un PDF.
- Essayez les fonctions de vos modules et lisez le journal du build.
- Comparez quelques totaux avec Odoo.sh, par exemple le chiffre d'affaires du mois.

## 5. Le jour du passage
> warn La copie importée est neutralisée | Forgia coupe toujours les e-mails, les actions planifiées et les paiements dans la base importée, car la production sur Odoo.sh est encore en vie. Pour en faire la vraie production, vous devez les réactiver vous-même.

1. Prévenez les utilisateurs et arrêtez-les sur Odoo.sh : ce qu'ils écrivent après la sauvegarde n'arrive pas sur le nouveau serveur.
2. Faites une sauvegarde manuelle sur Odoo.sh, téléchargez-la et importez-la dans la branche de production de Forgia.
3. Dans Odoo, réactivez à la main ce que la neutralisation a coupé (tableau ci-dessous).
4. Faites pointer le DNS vers le nouveau serveur et ajoutez le domaine à la branche, dans **Domaines personnalisés**.
5. Activez les [sauvegardes hors du serveur](page:guida-s3) et lancez tout de suite la première.
6. Gardez Odoo.sh actif encore quelques semaines avant de résilier.

| Ce qui est coupé | Que faire |
| Serveurs d'e-mail sortants | Ressaisir utilisateur et mot de passe et supprimer le faux serveur de la neutralisation |
| Serveurs d'e-mail entrants | Les réactiver et les tester |
| Actions planifiées | Ne réactiver que celles qui étaient actives sur Odoo.sh |
| Paiements | Remettre les fournisseurs de désactivé à activé |
| Transporteurs | Les réactiver et les remettre en environnement de production |
| Site web | Ressaisir le domaine et corriger robots.txt, qui bloque les moteurs de recherche |
| Webhooks sortants | Ressaisir les adresses |
| Avis de base neutralisée | Supprimer le paramètre `database.is_neutralized` et désactiver les vues de la bannière |

La liste vient des scripts de neutralisation d'Odoo 19. D'autres modules peuvent avoir les leurs : faites d'abord une répétition complète et écrivez votre propre liste. Si votre entreprise ne peut pas s'arrêter, faites-vous aider par un partenaire Odoo.

## Ce qui change ensuite
Vous retrouvez la production, le staging, le développement et un build à chaque push. En plus, vous choisissez les sauvegardes et le nombre de stagings, sans frais d'hébergement pour Forgia. En moins, vous n'avez ni service géré ni assistance qui répond du serveur. La [comparaison complète](page:confronto) met tout en regard, et [le prix d'Odoo.sh](page:guida-costi) vous aide à faire vos comptes. L'import est décrit dans le [manuel](man:7.8).
