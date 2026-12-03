# Barre de statut de Claude Code

Trois lignes en bas de chaque session (deux sans les tickets Jira, qui sont facultatifs) :

```
mon-app │ ⎇ feature/DEMO-12-004-export* │ 🌳 export │ PR #42 en revue
🎯 DEMO-1 › 🏁 DEMO-7 › ✅ DEMO-12
contexte ▰▰▰▱▱▱▱▱ 42 % │ Opus · high │ 5 h ▰▰▰▰▱▱▱▱ 55 % → 17:40 │ semaine ▰▱▱▱▱▱▱▱ 12 % → lun. 09:00 │ 4,20 $ │ +120 −8
```

Ce dossier n'est **jamais copié dans un projet** : la barre s'installe une fois par poste, dans `~/.claude/`.

## Ce qu'elle affiche

- **Ligne 1** : le dépôt (nom du remote `origin`, sinon le dossier), **⎇ la branche** complète (`*` quand des
  fichiers suivis sont modifiés ; HEAD détaché : le commit court), **🌳 le worktree** (`principal`, ou le nom du
  worktree lié), la **PR** de la branche et son état (lien cliquable).
- **Ligne 2** : les **tickets** du plus large au plus fin (chaque clé est un lien cliquable), suivis des ⚠. Pas de
  ligne 2 sans fichier de réglages ou hors git (jamais de ligne vide).
- **Ligne 3** : la **jauge de contexte en tête**, puis le **modèle** et son niveau d'effort, les limites des 5 heures
  et de la semaine avec leur remise à zéro, le coût estimé de la session, les lignes ajoutées et retirées.
- Dépôt, branche et worktree se lisent depuis le **dossier courant** de la session (`workspace.current_dir`, par
  `git -C`), jamais depuis le dossier de lancement : un `cd` dans un worktree ou dans un dépôt cloné à l'intérieur
  d'un autre est suivi.

Champs reçus de Claude Code : [doc officielle](https://code.claude.com/docs/en/statusline.md).

## Tickets Jira (facultatif)

- **Une seule clé déclarée** : la première clé du nom de branche qui correspond au `motif` réglé
  (`feature/DEMO-12-004-export` → `DEMO-12`). Les niveaux au-dessus se lisent dans Jira en remontant `parent`
  (`GET /rest/api/3/issue/<CLE>?fields=summary,issuetype,parent,status`), jusqu'à un type marqué `racine`, la racine
  déclarée du dépôt, ou le haut de la hiérarchie. Chaque niveau prend l'icône de son **type** Jira (table `[types]`).
- **Branche sans clé** (`main`…) : la racine déclarée du dépôt seule, lue dans `.claude/jira.toml` à son sommet git
  (`action = "DEMO-1"` ; fichier et clé réglables).
- **Contrôles (⚠, en rouge)** : la racine remontée n'est pas celle du dépôt ; un commit de la branche (sujet ou corps,
  commits absents de `origin/HEAD`) cite une clé hors de la chaîne. Sans `origin/HEAD`, pas de contrôle des commits.
- **Rien n'est deviné** : niveau inconnu, Jira injoignable → `?`.
- **Jira hors du chemin critique** : la barre ne lit qu'un cache. Une entrée absente ou périmée lance un
  rafraîchissement **détaché** (nouvelle session, sorties fermées : il survit à la barre, que Claude Code annule à
  chaque nouvelle mise à jour), avec un verrou par clé et une écriture atomique. Les échecs sont mis en cache aussi,
  pour une durée plus courte. Le ticket apparaît donc au passage suivant de la barre.
