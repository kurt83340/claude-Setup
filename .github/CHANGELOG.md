# Changelog — template claude-Setup

Format [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/) · versions [SemVer](https://semver.org/lang/fr/).
Versions du **template lui-même** — distinct du CHANGELOG d'un projet généré (qui vit dans `.claude/docs/CHANGELOG.md`).

## [Unreleased]

## [1.9.0] — 2026-12-03

Un ticket = une PR = une branche ; une branche = un worktree : la clé du ticket servi entre dans le
nom de branche (`feature/DEMO-12-004-export-csv`), et une barre de statut générique la lit pour
afficher les niveaux de ticket au-dessus. Aucune migration : `/upgrade-template` (rule
`git-workflow.md`, `.claude/CLAUDE.md`, skills `/spec`, `/feature`, `/feature-done`) ; une rule
`git-workflow.md` retouchée sur ses lignes de branches sort en conflit signalé, jamais écrasée. La
barre vit dans le dépôt du template (`statusline/`) et s'installe depuis lui ; ce dépôt, public, gagne
un garde-fou anti-fuite (CI et hook pre-push). Plugin `agent-teams` 1.2.8 :
`claude plugin update agent-teams@claude-setup`.

### Added — barre de statut générique (`statusline/`)

- `statusline/` : barre de statut générique sur 3 lignes — dépôt, branche, worktree et PR ; niveaux
  de ticket remontés depuis la clé du nom de branche (réglages par outil, cache rafraîchi à part,
  contrôles ⚠) ; jauge de contexte en tête de la 3ᵉ ligne.

### Added — garde-fou anti-fuite (dépôt du template seulement : il est public)

- `test/test_fuites.py`, en CI : règles génériques, dans le code, qui refusent dans le contenu et le
  nom des fichiers suivis (et des nouveaux fichiers non ignorés) un domaine GitHub Enterprise Cloud et
  tout site Atlassian autre que `exemple.atlassian.net`. Les motifs propres à l'utilisateur restent
  hors du dépôt : un fichier local (`CLAUDE_SETUP_FUITES`, défaut `~/.config/claude-setup/fuites.txt`)
  et, en CI, le secret `FUITES_MOTIFS` (absent : règles génériques seules). Exceptions justifiées dans
  `test/fuites-exceptions.txt` ; une exception qui ne sert plus fait échouer le test. La sortie ne
  montre jamais un motif ni une trouvaille, seulement la règle et l'endroit.
- Hook pre-push du dépôt du template (`test/hooks/pre-push`, jamais copié dans un projet) : lance le
  garde-fou avant chaque push ; installé une fois par clone, depuis le clone principal
  (`ln -sf ../../test/hooks/pre-push .git/hooks/pre-push`) ; indépendant de `pre-commit install`.

### Changed — un ticket = une PR = une branche ; une branche = un worktree

- `.claude/rules/git-workflow.md` : projet suivi dans un outil de tickets (Jira, Linear, GitHub
  Issues…) → `<type>/<CLE>-<00X>-<slug>`, où `<CLE>` est la clé, telle que l'outil l'écrit (forme
  `PROJET-123`), du ticket le plus fin servi par la branche : le ticket existe avant la branche. Sans
  outil de tickets : `<type>/<00X>-<slug>`, inchangé ; `<00X>-` pour une spec seulement ; branche d'un
  robot (synchro automatique…) : sans clé. La clé finit aussi le sujet du commit et le titre de la PR
  (`feat(api): … (DEMO-12)`). Remplace `feature/00X-nom-court`, `fix/description-courte`,
  `hotfix/description`.
- Plusieurs agents sur un même ticket : des sous-branches `<branche>--<x>` qui portent la même clé,
  chacune dans son worktree, fusionnées dans la branche du ticket (git refuse qu'une branche soit
  ouverte dans deux worktrees : « already used by worktree »).
- Une spec livrée en plusieurs PR : « 1 spec = 1 branche » et « 1 spec terminée = 1 PR » deviennent
  « `feature` : une spec (`00X`) ; livrée en plusieurs PR → une branche, un ticket et une PR par
  morceau, même `00X` » (squash : 1 commit par PR) — `git-workflow.md`, `/feature-done` (description,
  Étape 8), modèle `conception/tasks.md` (règle de découpe).
- Modèle `.claude/docs/HANDOFF.md` : `**Branche** : {{<type>/<CLE>-<00X>-<slug> | main}}` (nouveaux
  projets ; un HANDOFF existant est réécrit par `/handoff` depuis la branche courante).
- `.claude/CLAUDE.md` (« Façon de travailler ») : « Un ticket = une PR = une branche ; une branche = un
  worktree » ; toute branche de travail a son worktree `.claude/worktrees/<sujet>` (la 1.8.3 le
  réservait au cas d'une autre session active ou d'un dossier principal à garder sur `main`).
- Budget auto-chargé tenu sous 8k (template vierge 7,8k ; projet grossi, après upgrade, < 8k) :
  `git-workflow.md` donne ses types de commit sur une ligne et un seul exemple ; dans
  `.claude/CLAUDE.md`, la ligne worktree est resserrée, la ligne « Agents » renvoie à elle pour la
  commande, et « le ticket se crée avant sa branche » n'est dit qu'une fois, dans `git-workflow.md`. Un
  projet qui a retouché sa liste de types reçoit un conflit signalé.
- `/spec` (nouvelle Étape 2bis, selon `git remote`) : dépôt avec un remote (PR) → ticket, puis branche
  `feature/<CLE>-00X-<kebab>` dans son worktree `.claude/worktrees/00X-<kebab>`, puis spec, ROADMAP et
  HANDOFF écrits directement dans ce worktree (un worktree neuf part du dernier commit) ; dépôt sans
  remote (dossier de pilotage, commits directs sur `main`) → spec, ROADMAP et HANDOFF sur `main`, seul
  le code part ensuite dans une branche avec son ticket et son worktree. Le numéro `00X` regarde aussi
  les noms de branche ; réversibilité 🟠 (ticket).
- `/feature` (pipeline standard) : code sur la branche de la spec, dans son worktree. `/feature-done`
  (Étape 8) : pousse la branche courante (`git push -u origin "$(git branch --show-current)"`, au lieu
  de `feature/<spec-id>` qui n'existe plus), commit et PR titrés avec la clé, worktree retiré après la
  fusion.
- `USAGE.md` (workflow d'une feature, conventions) et `STRUCTURE.md` (naming : ligne « Branches git »).
- Tests : `test/test_skills.py` (convention de branche, plus aucun ancien motif dans `.claude/` ni
  `plugins/`) ; `test/test_upgrade.py` (`cas_branches_maison` : rule retouchée sur ses lignes de
  branches → conflit signalé, fichier gardé octet pour octet, convention déposée en `.template` ;
  retouchée ailleurs → fusion propre qui reçoit la convention).

### Changed — `agent-teams` 1.2.8

- Worktrees des teammates : `git worktree add .claude/worktrees/<x> -b <branche>--<x>`, sous-branche
  de la branche du ticket, même clé (`feature/<CLE>-<00X>-<slug>--<x>` ; sans outil de tickets : sans
  clé), fusionnée dans celle-ci (`invariants.md` § Lead, `protocole.md`, `SKILL.md` Étapes 3 et 7) ;
  remplace `feature/<00X>-<slug>--<x>`.
- Un agent dont la définition n'a pas `SendMessage` (ex. l'agent intégré `claude-code-guide`) ne peut
  pas répondre à un `shutdown_request` : le lead le ferme par `TaskStop`, avec son nom en `task_id`
  (`invariants.md` § Lead, `protocole.md` § Cycle de vie, `SKILL.md` Étape 8 et `allowed-tools`).
  Vécu le 2026-12-03.
- `test/test_agent_teams.py` : § Lead injecté dit `TaskStop` et la sous-branche à clé.

## [1.8.3] — 2026-12-02

La session aussi travaille dans un worktree du projet, sous `.claude/worktrees/<sujet>`, et y reste : la
1.8.2 le disait pour les agents seulement. Vécu sur Optimum Alternance le 02/12/2026 : un worktree de session
créé à côté du dépôt (`../<repo>--<sujet>`) ne gardait pas le `cd` de la session, et la ligne d'état restait
sur le dossier principal et sa branche `main`. Aucune migration : `/upgrade-template` (ligne « La session dans
son worktree » de `.claude/CLAUDE.md`).

### Added — la session dans son worktree

- `.claude/CLAUDE.md`, « Façon de travailler » : la session qui écrit sur une branche à elle crée son worktree
  dans `.claude/worktrees/<sujet>` et y fait un `cd` ; un `cd` hors du projet (autre dépôt, scratchpad, dossier
  mémoire) ramène la session à son dossier de lancement : sous-shell `( cd … && … )` ou `git -C` ; un autre
  dépôt piloté depuis la session se travaille par des agents nommés, chacun dans un worktree de ce dépôt.

## [1.8.2] — 2026-11-19

Les worktrees des agents vivent dans le projet, sous `.claude/worktrees/<nom>` (ignoré par git), et
plus à côté du dépôt (`../<repo>--<nom>`) : demandé par Julien le 19/11/2026 (« j'aime bien avoir mes
worktrees dans .claude/worktrees »), c'est là que l'option native `isolation` les mettait. Aucune
migration : `/upgrade-template` (`.gitignore`, ligne « Agents » de `.claude/CLAUDE.md`). Plugin
`agent-teams` 1.2.7 : `claude plugin update agent-teams@claude-setup`.

### Changed — worktrees des agents sous `.claude/worktrees/`

- `protocole.md`, `SKILL.md` (Étape 3 et clôture), `invariants.md` (§ Lead, point 3) et le message de
  refus du hook : `git worktree add .claude/worktrees/<nom>` pour créer ;
  `git worktree remove .claude/worktrees/<nom>` pour retirer.
- `.gitignore` du template : `.claude/worktrees/`.
- `test/test_agent_teams.py` : le refus du hook et § Lead donnent `.claude/worktrees/`.

## [1.8.1] — 2026-11-19

Un agent nommé lancé avec l'option `isolation` tournait en arrière-plan, sans pane tmux ni règles
d'équipe : le plugin le refuse désormais et dit la marche à suivre (worktree créé à la main, spawn sans
`isolation`). Aucune migration : `/upgrade-template` suffit (ligne « Agents » de `.claude/CLAUDE.md`).
Plugin `agent-teams` 1.2.6 : `claude plugin update agent-teams@claude-setup`.

### Fixed — agent nommé avec `isolation` : refusé, il ne serait pas un teammate (`agent-teams` 1.2.6)

Vécu le 19/11/2026 (Veille Handicap) : sept agents nommés lancés avec `isolation: "worktree"` ont
tourné en arrière-plan, sans pane tmux ni règles d'équipe ; Julien ne les voyait pas travailler.
Demandé par Julien : « dans mon setup, ça doit toujours se passer comme ça, dans le process ».

- Hook `team-invariants.py` : flag actif + `name` + `isolation` → `permissionDecision: deny`, avec la
  marche à suivre (worktree créé à la main par `git worktree add`, même spawn sans `isolation`).
- `invariants.md` (§ Lead, point 3), `protocole.md` (§ Spawn) et `.claude/CLAUDE.md` (« Agents ») le disent.
- `test/test_agent_teams.py` : le cas `isolation` attend le refus ; sans `name`, toujours rien.
- Mise à jour : `claude plugin update agent-teams@claude-setup`.

## [1.8.0] — 2026-11-10

Retours d'usage d'une session d'orchestration longue (plusieurs agents en panes tmux, tickets
suivis dans un outil externe) : la session principale délègue au maximum à des agents nommés,
visibles et fermés une fois finis, qui chargent les skills dont leur mission dépend ; un ticket
qu'on travaille passe « en cours » ; plan validé et rien ne bloque, on enchaîne sans redemander.
Plus le scan complet des secrets, qui ne scannait rien. Aucune migration : `/upgrade-template`
suffit (nouvelle section « Façon de travailler » de `.claude/CLAUDE.md`). Plugin `agent-teams`
1.2.5 : `claude plugin update agent-teams@claude-setup`.

### Changed — plan validé et rien ne bloque : on enchaîne sans redemander

Demandé par Julien (10/11/2026) : « quand il n'y a pas de bloquant, tu peux enchaîner sans me
demander ». Le plan et les scripts sont validés une fois ; un accord à chaque micro-étape ralentit
sans rien protéger.

- `.claude/CLAUDE.md` (« Façon de travailler ») : plan validé et rien ne bloque → enchaîner, rendre
  compte après coup. Arrêt sur une erreur, une décision hors plan, un écart avec ce qui a été montré,
  ou une action irréversible ou visible de l'extérieur (suppression, push, merge, publication,
  ouverture d'accès) que l'utilisateur n'a pas déjà autorisée pour ce projet.
- `/feature` : plus de gate après chaque étape. Gate à la fin de l'étape Planifier et sur un
  bloquant ; sinon l'étape suivante s'enchaîne. Anti-patterns : enchaîner malgré un bloquant, ou
  redemander à chaque étape quand rien ne bloque.

### Changed — la mission d'un agent nomme les skills qu'il charge d'abord (plugin `agent-teams` 1.2.5)

Vécu le 10/11/2026 : les agents n'appelaient pas l'outil `Skill` d'eux-mêmes. Ils lisaient
seulement les fichiers que le lead citait, donc une partie des règles de la skill (simulation
avant publication, formats).

- § Teammate injecté : règle 7, une skill citée par la mission, ou qui couvre la tâche, se charge
  avec l'outil `Skill` avant d'agir. § Lead, point 2 : la mission nomme les skills à charger.
- `protocole.md` (§ Teammate « Skills », § Lead « Spawn »), `/agent-teams:team` Étape 4,
  `.claude/CLAUDE.md` (« Façon de travailler », agents).
- `test_agent_teams` : le § Teammate injecté contient la règle ; `.claude/CLAUDE.md` la porte.

### Changed — équipe active : tout agent est nommé, donc visible (plugin `agent-teams` 1.2.4)

