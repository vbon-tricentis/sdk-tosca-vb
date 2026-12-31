# sdk-tosca-vb

**Tests Python exécutés dans Tosca Cloud avec le Tricentis Automation SDK.**

Ce dépôt est un projet de démonstration de bout en bout : un test pytest écrit en Python, versionné dans GitHub, lu par Tosca Cloud et exécuté sur un agent avec le moteur TBox. Il sert aussi de guide d'installation et de dépannage, construit à partir d'une mise en place réelle.

> **Statut.** Le SDK est en **bêta** (version 1.2.x) : son API peut encore changer d'une version à l'autre. La lecture de tests depuis Git dans Tosca Cloud est derrière un *feature flag*. Ce dépôt n'est pas un support officiel Tricentis.

## En bref (à lire en premier)

- **Quoi** : un test d'interface écrit en Python (pytest), stocké ici, que **Tosca Cloud** lit depuis GitHub et fait exécuter par un **agent** installé sur un PC. Le moteur de test est **TBox**, celui de Tosca, piloté par le **Tricentis Automation SDK**.
- **État au 10 décembre 2026** : la chaîne complète fonctionne. Le test `Rechercher un laptop` est passé dans Tosca Cloud, sur un agent personnel (219 secondes au premier lancement).
- **Où est la difficulté** : pas dans le code du test (10 lignes), mais dans la **configuration de l'agent** (section 9). Quatre réglages sont indispensables ; les oublier produit les erreurs listées en section 11.
- **Pour continuer** : sections 3 (rôle de chaque fichier) et 15 (décisions, procédures, glossaire).
- **Attention** : ce dépôt est **public**. Aucun secret, aucun nom de tenant interne, aucune donnée client.

## Sommaire