- **Accès** : l'entrée `machine <hôte de l'API>` de `~/.netrc` (droits `600`) ; aucun jeton dans les réglages, les
  arguments, les sorties ou le cache. Les redirections sont refusées (l'en-tête d'authentification ne part jamais vers
  un autre hôte).

| Situation                                                       | Ligne 2 (tickets)                                                      |
| --------------------------------------------------------------- | ---------------------------------------------------------------------- |
| Premier passage (cache froid)                                   | `? › 🎫 DEMO-12`                                                       |
| Chaîne lue                                                      | `🎯 DEMO-1 › 🏁 DEMO-7 › ✅ DEMO-12`                                   |
| Cache périmé                                                    | l'ancienne valeur, relue en arrière-plan                               |
| Branche sans clé                                                | `🎯 DEMO-1` (racine du dépôt ; `🎫 DEMO-1` tant qu'elle n'est pas lue) |
| Type absent de `[types]`                                        | icône neutre : `🎯 DEMO-1 › 🎫 DEMO-40`                                |
| Échec (`404`, `401`, `délai`, `réseau`, `netrc`, `redirection`) | `? › 🎫 DEMO-50 (jira : 404)`                                          |
| Racine différente de celle du dépôt                             | `🎯 DEMO-2 › 🏁 DEMO-30 ⚠ Projet du dépôt : DEMO-1`                    |
| Clé de commit hors de la chaîne                                 | `… ✅ DEMO-12 ⚠ commits : DEMO-99`                                     |
| Réglages faux                                                   | `⚠ réglages tickets : jira.motif manquant (ex. …)`                     |
| Pas de fichier de réglages, ou hors git                         | pas de ligne 2                                                         |

## Installer

Prérequis : `python3` 3.11 ou plus (bibliothèque standard seulement), `git` 2.31 ou plus. Linux, macOS ou WSL
(verrous `flock`).

```bash
mkdir -p ~/.claude/statusline
cp statusline/statusline.py statusline/tickets.py ~/.claude/statusline/
# Tickets (facultatif) : copier puis adapter les réglages
cp statusline/exemple-statusline.toml ~/.claude/statusline.toml
```

Puis dans `~/.claude/settings.json`, **fusionner** ce bloc (ne pas écraser le fichier) :

```json
"statusLine": {
  "type": "command",
  "command": "python3 -S ~/.claude/statusline/statusline.py",
  "padding": 0,
  "refreshInterval": 30
}
```

- `-S` : Python démarre sans `site` (la barre n'utilise que la bibliothèque standard), deux fois plus vite.
- `refreshInterval` : relance la barre même quand la session est inactive ; c'est aussi ce qui fait apparaître un
  ticket lu en arrière-plan. Plus court = ticket affiché plus tôt, pour un coût d'environ 0,1 s par passage.
- Accès Jira : une ligne `machine exemple.atlassian.net login <adresse> password <jeton d'API>` dans `~/.netrc`, puis
  `chmod 600 ~/.netrc`.
- Dans chaque dépôt suivi : `.claude/jira.toml` avec `action = "DEMO-1"` (la racine du dépôt).

## Réglages

`~/.claude/statusline.toml` (ou `$CLAUDE_CONFIG_DIR/statusline.toml`, ou le chemin de `CLAUDE_STATUSLINE_CONFIG`) ;
modèle commenté : [exemple-statusline.toml](exemple-statusline.toml).

| Clé                                       | Défaut                        | Rôle                                               |
| ----------------------------------------- | ----------------------------- | -------------------------------------------------- |
| `jira.site`                               | obligatoire                   | liens des clés, et adresse de l'API                |
| `jira.motif`                              | obligatoire                   | expression régulière d'une clé (branche, commits)  |
| `jira.delai`                              | `2.0`                         | secondes par appel à l'API                         |
| `racine.fichier`, `racine.cle`            | `.claude/jira.toml`, `action` | racine déclarée par chaque dépôt                   |
| `cache.dossier`                           | `~/.cache/claude-statusline`  | un sous-dossier par hôte d'API, un fichier par clé |
| `cache.duree_ticket`, `cache.duree_echec` | `600`, `120`                  | durées de vie (secondes)                           |
| `[types]`                                 | vide                          | type Jira → `libelle`, `icone`, `racine`           |
| `neutre.icone`                            | `🎫`                          | type absent de `[types]`, ou pas encore lu         |

Le `motif` est obligatoire et doit viser vos projets : un motif générique attraperait `UTF-8` ou `ISO-8601` dans les
messages de commit. Variable `CLAUDE_STATUSLINE_JIRA_API` : une autre adresse d'API que `jira.site` (tests, proxy).

## Tests

`python3 test/test_statusline.py` (lancé par la CI) : dépôts git jetables, faux Jira HTTP local, `HOME` temporaire ;
rien du poste n'est lu.