Demandé par Julien (10/11/2026) : il veut suivre tous les agents en split pane tmux, et que la
session principale délègue au maximum pour durer. Or le défaut du protocole laissait les besognes
courtes (scan, relevé, doc) en subagents sans nom : ils tournaient en arrière-plan, invisibles.

- `.claude/CLAUDE.md` (« Façon de travailler ») : déléguer au maximum à des agents bornés, qui rendent
  un résumé court ; agent teams actives → **toujours** un `name` au spawn ; fermé une fois fini.
- `protocole.md` (politique de délégation) : équipe active, tout agent est nommé, besognes courtes
  comprises ; le subagent sans nom est réservé aux sessions sans équipe.
- `/conception` : le mode visible (explorateurs et critique en teammates) devient le défaut dès que
  l'équipe est active.
- `doc-maintainer` : `SendMessage` ajouté à `tools:` (nommé, il devient teammate et doit pouvoir
  rapporter) ; la CI ne l'exempte plus du contrôle « Défs teammate ont SendMessage ».
- `USAGE`, `agents/README` ; `test_agent_teams` : 3 contrôles de plus.

### Changed — un ticket qu'on travaille passe « en cours », jamais de « à faire » à « terminé »

Demandé par Julien (10/11/2026) : les tickets restaient au backlog pendant le travail, puis
passaient directement à « terminé » à la clôture. L'outil de tickets ne montrait donc jamais ce qui
était en cours.

- `.claude/CLAUDE.md`, nouvelle section « Façon de travailler » : un ticket qu'on commence passe à
  l'état « en cours » de son outil (In Progress, On track…), puis à « terminé » une fois livré.
- `/spec` Étape 5 (démarrage immédiat) : le ticket de la feature passe en cours, selon les règles
  de publication du projet (simulation, accord).
- `/feature-done` Étape 1 : le ticket se clôt depuis « en cours » ; encore au backlog, il y passe
  d'abord.

### Changed — agent teams : tout teammate fini est fermé par le lead (plugin `agent-teams` 1.2.3)

Demandé par Julien (10/11/2026) : un teammate lancé à la demande de l'utilisateur était
« user-owned » ; il persistait et le lead ne le fermait jamais de sa propre initiative. Son pane
restait ouvert après le rapport, jusqu'à ce que l'utilisateur pense à le fermer.

- Une seule règle, quelle que soit l'origine du teammate : travail fini → débrief (et merge s'il
  code) → `SendMessage` `{"type": "shutdown_request"}`. Seul reste ouvert celui dont dépend une étape
  suivante annoncée, fermé dès qu'elle est faite ; un pane mort se ferme par `tmux kill-pane`.
- Distinction lead-owned / user-owned retirée (elle ne servait qu'à décider qui ferme) : § Lead
  injecté au lead (point 4), `protocole.md`, `/agent-teams:team` (Étapes 1, 7 et 8,
  anti-patterns), `USAGE`, `/conception` (mode visible).
- `test_agent_teams` : le § Lead injecté contient `shutdown_request` et plus « user-owned ».

### Changed — agent teams : rôles d'exécution avec tous les outils (plugin `agent-teams` 1.2.2)

- `worker`, `front-end`, `back-end`, `tester` : champ `tools:` retiré → héritage de **tous** les outils de la session (dont `SendMessage` et les serveurs MCP comme `n8n-mcp`). Avant, la liste fermée (`Read, Edit, Write, Bash, Grep, Glob, mcp__context7, SendMessage`) privait les teammates de `n8n-mcp` (`validate_workflow`) : contournement par `npx n8n-mcp` en local (vécu 03/11/2026, teamtailorStudi spec 004). La garde CI tolère l'absence de `tools:` (héritage complet = conforme).

### Fixed — le scan complet des secrets ne scannait rien

Relevé dans un projet généré (CerebroConformite, 2026-10-20) : `.pre-commit-config.yaml` et `USAGE`
donnaient `pre-commit run --all-files` comme scan complet. Le hook gitleaks a pour entry
`gitleaks git --pre-commit --staged` et ne reçoit pas de liste de fichiers : il ne lit que l'index.
Un secret déjà commité passait donc sans alerte (« Passed »).

- Hook manuel `gitleaks-tout` (`gitleaks git`, tout l'historique, `stages: [manual]`) :
  `pre-commit run gitleaks-tout --hook-stage manual`. Le hook de commit ne change pas.
- Commentaire de `.pre-commit-config.yaml` et `USAGE` corrigés.
- Vérifié dans un dépôt jetable avec un faux jeton GitHub commité : `--all-files` → Passed,
  `gitleaks-tout` → Failed (`github-pat`), le commit d'un secret indexé reste bloqué.

## [1.7.0] — 2026-10-09

Deux acquis d'un projet généré (node4jPOC) : `/adr amend`, pour remplacer un seul point d'un ADR
qui reste en vigueur, et `/doc-health`, qui ne compte plus une leçon décidée comme en attente.
Aucune migration : `/upgrade-template` suffit. Un projet existant garde son index des ADR (doc
projet) ; il peut y reprendre la section « Amendement partiel » du modèle.

### Added — `/adr amend` : un seul point d'un ADR remplacé, l'ancien reste en vigueur

Relevé dans un projet généré (node4jPOC, 2026-10-08) : un ADR ne changeait que sur un point (Claude
par l'API Anthropic au lieu de Vertex) et restait valable pour tout le reste. `/adr` ne connaissait
que `supersede`, qui archive toute la décision, et interdisait d'écrire dans un ADR accepté ; le
projet a inventé un amendement, sans règle commune.

- Mode `amend <NNNN>` : nouvel ADR avec `amends: NNNN` ; dans l'ancien, un bandeau daté en tête,
  seul ajout permis, et `status: accepted` inchangé ; dans l'index, « Accepted (point amendé par
  NNNN) » ; décision au CHANGELOG du projet.
- Immuabilité nuancée partout où elle est posée : modèle d'index des ADR, règle de maintenance de la
  doc (invariant 2), `CLAUDE.md`, `USAGE`, `STRUCTURE`, inventaire des skills.
- Scénario `test/benchmarks/adr/amend-partiel.md`.

### Fixed — `/doc-health` ne compte plus une leçon décidée comme en attente

Relevé dans un projet généré (node4jPOC, 2026-10-09) : l'étape 4 comptait toute ligne contenant
« 🆕 new » sous un en-tête daté. Or une leçon promue ou écartée garde « 🆕 new → … » dans son
statut (`/lecon promote`, `/lecon discard`), et une leçon peut citer le statut dans son corps : le
rapport annonçait 2 leçons en attente au lieu d'une.

- Seules comptent les lignes `**status:**` encore « 🆕 new », sans flèche de décision.
- `test_skills` rejoue la commande de l'étape 4 sur un jeu de leçons (en attente, promue, écartée,
  exemple du format, mention dans le corps) : rouge sur l'ancienne commande, verte sur la nouvelle,
  avec gawk comme avec mawk.

## [1.6.1] — 2026-10-07

Trois correctifs nés de la vérification de la 1.6.0 : tous les hooks prennent la racine du projet,
même quand la session reste dans un sous-dossier ; `test_archive` ne rougit plus à tort sous un
dossier `projects/` ; `/archive-projet` et `/doc-health` respectent `CLAUDE_CONFIG_DIR`. Plugin
`agent-teams` en 1.2.1. Aucune migration des docs d'un projet : `/upgrade-template` suffit.

### Fixed — `CLAUDE_CONFIG_DIR` respecté par `/archive-projet` et `/doc-health`

Relevé en corrigeant `test_archive` (PR n°13) : avec `CLAUDE_CONFIG_DIR` (un second compte, par
exemple), ces deux skills cherchaient la mémoire et la config sous `~/.claude`. `/archive-projet`
annonçait « rien à migrer » et sa commande finale laissait la mémoire derrière ; `context-budget.py`
sous-comptait le contexte sans le dire.

- Dossier de config = `CLAUDE_CONFIG_DIR`, sinon `~/.claude`, comme `teams.py`, `upgrade.py` et le
  hook SessionStart. `.claude.json` le suit (vérifié avec Claude Code 2.1.293 et
  `claude purge --dry-run` : celui du home est alors ignoré). Le rapport d'`/archive-projet` donne
  le chemin lu.
- `context-budget.py` : slug de la mémoire aligné sur Claude Code (tout caractère non alphanumérique
  devient `-`, `_` compris) ; il ne trouvait pas le `MEMORY.md` d'un chemin contenant `_`.
- `/doc-health`, étape 10 : la mémoire se cherche sous `$CLAUDE_CONFIG_DIR` s'il est défini.
- `test_archive` +3, `test_context_budget` +2 (portée user, jamais testée jusque-là), rouges sur
  l'ancien code ; le `CLAUDE_CONFIG_DIR` de la session qui lance les tests ne fuit plus dans le script.

### Fixed — `test_archive` : faux rouge si le chemin contient « projects »

Constaté à la vérification de la 1.6.0. L'assertion « pas de mv mémoire » cherchait le mot « projects »
dans toute la commande finale, qui contient aussi le chemin du projet : rouge à tort sous un dossier
`projects/`. Elle vise maintenant le dossier de mémoire lui-même (`<home>/.claude/projects`), et le
test tourne toujours sous un dossier temporaire en « projects », pour que la CI éprouve ce cas.

- Scénario `feature-done/relire-avant-clore` : ses `assert-contains` (« inconnue », « limite ») viennent
  de l'état de l'epic et non plus de l'entrée, pour ne réussir que si l'epic a vraiment été relu.

### Fixed — racine du projet pour tous les hooks (session restée dans un sous-dossier)

Constaté à la vérification de la 1.6.0 : la PR n°2 n'avait corrigé que `posttooluse-growth-detection`.
Les autres hooks lisaient le `cwd` du payload, qui suit les `cd` : une session restée dans `src/`
n'injectait aucun gotcha, n'écrivait ni ne ré-injectait aucun filet, et ne rappelait pas le HANDOFF.

- Racine = `CLAUDE_PROJECT_DIR`, sinon le `cwd` du payload : `pretooluse-inject-codemap.py`,
  `precompact-snapshot-handoff.py`, `sessionend-snapshot.py`, `sessionstart-inject-handoff.py`
  (fonction `racine_projet`), `stop-handoff-reminder.sh`, et `teamtask-log.py` du plugin
  `agent-teams` (1.2.1).
- `test_hooks` +8 : section « racine = CLAUDE_PROJECT_DIR », qui échoue sur l'ancien code.

## [1.6.0] — 2026-10-07

Huit PR depuis la 1.5.0, toutes nées de l'usage réel du template sur des projets générés : le filet
mémoire ne dépend plus de l'horloge, `rm` demande l'accord, l'équipe d'agents s'allume et s'éteint,
`/upgrade-template` déduit mieux le mode et le profil, `/handoff` consigne avant de réécrire,
`/feature-done` relit avant de clore, et tout le dépôt est au format Prettier. Aucune migration des
docs d'un projet : `/upgrade-template` suffit.

### Changed — tout le dépôt au format Prettier (3.9.8, configuration par défaut)

Le hook global de Julien formate chaque fichier édité par Claude Code : une simple retouche d'un
fichier pas encore au format ajoutait des centaines de lignes de mise en forme au vrai changement
(163 lignes de `USAGE.md` pour un paragraphe). Julien a préféré mettre le dépôt au format plutôt que
brider le hook.

- **Fichiers mis au format sans autre changement** : structure CommonMark identique avant et après,
  vérifiée fichier par fichier ; seul l'en-tête YAML d'`archive-projet` change de guillemets, pour la
  même valeur.
- **Deux gabarits Markdown placés dans des blocs de code** (`feature/SKILL.md`,
  `test/PROTOCOL-E2E.md`) marqués `<!-- prettier-ignore -->` : Prettier reformate le Markdown d'un
  bloc de code, et y aurait indenté une ligne de gabarit ou avalé deux lignes dans un tableau. Tout
  nouveau gabarit Markdown dans un bloc de code demande la même marque.
- **CI** : `npx --yes prettier@3.9.8 --check .`, même version que le hook.

### Changed — `/feature-done` : relire le ticket ou l'epic avant de le clore

Vécu sur node4jPOC (2026-10-07) : un epic s'est fermé en disant encore « la limite d'AuraDB Free est
inconnue », une semaine après qu'un ticket enfant l'avait trouvée.

- **Étape 1, point 5** : si le projet suit ses travaux dans un outil de tickets (Jira, Linear, GitHub
  Issues…), relire le ticket de la feature ou l'epic du jalon avant de le clore ; chaque critère reçoit
  son résultat, chaque question sa réponse, et ce qu'un enfant a trouvé remonte dans le parent.
  Anti-pattern ajouté.
- Scénario `test/benchmarks/feature-done/relire-avant-clore.md`.

### Changed — `/handoff` : consigner avant de réécrire

Vécu sur node4jPOC (2026-10-07) : le HANDOFF a été réécrit alors qu'une décision structurante (un
plafond de dépense), un accès cloud et un piège n'existaient que dans l'auto-memory et le nouveau
HANDOFF. Le skill supposait que tout avait déjà été rangé pendant la session.

- **Étape 2bis** : avant de composer, chaque décision, accès ou piège de la session reçoit sa place
  versionnée (ADR, `plan.md`, `ACCESS.md`, `/lecon` ou `code-map-gotchas.md`, `tasks.md`) ; ce qui
  n'en a pas est proposé à l'utilisateur avant la réécriture, et l'Étape 4 dit où chaque élément est
  consigné. Anti-pattern ajouté.
- Scénario `test/benchmarks/handoff/consigner-avant.md`.

### Changed — agent teams : interrupteur on/off/status, invariants au spawn (plugin `agent-teams` 1.2.0)

Demande Julien : un interrupteur plutôt qu'une activation cachée dans le 1er lancement, et plus de
rule d'équipe auto-chargée. En 1.5.0, l'activation copiait `.claude/rules/agent-teams.md` (~1,9k
tokens) dans le projet : chargée à CHAQUE session, teammates compris, équipe ou pas. Et rien ne
permettait de couper.

