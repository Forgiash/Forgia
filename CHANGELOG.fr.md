# Nouveautés de Forgia

[English](CHANGELOG.md) · [Italiano](CHANGELOG.it.md) · [Español](CHANGELOG.es.md) · **Français**

Numéros de version : le troisième chiffre change pour les corrections, le deuxième pour les nouvelles fonctions, le premier pour les changements qui demandent une intervention lors de la mise à jour.

## 1.3.0 - 2026-12-28

**Requêtes, erreurs et profiler**

### Nouveautés

- **Requêtes, erreurs et temps de réponse** : l'onglet Supervision de chaque branche a trois nouveaux graphiques à côté du CPU et de la mémoire, des dernières 24 heures à une période au choix.
- **Vraies erreurs** : Forgia compte aussi celles que l'utilisateur voit dans une fenêtre d'Odoo, pas seulement les pages en erreur 500.
- **Profiler** : le nouvel onglet Profiler de chaque branche enregistre pendant quelques minutes ce que fait Odoo et montre où passe le temps, avec un flame graph et les fonctions les plus lourdes : dans votre code, dans celui d'Odoo ou en attente de la base de données. Il fonctionne aussi en production et sans redémarrer l'instance.

### Mise à jour

Les nouveaux graphiques se remplissent d'eux-mêmes dès la mise à jour : inutile de reconstruire les instances ou de changer des réglages.

## 1.2.0 - 2026-12-28

**Alertes sur les sites, le disque et les certificats**

### Nouveautés

- **Sites qui ne répondent pas** : Forgia contrôle chaque minute les sites de production et, si vous voulez, ceux de staging. Après environ 3 minutes sans réponse, il vous envoie un e-mail avec la cause, puis un autre quand le site revient.
- **Disque presque plein** : un e-mail quand l'espace utilisé dépasse le seuil choisi, 90 % si vous ne le changez pas.
- **Certificats HTTPS** : un e-mail si un certificat expire sous 14 jours ou n'est pas émis.
- **Problèmes en cours** : Système › Notifications affiche ceux qui sont ouverts maintenant. Le manuel explique aussi comment être alerté de l'extérieur si tout le VPS s'arrête.

### Mise à jour

Si les notifications par e-mail sont déjà actives, les nouvelles alertes démarrent d'elles-mêmes pour la production, le disque et les certificats. Elles se règlent dans Système › Notifications.

## 1.1.3 - 2026-12-23

**Console plus légère et enregistrements fiables**

### Corrections

- **Mémoire du serveur** : avec la console ouverte, Forgia relisait en permanence les logs complets de tous les builds et, avec un long historique, pouvait épuiser la mémoire du serveur. Elle ne lit plus que le dernier build de chaque branche.
- **Enregistrements** : si la base de données de Forgia est occupée, l'enregistrement attend jusqu'à 15 secondes au lieu de 5. Si cela ne suffit pas, la console en explique la raison au lieu d'afficher seulement 500.
- **Base de données bloquée** : un enregistrement échoué ne bloque plus les requêtes suivantes.

### Mise à jour

Mise à jour recommandée à tous. Elle ne demande aucun changement de réglage.

## 1.1.2 - 2026-12-22

**Première version numérotée de Forgia**

### Nouveautés

- **Numéro de version** : il se trouve à côté du logo dans la barre du haut et sur la page Système.
- **Fenêtre Nouveautés** : un clic sur le numéro de version montre ce qui a changé, en italien, anglais, espagnol et français.
- **Manuels 1.1.2** : les quatre manuels PDF portent le même numéro de version que la console.

### Ce que comprend Forgia 1.1.2

- Production, staging et développement par branche, avec un build à chaque push sur GitHub.
- Sauvegardes automatiques, copies vers plusieurs destinations SFTP/NAS ou S3 et serveur de secours.
- Import depuis Odoo.sh et migration guidée vers une version plus récente d'Odoo.
- Rôles, vérification en deux étapes, SSH pour les collaborateurs et journal d'activité.
- Éditeur en ligne, assistant du manuel et liens publics pour les clients.

### Mise à jour

Jusqu'ici, Forgia n'avait pas de numéro de version : l'API indiquait toujours 0.1.0. La mise à jour ne demande aucun changement de réglage.