1. [Objectif](#1-objectif)
2. [Vue d'ensemble](#2-vue-densemble)
3. [Organisation du dépôt et rôle de chaque fichier](#3-organisation-du-dépôt-et-rôle-de-chaque-fichier)
4. [Prérequis](#4-prérequis)
5. [Démarrage rapide en local](#5-démarrage-rapide-en-local)
6. [Écrire un test](#6-écrire-un-test)
7. [Le manifeste](#7-le-manifeste)
8. [Connecter le dépôt à Tosca Cloud](#8-connecter-le-dépôt-à-tosca-cloud)
9. [Configurer l'agent d'exécution](#9-configurer-lagent-dexécution)
10. [Lancer l'exécution](#10-lancer-lexécution)
11. [Dépannage](#11-dépannage)
12. [Bonnes pratiques](#12-bonnes-pratiques)
13. [Limites connues](#13-limites-connues)
14. [Références](#14-références)
15. [État, décisions, procédures et glossaire](#15-état-décisions-procédures-et-glossaire)

## 1. Objectif

Écrire des tests d'interface comme du code (Python, pytest), les stocker dans Git et les exécuter dans Tosca Cloud, avec la même mécanique que les tests Tosca classiques : le moteur **TBox** trouve les contrôles, attend qu'ils soient prêts et les pilote.

Ce dépôt montre la chaîne complète sur un cas simple : une recherche de produit sur le site de démonstration public `demowebshop.tricentis.com`.

## 2. Vue d'ensemble

```mermaid
flowchart LR
    A["1. Poste de travail<br/>test Python, requirements.txt,<br/>manifeste"] -- git push --> B["2. GitHub<br/>ce dépôt, branche main"]
    B -- lit le dépôt --> C["3. Tosca Cloud<br/>connexion GitHub, playlist"]
    C -- envoie le test --> D["4. Agent sur un PC<br/>Launcher, runner Pytest,<br/>SDK, TBox, Chrome"]
    D -- remonte le résultat --> C
```

| Élément | Rôle |
|---|---|
| Test Python (`tests/`) | Décrit le scénario avec la fixture pytest `tb`. |
| `requirements.txt` | Dit à l'agent quelle version du SDK installer. |
| Manifeste (`tricentis-automation-manifest.json`) | Liste les tests que Tosca Cloud affiche et peut lancer. |
| Connexion GitHub | Donne à Tosca Cloud un accès en lecture au dépôt. |
| Agent | Programme installé sur un PC, qui exécute les tests et renvoie le résultat. |
| TBox | Moteur de test de Tosca, utilisé par le SDK pour chaque action. |

## 3. Organisation du dépôt et rôle de chaque fichier

```text
.
├── README.md                              Documentation complète (ce fichier)
├── AGENTS.md                              Consignes courtes pour un assistant IA
├── pytest.ini                             Marque la racine du projet de test
├── requirements.txt                       Ce que l'agent doit installer (SDK + pytest)
├── tricentis-automation-manifest.json     Liste des tests, lue par Tosca Cloud (généré)
├── .gitignore                             Fichiers à ne pas versionner
└── tests/
    └── smoke/
        └── test_demowebshop.py            Le test : recherche « laptop » sur la demo web shop
```

**Principe d'organisation.** Le dépôt est un *projet pytest classique* auquel on ajoute deux fichiers qui servent à Tosca Cloud : `requirements.txt` (pour que l'agent sache quoi installer) et le manifeste (pour que Tosca Cloud sache quels tests existent). Rien d'autre n'est spécifique à Tosca.

| Fichier | Ce qu'il fait | Pourquoi il existe | Quand le modifier |
|---|---|---|---|
| `tests/smoke/test_demowebshop.py` | Contient le test : ouvre la demo web shop, cherche « laptop », vérifie le premier résultat. | C'est le seul code métier. Le dossier `tests/smoke/` devient le dossier d'affichage dans Tosca Cloud, et `smoke` est aussi l'étiquette du test. | Pour changer ou ajouter un scénario. Ensuite : `tx manifest sync`. |
| `tricentis-automation-manifest.json` | Liste chaque test (identifiant, nom, description, étiquettes, dossier, étapes, empreinte du fichier). | **Tosca Cloud ne parcourt pas le code** : il lit ce fichier pour savoir quels tests afficher. Sans lui, la connexion GitHub ne montre rien. | Jamais à la main. Régénéré par `tx manifest sync` après chaque changement de test. |
| `requirements.txt` | Contient `tricentis-automation-sdk==1.2.1946` et `pytest`. | **L'agent n'installe que pytest et ce fichier.** Sans lui, la fixture `tb` n'existe pas (`fixture 'tb' not found`). La version est figée car le SDK est en bêta et doit correspondre au moteur TBox. | Pour changer de version du SDK. Refaire alors `tx auth` sur l'agent. |
| `pytest.ini` | Déclare `testpaths = tests`. | Il marque la **racine du projet pytest**. Seul ce dossier est envoyé à l'agent, et Tosca Cloud s'en sert pour savoir d'où lancer les tests. | Rarement : par exemple pour ajouter des options pytest. |
| `README.md` | Cette documentation. | Garder l'installation, les erreurs rencontrées et les décisions au même endroit que le code. | À chaque évolution de la procédure. |
| `AGENTS.md` | Consignes courtes pour un assistant IA qui ouvre le dépôt. | Lui indiquer où lire le contexte et ce qu'il ne doit pas faire (publier un secret, éditer le manifeste à la main). | Si les règles de travail changent. |
| `.gitignore` | Exclut `__pycache__/`, `.pytest_cache/`, `.venv/`. | Éviter de versionner des fichiers générés localement. | Rarement. |

**Ce qui n'est volontairement pas dans le dépôt** : le SDK lui-même et le moteur TBox (installés depuis PyPI et par `tx auth`), la configuration de l'agent (elle vit sur le PC de l'agent) et tout secret.

## 4. Prérequis

**Tosca Cloud**
- Un tenant où « GitHub connections » est disponible (fonction en bêta, activée par Tricentis).
- Les droits pour créer une connexion et une playlist dans l'espace de travail.

**GitHub**
- Un dépôt sur `github.com` (les autres hébergeurs ne sont pas pris en charge pour l'instant).

**PC de l'agent** (Windows pour ce guide)
- Python 3.10 ou plus, dans le `PATH` (`python`).
- Node.js 20 ou plus (le SDK s'appuie dessus).
- Google Chrome.
- Accès à PyPI.
- Le Tricentis Launcher, qui démarre l'agent.

**Poste de développement** (pour écrire et essayer les tests)
- Python 3.10 ou plus, Node.js 20 ou plus, Chrome, et un compte Tosca Cloud.

## 5. Démarrage rapide en local

Essayer le test sur son propre poste, sans passer par Tosca Cloud :

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Connexion à Tosca Cloud : télécharge le moteur TBox (une fois)
tx auth --url https://<votre-tenant>.my.tricentis.com/

pytest
```

À savoir :
- `tx auth` affiche une page et un code : ouvrir la page, saisir le code et se connecter. Le moteur TBox (environ 330 Mo) est ensuite téléchargé.
- `tx auth status` indique qui est connecté ; `tx doctor` vérifie la machine.
- **Le premier démarrage de TBox est long** (de 1 à 4 minutes). Les tests suivants sont plus rapides.
- Au premier chargement, le SDK décompresse un gros paquet : plus de deux minutes sans sortie à l'écran sont normales. Ne pas interrompre avec Ctrl+C.
- Si la commande `tx` n'est pas reconnue, l'environnement virtuel n'est pas activé : appeler `.\.venv\Scripts\tx.exe`.

## 6. Écrire un test

Un test est une fonction pytest qui reçoit la fixture `tb`. Le plugin du SDK ouvre une session avant le test et la ferme après.

```python
import pytest


@pytest.mark.tricentis_automation(id="demowebshop-search-laptop", tags=["smoke"])
def test_search_laptop(tb):
    """Rechercher un laptop

    Ouvre la demo web shop, cherche "laptop" et vérifie le premier résultat.
    """
    tb.open("https://demowebshop.tricentis.com/")
    page = tb.web.page()
    page.textbox(id="small-searchterms").input("laptop")
    page.button(value="Search").click()
    page.element(css="h2.product-title", index=1).verify("14.1-inch Laptop")
```

Conventions utiles :

| Élément | Effet dans Tosca Cloud |
|---|---|
| Première ligne de la docstring | Nom du test. |
| Texte après la ligne vide | Description du test. |
| `@pytest.mark.tricentis_automation(id=...)` | Identifiant **stable** du test. Le fixer évite de perdre l'historique si le fichier ou la fonction est renommé. |
| `tags=[...]` | Étiquettes de filtrage. |
| `path="Dossier/Sous-dossier"` | Dossier d'affichage dans Tosca Cloud (par défaut : le dossier du fichier). |
| `exclude=True` | Retire le test du manifeste. |
| `tb.group("Libellé")` | Regroupe des actions en une étape lisible dans le rapport. Le SDK recommande de nommer les étapes en langage métier. |

Chaque action (`input`, `click`, `verify`…) est exécutée comme un test step TBox : le contrôle est trouvé, attendu puis piloté. Un test qui appelle le SDK directement, comme l'exemple ci-dessus, fonctionne mais déclenche l'avertissement `no-business-steps` à la génération du manifeste ; pour un projet réel, regrouper les actions dans des fonctions aux noms métier.

## 7. Le manifeste

Le fichier `tricentis-automation-manifest.json` est ce que Tosca Cloud lit : il liste chaque test avec son identifiant, son nom, sa description, ses étiquettes, son dossier et ses étapes. **Il est versionné avec les tests.**

```powershell
# Première génération (à la racine du projet)
tx manifest generate tests --root . --tag smoke

# Après chaque modification des tests
tx manifest sync

# Vérifier qu'il est à jour (avant un push, ou en CI)
tx manifest check
```

- Ne pas modifier la section `tests` à la main : `tx manifest sync` la réécrit. On peut modifier `paths` (chemin, étiquettes, préfixe), puis lancer `sync`.
- `tx manifest check` retourne le code 1 si le manifeste est périmé, ce qui permet de bloquer une CI.
- Ces commandes ne demandent pas de connexion à Tosca Cloud.

## 8. Connecter le dépôt à Tosca Cloud

Dans Tosca Cloud : **Configurations > GitHub connections > Create connection**.

| Champ | Valeur |
|---|---|
| Name | un nom libre, par exemple `sdk-tosca-vb` |
| GitHub repository URL | `https://github.com/vbon-tricentis/sdk-tosca-vb` |
| Branch | `main` |
| Manifest file | vide (le manifeste est à la racine) |
| Personal access token | vide pour utiliser la GitHub App Tricentis |

Donner l'accès en lecture au dépôt, de l'une de ces deux façons :

1. **GitHub App Tricentis** (recommandé) : `Install GitHub App`, l'installer sur le compte ou l'organisation propriétaire en n'autorisant que ce dépôt, puis `Link GitHub` pour la rattacher à l'espace de travail.
2. **Jeton d'accès personnel** : un jeton fin limité à ce dépôt, avec la seule permission *Contents : Read-only*. Le saisir uniquement dans Tosca Cloud.

Ensuite :
- Chaque run prend le dernier commit de la branche. Après un push, le nouveau test réapparaît depuis la page de la playlist ; **Refresh** dans la connexion n'est utile que s'il n'apparaît pas.
- Chaque fichier de test est un cas de test dans Tosca Cloud.
- Créer une playlist avec les tests voulus : elle pourra être lancée sur un agent.

## 9. Configurer l'agent d'exécution

C'est l'étape qui demande le plus d'attention. Quatre points sont à régler :

```text
A  Activer le runner Pytest au démarrage de l'agent
B  Utiliser une version d'agent assez récente
C  Avoir requirements.txt dans le dépôt
D  Se connecter (tx auth) dans le dossier que l'agent utilise
```

### 9.1 Type d'agent : personnel ou partagé

| | Agent personnel (privé) | Agent partagé (équipe) |
|---|---|---|
| Commande | sans `--shared` | avec `--shared` (alias `--team`) |
| Qui peut l'utiliser | seulement son propriétaire | tous les utilisateurs de l'espace |
| Authentification | connexion par navigateur, aucun secret | client secret, fourni à la création de l'agent dans Tosca Cloud |
| Moteur TBox | à installer avec `tx auth` (voir 9.4) | l'agent peut le télécharger avec son secret (non testé ici) |
| Usage | démonstration, essais | exécutions d'équipe |

Ce choix ne dispense d'aucun des quatre points A à D.

### 9.2 Version de l'agent (point B)

L'agent livré à l'origine (version **1.1.529**) ne connaît que le runner Powershell et refuse un test pytest (`Runner with Id 'PYTEST' not found`). La version **1.1.1511** a été utilisée avec succès.

- La version figure dans le journal de l'agent, ligne `Initializing Agent … with version …`.
- Le Launcher propose l'option `--early-update` (installe les mises à jour disponibles avant de démarrer).
- Fermer l'ancien agent avant de relancer.

### 9.3 Démarrer l'agent avec le runner Pytest (point A)

Le runner Pytest n'est **pas actif par défaut**. Il s'active avec l'argument `/E2G_ENABLED_RUNNERS=Pytest`.

Agent personnel :

```powershell
& "$env:LOCALAPPDATA\Launcher\current\Launcher.exe" agent --keepdisplayon `
  --tenant <votre-tenant> --agentArguments /E2G_ENABLED_RUNNERS=Pytest
```

Agent partagé : ajouter `--shared` ; le Launcher demande le client secret dans une fenêtre. Ne jamais le coller dans un chat, un fichier ou un dépôt.

Contrôles : le journal doit passer à l'état `Idle`, et l'exécution doit indiquer les runners chargés (`Pytest` doit y figurer).

Journaux de l'agent : `%PROGRAMDATA%\TRICENTIS\Logs\E2GAgent\`.

### 9.4 Se connecter depuis l'agent : `tx auth` (point D)

Le SDK public (PyPI) n'embarque pas le moteur TBox. Une connexion unique à Tosca Cloud le télécharge. Deux règles :

- Se connecter avec **le même utilisateur Windows** que celui qui fait tourner l'agent.
- Se connecter **dans le dossier que l'agent utilise**. Il figure dans le journal d'un test, à la ligne `authHome` (de la forme `…\Temp\E2G\tx-<identifiant>\auth`), avec le chemin du `tx.exe` à la ligne `path`.

```powershell
$env:TX_AUTH_HOME = "<valeur de authHome indiquée dans le journal du test>"
& "<chemin du tx.exe indiqué dans le journal>" auth --url https://<votre-tenant>.my.tricentis.com/
```

Se connecter dans le navigateur, puis laisser le téléchargement se terminer (environ une minute).

Refaire cette étape après un changement de version du SDK, ou si un test échoue avec « You are not signed in » ou « Your sign-in has expired ».

### 9.5 Ne pas mélanger deux installations du SDK

Le SDK existe sous deux formes : le paquet public de PyPI (environ 5 Mo, sans TBox, qui demande `tx auth`) et un paquet complet distribué séparément (environ 350 Mo, avec TBox). Si les deux sont installés sur le **PC de l'agent**, le SDK choisit le `tx.exe` le plus récent de son cache, qui peut être celui qui ne connaît pas la connexion `tx auth`. Sur le PC de l'agent, n'utiliser que le paquet public.

## 10. Lancer l'exécution

1. Vérifier que l'agent est démarré et `Idle`.
2. Dans Tosca Cloud, lancer un **nouveau run** de la playlist (un « Rerun » d'un ancien run peut rester sur « Running »).
3. Premier démarrage de TBox sur l'agent : environ 3 à 4 minutes (219 secondes mesurées). Les exécutions suivantes sont plus rapides. **Faire un test à blanc avant une démonstration.**
4. Si l'écran reste sur « Running », recharger la page, puis lire le journal de l'agent.

Résultat attendu : le test passe, avec ses journaux, ses étapes et un enregistrement vidéo dans Tosca Cloud.

### 10.1 Exemple : scénario SAP « Mes incidents »

Test `tests/smoke/test_sap_my_incidents.py` (démo SAP : Solution Manager, système A4H, `https://solman.almdemo.com/sap/bc/ui2/flp`, utilisateur BAUERA).

- **Scénario** : connexion, ouverture de « Mes incidents », création d'un incident de type SMIN avec des valeurs fictives (titre horodaté `TEST AUTO Tosca SDK <date>`), lecture du numéro généré, stockage dans le buffer `IncidentNumber` (tâche TBox `SetBuffer`, visible dans les logs Tosca), puis vérification dans la liste (le numéro affiché doit égaler `{B[IncidentNumber]}`).
- **Mot de passe** : jamais dans le dépôt. Variable utilisateur `SAP_DEMO_PASSWORD` sur le PC de l'agent (`setx`), puis relancer l'agent. Le test lit la valeur avec `Secret.from_env`.
- **Statut** : exécuté avec succès le 10/12/2026, en local (1 passed, environ 60 s) puis dans Tosca Cloud sur l'agent personnel (run OK).
- **Effet de bord** : chaque exécution crée un vrai incident sur le système de démo SAP, partagé.
- **Pièges** : l'interface est en français (tuile « Mes incidents », bouton « Créer ») ; le clic TBox ne navigue pas sur la tuile ni sur la ligne du type d'incident, d'où `page.javascript("location.hash='#Action-SMMyIncidents'")` et le déclenchement JavaScript de l'événement `press` de la ligne SMIN ; le titre apparaît deux fois (liste et détail), d'où `index=1` ; `input(V.buffer(...))` échoue sur un libellé, d'où `read()` puis `tb.tasks.set_buffer`.
- **Explorer l'application** : `tx open <url>`, `tx scan`, `tx click <réf>`, `tx js '<script>'`, `tx screenshot`.

## 11. Dépannage

| Symptôme | Cause | Solution |
|---|---|---|
| Le chargement du SDK semble figé (plus de 2 minutes) | Première décompression d'un gros paquet (146 s mesurées). | Attendre, ne pas interrompre. |
| `tx` introuvable, ou `Unknown command 'auth'` | `tx` n'est pas dans le `PATH`, ou le paquet complet (qui contient déjà TBox) est utilisé. | Appeler `tx.exe` par son chemin complet ; sur l'agent, n'utiliser que le paquet PyPI. |
| `No credential can read this repository` | Dépôt privé, la GitHub App n'a pas accès. | `Install GitHub App` puis `Link GitHub`, ou jeton en lecture seule. |
| `Runner with Id 'PYTEST' not found` | Agent trop ancien (1.1.529). | Mettre l'agent à jour (≥ 1.1.1511). |
| `Runner 'Pytest' is not available … Loaded runners: Powershell, TBox` | Runner Pytest non activé. | Démarrer avec `/E2G_ENABLED_RUNNERS=Pytest`. |
| Le Launcher demande un *client secret* | Démarrage en mode partagé (`--shared`). | Utiliser un agent personnel, ou le secret fourni par Tosca Cloud. |
| Run « Pending » ou « Running » sans fin | Run lancé avant que l'agent soit prêt, ou affichage en retard. | Vérifier que l'agent est `Idle`, lancer un nouveau run, recharger la page. |
| `fixture 'tb' not found` | SDK absent de l'environnement de l'agent : `requirements.txt` manquant, ou ancienne copie du dépôt dans Tosca Cloud. | Ajouter `requirements.txt`, pousser, puis recharger la playlist (**Refresh** de la connexion GitHub si la copie reste ancienne). |
| `You are not signed in. Run tx auth first` | Le SDK public n'a pas de TBox et aucune connexion n'existe pour l'agent. | Étape 9.4. |
| La même erreur après `tx auth` | Deux `tx.exe` dans le cache du SDK, et/ou connexion faite hors du dossier `authHome` de l'agent. | Étape 9.5, puis `TX_AUTH_HOME` = valeur de `authHome`. |
| Avertissement `can't get a token for the Download Service` | Un agent personnel ne peut pas télécharger TBox lui-même. | Étape 9.4, manuelle. |
| Premier test très long | Premier démarrage de TBox sur l'agent. | Normal ; faire un test à blanc. |

Pour diagnostiquer : lire le journal de l'agent (`%PROGRAMDATA%\TRICENTIS\Logs\E2GAgent\`) et le journal du test dans Tosca Cloud. L'erreur exacte y figure presque toujours, avec la cause et un indice.

## 12. Bonnes pratiques

- **Une seule installation du SDK sur l'agent** : celle de PyPI, avec la version figée dans `requirements.txt` (une version proposée par votre tenant dans ses téléchargements).
- **Après chaque modification de test** : `tx manifest sync`, commit, push, puis rouvrir la playlist dans Tosca Cloud (Refresh seulement si le test n'apparaît pas).
- **Après un changement de version du SDK** : modifier `requirements.txt`, refaire `tx auth`.
- **Démarrer l'agent avec le runner Pytest** et contrôler les runners chargés dans le journal.
- **Identifiants de test stables** (`id=` du marqueur) : ils conservent l'historique malgré un renommage.
- **Étapes en langage métier** (`tb.group`) et description dans chaque test : ils s'affichent dans Tosca Cloud.
- **Garder la fenêtre de l'agent ouverte** pendant les exécutions.
- **Aucun secret dans le dépôt** : ni client secret, ni jeton GitHub, ni mot de passe applicatif. Pour un mot de passe de test, utiliser une variable d'environnement (`Secret.from_env("NOM")` dans le SDK).
- **Vérifier le manifeste en CI** avec `tx manifest check`.
- **Test à blanc avant une démonstration** : le premier démarrage de TBox est long.

## 13. Limites connues

- Fonction en bêta : l'API du SDK peut changer d'une version à l'autre, et la lecture de tests depuis Git est derrière un *feature flag*.
- Seuls les dépôts `github.com` et seuls les tests Python avec pytest sont pris en charge par Tosca Cloud.
- La connexion `tx auth` faite dans le dossier temporaire de l'agent peut être supprimée par son nettoyage automatique après quelques jours d'inactivité : refaire l'étape 9.4 si l'erreur « not signed in » revient.
- Non testés dans ce projet : agent partagé avec client secret, SAP GUI, mobile, exécution en parallèle. Le SDK propose ces moteurs ; les moteurs desktop (SAP GUI, Java, .NET) exigent Windows.
- Le démarrage rapide local (section 5) suit la documentation du SDK ; le parcours complet a été vérifié sur un agent Windows, pas rejoué pas à pas sur un poste vierge.
- Ce dépôt est **public** : n'y publier aucun identifiant, nom de tenant interne ou donnée client.

## 14. Références

- SDK sur PyPI : <https://pypi.org/project/tricentis-automation-sdk/>
- Site de démonstration testé : <https://demowebshop.tricentis.com/>
- Aide intégrée du SDK : `tx --help`, `tx help manifest`, `tx doctor`

## 15. État, décisions, procédures et glossaire

### 15.1 État au 10 décembre 2026

| Élément | État |
|---|---|
| Test pytest `Rechercher un laptop` | Écrit, passe en local et dans Tosca Cloud. |
| Manifeste | Généré, versionné, lu par Tosca Cloud. |
| Connexion GitHub dans Tosca Cloud | Créée, tests visibles après avoir donné l'accès au dépôt. |
| Exécution sur un agent personnel | Validée (version d'agent 1.1.1511, SDK 0.4.1263, 219 s au premier lancement). |
| Test SAP `Mes incidents` (démo SAP) | Écrit, passe en local et dans Tosca Cloud (run OK le 10/12/2026). Crée un vrai incident à chaque exécution. |
| Agent partagé (avec client secret) | Non testé. |
| Autres moteurs (SAP GUI, mobile, API, Excel…) | Non testés ; le SDK les propose. |
| Intégration continue (`tx manifest check`) | Non mise en place. |

### 15.2 Décisions de conception et leurs raisons

| Décision | Raison |
|---|---|
| Python avec pytest | C'est le seul langage pris en charge par la lecture de tests depuis Git dans Tosca Cloud. |
| SDK de PyPI, version figée (`==1.2.1946`) | Le SDK est en bêta ; il doit avoir la même version que le moteur TBox. Le figer évite qu'un agent récupère une version incompatible. |
| Un seul SDK sur le PC de l'agent (celui de PyPI) | Deux installations différentes créent deux `tx.exe` dans le cache ; le SDK prend le plus récent et peut choisir celui qui ne connaît pas la connexion de l'agent (section 9.5). |
| Agent personnel pour la démonstration | Aucun client secret à manipuler ; seuls ses propres runs y arrivent. |
| Manifeste versionné | Tosca Cloud le lit pour lister les tests ; l'avoir dans Git garde la liste synchronisée avec le code. |
| Site de démonstration public | Aucun identifiant ni donnée client nécessaires ; le dépôt reste publiable. |
| Dépôt public sans nom de tenant | Éviter toute fuite d'information interne ; les commandes utilisent `<votre-tenant>`. |

### 15.3 Procédures pour continuer

**Ajouter un test**
1. Créer `tests/<dossier>/test_<nom>.py` avec une fonction qui prend la fixture `tb` (voir section 6).
2. Fixer un identifiant stable : `@pytest.mark.tricentis_automation(id="...", tags=[...])`.
3. L'essayer en local : `pytest`.
4. Mettre à jour le manifeste : `tx manifest sync`.
5. Commit, push.
6. Dans Tosca Cloud : ouvrir la playlist (le test réapparaît ; Refresh de la connexion seulement si besoin), puis l'ajouter.

**Changer de version du SDK**
1. Modifier la version dans `requirements.txt` (une version proposée par le tenant).
2. Push, puis rouvrir la playlist (Refresh de la connexion seulement si besoin).
3. Sur le PC de l'agent : refaire `tx auth` (section 9.4).

**Passer à un agent partagé**
1. Créer l'agent partagé depuis Tosca Cloud (« Add agent ») et récupérer le client secret via l'interface, sans le copier ailleurs.
2. Démarrer avec `--shared` et `/E2G_ENABLED_RUNNERS=Pytest` (section 9.3).
3. Vérifier si l'agent télécharge TBox seul ; sinon, `tx auth` comme en 9.4.

**Diagnostiquer un échec**
1. Ouvrir le journal du test dans Tosca Cloud, puis celui de l'agent (`%PROGRAMDATA%\TRICENTIS\Logs\E2GAgent\`).
2. Chercher le message d'erreur dans le tableau de la section 11.
3. Si l'agent est `Idle` et n'a rien reçu : relancer un nouveau run.

### 15.4 Glossaire

| Terme | Signification |
|---|---|
| **Tosca Cloud** | La plateforme web où l'on pilote les tests, les playlists et les résultats. |
| **Tricentis Automation SDK** | La bibliothèque Python (et C#, Java, JavaScript) qui permet d'écrire des tests exécutés par TBox. |
| **TBox** | Le moteur d'exécution de Tosca : il trouve les contrôles, les attend et les pilote. |
| **`tx`** | La ligne de commande du SDK : connexion (`tx auth`), manifeste (`tx manifest`), pilotage direct (`tx open`, `tx click`…). |
| **Manifeste** | Le fichier JSON qui liste les tests que Tosca Cloud peut lire dans Git. |
| **Playlist** | Une sélection de tests à lancer ensemble depuis Tosca Cloud. |
| **Agent** | Le programme installé sur un PC qui exécute les tests demandés par Tosca Cloud (aussi appelé E2G, Elastic Execution Grid). |
| **Launcher** | L'application Tricentis qui installe, met à jour et démarre l'agent. |
| **Runner** | Le « moteur de langage » d'un agent : `Powershell`, `TBox`, `Pytest`… Il doit être activé pour qu'un agent accepte un type de test. |
| **Agent personnel / partagé** | Privé (un seul utilisateur, sans secret) ou d'équipe (tout l'espace, avec client secret). |
| **`authHome`** | Le dossier où se trouve la connexion `tx auth` que l'agent utilise. Il est indiqué dans le journal d'un test. |

### 15.5 Si vous êtes un assistant IA qui reprend ce projet

- Lire ce README en entier avant toute modification : il décrit l'organisation (section 3), les raisons des choix (15.2) et les pièges (section 11).
- Ne jamais ajouter de secret, de jeton, de nom de tenant ou de donnée client : le dépôt est public.
- Ne pas modifier la section `tests` du manifeste à la main : lancer `tx manifest sync`, puis `tx manifest check`.
- Après toute modification de test : manifeste à jour, commit, push, puis rouvrir la playlist dans Tosca Cloud (Refresh seulement si besoin).
- Ne pas supposer que l'agent a le runner Pytest, la bonne version ni une connexion `tx auth` : vérifier la section 9.
- Les chemins et commandes sont pour Windows (PowerShell).

## 16. Scénario croisé SAP GUI vers SAP Fiori

Test `tests/sap_cross/test_commande_gui_vers_fiori.py` (étiquette `sap_cross`) : crée une commande de vente dans SAP GUI (VA01), mémorise numéro, référence et montant net dans des buffers, puis les vérifie dans « Manage Sales Orders ».

Variables d'environnement utilisateur à définir sur le PC de l'agent (puis relancer l'agent) :

| Variable | Contenu |
|---|---|
| `SAP_S4H_CONNECTION` | Nom de la connexion dans SAP Logon |
| `SAP_S4H_FIORI_URL` | Adresse du Fiori Launchpad (avec `sap-client` et `sap-language=EN`) |
| `SAP_S4H_USER` | Utilisateur SAP |
| `SAP_S4H_PASSWORD` | Mot de passe, jamais dans le dépôt |

- L'agent doit être un PC Windows avec SAP GUI, scripting activé et session Windows déverrouillée.
- Fermer les autres fenêtres SAP GUI avant le lancement.
- Chaque exécution crée une vraie commande de vente.
- Statut : passé en local ; pas encore exécuté dans Tosca Cloud.

## 17. V2 : deux tests qui se passent des valeurs par un fichier

`tests/sap_v2/` (étiquette `sap_v2`) découpe le scénario de la section 16 : `test_v2_1_sap_gui.py` crée la commande et écrit les valeurs dans `tosca_buffers_v2.json` (dossier utilisateur du PC de l'agent), `test_v2_2_fiori.py` les relit et les vérifie.

- Même PC et même utilisateur Windows pour les deux tests.
- Dans Tosca Cloud : les valeurs sont marquées avec l'identifiant du run (`TOSCA_EXECUTIONRUNID`), Fiori ne reprend donc jamais la commande d'un ancien run. **Limite connue** : sur un agent personnel les deux tests tournent l'un après l'autre, même avec une playlist en parallèle, et un dossier Git peut lancer Fiori en premier. Il attend alors 4 minutes et échoue.
- En local : `pytest` lance le test SAP GUI puis le test Fiori, sans attente.
- Une valeur ne sert qu'une fois et expire après une heure.
- Paramètre de playlist `demo` (facultatif) : ajouté à la référence client de la commande.