- **`/agent-teams:team on | off | status`** (`skills/team/scripts/teams.py`, stdlib, `--dry-run`
  montré avant tout changement) : lit le flag dans l'ordre de priorité de Claude Code
  (`settings.local.json` > `settings.json` > `~/.claude/settings.json`). `on` pose le flag
  (+ `teammateMode: "auto"` si rien ne le définit) et annonce la relance. `off` retire le flag, ou le
  met à `"0"` s'il reste à 1 ailleurs (user, export shell). D'après la doc, Claude Code relit le flag
  à chaque spawn, donc pas de relance. `--scope user` ne touche jamais un projet qui a choisi. Un
  JSON invalide n'est jamais réécrit (code 2). `status` avertit si le flag est posé en user, donc
  actif dans toutes les sessions de tous les projets.
- **Invariants au spawn, 0 token sans équipe** : la rule devient `skills/team/invariants.md`, jamais
  copiée. Le hook `team-invariants.py` (PreToolUse `Agent`) agit quand le flag est actif et que
  l'appel porte un `name` (ni fork, ni `isolation`, ni appel depuis un subagent). Il ajoute § Teammate
  à la fin du prompt de spawn (`updatedInput`), donc chaque teammate le reçoit, rôle préconfiguré ou
  ad-hoc, sans que le contexte du lead grossisse. Il injecte aussi § Lead au lead au 1er spawn de la
  session (ré-armé après compaction ou `/clear`). Vérifié dans une vraie session `claude -p`
  (2.1.287) : le hook voit le flag des settings, le subagent reçoit le texte ajouté, le lead reçoit
  l'`additionalContext`. Invariants illisibles → le lead est averti, jamais de teammate sans règles
  en silence. Limite connue : en `claude -p`, un subagent nommé reste un subagent (doc : pas de teammates
  en non interactif), mais reçoit quand même § Teammate. Le hook n'a aucun moyen de le savoir.
- **Plugin absent, flag à 1 → dit au démarrage** : le hook SessionStart du cœur (startup) le signale
  avec la source du flag et la commande d'install. Une clé `agent-teams@…` désactivée en local prime
  sur le projet. `CLAUDE_TEAMS_PLUGIN_CHECK=off` pour le taire. `.claude/CLAUDE.md` : plugin absent →
  le dire, jamais monter une équipe en silence.
