# Forgia : hébergement géré pour Odoo

[Italiano](README.it.md) · [English](README.md) · [Español](README.es.md) · **Français**

**Version actuelle : 1.2.0** · [Nouveautés](CHANGELOG.fr.md) · [Releases](https://github.com/Forgiash/Forgia/releases)

Backend d'une plateforme dans l'esprit d'Odoo.sh / EasyInstance : elle crée des instances Odoo dans
des conteneurs Docker, les relie à un dépôt GitHub, les reconstruit à chaque push, gère la
production, le staging et le développement, et s'occupe des sauvegardes et des restaurations.

Forgia est une alternative auto-hébergée à Odoo.sh : elle tourne sur votre propre serveur ou NAS,
avec vos propres sauvegardes et vos propres données.

## Forgia et Odoo.sh comparés

| Aspect | Odoo.sh | Forgia | Principales différences (avantages / inconvénients) |
|---|---|---|---|
| Infrastructure et données | Cloud géré par Odoo dans les centres de données Google Cloud (Europe : Belgique). La région est choisie à la création et ne peut pas être changée. | Votre propre serveur avec Docker : VPS Linux, NAS Synology (x86_64 ou arm64) ou machine locale. | **Avantage Forgia :** contrôle total et souveraineté des données, vous choisissez où elles se trouvent. **Inconvénient Forgia :** la maintenance du serveur, du réseau, du domaine et du système est à votre charge. |
| Modèle de coût | Deux parties : licence Odoo Enterprise (offre Custom, par utilisateur et par mois) plus l'hébergement Odoo.sh selon l'usage : workers, Go de stockage, environnements de staging supplémentaires, serveur dédié en option. | Pas de frais d'hébergement, rien par worker ni par staging : vous payez le serveur que vous possédez ou louez, plus un second VPS si vous voulez le serveur de secours, et vous y consacrez le temps de gestion. La licence Odoo par utilisateur reste due pour Enterprise ; Community ne demande aucune licence. | **Avantage Forgia :** coût d'hébergement fixe et prévisible, staging et workers sans supplément. **Inconvénient Forgia :** le temps de gestion est à votre charge. **Identique :** la licence Enterprise par utilisateur est payée dans les deux cas. |
| Sauvegardes : emplacement et durée | Production : quotidiennes, avec 7 quotidiennes, 4 hebdomadaires et 3 mensuelles conservées (jusqu'à 3 mois), sur 3 serveurs de sauvegarde situés à des endroits différents ; les mensuelles seulement via le support. Sauvegarde automatique "Update" quand un merge augmente la version d'un module ou change les dépendances Python. Les sauvegardes manuelles (production et staging) durent 3 jours, 5 par jour au maximum. Staging seulement manuelles, développement jamais. | Locales (/srv/forgia/backups/) plus des copies externes optionnelles vers autant de destinations que vous voulez, SFTP/NAS ou S3 même mélangées (chaque sauvegarde va vers toutes celles qui sont actives ; si l'une ne répond pas, les autres la reçoivent quand même). Planifiées (toutes les 6 h, 12 h, chaque jour ou chaque semaine ; production et, au choix, staging) et avant chaque build de production, avec une conservation par projet (14 jours par défaut) appliquée aussi sur chaque destination externe. Les sauvegardes manuelles ne sont jamais supprimées, ni en local ni à l'extérieur. Les sauvegardes faites avant un renommage ne sont jamais supprimées en local, mais suivent la conservation à l'extérieur. La suppression d'un projet laisse les fichiers de sauvegarde sur le serveur (sauf si "Supprimer aussi les sauvegardes" est coché) et ne touche pas les copies externes, mais ils quittent la console : récupérez-les à la main ou supprimez-les dans Système › Nettoyage. | **Avantage Forgia :** les sauvegardes manuelles n'expirent jamais, même à l'extérieur ; fréquence et conservation au choix ; sauvegardes automatiques du staging ; copies sur votre propre stockage et vers plusieurs destinations à la fois ; import direct des zip d'Odoo.sh. **Inconvénient Forgia :** la redondance géographique est à mettre en place vous-même (destinations externes) ; pas de copie immuable chez un tiers. |
| Mises à jour du cœur d'Odoo et liste des changements | Automatiques chaque semaine sur odoo, enterprise et themes (plus des passages supplémentaires pour les correctifs de sécurité urgents), production comprise. Une branche de développement peut figer une révision, qui expire au bout de 3 mois. Pas de liste des changements. | Par version d'Odoo : manuelle, quotidienne ou hebdomadaire (désactivée par défaut). Vous choisissez de mettre à jour Enterprise et/ou l'image Community, et ce qu'il faut reconstruire : rien, le développement, ou le développement et le staging. La production n'est jamais reconstruite automatiquement. Fenêtre "Ce qui a changé" avec les nouveaux commits classés en Sécurité, Corrections de bugs, Améliorations et Autres modifications, les plus importants signalés. | **Avantage Forgia :** vous décidez quand vous mettre à jour et voyez ce qui change avant de reconstruire la production. **Inconvénient Forgia :** les correctifs de sécurité n'arrivent que lorsque vous planifiez ou lancez la mise à jour. |
| Documentation et aide intégrée | Documentation et FAQ sur odoo.com / odoo.sh. | Bouton ? à côté des fonctions et sur chaque page de la console : il ouvre le manuel PDF à la page de cette fonction, en italien, anglais, espagnol ou français. | **Avantage Forgia :** aide contextuelle intégrée, dans la langue de la console. |
| Langue de l'interface | Anglais. | Console en italien, anglais, espagnol et français, choisie dans le menu en haut (la première fois, la langue du navigateur). | **Avantage Forgia :** interface et manuel en quatre langues. |
| Modules Enterprise | Sources Enterprise fournies et mises à jour par la plateforme ; la licence n'est pas comprise dans le prix de l'hébergement (un abonnement Odoo est nécessaire). | Téléchargés depuis GitHub (odoo/enterprise) avec le jeton GitHub d'un projet qui a accès au dépôt. | **Avantage Odoo.sh :** aucune configuration. **Inconvénient Forgia :** il faut un accès au dépôt Enterprise et un jeton. **Identique :** un abonnement Odoo est nécessaire dans les deux cas. |
| Haute disponibilité (HA) | Réplication du stockage en temps réel, sauvegardes sur 3 serveurs, surveillance 24 h/24 et 7 j/7, serveurs gérés et migrés par Odoo. Pas de cluster actif-actif annoncé. | Serveur de secours facultatif sur un second VPS : réplique en streaming de la base, copie des fichiers toutes les quelques minutes, bouton **Promouvoir** dans la console. Sans secours : un seul serveur et un seul PostgreSQL partagé par toutes les instances. | **À égalité :** une copie des données dans un autre datacenter, si vous connectez un secours. **Avantage Odoo.sh :** bascule gérée et surveillance 24 h/24 et 7 j/7. **Inconvénient Forgia :** la promotion et le changement de DNS sont à votre charge. |
| Environnements et déploiement | Production, staging (neutralisé, avec mail catcher) et développement (données de démonstration et tests), mis à jour à chaque push sur GitHub. Le staging au-delà de celui inclus est payant ; les bases de staging sont supprimées au bout d'un mois, celles de développement au bout d'environ 3 jours. | Production, staging neutralisé (sans actions planifiées ni paiements réels) et développement (données de démonstration, tests en option), mis à jour à chaque push via un webhook GitHub signé (HMAC SHA-256). Mail catcher (Mailpit) en staging et en développement : les e-mails se lisent dans l'onglet Email de la branche, selon les règles du rôle. Staging gratuit et sans limite de nombre (la RAM et le disque du serveur comptent) ; les bases ne sont jamais supprimées automatiquement. Chaque branche de développement choisit quels modules installer (tous ceux du dépôt ou une liste), s'il faut lancer les tests et avec quels test tags. Une branche de développement peut utiliser une autre version d'Odoo (pour préparer une migration) et bloquer la révision d'Odoo pendant 3 mois. Chaque branche peut aussi répondre sur vos propres domaines, avec un certificat Let's Encrypt automatique (Forgia doit disposer des ports 80 et 443). | **Identique :** travail par branches, merge vers la production, neutralisation et mail catcher. **Avantage Forgia :** staging sans supplément, tant que la RAM et le disque suffisent, et bases de données persistantes. |
| Accès et sécurité | Compte GitHub uniquement (avec sa vérification en deux étapes) ; SSH vers les builds avec une clé personnelle. | Identifiant et mot de passe locaux avec vérification en deux étapes (TOTP), connexion GitHub en option, jeton de secours (aussi pour les scripts). Le bouton Ouvrir entre dans Odoo en administrateur de la base, comme Connect sur Odoo.sh, selon le rôle et inscrit au journal ; Ouvrir en tant que… se connecte comme n'importe quel autre utilisateur de la base (Connect as). | **Avantage Forgia :** les collaborateurs n'ont pas besoin d'un compte GitHub. |
| Outils de développement | Web shell interactif (plusieurs onglets), SSH, éditeur en ligne (IDE), profiler, mail catcher, logs en direct (odoo, install, update, requêtes lentes, webshell, éditeur), onglet Upgrade. | SSH vers le serveur (VPS ou NAS) avec accès root : de là, `docker exec -it` ouvre un shell interactif dans n'importe quel conteneur et `psql` sur toutes les bases. Dans la console : shell du conteneur, une commande non interactive à la fois (psql préconfiguré), dans les limites du rôle et avec chaque commande journalisée ; SSH pour chaque collaborateur avec sa propre clé et les permissions du rôle, avec les commandes Odoo prêtes (`odoo-shell`, `odoo-update`, `odoo-restart`…) et chaque session journalisée ; logs de build et du serveur, copiés dans le presse-papiers en un clic ; explorateur de bases de données pour les Administrateurs Forgia (Adminer ou pgAdmin, choisi à l'installation) ; téléchargement des sauvegardes ; log des requêtes lentes par branche avec seuil, recherche et résumé ; profiler avec flame graph et fonctions les plus lourdes, aussi en production ; éditeur en ligne JupyterLab sur les branches de développement et de staging (code modifiable, terminal interactif avec git, notebooks avec le shell Odoo) et bouton Redémarrer Odoo ; test de la migration vers une nouvelle version avec le service d'Odoo (upgrade.odoo.com) sur une branche de développement, avec rapport téléchargeable, puis passage guidé de la production vers la nouvelle version (site arrêté, migration refaite sur les données les plus récentes, retour arrière automatique en cas d'échec). | **Avantage Forgia :** accès root complet au serveur, explorateur web des bases de données. **Avantage Odoo.sh :** éditeur en ligne aussi en production (avec le code en lecture seule), shell web interactif multi-onglets. **À savoir :** dans Forgia, une migration complète avec le service d'Odoo n'a pas encore été testée en conditions réelles. |
| Audit, surveillance et API | Journal d'audit pour les Admin du projet et log du webshell ; Monitor avec mémoire, CPU, stockage, requêtes HTTP, temps de réponse et e-mails (données anciennes agrégées). API : seulement le XML-RPC d'Odoo, pas d'API de plateforme ; PostgreSQL externe en lecture seule uniquement sur hébergement dédié. | Journal d'activité (connexions et tentatives échouées, chaque commande du shell, builds, sauvegardes, utilisateurs, système) conservé 1 an. CPU et mémoire par branche et par serveur, requêtes, erreurs et temps de réponse par branche : à la minute pendant 35 jours, à l'heure pendant 400 jours. API REST complète de la plateforme plus WebSocket (logs de build et shell). | **Avantage Forgia :** API de plateforme pour les scripts et l'automatisation, historique des mesures plus long, journal de chaque commande. **Inconvénient Forgia :** pas de graphique des e-mails. |
| Alertes | E-mails aux Admin du projet (par exemple une révision qui expire ou un changement d'IP). | E-mails via votre propre serveur SMTP quand un build, une sauvegarde, une copie externe ou une mise à jour d'Odoo échoue, quand un site ne répond pas, que le disque se remplit ou qu'un certificat va expirer ; événements, destinataires et langue au choix (Système › Notifications). | **Atout Forgia :** alertes sur sauvegardes, builds, sites et disque. |
| Aide sur la plateforme | Documentation en ligne sur odoo.com à consulter. | **Assistant du manuel** dans la console : questions en langage courant, réponses tirées uniquement du manuel Forgia dans la langue de la console, avec les sections citées qui ouvrent le PDF à la bonne page. Vous choisissez le modèle : API natives de Claude, ChatGPT, Gemini et DeepSeek, agrégateurs comme OpenRouter et OpenCode Zen/Go, modèles gratuits ou tout service compatible OpenAI, même un Ollama chez vous (Système › Assistant). | **Atout Forgia :** réponses immédiates sur le fonctionnement de la plateforme. **Limite Forgia :** il faut la clé d'un fournisseur de modèles, en général payante à l'usage (les modèles gratuits ont des limites d'usage). |
| Rôles et permissions | Admin, Tester, Developer par projet ; seuls les Admin voient les paramètres et l'audit. | Les mêmes rôles avec les mêmes limites par étape, plus l'Administrateur Forgia qui gère le serveur, tous les projets et les utilisateurs. | **Avantage Forgia :** niveau d'administration global et gestion centrale des utilisateurs. |
| Accès public et liens de démonstration | Réglage Allow public access : la page des builds devient publique et les visiteurs peuvent ouvrir les builds de développement avec leurs logs, leur shell et leurs e-mails. Pour la production et le staging, ils ne voient que le statut. | Lien public pour les clients sur développement et staging : ouvre Odoo comme l'utilisateur de la base que vous choisissez, avec expiration (de 1 à 90 jours ou aucune), limite d'ouvertures et chaque accès dans le journal. La production n'a jamais de lien public et les logs des builds restent privés. | **Cela dépend :** ce sont des fonctions différentes. Odoo.sh ouvre les builds de développement à qui veut les examiner ; Forgia donne au client un accès contrôlé à Odoo. |
| Cycle de vie des versions d'Odoo | Correctifs de sécurité pendant environ 3 ans (support standard). Après 3,5 ans, +25 % sur l'abonnement ; à 6 ans la version est retirée et les bases sont bloquées. | Aucun blocage : vous gardez la version que vous voulez, à vos risques, car une fois le support standard terminé, Odoo ne publie plus de correctifs de sécurité. Avec un abonnement Enterprise, le supplément de 25 % d'Odoo s'applique aussi sur votre propre serveur. | **Cela dépend :** Forgia n'impose aucune mise à niveau, mais une version hors support ne reçoit plus de correctifs de sécurité. |

Sources sur Odoo.sh : documentation officielle ([Branches](https://www.odoo.com/documentation/20.0/administration/odoo_sh/getting_started/branches.html), [Settings](https://www.odoo.com/documentation/20.0/administration/odoo_sh/getting_started/settings.html)), [tarifs](https://www.odoo.sh/pricing), [FAQ](https://www.odoo.sh/faq), [support standard et étendu](https://www.odoo.com/documentation/20.0/administration/standard_extended_support.html) et [contrat Enterprise](https://github.com/odoo/documentation/blob/20.0/content/legal/terms/enterprise.rst), consultés en décembre 2026.

## Fonctionnement

```
GitHub ──push──▶ /api/webhooks/github ──▶ build ──▶ Odoo container ──▶ Traefik ──▶ https://project.domain
                                              │
                         shared Postgres ◀────┘──▶ backups in /srv/forgia/backups
```

Chaque **projet** a un dépôt de modules et plusieurs **branches**. Chaque branche est une instance
Odoo avec sa propre base de données, son filestore et son adresse :

| Type | Adresse | Ce qui se passe à chaque build |
|---|---|---|
| Production | `projet.domaine` | sauvegarde, puis mise à jour des modules (`-u`). Si la mise à jour échoue, la sauvegarde et le code précédent sont restaurés automatiquement |
| Staging | `projet-branche.domaine` | au premier build (ou sur demande) une copie de la base de production, **neutralisée** (sans e-mails, cron ni paiements réels), puis mise à jour des modules |
| Développement | `projet-branche.domaine` | une nouvelle base avec des données de démonstration, installation des modules du dépôt, tests automatiques |

Chaque push sur une nouvelle branche crée automatiquement une branche de développement. Pour chaque branche de développement, vous choisissez la base de données entre les builds : neuve avec données de démonstration (comme Odoo.sh), gardée avec seulement la mise à jour des modules, ou une copie neutralisée de la production qui reste ensuite (`dev_db` : `new`, `keep`, `prod`). Les sous-modules Git sont téléchargés à chaque build ; les privés sur GitHub avec le jeton du projet (qui doit aussi accéder à leurs dépôts), comme la deploy key d'Odoo.sh. Comme sur Odoo.sh, le résultat de chaque build apparaît sur GitHub à côté du commit (permission du jeton « Commit statuses: read and write », désactivable dans les paramètres du projet), et le bouton « Vérifier le webhook » contrôle, teste avec un ping et corrige le webhook du dépôt (permission « Webhooks: read and write »). Pour faire
passer une branche en production, utilisez `POST /api/branches/{id}/merge`, qui fait le merge sur
GitHub et lance le déploiement, comme sur Odoo.sh.

Un build se termine en `success`, `warning` (Odoo a démarré mais le log contient des erreurs, par
exemple des tests en échec) ou `failed`.

## Essayer tout de suite, sans Docker

Le mode simulé imite les conteneurs et les bases de données : il sert à développer l'interface ou
à essayer l'API.

```bash
pip install -r requirements-dev.txt
FORGIA_RUNTIME=fake FORGIA_API_TOKEN=prova FORGIA_DATA_DIR=./data FORGIA_CERT_RESOLVER= \
  uvicorn app.main:app --reload
```

La console s'ouvre sur http://localhost:8000 (jeton `prova`) ; la documentation de l'API sur
http://localhost:8000/docs. Pour lancer les tests : `pytest -q`.

## Installation en une commande sur un VPS (par exemple Aruba Cloud)

Il vous faut un VPS Linux avec une IP publique et les ports 22, 80 et 443 ouverts. Connectez-vous
au serveur et lancez ces commandes, qui téléchargent Forgia depuis GitHub et l'installent :

```bash
ssh root@IP-DU-VPS
mkdir -p forgia-backend
curl -L https://github.com/Forgiash/Forgia/archive/refs/heads/main.tar.gz \
  | tar xz --strip-components=1 --exclude='*/video' -C forgia-backend
cd forgia-backend
sh install-vps.sh vous@email.com
```

Sans domaine à vous, le script utilise `<ip-avec-tirets>.sslip.io`, avec un certificat HTTPS
valide. Pour utiliser votre domaine, ajoutez `--dominio=odoo.votredomaine.com` après l'e-mail et créez d'abord
l'enregistrement DNS générique (voir plus bas). À la fin, le script affiche l'adresse de la console
et le jeton.

Les ports sont 80 et 443 par défaut ; d'autres se choisissent avec `--porta-http=` et `--porta-https=` (le script les retient). Let's Encrypt appelle toujours le port 80 public : avec un autre port HTTP, le certificat est celui, privé, de Forgia, sauf si le port 80 est redirigé vers celui-ci (`--certificato=le`). Voir le manuel, 2.6.

## Installation manuelle sur un serveur

Prérequis : un serveur Linux avec Docker (au moins 4 Go de RAM pour quelques instances) et un
domaine.

1. **DNS :** créez un enregistrement générique `*.odoo.votredomaine.com` qui pointe vers l'IP du
   serveur.
2. **Téléchargement :** téléchargez Forgia depuis GitHub :
   ```bash
   mkdir -p forgia-backend
   curl -L https://github.com/Forgiash/Forgia/archive/refs/heads/main.tar.gz \
     | tar xz --strip-components=1 --exclude='*/video' -C forgia-backend
   cd forgia-backend
   ```
3. **Configuration :**
   ```bash
   sudo mkdir -p /srv/forgia/backups
   cp .env.example .env   # puis changez jeton, domaine, mot de passe et e-mail
   ```
4. **Démarrage :**
   ```bash
   docker compose up -d --build
   ```
   La console (interface + API) répond sur `https://console.odoo.votredomaine.com` : connectez-vous
   avec la valeur de `FORGIA_API_TOKEN`. Traefik obtient les certificats HTTPS auprès de
   Let's Encrypt.

Pour essayer sur votre ordinateur sans HTTPS : dans `.env`, mettez
`FORGIA_BASE_DOMAIN=forgia.localhost` et laissez `FORGIA_CERT_RESOLVER` vide, puis
`docker compose -f docker-compose.yml -f docker-compose.local.yml up -d --build`.
L'API est sur http://localhost:8000 et les instances sur http://nomprojet.forgia.localhost.

## Installation sur un NAS Synology (réseau domestique)

Cela fonctionne sur les Synology à processeur x86_64 ou ARM 64 bits avec au moins 4 Go de RAM. Les
ports 80 et 443 restent à DSM : Forgia utilise le **8000** pour la console et le **8080** pour les
instances Odoo.

1. Dans DSM, installez **Container Manager** depuis le Centre de paquets.
2. Toujours dans DSM, ouvrez Panneau de configuration → Terminal & SNMP et activez **SSH**.
   L'utilisateur avec lequel vous vous connectez doit être administrateur.
3. Depuis votre ordinateur, ouvrez un terminal et lancez :
   ```bash
   ssh votreutilisateur@IP-DU-NAS
   cd /volume1/docker
   mkdir -p forgia-backend
   curl -L https://github.com/Forgiash/Forgia/archive/refs/heads/main.tar.gz \
     | tar xz --strip-components=1 --exclude='*/video' -C forgia-backend
   cd forgia-backend
   sudo sh install-nas.sh
   ```
   Le script vérifie le NAS, crée `.env` avec un jeton et un mot de passe aléatoires, construit et
   démarre les conteneurs, puis affiche l'adresse de la console et le jeton.
4. Ouvrez `http://IP-DU-NAS:8000` et connectez-vous avec le jeton.

Les instances répondent sur `http://<projet>.<ip-avec-tirets>.sslip.io:8080`, par exemple
`http://acme.192-168-1-10.sslip.io:8080`. sslip.io est un DNS public qui répond avec l'IP écrite
dans le nom : il n'y a rien à configurer.

**Si les instances ne s'ouvrent pas :** certains routeurs (FRITZ!Box par exemple) bloquent les noms
publics qui pointent vers des adresses domestiques : c'est la protection contre le DNS rebinding.
Dans les réglages DNS du routeur, ajoutez `sslip.io` aux exceptions. Sinon, sur l'ordinateur,
ajoutez une ligne par instance au fichier hosts, par exemple
`192.168.1.10 acme.192-168-1-10.sslip.io`.

**Bon à savoir sur un NAS :**
- **Push depuis GitHub :** GitHub ne peut pas joindre un NAS à la maison, donc les push ne lancent
  pas de build tout seuls. Après un push, cliquez sur "Reconstruire" dans la console.
- **Performances :** la production tourne sans workers (`FORGIA_PROD_WORKERS=0`) pour économiser la
  mémoire. Avec 4 Go, gardez au plus deux ou trois instances en marche et supprimez les branches de
  développement inutilisées.
- **Pare-feu :** si le pare-feu de DSM est actif, ouvrez les ports 8000 et 8080 pour le réseau
  local.
- **Commandes utiles**, depuis le dossier `forgia-backend` :
  - logs : `sudo docker compose -f docker-compose.nas.yml logs -f api`
  - arrêt : `sudo docker compose -f docker-compose.nas.yml down`
  - redémarrage après une mise à jour : `sudo sh install-nas.sh`

## Premier projet

```bash
TOKEN=votre-jeton; API=https://console.odoo.votredomaine.com/api

# crée le projet : le build de production démarre aussitôt (branche main)
curl -X POST $API/projects -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"name":"acme-erp","repo":"acme/odoo-addons","odoo_version":"18.0","git_token":"ghp_..."}'
```

La réponse contient `webhook_secret`. Sur GitHub, ouvrez le dépôt et allez dans
**Settings → Webhooks → Add webhook**, puis indiquez :

- Payload URL : `https://console.odoo.votredomaine.com/api/webhooks/github`
- Content type : `application/json`
- Secret : la valeur de `webhook_secret`
- Events : `push` seulement

Dès lors, chaque push lance un build. Le `git_token` est nécessaire pour les dépôts privés et pour
le merge vers la production. Utilisez un jeton "fine-grained" avec *Contents: read and write* sur
ce seul dépôt.

Pas encore de dépôt ? Ajoutez `"create_repo": true` (et `"repo_private": false` pour le rendre public) : Forgia le crée sur GitHub avec un premier commit, la branche de production et le webhook de push déjà configuré, et les étapes ci-dessus deviennent inutiles. Dans la console, c'est la case **Créer le dépôt sur GitHub** du nouveau projet. Le jeton doit pouvoir créer des dépôts : portée classique `repo`, ou fine-grained avec *Administration*, *Contents* et *Webhooks* en écriture. Détails dans la section 4.1 du manuel.

## API principale

Tous les appels demandent `Authorization: Bearer <FORGIA_API_TOKEN>`.

| Méthode | Chemin | Usage |
|---|---|---|
| GET/POST | `/api/projects` | lister et créer les projets |
| GET/PATCH/DELETE | `/api/projects/{id}` | détail, modification (version, dépôt...), suppression |
| POST | `/api/projects/{id}/branches` | nouvelle branche (`dev` ou `staging`) |
| PATCH/DELETE | `/api/branches/{id}` | changer le type, `refresh_from_prod`, modules et tests du développement (`install_mode`, `install_modules`, `test_mode`, `test_tags`), domaines personnalisés (`domains`), version et révision d'Odoo du développement (`odoo_version`, `pin_odoo`), supprimer |
| POST | `/api/branches/{id}/builds` | reconstruire |
| POST | `/api/branches/{id}/merge` | faire passer la branche en production |
| GET | `/api/projects/{id}/webhook` | vérification du webhook GitHub du projet |
| POST | `/api/projects/{id}/webhook/ping` · `/webhook/fix` | ping du webhook ; correction ou création avec l'adresse et le secret de Forgia |
| POST | `/api/branches/{id}/upgrade` | teste la migration de la production vers la version de la branche avec le service d'Odoo (`{"contract": ...}` facultatif), comme l'onglet Upgrade d'Odoo.sh |
| GET | `/api/builds/{id}/upgrade-report` | rapport de migration |
| POST | `/api/branches/{id}/upgrade-production` | fait passer la production à la version et au code de la branche de développement testée (`{"confirm": "<nom du projet>", "contract": ...}`), avec retour arrière automatique |
| POST | `/api/branches/{id}/connect` | ouvrir Odoo déjà connecté en administrateur, ou en tant que l'utilisateur de `{"login": ...}` (lien d'une minute, comme Connect / Connect as sur Odoo.sh) |
| POST | `/api/branches/{id}/connect/warm` | prépare en arrière-plan la session Odoo et charge son interface, pour qu'Ouvrir soit immédiat (la session est créée sans odoo shell) |
| GET | `/api/branches/{id}/domains/check` | où pointent dans le DNS les domaines personnalisés de la branche |
| GET | `/api/branches/{id}/odoo-users` | utilisateurs actifs de la base, pour Ouvrir en tant que… |
| GET / PUT | `/api/branches/{id}/public` | lien public pour les clients : état, activation (`enabled`, `login`, `days`, `new_link`) |
| GET | `/api/branches/{id}/builds` · `/api/builds/{id}` | historique et log des builds |
| GET | `/api/branches/{id}/logs` · `/metrics` | log du serveur Odoo, CPU et mémoire |
| GET | `/api/branches/{id}/metrics/history` | historique du CPU, de la mémoire, des requêtes, des erreurs et des temps de réponse |
| POST | `/api/branches/{id}/ide` | démarre l'éditeur en ligne d'une branche de développement ou de staging (la première fois il prépare l'image : redemandez tant que `state` vaut `preparing`) ; une fois lancé, renvoie le lien d'une minute qui ouvre JupyterLab. `GET` donne l'état, `DELETE` le ferme |
| POST | `/api/branches/{id}/restart` | redémarre l'Odoo de la branche tel quel, pour relire le code Python modifié dans l'éditeur |
| GET | `/api/branches/{id}/slow-queries` | requêtes lentes de la base de la branche et résumé (`hours` de 1 à 168) ; seuil avec `PATCH /api/branches/{id}` et `slow_ms` (0 = désactivé) |
| GET / POST | `/api/branches/{id}/profiles`, `/profiles/stop` | enregistrements du profiler : liste, lancement (`seconds` de 5 à 300), arrêt ; `/{n}` donne le graphique, `/{n}/raw` le fichier pour speedscope, `DELETE` le supprime |
| GET/POST | `/api/projects/{id}/backups` | lister et faire une sauvegarde manuelle |
| POST | `/api/backups/{id}/restore` | restaurer (aussi dans une autre branche, par exemple le staging) |
| WS | `/api/ws/builds/{id}?token=` | log du build en temps réel |
| GET/PUT | `/api/system/notify` | notifications par e-mail (Admin Forgia) |
| POST | `/api/system/notify/test` | envoie un e-mail de test |
| POST | `/api/assistant/ask` | question à l'assistant du manuel : réponse et sections citées |
| GET/PUT | `/api/system/assistant` | fournisseur, clés, adresses et modèles de l'assistant (Admin Forgia) |
| GET | `/api/system/assistant/models?provider=…` | catalogue des modèles d'un fournisseur (Admin Forgia) |
| GET/POST/DELETE | `/api/system/register` | inscription facultative aux mises à jour : état, envoi avec consentement, retrait (Admin Forgia) |
| POST | `/api/system/register/skip` | `later` (de nouveau dans 30 jours) ou `never` |
| GET | `/api/ssh` | SSH pour les collaborateurs : actif ou non, port, empreinte du serveur |
| GET/POST/DELETE | `/api/auth/ssh-keys` · `/api/auth/ssh-keys/{id}` | clés SSH de son propre compte |
| POST | `/api/auth/ssh-keys/github` | importe les clés publiques du compte GitHub lié |
| WS | `/api/ws/branches/{id}/shell?token=` | commandes dans le conteneur de la branche |

Les sauvegardes de production sont **automatiques chaque jour** (après `FORGIA_BACKUP_HOUR`), plus
une avant chaque déploiement. Elles sont conservées `FORGIA_BACKUP_RETENTION_DAYS` jours ; les
manuelles ne sont jamais supprimées.

## Accès SSH pour les collaborateurs

Comme sur Odoo.sh, chaque collaborateur entre en SSH dans le conteneur d'une branche avec **sa propre clé** et **les permissions de son rôle** (Admin partout, Tester en développement et staging, Developer en développement) : un vrai shell, avec les programmes interactifs. Les clés publiques s'ajoutent dans **Votre compte** (ou s'importent depuis le compte GitHub lié) ; la commande à copier se trouve dans l'onglet **Shell** de la branche :

```
ssh -p 2222 forgia-acme-feat-1a2b@console.votredomaine.fr
ssh -p 2222 forgia-acme-feat-1a2b@console.votredomaine.fr odoo-update mon_module
```

Commandes prêtes : `odoo-shell`, `odoo-update` et `odoo-install` MODULES, `odoo-restart`, `odoo-test` (développement uniquement), `odoo-log`, `psql`. Clés uniquement, ni mot de passe, ni redirection de ports, ni SFTP ; chaque session va dans le journal et Forgia revérifie utilisateur et rôle toutes les 30 secondes. Le port (2222 par défaut) se choisit avec `--porta-ssh=N` ou se désactive avec `--porta-ssh=no` ; si le fournisseur du VPS a son propre pare-feu, ouvrez-le aussi là. Détails dans la section 6.14 du manuel.

## Lien public pour les clients

Pour faire essayer une démo à un client sans lui donner de compte : dans l'onglet **Branch** d'une branche de développement ou de staging, un Admin du projet active **Lien public pour les clients** et choisit l'utilisateur Odoo du visiteur et l'expiration (1, 7, 30, 90 jours ou aucune). Le lien, du type `https://<branche>/__forgia/connect/demo/<code>`, ouvre Odoo déjà connecté ; **Nouveau lien** invalide le précédent. La production n'a jamais de lien public, chaque ouverture est inscrite au journal d'activité avec l'IP du visiteur, et 20 ouvertures au plus sont permises toutes les 10 minutes. Utilisez un utilisateur Odoo avec peu de droits : le staging contient une copie neutralisée des vraies données. Détails dans la section 6.15 du manuel.

## Odoo Enterprise

Les modules Enterprise ne sont pas inclus : il faut un abonnement Odoo et l'accès à leur dépôt.
Placez les modules dans `/srv/forgia/enterprise/<version>` (par exemple `18.0/`), définissez
`FORGIA_ENTERPRISE_DIR=/srv/forgia/enterprise` et créez le projet avec `"edition":"enterprise"`.

## Thèmes de la console

En haut, à côté de la langue, on choisit le thème de couleurs : **automatique** (clair ou sombre comme le système), **sombre**, **clair**, **bleu nuit** ou **bleu ciel**. Le choix reste dans le navigateur et s'applique tout de suite ; sur téléphone, le sélecteur est dans **Votre compte**. Détails dans la section 1.8 du manuel.

## Assistant du manuel

Le bouton en forme de bulle en haut de la console ouvre un assistant qui répond aux questions sur Forgia en utilisant **uniquement le manuel**, dans la langue de la console, et cite les sections d'où vient la réponse (un clic ouvre le PDF à la bonne page). Forgia cherche les sections les plus proches de la question et n'envoie au modèle que celles-ci, la question et les derniers échanges : jamais de données de projets, branches, logs ou bases de données.

Le modèle est fourni par un service au choix, qu'un Admin Forgia règle dans Système › Assistant : [OpenRouter](https://openrouter.ai) (une clé pour des centaines de modèles, gratuits aussi avec `:free` dans leur nom), les API natives d'Anthropic (Claude), OpenAI (ChatGPT), Google Gemini (avec un niveau gratuit) et DeepSeek, les agrégateurs OpenCode Zen et OpenCode Go, ou tout service compatible OpenAI à l'adresse de votre choix (Groq, Mistral, Together, un Ollama ou LM Studio sur votre réseau). Chaque fournisseur garde sa clé, son modèle et son adresse : on passe de l'un à l'autre sans les ressaisir ; le modèle se choisit dans un catalogue avec filtre et, quand le fournisseur les publie, les prix. Par défaut : `~anthropic/claude-sonnet-latest` sur OpenRouter, `claude-opus-5-5` sur Anthropic. Tout se change quand vous voulez, sans toucher au code ; sans clé, l'assistant est désactivé. Détails dans la section 8.12 du manuel.

## Inscription pour recevoir les mises à jour

À la première connexion d'un Admin, la console propose une seule fois **Inscrivez-vous pour recevoir les mises à jour** : e-mail (obligatoire), nom et entreprise (facultatifs) et un consentement explicite sur la confidentialité. On peut répondre **Plus tard** (redemandé après 30 jours) ou **Ne plus demander**. Sans le consentement, rien n'est envoyé : Forgia envoie une seule requête, quand vous appuyez sur S'inscrire, avec exactement les données du formulaire et la langue de la console, jamais d'informations sur le serveur, les projets ou les utilisateurs. Les données parviennent à l'auteur de Forgia via [Formspree](https://formspree.io) et servent uniquement aux e-mails sur les nouvelles versions et les nouveautés. Système › Inscription montre l'état et permet de retirer le consentement : Forgia envoie la demande de suppression et retire les données du serveur. L'adresse est `FORGIA_REGISTER_URL` dans le fichier `.env` ; vide, l'inscription est désactivée. Détails dans la section 8.13 du manuel.

## Serveur de secours

Un second VPS, de préférence dans un autre datacenter, garde une copie à jour de tout et est prêt à remplacer le serveur principal.

- **Base de données :** réplication en streaming de Postgres via un tunnel SSH ; le port de Postgres reste fermé vers Internet.
- **Fichiers :** toutes les 2 à 60 minutes (réglable dans la console), le secours copie avec rsync le dossier de Forgia, la base de la console et les pièces jointes de chaque instance.
- **Clé limitée :** la clé SSH du secours peut seulement lire ces dossiers, ouvrir le tunnel et envoyer son état.
- **Installation :** dans Système → Serveur de secours, saisissez l'IP du nouveau VPS et le mot de passe root (ou collez une clé SSH) et appuyez sur **Installer le serveur de secours**. La console se connecte une fois avec le mot de passe, y dépose sa propre clé SSH et n'utilise ensuite que celle-ci : le mot de passe n'est pas enregistré. Après une mise à jour de Forgia, appuyez sur **Mettre à jour le secours**. Le script `installa-riserva.cmd` du PC, avec un code de connexion valable 24 heures, reste disponible.
- **Promotion :** si le principal s'arrête, cliquez sur **Promouvoir** dans la console du secours (ou lancez `promuovi-riserva.cmd`). En quelques minutes, le secours isole l'ancien principal s'il répond, promeut Postgres et redémarre toutes les instances ; il reste à pointer le DNS vers son IP.

Il faut un domaine à vous avec un TTL bas (60 à 300 secondes) : avec sslip.io, l'adresse contient l'IP et change pour tout le monde après une promotion. Détails dans la section 8.10 du manuel.

## Avant la mise en production

- **Sécurité :** l'API a accès au socket Docker, donc qui possède le jeton contrôle le serveur.
  Utilisez un jeton long, gardez l'API derrière HTTPS et, si possible, limitez les IP qui peuvent
  la joindre. Le shell exécute des commandes dans les conteneurs Odoo.
- **Un seul serveur :** toutes les instances tournent sur la même machine avec un seul Postgres.
  Beaucoup de clients demandent plusieurs nœuds et un Postgres séparé (par exemple géré).
- **Sauvegardes hors du serveur :** dans l'onglet Projet de la console, ajoutez une ou plusieurs
  destinations externes (NAS en SFTP, stockage S3), sans limite de nombre : chaque sauvegarde est copiée vers toutes. Une sauvegarde sur la même machine ne vous protège pas d'une panne de disque.
- **Données de la plateforme :** par défaut elles sont dans SQLite (`/srv/forgia/forgia.db`). Pour
  plus de sûreté, utilisez Postgres : `FORGIA_DATABASE_URL=postgresql+psycopg://...`.
- **Notifications :** dans Système › Notifications, configurez un serveur SMTP et les destinataires,
  pour qu'un build, une sauvegarde ou une copie externe échoué, un site qui ne répond pas ou un disque presque plein ne passent pas inaperçus. Si tout le VPS tombe, Forgia ne peut pas vous écrire : ajoutez un contrôle externe, par exemple UptimeRobot (manuel, 8.11).
- **Mises à jour de Forgia :** installer une mise à jour redémarre Forgia. Les builds en cours ou en file sont interrompus, mais le plus récent de chaque branche (un push ou Reconstruire) repart de lui-même, une fois. Les restaurations, importations et migrations doivent être relancées à la main.
- **Utilisateurs :** il y a un seul jeton administrateur. Plusieurs comptes, des rôles et la
  facturation sont la prochaine étape.

## Organisation

`web/index.html` est la console : le backend la sert à la même adresse que l'API. Ouverte seule,
sans serveur, elle démarre en mode démo avec des données simulées.

```
app/
  main.py      démarrage, tables, planificateur des sauvegardes
  api.py       API REST et websocket
  webhooks.py  webhook GitHub (signature HMAC, push → build)
  builder.py   pipeline de build pour production / staging / développement
  odoo.py      commandes Odoo, volumes, labels Traefik
  backups.py   dump de la base + filestore, restauration, sauvegardes quotidiennes
  runtime.py   Docker réel ou simulé
  gitops.py    clone / fetch / checkout
  standby.py   serveur de secours : installation, état, code, promotion
  notify.py    notifications par e-mail (builds, sauvegardes, copies externes, mises à jour échoués)
  watch.py     alertes sur les sites qui ne répondent pas, le disque presque plein et les certificats
  assistant.py assistant du manuel (recherche dans les sections, modeles de plusieurs fournisseurs)
  register.py  inscription facultative aux mises à jour (seulement avec consentement)
  sshgate.py   SSH pour les collaborateurs (cles, roles, commandes Odoo pretes)
  version.py   numéro de version (la console l'affiche à côté du logo)
tests/         tests de bout en bout en mode simulé
```

## Documentation

Quatre manuels utilisateur complets, de 64 à 69 pages chacun, se trouvent dans `docs/` :

- `docs/Forgia-Manuel-FR.pdf` : français
- `docs/Forgia-Manual-EN.pdf` : anglais
- `docs/Forgia-Manuale-IT.pdf` : italien
- `docs/Forgia-Manual-ES.pdf` : espagnol

Ils couvrent l'installation sur VPS, sur NAS et en local, les projets et les branches, les builds
et les logs, la sauvegarde et la restauration (y compris l'import depuis Odoo.sh), la
surveillance, la sécurité et la référence complète de l'API.

## Licence

Forgia est un logiciel libre, distribué sous la **GNU Affero General Public License v3.0
(version 3 uniquement)** (AGPL-3.0-only), © 2026 Maurizio Girometti : le texte complet se trouve dans le fichier [`LICENSE`](LICENSE)
et chaque fichier source porte l'en-tête `SPDX-License-Identifier`.

En pratique :

- vous pouvez utiliser Forgia gratuitement, pour vous ou pour vos clients, la modifier et la
  redistribuer ;
- si vous distribuez une version modifiée, ou si vous la faites utiliser par d'autres à travers le
  réseau (par exemple comme service d'hébergement), vous devez leur proposer son code source sous
  la même licence ;
- Forgia est fournie sans aucune garantie.

Odoo ne fait pas partie de Forgia. **Odoo Community** est distribué par Odoo S.A. sous licence
LGPLv3 et Forgia se contente de l'exécuter dans des conteneurs séparés, avec les images
officielles. **Odoo Enterprise** est un logiciel propriétaire d'Odoo S.A. : ses modules ne sont pas
inclus dans ce dépôt et ne sont pas distribués avec Forgia. Forgia les télécharge uniquement sur
votre serveur, avec votre jeton GitHub, et leur utilisation demande un abonnement Odoo Enterprise
valide.