- **Rule héritée** (`.claude/rules/agent-teams.md`, plugin ≤ 1.1 ou template 1.4) : `on` et `off` la
  déplacent dans `.claude/.cache/agent-teams.md.obsolete` (une rule maison au titre inattendu est
  laissée). `/upgrade-template` sur un projet équipé ne la met plus à jour : il la laisse et la
  signale. `slim-context.py` la sauvegarde au lieu de la recopier, sauf avec `--no-template-files`
  (le mode de l'upgrade, qui garde ses garde-fous sur les liens symboliques). Rôles du plugin et
  agents du cœur (`reviewer`, `explore-*`) : référence au protocole injecté.
- Tests : `test/test_agent_teams.py` (35 assertions, en CI). `test_hooks` : +6 assertions (rappel
  plugin absent) ; `run_hook` est hermétique (flag d'équipe et settings user du testeur ignorés).
  `test_upgrade` et `test_context_budget` alignés.

### Changed

- **`rm` : l'accord est demandé, au lieu d'un refus sans prévenir** (demande Julien). `settings.json`
  retire `Bash(rm -rf:*)` du `deny` et ajoute `Bash(rm:*)` à la fin de `ask` : toute commande `rm`
  demande l'accord, même en bypassPermissions, car une règle `ask` explicite y demande encore
  ([permission-modes](https://code.claude.com/docs/en/permission-modes#actions-no-mode-auto-approves)) ;
  en `claude -p` non interactif, elle est refusée. Avant, le `deny` la refusait sans prévenir et
  ne visait que les commandes qui commencent par `rm -rf` : `rm -fr` ou `rm -r -f` passaient.
  `Bash(rm:*)` couvre toute commande `rm …`, sous-commandes d'une commande composée comprises,
  mais pas `rmdir` ([permissions](https://code.claude.com/docs/en/permissions)).
  `.claude/CLAUDE.md` : avant un `rm`, annoncer le chemin, le contenu et la raison. USAGE,
  `init-from-template` et PROTOCOL-E2E (M3) alignés.

### Fixed — constats d'un projet généré (2026-10-02), tous reproduits avant correction

- **Commandes rsync documentées** (`.github/README.md`, USAGE, `/adopt-template`) : un `--exclude`
  sans « / » initial vaut à tous les niveaux (man rsync). Avec `--exclude='README.md'`, la copie
  brownfield écartait en silence **11 README imbriqués**, dont `.claude/skills/README.md` (l'inventaire
  que la CI vérifie) et `.claude/agents/README.md`. Tous les motifs sont maintenant ancrés
  (`/README.md`, `/.env.example`, `/test/`, `/plugins/`…), y compris dans `phase0-harness.py`.
  `/.git` perd son « / » final : dans un worktree, `.git` est un fichier, que `/.git/` (dossiers
  seulement) laissait passer, et le projet se retrouvait rattaché au dépôt du template.
  Nouveau test `test/test_rsync_docs.py` (en CI) : il extrait chaque commande rsync de la doc, vérifie
  que ses motifs sont ancrés et la joue pour de vrai (README imbriqués copiés, dossiers de maintenance
  laissés dehors, README et `.env.example` du projet intacts). Il échoue sur l'ancienne doc.
- **`/upgrade-template` : mode déduit brownfield à tort.** Sans lock, n'importe quelle ligne de liste
  qui citait `` `/init-from-template` `` faisait passer en brownfield, par exemple « ⚠️
  `/init-from-template` a été retiré… », écrite par l'utilisateur dans USAGE.md. Résultat : 3
  conflits parasites. Seule compte désormais une ligne **identique** à une ligne d'inventaire livrée
  par le template (versions base et cible ; espaces et colonnes de tableau normalisés). Le rapport
  marque `mode … (déduit)` et cite l'indice retenu.
- **`/upgrade-template` : profil web-app deviné d'après un `package.json`.** Avant 1.5.0, les inits
  python-app et web-app sont identiques : rien ne dit lequel a été choisi. Appliquer web-app ajoutait
  `code-style-web.md` et `testing-web.md` (chargés sur `**/*.ts`) et retirait les rules Python. Ce cas
  est maintenant **refusé** hors dry-run sans `--profile` (code 2, rien d'écrit) ; en dry-run, il
  s'affiche avec un avertissement. Le défaut python-app reste, car il garde les rules d'origine.
- **Gotchas : les plus spécifiques d'abord, coupe sur une entrée entière.** Le hook
  `pretooluse-inject-codemap.py` gardait l'ordre du fichier, puis coupait à 2 500 caractères. Vécu : 53
  Globaux en tête, donc aucun gotcha propre au fichier n'arrivait. Et `src/adapter/` passait avant
  `src/adapter/ocr/` : sur 8 gotchas OCR, 1 seul arrivait entier. Nouvel ordre : chemin exact ou nom
  du fichier, puis le dossier le plus profond, puis les parents, les Globaux en dernier. La coupe tombe
  entre deux entrées, avec « N gotcha(s) non injecté(s) → code-map-gotchas.md ». Une entrée seule plus
  longue que le budget est tronquée (`[…]`) plutôt que perdue.
- **Migration 1.4.0 : 53 gotchas sans chemin rangés sous « Globaux ».** `slim-context.py` les mettait
  tous sous ce titre, alors que le gabarit dit « max 5 ». Au-delà de 5, ils vont maintenant sous
  « À classer » (jamais injectés, rien n'est perdu), avec le remède en tête de section, et le log le
  signale (`⚠️ 3.`). `/upgrade-template` reprend ces lignes ⚠️ dans le rapport de migration.
- **`--ack-conflicts` refusé sur un arbre non commité**, alors que le skill fait acquitter (Étape 4)
  avant le commit (Étape 5). L'acquittement d'un projet déjà à la version cible ne réécrit que le
  lock : il passe maintenant sans `--allow-dirty`. Une vraie mise à jour avec `--ack-conflicts` exige
  toujours un arbre propre.
- Tests : `test_hooks` +6 (ordre, coupe, troncature ; ils échouent sur l'ancien hook), `test_upgrade`
  +6 (mention vs ligne livrée, refus du profil deviné, acquittement sur arbre sale), et
  `test_context_budget` +4 (« À classer », log, hook).

### Fixed

- Skills `/adr` et `/doc-health` : Claude Code remplace `$0`, `$1`… d'un SKILL.md par les arguments de
  l'invocation, blocs de code compris ([skills](https://code.claude.com/docs/en/skills)). Appelés avec
  des arguments, leurs `awk '{print $2}'` lisaient un faux statut : `/doc-health + … necessaire ?`
  exécutait `awk '{print necessaire}'`. Lecture par `sed`, qui capture le premier mot après `status:`
  ou `scope:`, commentaire compris. `test_skills` refuse désormais tout `$chiffre` non échappé dans un
  SKILL.md.
- Hook `posttooluse-growth-detection` : la racine du projet vient de `CLAUDE_PROJECT_DIR`, plus du
  `cwd` de l'outil, qui suit les `cd` des commandes (un `.claude/` vide apparaissait dans le
  sous-dossier courant). Un fichier hors du projet (scratchpad, `/tmp`) n'est plus signalé ; il
  l'était sous son seul nom. Le dossier n'est créé qu'au moment d'écrire une alerte. Trois tests de
  régression dans `test/test_hooks.py`, qui échouent sur l'ancien hook.
- Hook `sessionend-snapshot` (filet mémoire) : `sim-growth` échouait au hasard à code égal (71/1,
  68/4… : un filet écrit à tort). L'horloge murale de WSL2 recule de ~2,9 s toutes les ~30 s
  (`journald` : « Time jumped backwards ») ; un `/handoff` écrit juste après un recul paraissait
  antérieur au début de session, donc ignoré (12 échecs relevés sur 12). Le marqueur de début relève
  la signature de `HANDOFF.md` (mtime_ns, taille) : « mis à jour pendant la session » = signature
  changée, sans comparer deux horloges. En vrai, il fallait un recul plus long que l'écart démarrage
  → `/handoff` ; une session simulée (~0,6 s) y tombait à chaque recul. Autre défaut trouvé en
  chemin : `work_after` lisait `git status` rogné, « ␣M app.py » en 1re ligne donnait le chemin
  « pp.py », et un travail fait seul après `/handoff` passait inaperçu (test H rouge ~1 fois sur 5).
  Deux tests de régression (K, L) dans `test/test_hooks.py`, qui échouent sur l'ancien hook ; H, I, J
  posent l'ordre des mtimes au lieu d'un `sleep` ; `sim-growth` date le HANDOFF simulé après le
  travail déjà fait, comme un vrai `/handoff`.

## [1.5.0] — 2026-09-23

Revue complète du template (rapport du 2026-09-23) : tout ce qui était vérifiable a été reproduit —
sur des projets générés, sur les 17 versions taguées et en sessions `claude -p` réelles — avant d'être
corrigé. Sur un projet qui a déjà vécu, rien n'était mis à jour : v1.5.0 apporte la mise à jour.

### Added — `/upgrade-template` : les projets générés suivent le template

Jusqu'ici un projet était une copie figée (37 versions en 3 mois ; aucun correctif ne descendait ;
`slim-context.py` avait dû être écrit pour migrer les projets < 1.4 à la main).

- **Moteur `upgrade.py`** (toujours lancé depuis le template le plus récent) : rejoue l'init de la
  version du projet (base) et de la cible — `git archive <tag>` → `render.py` + `cleanup-for-type.py`
  **de cette version**, même profil, variables redéduites des fichiers rendus (jamais stockées : PII) —
  puis fichier de méthode par fichier : projet = base → cible · template inchangé → projet gardé ·
  les deux ont bougé → `git merge-file` (fusion JSON 3 voies pour `settings.json` : règles, hooks
  clés (événement, matcher, commande), clés imbriquées) ; **conflit → fichier du projet gardé**, cible
  - merge annoté dans `.claude/.cache/upgrade-<v>/` + `REPORT.md`. `.claude/docs/` n'est jamais
    fusionné : migrations versionnées idempotentes (< 1.4.0 → `slim-context.py` ; 1.5.0 → note
    multi-agent du gabarit HANDOFF). Arbre git sale refusé, `--dry-run`, `--json`, équipe d'agents
    active préservée.
- **Skill `/upgrade-template`** (manuel) : clone, dry-run montré, validation, application, conflits
  résolus avec l'utilisateur, vérifications, commit. Projets < 1.5 : one-liner dans le README.
- **`.claude/template-lock.json`** écrit à l'init (version, profil, mode, source).
- **Tags rétroactifs** v0.16.0 → v1.4.1 + job CI `tag` : chaque version publiée a sa base de merge.
- `test_upgrade.py` (47 checks) : les 17 versions taguées, non modifiées → **octet pour octet une
  init fraîche** de 1.5.0, code 0, idempotent ; personnalisations gardées ; conflits gardés ;
  projet v1.3.3 « grossi » → journal et gotchas migrés sans perte, budget 31k → 7k tokens.

### Fixed — hooks (vérifié en sessions réelles : `test/live-hooks-check.py`)

- **Filet mémoire : fausse alerte à CHAQUE démarrage.** `SessionEnd` passe toujours après `/handoff`
  → le snapshot était toujours « plus frais » que HANDOFF → « session fermée sans /handoff » injecté
  à chaque session. Désormais le filet n'est écrit que si la session s'est fermée **sans /handoff ET
  en laissant une trace git** (marqueur de début posé par `SessionStart` startup|resume|clear —
  horodatage + empreinte git ; repli : 1re date du transcript). Mesuré avec claude 2.1.280 :
  **v1.4.1 6/10 → v1.5.0 10/10**.
- **Snapshots : les « derniers messages user » étaient vides ou du bruit** (44 entrées `user` sur 45
  sont des `tool_result` ; en fin de session : `caveat / /exit / Goodbye!`). Seuls les messages
  humains sont gardés.
- **Rappel `/handoff` (Stop) une fois par session** — il suivait chaque réponse de Claude.
- **Hook code-map : gotchas ciblés seulement.** Le couplage (déjà en contexte via `code-map.md`
  @-importé, relu après compaction) n'est plus réinjecté ; plus de liste fixe `src/tests/lib/app`
  (ratait `packages/`, `backend/`…) ; gate sur chemin relatif. Doc : l'`additionalContext` d'un
  PreToolUse arrive avec le résultat de l'outil — rattrapage immédiat, pas blocage.
- Purge au démarrage du cache par-session (> 7 jours) ; matchers `Edit|Write` (`MultiEdit` = legacy).

### Fixed — secrets, dérives, contradictions

- **`.gitignore` n'ignorait que `.env` et `.env.local`** : `.env.production/.staging/.development/.test`
  pouvaient partir au commit (`git add .` dans `/feature-done`, `-A` dans `/archive-projet`) → `.env*`
  (hors `.env.example/.sample/.template`) + `secrets.*` ; `git add` sur chemins explicites.
- **gitleaks cité par la rule git-workflow mais absent** → `.pre-commit-config.yaml` (gitleaks
  v8.30.1), activation proposée à l'init.
- `settings.json` : deny secrets à **toute profondeur** avec exceptions `!.env.example` (avant :
  racine seulement) ; `git branch -d/-D` et `git tag -d` demandent confirmation ; allows redondants
  (lecture native) et `autoMemoryEnabled` (défaut) retirés.
- **Gotchas → `code-map-gotchas.md` partout** : `/debug`, `/feature-done` et le protocole d'équipe
  écrivaient encore dans `code-map.md` (auto-chargé) — le bloat corrigé en v1.4.
- **`doc-maintainer` ne fait plus le HANDOFF** (subagent : ni conversation, ni validation possible).
- Rules `code-style`/`testing` : plus d'`AcmeSyncError`/`SapApiError`/`sap_client`, plus de
  « make lint déjà dans pre-commit » inexistant ; **nouvelles rules web** (TS/JS) — le profil
  `web-app` n'avait aucune convention.
- Profil **`other`** (proposé par `/init`, refusé par le script) ; `chmod +x` inutile retiré ;
  liens cassés ; note « 1 HANDOFF par worker » (contredisait la rule d'équipe) ; `/handoff` sans
  branche `main` ; `slim-context` migre toutes les sections Gotchas empilées.

### Changed — budget de contexte au démarrage −41 %

Mesuré par `context-budget.py` sur le template vierge : **11 057 → 6 531 tokens** auto-chargés
(seuil CI 12k → 8k) ; rule `template-maintenance` (chargée à chaque lecture de doc, donc presque
chaque session) : **15 925 → 2 202**.

- `.claude/CLAUDE.md` 7,9 Ko → 2,5 Ko : il ré-inventoriait les skills que Claude Code liste déjà ;
  inventaire canonique (compte CI) → `.claude/skills/README.md`.
- `rules/template-maintenance.md` : 404 → ~70 lignes d'invariants ; formats dans les skills,
  conventions dans `STRUCTURE.md`.
- Listing des skills mesuré comme Claude Code le charge (nom + description, hors
  `disable-model-invocation`) : ~2,2k ; 4 descriptions resserrées ; `/adopt-template` manuel.

### Changed — agent teams réellement opt-in

Le flag `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` n'est pas « inerte sans le plugin » (doc : une équipe
est montée à chaque session, Claude peut proposer des teammates) et la rule d'équipe pesait ~1,8k
tokens sur chaque session de chaque projet. La rule vit dans le plugin ; le 1er `/agent-teams:team`
**active** l'équipe (rule copiée, flag + `teammateMode: "auto"`, relance). Rôles du plugin : « Cadre
de travail » autonome (en mode panes, le corps d'agent **remplace** le system prompt par défaut).
Plugin `agent-teams` 1.1.0.

### Fixed — revue adverse et simulation (avant publication)

Une relecture adverse à contexte frais (15 constats, tous reproduits) et la simulation de croissance
ont trouvé, puis fait corriger avant publication :

- **upgrade** : hooks sans `command` (`prompt`, `agent`, `http`, `mcp_tool`) ou à `if` différents
  qui s'écrasaient à la fusion (un garde `git push` disparaissait) → identité = handler complet ;
  écritures à travers un lien symbolique (dossier partagé réécrit hors du dépôt) → refusées ;
  faux conflits (titre du CLAUDE.md retouché, fichiers propres au projet, skills bootstrap retirés
  après adoption) ; retraits volontaires réintroduits à chaque upgrade d'un projet adopté ;
  conflits oubliés → mémorisés dans le lock jusqu'à `--ack-conflicts` ; gotchas transversaux
  migrés là où le hook ne les lisait plus ; toute erreur → code 2.
- **hooks** : source `fork` (/fork, /branch) qui ramenait la fausse alerte ; travail fait APRÈS un
  /handoff de mi-session ; filet d'une session parallèle supprimé ; projets hors git ; résumé de
  compaction et messages de teammates pris pour des messages humains ; entrée d'exemple du gabarit
  (`{{…}}`) injectée à chaque fichier ; workflows n8n `.json` jamais ciblés ; marqueurs `$TMPDIR`
  jamais purgés.
- **réglages** : `secrets.*` qui masquait `src/lib/secrets.ts` ; `git branch -df` qui contournait
  la confirmation de suppression.
- **migration 1.4.0** : prose de « Quand mettre à jour » perdue ; gotchas v1.4.x restés
  auto-chargés. Cible HANDOFF « < 30 lignes » intenable (le format strict en fait 39) → ≤ 40.

### Tests

`test_hooks` 62 → 99 (séquences réelles startup → travail → SessionEnd → startup, fork, sessions
parallèles, fixture de transcript réaliste, purge) · `test_cleanup` 80 → 86 · `test_skills` 148 → 166 ·
`test_context_budget` 33 → 38 · **`test_upgrade`** (nouveau, 66 : les 17 versions taguées, personnalisations,
conflits, adoption, liens symboliques, hooks exotiques) · **`sim-growth`** (nouveau : 60 sessions ×
v1.3.3 vs 1.5.0 + upgrade à mi-vie + 6 profils, 72/72 ; `--quick` en CI) · **`live-hooks-check`**
(nouveau, manuel : vraies sessions `claude -p`, 10/10) · harnais Phase 0 × 6 profils.

Mesuré par `sim-growth` (60 sessions, même croissance seedée, python-app) : budget au démarrage
**29,3k → 38,5k tokens (v1.3.3) contre 6,4k → 6,6k (1.5.0)** ; fausses alertes du filet 50 → 0 ;
snapshots sans message humain 62/62 → 0/12 ; HANDOFF final 373 → 37 lignes ; injections PreToolUse
6,6k → 0,6k caractères par session.

## [1.4.1] — 2026-09-16

### Fixed — le HANDOFF ne peut plus redevenir un journal empilé

Vécu 2026-09-16 sur un projet hors template : `CLAUDE.md` importait 13 docs (780 Ko ≈ 200k tokens),
HANDOFF de **175 Ko** (55 sections datées « préservées » session après session), reprise de session →
`prompt is too long` (1 004 513 > 1 000 000), session bloquée, plafond de dépenses consommé. Claude Code
affiche bien la notice native « Large <fichier> will impact performance (N chars > seuil) » au
démarrage, mais rien n'en découle. Vérifié sur le template v1.4.0 : `CHANGELOG`/`lecons`/`ROADMAP`
sont des liens (jamais importés), 2 `@` seulement ; restait la **règle `/handoff` « préserver les
sections custom »**, exactement le mécanisme d'empilement.

- **`/handoff` Étape 2** : HANDOFF **réécrit** au format strict, jamais appendé ; sections hors format
  conservées seulement si non datées ET fichier < 30 lignes, sinon **déplacées** dans
  `HANDOFF-journal.md` sous `## Archive <date>` (jamais supprimées, dit dans le diff).
- **Hook Stop — garde-fou taille** : HANDOFF > 12 000 octets (~6k tokens) → `systemMessage` avec
  Ko/lignes et le remède, même si le fichier est frais, **une fois par session**
  (`CLAUDE_HANDOFF_MAX_BYTES`, 0 = off).
- **Hook SessionStart(startup) — filet budget** : si `context-budget.py` est présent et que la surface
  auto-chargée dépasse 25k tokens, injecte les 3 coupables + remède (Claude le signale en 1 ligne et
  propose `/doc-health` / `slim-context.py`, sans rien modifier). `CLAUDE_CONTEXT_BUDGET_MAX` (0 = off).
  Silencieux sur `script-jetable` (pas de doc-health).
- Tests : +7 assertions `test_hooks.py` (taille 1×/session, désactivation, budget dépassé/sous seuil/off).

## [1.4.0] — 2026-09-08

### Changed — budget de contexte (« le template lit trop au démarrage »)

Mesuré via `claude -p --output-format json` (usage du 1er tour, Claude Code 2.1.263) : dossier vide
28,7k tokens · template vierge 59,0k · **projet généré d'un mois : 144,0k** (14 % d'un contexte 1M
avant le premier prompt), dont **86,3k pour les 3 `@-imports`** HANDOFF/ROADMAP/code-map (journal
append-only 12,8k est., gotchas 7,2k, « Quand mettre à jour » 4,7k, ROADMAP Phase 1 6,1k) et
**12,1k pour `@rules/template-maintenance.md`** importé depuis `.claude/CLAUDE.md` alors que son
`paths:` le rend déjà conditionnel (vérifié : sans `@`, une rule scopée n'est PAS chargée au
démarrage). Le hook PreToolUse réinjectait en plus ~2,2k tokens à **chaque** Edit/Write, et ces
injections restent dans le transcript pour toute la session (vérifié via `--resume`).
Après migration `slim-context.py` sur le même projet : **59,8k** (−58 %). L'estimation `chars/4` du template sous-évaluait
d'un facteur 2 sur du markdown français → **calibrée à `chars/2`**.

- **`.claude/CLAUDE.md` n'importe plus `@rules/template-maintenance.md`** (lien simple) — la rule
  garde son `paths: .claude/docs/**` et se charge quand on touche la doc. −12k sur tous les projets.
- **HANDOFF : le Journal append-only sort dans `.claude/docs/HANDOFF-journal.md`** (non importé,
  créé par `/handoff` Étape 3bis, migration des entrées existantes sans perte). HANDOFF revient à
  sa règle « < 30 lignes ».
- **code-map scindée** : `code-map.md` (vue macro + couplage + intention, auto-chargée, < 3k tokens)
  / **`code-map-gotchas.md`** (non auto-chargé). Chaque gotcha cite en backticks le chemin/fichier/
  dossier qu'il concerne — c'est la clé de ciblage du hook.
- **Hook `pretooluse-inject-codemap.py` sous budget** : couplage + intention **une fois par
  session** (marker `.claude/.cache/codemap-injected-<session>.json`, effacé par le hook SessionStart
  post-compaction → ré-armé là où le rappel compte) ; gotchas **uniquement ceux qui ciblent le
  fichier édité** (+ § Globaux), une fois par (session, fichier). Fallback sur § Gotchas de
  `code-map.md` pour un projet < 1.4. Tests réécrits (13 assertions).
- **ROADMAP n'est plus importée** (lien simple dans « Lus à la demande ») : dashboard lu
  explicitement par les 11 skills qui en ont besoin. Invariant CI « 3 `@-imports` » → **2**
  (racine + EXAMPLES/acme), `verify-e2e` 1-2, `adopt-template` max 2.
- **Rule `agent-teams.md` réduite aux invariants** (§ Teammate 6 règles, § Lead 5 invariants, ~2,5k
  chars au lieu de 9,5k — auto-chargée partout, teammates compris). Le protocole complet déménage
  dans le plugin : `plugins/agent-teams/skills/team/protocole.md`, lu par `/agent-teams:team`
  (Étape 0). Références mises à jour (plugin README/SKILL/rôles, agents/README, template-maintenance).

### Added

- **`context-budget.py`** (`.claude/skills/doc-health/scripts/`, stdlib) : chiffre la surface
  auto-chargée (index + `@-imports` récursifs ≤ 4 niveaux hors fences/spans + rules non scopées ;
  user et auto-memory à part), flague une rule scopée ré-importée en `@` et les fichiers > 4k tokens
  avec leur remède, `--max` → exit 1. `/doc-health` **Étape 0** (seuil 25k), `/handoff` Étape 5,
  **CI : template vierge < 12k**.
- **`slim-context.py`** (`init-from-template/scripts/`, à lancer depuis le checkout du template
  avec `--root <projet>`) : migration **idempotente** d'un projet < v1.4 — de-`@` des rules scopées,
  journal et gotchas déplacés sans perte, ROADMAP en lien, fichiers v1.4 copiés (hook, rule courte,
  context-budget) avec sauvegarde de l'ancienne rule. `--dry-run` d'abord.
- `test/test_context_budget.py` (32 assertions, en CI) ; placeholder `.claude/docs/code-map-gotchas.md` ;
  `_ON_DEMAND_LINKS` + `HANDOFF-journal.md` (le pointeur survit au cleanup) ; `script-jetable` retire
  aussi `code-map-gotchas.md` ; USAGE § troubleshooting « contexte à 15-20 % au premier prompt » ;
  STRUCTURE : exemple de CLAUDE.md remis en just-in-time (il montrait 12 `@`).

### Migration d'un projet existant

```bash
python3 <template>/.claude/skills/init-from-template/scripts/slim-context.py --root <projet> --dry-run
python3 <template>/.claude/skills/init-from-template/scripts/slim-context.py --root <projet>
python3 .claude/skills/doc-health/scripts/context-budget.py   # dans le projet
```

Hors template (socle ~29k) : `~/.claude/CLAUDE.md` et le hook SessionStart du plugin n8n
(~4k, injecté sur tout projet) pèsent aussi — visibles dans le rapport, hors périmètre ici.

## [1.3.3] — 2026-09-08

### Fixed

- **`cleanup-for-type.py` : les purges post-cleanup respectent le contexte CODE markdown**
  (bug vécu sur un projet généré 2026-09-08, reproduit sur les 5 profils) — dans
  `.claude/rules/template-maintenance.md`, 3 blocs légitimes étaient perdus à chaque init :
  `` `![](path)` `` (syntaxe citée en code inline → « lien mort »), `[path/to/spec](path)`
  du pattern HANDOFF fencé (idem) et `## Contexte / ## Options considérées / ## Décision` du
  pattern ADR fencé (repliés comme « sections vides »). Nouveau masque `_fenced()` (blocs
  ``` / ~~~) + `_in_code_span()` partagés par `prune_dead_nav_links`, `_drop_empty_sections`,
  `_drop_section` et `prune_dead_inventory` : **un bloc fencé est un exemple, jamais de la
  navigation, de la structure ni de l'inventaire — aucune purge n'y touche** (y compris une
  réf `` `/skill` `` mort citée dans un exemple). Garde-fou 7 + 4 assertions dans
  `test/test_cleanup.py` (rouges sur l'ancien script).

## [1.3.2] — 2026-09-02

### Changed

- **Hook growth-detection : guard élargi à tout `.claude/`** (au lieu de `.claude/docs/` +
  `.growth-suggestions.md`) — pattern battle-testé sur un projet généré (fix indépendant
  2026-06-10, après 3 purges de faux positifs) : les rules/skills/hooks parlent légitimement
  de « credentials »/« deploy »/« prod » sans être du code projet. Test de régression ajouté.
- **Hook stop-handoff-reminder : silencieux sur un projet archivé** (marqueur
  `.claude/archived` de `/archive-projet` présent) — un projet en lecture seule n'a pas à
  rappeler `/handoff`. Test ajouté.
- **PROTOCOL-E2E § Phase B : ordre des benchmarks** — jouer `archive-projet/*` en DERNIER
  (s'il va jusqu'au move réel, le jetable change de chemin), ou s'arrêter au `--dry-run`.

## [1.3.1] — 2026-09-02

### Changed

- **`Read(./.claude/docs/ACCESS.md)` retiré du `deny` de `settings.json`** (demande Julien) :
  ACCESS.md documente **où** vivent les accès (nom de variable, fichier, URL de console), pas
  les valeurs — le deny empêchait Claude de s'en servir pour ce à quoi il sert (retrouver un
  accès, enrichir via growth-detection). Les vraies protections restent : `.env*` / `secrets.*`
  en deny, et la règle « jamais de valeur en clair dans ACCESS.md » (USAGE § permissions).

## [1.3.0] — 2026-08-31

### Added

- **Skill `/archive-projet`** (16ᵉ skill cœur) — fin de vie d'un projet, sans angle mort :
  bilan de fermeture (HANDOFF final, ROADMAP gelée à l'état réel, entrée CHANGELOG, leçon
  post-mortem optionnelle), marquage archivé visible par toute session future (bannière en
  tête du CLAUDE.md racine entre marqueurs HTML + marqueur machine-lisible `.claude/archived`
  avec chemins aller/retour), scan des références au chemin absolu (repo + crontab +
  `~/.claude.json`, rapport seul), migration de l'auto-memory (`~/.claude/projects/<slug>`),
  et **commande finale remise à l'utilisateur** (`mkdir` + `mv` projet + `mv` mémoire) à
  lancer après fermeture de la session — le script ne déplace jamais le dossier dans lequel
  la session tourne. Pré-flights bloquants : déjà archivé, worktrees actifs, destination
  occupée. Sous-modes `restore` (dé-archivage symétrique) et `status`. Slash-only
  (`disable-model-invocation: true`). Destination **choisie par l'utilisateur au moment de
  l'archivage** (AskUserQuestion — défaut proposé `<parent>/_archives/<projet>`, tout autre
  dossier via `--dest`).
  Mécanique déterministe dans `scripts/archive-projet.py` (stdlib, `--dry-run` partout),
  couverte par la nouvelle suite `test/test_archive.py` (34 checks, branchée en CI) + un
  scénario benchmark Phase B. Survit à tous les profils de cleanup (aucun type ne le retire).

### Fixed

- **Hook growth-detection : boucle auto-référentielle au tri des suggestions** (vécu
  2026-09-02 sur un projet généré, fixé là-bas en `43ce101` puis backporté ici) : en triant
  `.claude/.growth-suggestions.md`, le hook PostToolUse scannait le tri lui-même, retrouvait
  « credentials »/« prod » dans les lignes barrées et **regénérait des suggestions dans le
  fichier en cours de nettoyage**. Le hook s'ignore désormais lui-même
  (`file_path.endswith(".growth-suggestions.md")` → skip) + test de régression dans
  `test_hooks.py`. Projets déjà générés : reporter la ligne à la main (1 ligne).

## [1.2.4] — 2026-08-31

### Changed

- **Plugin n8n : check-first au lieu d'une install proposée systématiquement.** L'étape « plugin
  stack » de `/init-from-template`, le pipeline `n8n` et la doc proposaient à chaque projet
  `/plugin marketplace add czlonkowski/n8n-skills` + install `--scope project` — soit un re-clone
  du repo à chaque init, alors que le plugin est généralement déjà installé en **user-scope**
  (une install couvre tous les projets). Nouvelle doctrine partout : **vérifier d'abord**
  (`claude plugin list`) → déjà en scope `user` = confirmation en UNE ligne, rien à cloner ;
  absent = proposer l'install **`--scope user`** (une fois pour toutes). Touchés : SKILL
  `/init-from-template`, `cleanup-for-type.py` (message keep_reason), `.claude/CLAUDE.md`,
  `USAGE.md`, `skills/README.md`, `rules/template-maintenance.md`, pipeline `n8n`,
  quick-start `.github/README.md`, exemple ACME. `db-migration` reste par projet
  (marketplace `claude-setup`).

## [1.2.3] — 2026-08-04

### Fixed

- **Hooks cassés si le chemin du projet contient un espace** (trouvé à l'init d'un projet réel) :
  les commandes de hooks ne quotaient pas `${CLAUDE_PROJECT_DIR}` (7 occurrences dans le
  `settings.json` shippé) ni `${CLAUDE_PLUGIN_ROOT}` (3 occurrences dans le `hooks.json` du
  plugin `agent-teams`) → le shell coupait le chemin au premier espace et aucun hook ne se
  déclenchait. Variables désormais quotées (`\"${CLAUDE_PROJECT_DIR}\"`) + note quoting dans
  USAGE.md § troubleshooting hooks. Projets déjà générés : ajouter les quotes dans
  `.claude/settings.json` à la main.

## [1.2.2] — 2026-08-03

### Added

- **Agent teams — garde-fous anti-« teammate figé au spawn »** (vécu sur projet généré) : un
  `cd` Bash du lead **persiste** et est **hérité** par les teammates → spawnés depuis un
  sous-dossier, ils démarrent leur session là-bas et se figent EN SILENCE sur le dialogue
  « Allow external CLAUDE.md file imports? » (approbation keyée par chemin dans
  `~/.claude.json` : celle de la racine ne couvre pas le sous-dossier) — indistinguables
  d'agents morts (pas d'erreur, pas d'idle ping, SendMessage non lus → respawns en double).
  Encodé dans `rules/agent-teams.md` § Lead : sous-section **Spawn** (toujours depuis la
  racine, `cd "$(git rev-parse --show-toplevel)"`) + § Suivi (**teammate silencieux ≠ mort** :
  `tmux capture-pane -p -t <pane>` avant respawn ; déblocage `tmux -L <socket> send-keys -t
<pane> Enter`, socket via `ls /tmp/tmux-$UID/`). Relayé dans `/agent-teams:team` (Étapes 4-5
  - anti-patterns) et `/init-from-template` Étape 0 (l'approbation d'imports est
    machine-locale, non shippable).

## [1.2.1] — 2026-07-13

### Fixed

- **Règles `Write(path)` mortes dans le `settings.json` shippé** : depuis Claude Code ~2.1.x,
  seules les règles `Edit(path)` sont matchées par les checks de permission fichier (et elles
  couvrent TOUS les outils d'édition — Write, Edit, NotebookEdit) → chaque session d'un projet
  généré affichait des warnings de dépréciation. Les 3 règles `Write(./.claude/docs/**)`,
  `Write(./src/**)`, `Write(./tests/**)` étaient de plus **redondantes** (le `Edit(./**)`
  global les couvrait déjà) → supprimées. Projets déjà générés : retirer les lignes `Write(`
  de `.claude/settings.json` (une commande, voir ci-dessous).

## [1.2.0] — 2026-07-13

### Changed

- **P2 — `specs/` promu au rang de bucket frère** : `.claude/docs/conception/specs/` →
  `.claude/docs/specs/` (specs à 4 niveaux au lieu de 5). **`conception/` reste intact**
  (les 5 md du « PRD from scratch » + diagrams/) — seul le bac à features remonte. Le
  pattern mirror macro↔micro est inchangé (il est conceptuel). 27 fichiers ré-alignés
  (skills, templates ROADMAP/HANDOFF, rules, STRUCTURE arbre redessiné, EXAMPLES/acme
  déplacé, verify-e2e, harnais, benchmarks) ; `script-jetable` strippe le nouveau chemin.

### Added

- **P5 — mode macro express** (`/conception macro`) : par défaut si le MVP tient en ≤ 3 specs —
  PRD 1 page (≤ 5 features, Scope OUT obligatoire), ARCHITECTURE ~10 lignes + ASCII, tasks =
  table de découpage seule. Le design profond part dans le micro de la feature 1 : on ne
  conçoit plus deux fois avant la première ligne de code.
- **P6 — règle « spec 001 = tranche verticale »** (encodée dans `/conception` macro + le
  template `conception/tasks.md` § 1.1) : la première spec traverse le système de bout en
  bout, même moche — dé-risque l'archi tôt ; le transverse devient sa propre spec.

### Rejected

- **P4 — index `README.md` à la racine de `docs/`** : testé avec/sans sur jetable — 8 READMEs
  de bucket existent déjà + CLAUDE.md (nav, auto-chargé) + rule template-maintenance (matrice,
  auto-chargée en écrivant dans docs/). 0 % d'info nouvelle = 3ᵉ copie à drift garanti.

## [1.1.0] — 2026-07-13

Revue d'arbo « yeux frais » sur 3 jetables : la racine d'un projet généré passe de 8 entrées
(dont **1 631 lignes de doc de MÉTHODE** — les 2 plus gros fichiers que voyait le client)
à **5 entrées** : seuls `CLAUDE.md` et `README.md` restent visibles.

### Changed

- **P1 — `USAGE.md` + `STRUCTURE.md` déplacés à la racine → `.claude/`** : la règle du
  template (« info projet → racine ; info template/outillage → `.claude/` ») s'applique
  enfin à sa propre doc. Liens internes ré-ancrés (`](.claude/…` → `](…`, `EXAMPLES` →
  `../EXAMPLES`), toutes les réfs alignées (README, `.claude/CLAUDE.md`, rules, CI,
  cleanup NAV, harnais, test_cleanup). **`script-jetable` les STRIPPE entièrement**
  (1 600 lignes de méthode pour un 1-shot = overkill assumé du profil -80 %).

### Fixed

- **P3 — `vars.json` d'init (PII : emails, noms)** : le harnais l'écrivait dans le projet
  et l'y laissait → écrit HORS projet (comme le skill) + **filet dans `cleanup-for-type`**
  (supprime un `vars.json` racine oublié s'il contient nos clés CORE, greenfield only).
  `test_cleanup` : 73 → 76 checks (strip USAGE/STRUCTURE jetable, conservation python-app,
  filet vars).

## [1.0.0] — 2026-07-13

**Première version production.** Critères de promotion : protocole E2E intégralement joué
(Phase 0 ×5, 0bis, 1-10, B, E, M1-M4 — M5 reste interactif pur), 262 checks CI mécaniques,
~90 vérifications sur 7 projets jetables, 0 défaut résiduel — chaque friction trouvée
(F6-F8) est corrigée ET verrouillée par un test.

### Added

- **`test/phase0-harness.py` versionné + branché en CI** : l'outil qui a attrapé F6 (init
  réelle rsync→render→cleanup→verify-e2e + scans S1/S2/S3 sur les 5 profils) tourne
  maintenant à chaque push — plus un script de session perdu comme le harnais v0.18.
  **Garde-fou anti-`rmtree` encodé** (leçon v0.19) : refuse d'écraser un jetable contenant
  de l'état agentique sans `--force`.

### Fixed

- **F8 — plugins ininstallables (attrapé par M4 réel, `claude plugin install`)** : les
  `plugin.json` déclaraient `skills`/`agents`/`hooks` en strings, invalides au schéma réel
  (`Validation errors: agents: Invalid input`) — la CI vérifiait la cohérence des manifests,
  jamais leur installabilité. Fix : champs retirés, **auto-découverte du layout standard**.
  Vérifié : `agent-teams@claude-setup` (1 skill + 4 agents + 3 hooks inventoriés) et
  `db-migration@claude-setup` s'installent en `--scope project`.

### Verified

- **M4 joué en réel** : `claude plugin marketplace add` + install des 2 plugins maison sur
  jetable, inventaire de composants complet. **M5** (compaction réelle) : pas-à-pas documenté
  dans PROTOCOL-E2E — seul résidu interactif pur.

## [0.19.0] — 2026-07-13

Moisson [Citadel](https://github.com/SethGammon/Citadel) (SethGammon, MIT) : après comparaison
approfondie des deux systèmes, adoption de 4 idées compatibles avec notre philosophie
(markdown pur, zéro runtime) — testabilité des skills, critères de fin vérifiables,
état machine-readable, anti-mauvais-routage. Détail de l'analyse : leur `Decision Log` meurt
avec la campagne archivée là où nos ADR survivent ; en échange, leur culture « une instruction
se teste comme du code » nous manquait — c'est corrigé ici.

### Added

- **`test/test_skills.py`** (4ᵉ suite CI, stdlib) : un SKILL.md est du code d'instruction —
  frontmatter (`name` = dossier, description), bloc anti-mauvais-routage présent avec voisins
  **existants** (même résolution que le check pipelines : cœur + `plugin:skill` + externes +
  builtins), réversibilité typée, contrats v0.19 des templates bundlés (DoD typée, circuit
  breakers, `status:`, Continuation State), structure des scénarios benchmarks. 132 checks.
- **`test/benchmarks/`** (pattern `__benchmarks__/` de Citadel) : scénarios comportementaux
  par skill (frontmatter `input`/`state`/`assert-contains`) — structure validée en CI,
  exécution agentique via **PROTOCOL-E2E Phase B** (nouvelle). 3 seeds : `handoff/fresh-regen`,
  `doc-health/rapport-lecture-seule`, `spec/numerotation-continue`.
- **Bloc anti-mauvais-routage dans les 15 skills cœur** : « **Quand ne PAS utiliser** » nommant
  1-2 skills voisins (le bon routage vient des voisins nommés, pas de la description) +
  « **Réversibilité** » typée 🟢/🟠/🔴 avec undo littéral. Convention encodée dans `/scaffold`
  (mode skill, étape 3) et exigée par `test_skills.py`.
- **DoD typée dans `spec/templates/tasks.md`** : `command_passes:` / `file_exists:` / `manual:`
  — le critère de fin devient exécutable, pas interprétable. + budget **~35 min de travail
  agent par phase** (au-delà, l'agent « perd le fil » — télémétrie Morph 2026 via Citadel).
- **§ Circuit breakers dans `spec/templates/plan.md`** : conditions d'arrêt décidées À FROID
  à la conception (3 échecs consécutifs → replanifier, etc.) — `/conception` Étape 4 les remplit.
- **Frontmatter `status:` machine-readable sur `spec.md`** (draft/validated/in-progress/done/
  parked) : posé par `/spec`, `validated` par `/conception` Étape 6, `done` par `/feature-done`
  Étape 3 ; **cohérence ROADMAP ↔ frontmatter auditée par `/doc-health`** (Étape 8 étendue).
- **Continuation State dans HANDOFF** (template + `/handoff` + pattern minimal de
  template-maintenance) : 5 clés `Clé: valeur` fixes (Spec/Task/Fichiers en cours/Bloqué sur/
  Commande de reprise) — le point de reprise parseable quand la prose ambiguë coûte cher.
- **`/doc-health` Étape 10bis — no-op audit des instructions** (inspiré du no-op detector
  Citadel) : références `/skill` mortes, chemins morts (whitelist création-différée),
  placeholders résiduels dans les skills maison — en CI pour le template (`test_skills.py`),
  agentique pour les projets générés.

### Fixed

- **F6 — refs mortes livrées par les blocs anti-mauvais-routage sur projets générés**
  (attrapé par la Phase 0 × 5 rejouée) : `/scaffold` routait vers les bootstrap strippés
  (tous profils) ; `handoff`/`lecon` vers des voisins strippés (script-jetable). → nouvelle
  purge **`prune_dead_skill_blocks()`** dans `cleanup-for-type.py` : segments morts retirés
  et recousus (« · »), ligne « Quand ne PAS utiliser » 100 % morte retirée entière (la
  « Réversibilité » reste), logique positive (jamais les builtins/plugins namespacés).
  `test_cleanup.py` bloc 6 (67 → 73 checks).
- **F7 — auto-faux-positifs du no-op audit** : l'Étape 10bis de `/doc-health` flaggait ses
  propres exemples (`/deploy-x`, `/vieux-skill`) et ceux de `/scaffold` → exclusions
  documentées + priorité de scan aux quote blocks et skills ajoutés par le projet.
- Ajouts `template-maintenance.md` reformatés en **bullets purgeables** (la purge
  d'inventaire opère par bullet/rangée — une prose flèche `→` y échappait sur script-jetable).

### Vérifié sur projets générés (2026-07-13)

- **Phase 0 × 5 profils** (harnais rsync→render→cleanup→verify-e2e + scans blocs/nav/contrats) :
  **PASS ×5**, 0 ref morte post-purge, contrats v0.19 présents.
- **Phase B (agentique, jetable python-app)** : `spec/numerotation-continue` PASS (003 = max+1,
  `status: draft`, 0 `{{SPEC_*}}`) · `handoff/fresh-regen` PASS (fresh à 19 placeholders,
  5 clés, journal 1 ligne) · `doc-health/rapport-lecture-seule` PASS (🔴 10j + 🟠 incohérence
  attrapées, git status inchangé). Détail : `test/PROTOCOL-E2E.md` § Rapport v0.19.0.
- **Audit fonction-par-fonction sur jetables (59 checks, 0 défaut)** : hooks × 7 avec payloads
  réels (20/20), cycle `/adr`·`/lecon`·`/idee` avec immuabilité vérifiée par hash (12/12),
  machine à états spec de bout en bout avec DoD exécutée pour de vrai (6/6),
  `/codemap`·`/debug`·`/scaffold`·`/pivot` (12/12), **brownfield** : adoption sur projet
  existant, 0 fichier user modifié (9/9). Table complète : PROTOCOL-E2E § Audit.
- **Déroulé agentique des phases restantes (23 checks, 0 défaut)** : Phase 1 cadrage + piège
  bucket, Phase 3 conception complète (options + revue adverse appliquée jusqu'au code),
  Phase 4 pipeline **TDD** (rouges pour la bonne raison → verts, tests intouchés par hash),
  Phase E refus E1/E3/E4/E5, Phase 0bis rétro-remplissage. Le protocole E2E est intégralement
  joué hors M4/M5 (interactifs purs). Table : PROTOCOL-E2E § Déroulé agentique.

### Notes

- Idées Citadel **écartées** (incompatibles avec la philosophie du template) : runtime JS +
  router 4-tiers (49 skills → nécessaire ; 15 bien nommés → non), télémétrie/dashboard
  (absorbés par les vendors — leur propre lab report le documente), trust levels (produit
  multi-utilisateurs, pas solo-dev).

## [0.18.0] — 2026-07-08

Phase 0 du protocole E2E rejouée mécaniquement sur les **5 types** de `cleanup-for-type.py`
(harnais rsync→render→cleanup→verify-e2e + scan liens/inventaire) : 4 frictions corrigées
(F2-F5, détail dans `test/PROTOCOL-E2E.md` § Rapport complémentaire). Résultat : **PASS ×5,
0 lien mort, 0 inventaire mort** sur les cinq profils.

### Added

- **Cohérence post-cleanup par profil** (`cleanup-for-type.py`) : la purge d'inventaire est
  généralisée des seuls skills bootstrap à **tous les skills supprimés par le profil** —
  bullets et rangées de table dans `.claude/CLAUDE.md`, `rules/template-maintenance.md`,
  `USAGE.md` et `CLAUDE.md` racine (forme d'invocation backtickée `` `/nom `` uniquement,
  jamais les chemins), compte « **N skills cœur** » recalé, sous-sections vidées repliées,
  sections structurellement mortes retirées (« Agent perso »/« Agents disponibles » si
  `agents/` part, « Pipelines récurrents » si `/feature` part, « Agent teams » si la rule
  part). Nouvelle purge des **liens de navigation morts** (CLAUDE.md racine,
  `cadrage/README.md`, `template-maintenance.md`) avec recouture des séparateurs « · » —
  les pointeurs create-on-demand (ACCESS/GLOSSARY/RUNBOOK/STAKEHOLDERS) et les
  liens-patterns sont **conservés**. Greenfield uniquement (jamais en `--brownfield`).
- `script-jetable` supprime aussi `.claude/rules/agent-teams.md` — protocole d'équipe
  auto-chargé à chaque session, sans objet sur un 1-shot (agents déjà retirés).
- `test/test_cleanup.py` : bloc 5 « cohérence script-jetable » + assertions non-régression
  python-app/dry-run (40 → 67 checks).

### Fixed

- **`cleanup-for-type.py` (type `automation-n8n`)** : le message de fin recommandait encore
  le plugin **retiré** `n8n-expertise` (`/plugin install n8n-expertise@claude-setup`,
  mort depuis v0.14.0) → plugin officiel `n8n-mcp-skills` (czlonkowski/n8n-skills).
- **`verify-e2e.py`** ne FAIL plus sur un jetable qui n'a joué que la Phase 0 : HANDOFF
  jamais exercé (template intact) → **skip** au lieu de fail ; « 3 @-imports » strict →
  « 1-3 @-imports, tous vivants » (`script-jetable` en garde légitimement 1 après purge).
- **Liens shippés morts dans tout projet généré** : réfs `../plugins/` et `../EXAMPLES/…`
  délinkées dans `.claude/CLAUDE.md` + `conception/specs/README.md` (dossiers strippés à
  l'init) ; lien `adr/README.md` de `rules/template-maintenance.md` **cassé partout**
  (relatif depuis `rules/` → résolvait `.claude/rules/.claude/docs/…`) corrigé en
  `../docs/adr/README.md`.
- `init-from-template/SKILL.md` Étape 4 : la traçabilité `stack.md` est sautée en
  `script-jetable` (le profil supprime le fichier — la trace = `.claude/template-version`).

## [0.17.0] — 2026-07-07

### Added

- **Protocole E2E agentique** (`test/PROTOCOL-E2E.md`) — le trou de couverture restant : les suites mécaniques gardent scripts/hooks/manifests, RIEN ne testait qu'une session Claude suivant les skills produit les bons artefacts. Protocole rejouable à chaque version majeure : fixture « caisse » (mini-app réelle + bug dormant), **12 phases** (greenfield, brownfield, cadrage+piège bucket, spec, conception, pipeline tdd, artefacts+supersede, debug, feature-done+pivot, doc-health+codemap, scaffold, handoff), **cas d'erreur E1-E5** (tester les REFUS : ADR immuable, buckets, maillon absent…), **phases M** manuel-assisté (auto-invocation, hooks réels, permissions, plugins, compaction — honnêtement classées non-testables headless), verdicts PASS/PARTIEL/FAIL/N-T + F-notes (successeur méthodologique de TEST-REPORT F1→F10).
- **`test/verify-e2e.py`** — vérificateur scripté des invariants post-run (stdlib, tolérant à la matière absente) : CORE=0, bootstrap purgé, 4 fichiers/spec, numérotation continue, specs↔ROADMAP, statuts ADR + cohérence `supersedes`, leçons statutées, HANDOFF sans placeholder, version tracée dans stack.md.

### Notes — étalonnage réel (fixture « caisse »)

- 12 phases + E1-E4 jouées : **PASS** ; `verify-e2e.py` : **18/18 au premier run**.
- **F1 attrapée par l'étalonnage** : le bug dormant conçu pour la Phase 6 (« remise après TVA ») était mathématiquement équivalent au code correct (commutativité) → aucun rouge, le debug ne testait rien. Fixture corrigée (remise en montant absolu), phase rejouée avec rouge observé. Un protocole jamais joué ment.

## [0.16.0] — 2026-07-07

Durcissement final post-revue de système : gardes permanentes, fin des comptes dupliqués, traçabilité de version, régime de contexte.

### Added

- **CI « pipelines → maillons existants »** : chaque `/x` référencé dans `feature/pipelines/*.md` doit résoudre (skill cœur, plugin maison, namespace officiel connu, built-in) — le check fait 2× à la main pendant la revue est maintenant permanent.
- **CI « compte auto-vérifié »** : le nombre déclaré dans « **N skills cœur** » (`.claude/CLAUDE.md`) doit égaler le nombre réel de dossiers — le compte ne peut plus mentir.
- **Traçabilité de version** : nouveau fichier **`.claude/template-version`** (copié dans chaque projet généré et conservé) + check CI « version = tête du CHANGELOG » ; `/init-from-template` et `/adopt-template` notent `Template claude-Setup vX.Y.Z` dans `stack.md` → base d'un futur `/template-update`.

### Changed

- **Fin des comptes dupliqués** (2 erreurs de synchro aujourd'hui) : le nombre de skills ne vit QUE dans `.claude/CLAUDE.md` (CI-vérifié) ; README, USAGE (table des types), STRUCTURE dé-numérotés (pointeurs vers l'inventaire canonique).
- **Régime de contexte des rules** (mesuré : **~12,2k tokens** auto-chargés/session — 8× la philosophie « ~1,5k » du CLAUDE.md) : `template-maintenance.md` **scopée `paths: .claude/docs/**`** (chargée quand on écrit de la doc — son déclencheur déclaré) **+ dégraissée** (tables « Skills/Agents EN PLACE » supprimées : dupliquaient l'inventaire `.claude/CLAUDE.md` et `agents/README` — et avaient déjà drifté). `code-style`/`testing` étaient déjà scopées `**/*.py`. Reste auto-chargé en permanence : agent-teams + doc-lookup + git-workflow ≈ **2,9k tokens** (−76 %).
- **Hygiène de version des plugins maison** : rappel mainteneur dans les README de `db-migration`/`agent-teams` + dans `/scaffold` (bump `plugin.json` à chaque modif, sinon `/plugin marketplace update` ne propage rien de visible).

## [0.15.0] — 2026-07-07

### Added

- **Skill `/scaffold skill|agent|pipeline "<nom>"`** (15e skill cœur) — **générateur de composants conformes** : les conventions gardées par la CI sont encodées à la création au lieu d'être rattrapées après. Mode **skill** (name = dossier, description auto-invocante, `disable-model-invocation` pour le sensible, + ligne d'inventaire `.claude/CLAUDE.md`). Mode **agent** (teammate → `SendMessage` obligatoire, libs externes → `mcp__context7`, + ligne `agents/README`). Mode **pipeline** en 2 façons : **dirigé** (l'utilisateur dicte l'ordre des étapes + maillons/MCP de chacune — le skill vérifie l'existence de chaque maillon et complète les critères de sortie) ou **proposé** (l'utilisateur décrit la tâche récurrente — le skill inventorie les maillons disponibles, instancie la grammaire Planifier→…→Persister et propose le pipeline optimal, l'utilisateur tranche). Étape 0 anti-doublon systématique + rappels contextuels (repo template : comptes/CHANGELOG ; projet généré : rien de plus). `script-jetable` le retire.

## [0.14.0] — 2026-07-07

### Changed

- **Stack n8n : plugin vendored → plugin OFFICIEL upstream.** Les 7 skills du plugin `n8n-expertise` provenaient du projet [n8n-mcp](https://github.com/czlonkowski/n8n-mcp) (MIT) — et czlonkowski les distribue **lui-même** comme plugin Claude Code via le repo dédié [`n8n-skills`](https://github.com/czlonkowski/n8n-skills) : marketplace `n8n-mcp-skills`, **14 skills** (nos 7 + error-handling, subworkflows, agents, binary-and-data, code-tool, multi-instance, self-hosting + skill routeur) **+ hooks d'enforcement**, v1.23.0, activement maintenu. Notre copie (sous-ensemble driftant, auteur mal attribué) est **supprimée** ; le template référence l'officiel : `/plugin marketplace add czlonkowski/n8n-skills` puis `/plugin install n8n-mcp-skills@n8n-mcp-skills`. Le marketplace `claude-setup` ne garde que les plugins **maison** (`db-migration`, `agent-teams`). Pipeline `n8n` re-namespacé `/n8n-mcp-skills:*` (+ appui `n8n-error-handling` à l'étape Tester).

## [0.13.0] — 2026-07-07

### Added

- **Pipeline `n8n`** (3e fichier de `feature/pipelines/`) — implémentation d'un workflow d'automatisation : Planifier (pattern choisi via `n8n-workflow-patterns`) → Construire (outils n8n-mcp + skills du plugin `n8n-expertise` : node-configuration, expression-syntax, code-js/py) → **Valider** (validation n8n-mcp + `n8n-validation-expert`, faux positifs écartés) → **Tester en réel** (cas nominal ET cas d'erreur, sortie de chaque nœud inspectée) → Review adverse sur l'**export JSON** (secrets absents, idempotence, rate limits) → Persister (**JSON versionné dans `workflows/`** + RUNBOOK si prod). Illustre la doctrine : le squelette (Planifier→…→Persister) est universel, chaque contexte instancie ses étapes — nouveau fichier pipeline seulement quand une étape change de **nature**, pas d'outil.

## [0.12.1] — 2026-07-07

### Fixed

- **Grep de vérification post-init trop large** (découvert par test E2E sur projet jetable) : il matchait les `{{SPEC_*}}` des templates bundlés de `/spec` (qui DOIVENT garder leurs placeholders — c'est le scaffold) → faux « ❌ CORE restants ». Périmètre restreint aux fichiers réellement substitués (`CLAUDE.md`, `README.md`, `.env.example`, `.claude/CLAUDE.md`, `.claude/docs/`, `.claude/rules/`).

### Notes — E2E validé sur 2 projets jetables

- **python-app** : rsync → chmod → git init → render (20 substitutions, 0 CORE) → cleanup (strip complet, 2 allow-rules + 10 lignes d'inventaire purgées) → hooks smoke-testés → **pipeline `tdd` déroulé en entier** (spec scaffoldée depuis les templates, auto-sélection TDD via plan.md § Décisions, tests ROUGES → code VERT, review adverse, DoD, ROADMAP/CHANGELOG/HANDOFF).
- **script-jetable** : -80% → il reste exactement `handoff`+`lecon`, hooks fantômes et @-imports cassés auto-réparés, settings valide.

## [0.12.0] — 2026-07-07

### Added

- **Skill `/feature "<titre>" [pipeline]`** (14e skill cœur) — **orchestrateur de pipeline** : déroule une feature de bout en bout en enchaînant les maillons EXISTANTS (`/spec` → `/conception` → solo|`/agent-teams:team` → tests → `reviewer` adverse → vérif DoD → `/feature-done`), avec **gate utilisateur entre chaque étape** et reprise propre après un stop. **1 pipeline = 1 fichier déposable** dans `feature/pipelines/` — extensible au fil de l'eau sans toucher l'orchestrateur. Livrés : `standard` (Planifier → Coder → Tester → Review → Vérifier → Persister) et `tdd` (Planifier → **Écrire les tests rouges** → Coder vert → Review → Vérifier → Persister). Auto-sélection : `/conception` note le mode par spec dans `plan.md § Décisions` → `/feature` le respecte.
- **Section « 🔁 Pipelines récurrents » dans `.claude/CLAUDE.md`** (auto-chargé) : les 3 séquences canoniques (standard, tdd, bug) visibles d'un coup d'œil — fini le « je ne me les rappelle plus ».

### Changed

- Comptes et inventaires synchronisés (**14 skills cœur**) ; `script-jetable` retire aussi `/feature` (overkill pour un 1-shot).

## [0.11.0] — 2026-07-07

Étape 2 du plan plugins : l'**exécution d'équipe** sort du cœur — un projet solo/n8n n'embarque plus les rôles web.

### Added

- **Plugin `agent-teams`** (3e plugin du marketplace) : skill **`/agent-teams:team`** (orchestration tmux — plan validé, worktrees, task list native, TDD opt-in, merge, débrief mémoire) + **rôles d'exécution** `worker`/`front-end`/`back-end`/`tester` + **hook de trace** `teamtask-log` (TaskCreated/TaskCompleted/TeammateIdle via `hooks.json` du plugin). Install : `claude plugin install agent-teams@claude-setup --scope project`.
- Matrice « quand créer un fichier » : trigger **STAKEHOLDERS.md** (> 4-5 interlocuteurs → modèle prêt dans STRUCTURE.md § STAKEHOLDERS) — clôt **F9**, le dernier item du backlog TEST-REPORT.

### Changed

- **Restent dans le cœur** (dépendances des skills cœur) : `reviewer` (revue adverse `/conception` + diffs d'équipe), les 3 explorateurs, la rule `agent-teams.md` (protocole, SOURCE UNIQUE) et le câblage `settings.json` (flag agent-teams + `teammateMode` — inertes sans le plugin). **13 skills cœur** (comptes et inventaires synchronisés : `.claude/CLAUDE.md`, README repo, USAGE, STRUCTURE, template-maintenance, agents/README).
- `settings.json` : hooks TaskCreated/TaskCompleted/TeammateIdle retirés (livrés par le plugin) ; `test_hooks.py` teste le hook à son emplacement plugin ; CI : la garde SendMessage couvre aussi `plugins/*/agents/*.md`.

### Removed

- **`test/build-plugin.py`** (proto « tout-`.claude/`-en-un-plugin ») — supplanté par le vrai marketplace `claude-setup` : les composants distribuables sont désormais des plugins dédiés (`plugins/`), le cœur reste un scaffold copié par rsync+init (rules, docs et settings ne sont pas transportables en plugin).

## [0.10.0] — 2026-07-07

### Added

- **Rule `doc-lookup.md`** (SOURCE UNIQUE, auto-chargée) : politique de recherche de doc externe pour toute session, skill et agent — **jamais de réponse de mémoire** pour une API/version ; ordre **context7 (MCP)** → autres MCP docs → WebFetch/WebSearch ; toute affirmation sourcée (version + URL) ; recherche large → `explore-docs`. context7 supposé connecté **user-level** (fallback web sinon).

### Changed

- **Câblage de la politique là où elle manquait** : `/debug` étape 2 spawn aussi `explore-docs` quand une lib/API externe est en jeu (+ `mcp__context7` dans ses allowed-tools) ; `mcp__context7` ajouté aux **5 rôles teammate** (`worker`, `front-end`, `back-end`, `tester`, `reviewer`) — doc versionnée en direct sans ouvrir le web aux codeurs ; pointeurs vers la rule dans `explore-docs`, le plugin `db-migration` (doc Alembic à jour), le `CLAUDE.md` racine (liens conventions), `STRUCTURE.md` (arbre rules/) ; prérequis « MCP context7 user-level » documenté dans USAGE. (`/conception` + `explore-docs` étaient déjà câblés.)

## [0.9.1] — 2026-07-07

Post-review complète (workflow multi-agents : 15 findings confirmés + vérifs inline + sweep) — durcissement init/adopt et correctifs de cohérence.

### Fixed

- **🔴 `/adopt-template` détruisait les dossiers du PROJET** : `strip_template_maintenance` supprimait sans condition `.github/`, `test/`, `plugins/` — or en brownfield ils appartiennent à l'**utilisateur** (le rsync d'adopt exclut ceux du template) → CI/tests/code client effacés puis commités. Double protection : **mode `--brownfield`** (aucun strip, deletes de profil confinés à `.claude/`, permissions et inventaires non purgés — le SKILL adopt le passe désormais, et `render --check` repasse AVANT le cleanup) **+ sentinelles de propriété** (`_is_template_owned` : un `.github/`/`test/`/`plugins/` homonyme sans marqueur template n'est **jamais** supprimé, même sans flag).
- **🔴 `prune_dead_permissions` effaçait des allow-rules vivantes** : globs (`.claude/hooks/*.py`) testés en chemin littéral, chemins `~/.claude/…` matchés en substring → supprimés à tort. Lookbehind d'ancrage + skip des chemins à métacaractères ; au doute on **garde** (une règle morte est inoffensive, une vivante supprimée = prompts en boucle).
- **🔴 Deny `.env` troué** : l'énumération laissait `.env.prod`, `.env.dev`… **silencieusement lisibles** via l'allow `Read(./**)`. Ajout du filet **`ask: Read(./.env.*)`** — fail-closed : tout `.env.*` non listé en deny déclenche un prompt ; `.env.example` lisible après 1 confirmation.
- **Projet généré propre** : `prune_bootstrap_inventory` purge les lignes `/init-from-template` + `/adopt-template` des index shippés (`.claude/CLAUDE.md`, `template-maintenance.md`, `USAGE.md`) ; sections « Garantie skills vitaux » / « affiner ensuite » réécrites (le cleanup **s'auto-retire**, décision de type AVANT exécution) ; vérif post-init sans `render.py` (grep) ; note marketplace sans liens locaux morts.
- **Rsync brownfield aligné** (adopt SKILL + USAGE) : exclut `EXAMPLES/`, `plugins/`, `.claude-plugin/` comme le greenfield.
- **`render.py`** : EXCLUDE += `plugins/` + `.claude-plugin/` (les exemples `{{ }}` n8n des plugins ne sont pas des placeholders).
- **CI durcie** : garde SendMessage tolère l'absence de `tools:` (héritage complet = conforme) ; check manifests **croisé** (sources présentes, `plugins/*` tous recensés, `name` plugin ↔ marketplace) ; références `/n8n-push` mortes nettoyées (STRUCTURE.md, exemple ACME ×3) ; entrée `adopt-template` redondante retirée de `SCRIPT_JETABLE`.

### Added

- **`test/test_cleanup.py`** (40 asserts, stdlib) + step CI : greenfield strippé/pruné, **homonymes protégés**, **brownfield intouché**, dry-run inerte — les 2 fonctions destructrices ne re-régresseront plus en silence.

## [0.9.0] — 2026-07-06

Composants stack → **plugins** (archi C incrémentale) : les capacités optionnelles sortent du scaffold standalone pour devenir des plugins installables par projet, **auto-découverts** par le harness → plus aucun inventaire `.md` à maintenir pour eux.

### Added

- **Marketplace** dans le repo (`.claude-plugin/marketplace.json`) + 2 plugins sous `plugins/` : **`n8n-expertise`** (les 7 skills n8n) et **`db-migration`** (Alembic), chacun avec `.claude-plugin/plugin.json` (`skills: "./skills/"`) + README. Install par projet : `/plugin marketplace add kurt83340/claude-Setup` puis `claude plugin install <plugin>@claude-setup --scope project` (skills namespacés `/<plugin>:<skill>`).
- **Check CI** « manifestes marketplace + plugins valides ».

### Changed

- **`cleanup-for-type.py`** : `automation-n8n`/`bdd-migration` ne copient plus de skills (retrait `copy_examples`/`copy_examples_glob` + les 2 fonctions de copie devenues mortes) ; `plugins/` + `.claude-plugin/` ajoutés au strip des artefacts de maintenance (le projet **installe** depuis le marketplace, il n'embarque pas la source).
- **`EXAMPLES/skills-n8n/` + `EXAMPLES/skills-db/` supprimés** (déplacés dans `plugins/`) → `EXAMPLES/` ne garde que l'exemple ACME. Le rsync d'init exclut désormais `plugins/` + `.claude-plugin/`.
- Doc basculée « skills stack copiés depuis EXAMPLES » → « plugins » : init SKILL, `.claude/CLAUDE.md`, `.claude/skills/README.md`, `template-maintenance.md`, `STRUCTURE.md`, `USAGE.md`, README repo.

## [0.8.2] — 2026-07-06

### Added

- **Garde-fou CI « teammate → SendMessage »** — nouvelle étape CI + règle #4 dans `agents/README.md` : toute déf `.claude/agents/*.md` (hors subagent pur `doc-maintainer`) DOIT lister `SendMessage` dans `tools:`, sinon le build **échoue**. Empêche de recréer le bug v0.8.1 (teammate muet) en ajoutant un futur rôle — plus besoin d'y penser, l'oubli est attrapé automatiquement.

## [0.8.1] — 2026-07-06

### Fixed

- **Teammates muets : `SendMessage` absent des défs d'agents** — spawné **nommé**, un agent tourne en **teammate** (session à boîte aux lettres) et son texte final ne remonte PAS au lead : le seul canal est l'outil `SendMessage`. Or **aucune** déf `agents/*.md` ne le listait dans son `tools:` (bug révélé par les explorateurs de `/conception` spawnés nommés → rapport évaporé, idle muet, zombie qui ping). `SendMessage` ajouté aux **8 rôles teammate** (`worker`, `front-end`, `back-end`, `tester`, `reviewer`, `explore-code`, `explore-docs`, `explore-memoire`) + garde-fou dans `.claude/rules/agent-teams.md` (§ intro). `doc-maintainer` (subagent pur, jamais teammate) laissé tel quel.

## [0.8.0] — 2026-07-06

Hygiène d'init : un projet **généré** ne doit hériter d'**aucun** artefact de maintenance du template — sinon sa CI casse (elle teste des chemins que l'init supprime) et il traîne du cruft.

### Changed

- **`cleanup-for-type.py` retire les artefacts de maintenance DU template pour TOUS les types** (nouveau `TEMPLATE_MAINTENANCE` + `strip_template_maintenance`) : `.github/` (self-CI qui testait `render.py` / `EXAMPLES` / l'inventaire des skills → **CI rouge héritée**, la cause racine), `test/`, `EXAMPLES/` (après copie des skills stack) et les skills bootstrap `adopt-template` + `init-from-template` (retiré **en dernier** — il contient le script). Résultat : le projet généré démarre **propre, sans CI héritée**.
- **Suppression déplacée du shell vers Python** : le SKILL `init-from-template` ne fait plus de `rm -rf` / `git rm` à la main (Étape 4 = simple `git add -A` + commit) — tout passe par `shutil.rmtree` dans `cleanup-for-type.py`, donc plus jamais bloqué par la règle `deny Bash(rm -rf:*)` (source de refus + retries à chaque init).
- Nouveau `prune_dead_permissions` : purge de `settings.json` les allow-rules pointant vers un script `.claude/…` supprimé (ex. les 2 règles `init-from-template` render/cleanup, mortes une fois le skill bootstrap retiré).

### Fixed

- **`settings.json` : deny `Read(./.env.*)` trop large** — il bloquait aussi `.env.example` (fichier template sain, committé). Remplacé par un set énuméré (`.env`, `.env.local`, `.env.*.local`, `.env.{development,staging,production,test}`) : les vrais secrets restent bloqués, `.env.example` / `.sample` / `.template` redeviennent lisibles.

## [0.7.0] — 2026-07-06

### Changed

- **Skills n8n hors-cœur remplacés** : les 3 skills d'exemple « jouets » (`n8n-push`, `n8n-seed-db`, `n8n-deploy` — déploiement) laissent place à **7 skills d'expertise n8n réels** dans `EXAMPLES/skills-n8n/` : `n8n-node-configuration`, `n8n-validation-expert`, `n8n-workflow-patterns`, `n8n-code-javascript`, `n8n-code-python`, `n8n-expression-syntax`, `n8n-mcp-tools-expert` (skills de référence auto-invoqués, avec fichiers de support type `DEPENDENCIES.md` / `OPERATION_PATTERNS.md`). Toujours copiés dans `.claude/skills/` par `/init-from-template` (type `automation-n8n`).
- **`cleanup-for-type.py`** : la copie des skills n8n passe d'un **mapping en dur** (3 entrées) à un **glob** `EXAMPLES/skills-n8n/n8n-*` (nouvelle clé de profil `copy_examples_glob` + fonction `copy_glob_from_examples`) → robuste à l'ajout/retrait de skills n8n sans toucher le script.
- Inventaires & doc synchronisés : `.claude/CLAUDE.md`, `.claude/rules/template-maintenance.md`, `USAGE.md`, `.github/README.md`, `EXAMPLES/skills-n8n/README.md`, `.env.example`, `workflows/README.md`.

## [0.6.0] — 2026-07-05

### Added

- **Skill `/adopt-template`** (14e skill cœur) — pendant **brownfield** de `/init-from-template` : greffe le template sur un projet EXISTANT sans jamais rien écraser. Copie via `rsync --ignore-existing` (l'existant gagne toujours), état des lieux détecté (manifests → stack + commandes pré-remplies), merges **diff-par-diff** des collisions (CLAUDE.md user préservé + index just-in-time, settings.json fusionné, .gitignore append), mêmes scripts render/cleanup que l'init (source unique), puis **rétro-remplissage** de la doc depuis le projet : stack.md ← manifests, code-map ← `/codemap`, cadrage ← README existant, ROADMAP ← Phase 0 + scan TODO/FIXME, HANDOFF ← git log, ADRs rétroactifs optionnels (max 2-3 — pas d'archéologie).

### Changed

- Inventaires synchronisés (14 skills cœur) ; `cleanup-for-type.py` : `script-jetable` retire aussi `/adopt-template` ; USAGE § « Projet EXISTANT (brownfield) » ; README repo (variante brownfield).

## [0.5.0] — 2026-07-05

Les « templates d'orchestration » : la chaîne implémentation existait déjà (`/spec` → `/conception` → `/team` → `/feature-done`, chaque maillon suggère le suivant) — cette version ajoute les chaînons manquants + le pipeline debugging.

### Added

- **Skill `/debug "<symptôme>"`** (13e skill cœur) — pipeline debugging : symptôme **verbatim** → REPRODUIRE (test rouge minimal — règle d'or : pas de repro = pas de fix) → explorer (`explore-code` + git log + `explore-memoire`) → hypothèses **discriminées par instrumentation** → fix minimal (la cause, pas le symptôme, sans refacto opportuniste) → suite verte → pérenniser (le test de repro RESTE, `/lecon`, gotcha code-map, CHANGELOG Fixed).
- **Mode TDD dans `/team`** (opt-in, décidé au plan d'équipe) : tasks de tests créées d'abord (assignées à `tester`), tasks d'implémentation **bloquées dessus** (`addBlockedBy`) — back/front font passer au vert sans modifier les tests.
- **Étape PR GitHub dans `/feature-done`** : `gh pr create` selon git-workflow (1 spec = 1 PR, squash, CI verte) ; `git push` reste en permission « ask » ; fallback commit local + tag.
- **Choix SDD/TDD critérisé dans `/conception`** (étape 4) : le mode d'exécution est décidé PAR SPEC et noté dans `plan.md` § Décisions — TDD si comportements spécifiables a priori (logique métier, parsing, contrats d'API) ; tests-après + E2E ciblés si exploratoire — `/team` lit ce choix.

### Changed

- Inventaires synchronisés (13 skills cœur) ; `cleanup-for-type.py` : `script-jetable` retire aussi `/debug`.

## [0.4.0] — 2026-07-05

### Added

- **3 agents explorateurs réutilisables** (lecture seule) : `explore-code` (patterns/points d'intégration en `chemin:ligne`), `explore-docs` (doc officielle à jour — context7 → MCP docs → web, URLs + versions, jamais de mémoire), `explore-memoire` (ADRs/leçons/idées/cadrage — « qu'a-t-on déjà décidé/tenté ? »). Le rôle et le format de rapport vivent dans la définition (source unique) ; `/conception` ne fournit que le brief par spec. Subagents par défaut, teammates en mode visible, invocables hors `/conception` pour toute investigation. Justification : `/conception` tourne à chaque spec → le seuil create-on-demand de réutilisation est atteint par construction.

### Changed

- `reviewer` : couvre explicitement la **revue adverse de plans** (`/conception` étape 5) en plus des diffs.
- Interaction directe user ↔ teammate **vérifiée sur doc officielle** et encodée : l'utilisateur peut répondre dans le pane d'un teammate (les gates de `/conception` peuvent s'y jouer) ; question utilisateur = texte dans le pane + `SendMessage` au lead « en attente décision » ; les prompts de permission remontent TOUJOURS au lead.
- Inventaires synchronisés (9 agents) : `agents/README`, `.claude/CLAUDE.md`, `template-maintenance.md`, rule `agent-teams.md`, `STRUCTURE.md`, README repo. (La variante « planifier dans un pane dédié » reste documentée dans `/conception` § Mode visible — via teammate **ad-hoc**, sans agent supplémentaire.)

## [0.3.0] — 2026-07-05

### Added

- **Skill `/conception <spec-id|macro>`** (12e skill cœur) — le workflow de planification arrêté qui manquait entre `/spec` (scaffold) et `/team` (exécution) : contraintes d'abord (code-map/ADR/leçons), **explorations parallèles par subagents** (code, docs officielles, mémoire projet — rapports sourcés), **2-3 options avec trade-offs** (jamais une seule), décision par l'utilisateur (ADR si structurante), plan avec **un point de vérification exécutable par étape**, tasks **partitionnées par fichiers** (prêtes pour `/team`), **revue adverse à contexte frais**, gel + ROADMAP/HANDOFF. Zéro nouveau type de fichier (remplit research/spec/plan/tasks existants), zéro nouvel agent (le skill est le foyer et orchestre des subagents — doctrine post-audit).

### Changed

- `/spec` : les « prochaines étapes » pointent vers `/conception` (au lieu de « remplir les 4 fichiers à la main »).
- Inventaires synchronisés (12 skills cœur) : `.claude/CLAUDE.md`, `template-maintenance.md`, `USAGE.md` (cheat-sheet + workflow feature complète), `STRUCTURE.md`, README repo ; `cleanup-for-type.py` (le type `script-jetable` retire aussi `/conception`).

## [0.2.1] — 2026-07-05

### Fixed

- **`render.py` (init-from-template) : init silencieusement à vide** — les motifs `EXCLUDE` étaient testés en substring sur le chemin **absolu** ; un projet situé sous un dossier parent nommé comme un motif (ex. `.../test/projetA/`) voyait 100 % de ses fichiers exclus → « 0 fichiers à scanner », 0 substitution, aucune erreur. Découvert au **premier init réel** (projetA, session satellite) et rapatrié ici. Correctif : matching sur le chemin **relatif** à la racine, **ancré sur les frontières de segments** (`latest/` ne matche plus `test/`). Test de régression `test/test_render.py` + step CI.

## [0.2.0] — 2026-07-05

Câblage **agent-teams** complet + **filets mémoire** — objectifs : tout déléguer à des agents visibles sous tmux (préconfigurés ou à la volée, retours à l'orchestrateur), mémoire cross-session qui n'oublie rien.

### Added

- **Agent teams câblés** dans `settings.json` : `env.CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS: "1"` + `teammateMode: "tmux"` (split panes) ; permissions `git worktree` (add/list/prune en allow ; remove + merge en ask).
- **Rule `.claude/rules/agent-teams.md`** — SOURCE UNIQUE du protocole d'équipe, auto-chargée par toute session (lead ET teammates, y compris ad-hoc) : § Teammate (SendMessage avant idle, périmètre, docs partagés interdits, jamais committer HANDOFF.md), § Lead (politique teammate vs subagent, worktrees, task list native, débrief mémoire OBLIGATOIRE), **cycle de vie lead-owned vs user-owned** (un teammate demandé par l'utilisateur persiste, seul l'utilisateur le ferme ; un teammate auto-invoqué est fermé par le lead après débrief), **topologie hub-and-spoke par défaut / mesh opt-in scopé** (fixée au spawn).
- **Skill `/team <spec-id>`** (11e skill cœur) : préflight → plan d'équipe **validé par l'utilisateur** (rôles + topologie) → tasks natives (miroir de `specs/00X/tasks.md`) → 1 worktree par codeur → spawn → suivi (idle notifications + task list + trace) → **débrief mémoire à chaque rapport** → merge + tests après chaque merge → clôture propre.
- **4 rôles teammate préconfigurés** : `front-end`, `back-end`, `tester`, `reviewer` (lecture seule) — chaque fichier ne porte que sa spécialité, le protocole vient de la rule ; `worker.md` aminci de même (fin de la duplication).
- **Filet « n'oublie rien »** : hook `SessionEnd` (`sessionend-snapshot.py`) snapshotte l'état à CHAQUE fin de session ; `SessionStart(startup)` injecte le filet s'il est plus frais que `HANDOFF.md` (= `/handoff` oublié) puis le **consomme**.
- **Trace d'équipe** : hooks `TaskCreated`/`TaskCompleted`/`TeammateIdle` → `teamtask-log.py` → `.claude/.cache/team-progress.log` (1 ligne JSON/événement, jamais bloquant).
- **`/doc-health` étape 10 — auto-memory** : localise `MEMORY.md` (machine-locale, keyée par repo git — partagée par les worktrees), propose la **promotion** des patterns stables en rule / leçon / ADR (consolidation cache → docs versionnées).
- `snapshot_common.py` : helpers partagés PreCompact/SessionEnd (source unique du format snapshot).
- Suite de tests hooks étendue → **40 tests** (sessionend ×3, injection startup ×5, routing compact, teamtask-log ×5).

### Changed

- `template-maintenance.md` : § Agent teams remplacé par un pointeur vers la rule (single-source) ; § 3 layers enrichi — auto-memory = **cache** (machine-local, écrit en concurrence) → durabilité par promotion via `/doc-health`.
- Inventaires synchronisés : `.claude/CLAUDE.md` (11 skills cœur + roster agents), `USAGE.md` (cheat-sheet, table hooks, § Agent teams), `STRUCTURE.md` (arbres rules/skills/agents), `agents/README.md` (invocation subagent OU teammate), README repo.
- `cleanup-for-type.py` : le type `script-jetable` retire aussi `.claude/skills/team/`.

### Fixed

- Frontmatter `/lecon` : un « : » dans la description cassait le YAML strict (le parser Claude Code le tolère, mais fragile) → remplacé par un tiret.

## [0.1.0] — 2026-06-28

Première mise sous version, après audit complet (cf. `test/AUDIT-2026-06-28.md`).

### Added

- Repo GitHub privé `kurt83340/claude-Setup` + mise sous git.
- Suite de tests des hooks `test/test_hooks.py` (16 tests, stdlib, 0 dépendance).
- Proto de packaging plugin `test/build-plugin.py` (assemble un plugin distribuable, non-destructif).
- Rapport d'audit vérifié `test/AUDIT-2026-06-28.md`.
- CI GitHub Actions (tests hooks + validations structurelles à chaque push).

### Changed

- `CLAUDE.md` → **index just-in-time** : 3 `@-import` (HANDOFF/ROADMAP/code-map) au lieu de 18 ; reste lu à la demande. Mesuré : **~14,6k → ~1,5k tokens** auto-chargés au démarrage (−90 %).
- Hook PreCompact → snapshot dans `.claude/.cache/` (non-versionné, overwrite) au lieu d'être appendé au `HANDOFF.md` versionné. Fin du gonflement (+442 o/compaction avant).
- Réfs GitHub Spec Kit corrigées : `uv tool install specify-cli --from git+…@vX.Y.Z` + commandes `/speckit.*` (au lieu de `npx specify init`).

### Fixed

- `db-migration` : ajout `allowed-tools` + `disable-model-invocation` (frontmatter hors-norme).
- Permissions `/init-from-template` (`python3` scopé / `chmod` / `git init`) et `/spec` (`Bash(cp:*)`) → fin des prompts de permission pendant ces workflows.
- Retrait de la clé de réglage inerte `autoMemory.scope` (seuls `autoMemoryEnabled` / `autoMemoryDirectory` existent).

### Notes

- 2 pistes de l'audit initial **invalidées** après vérification sur la doc officielle : le layout skills à plat est correct (pas de scan récursif pour le regroupement) ; les schémas de hooks (`systemMessage`, stdout SessionStart) sont valides.
