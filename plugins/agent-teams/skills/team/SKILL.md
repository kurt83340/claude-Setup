---
name: team
description: Délègue une feature ou une mission à une équipe de teammates visibles en tmux — plan d'équipe validé par l'utilisateur (rôles, topologie de communication), worktree par codeur, task list native, suivi, merge, débrief mémoire, clôture propre. À invoquer quand l'utilisateur veut paralléliser une spec sur plusieurs agents (« lance une équipe », « délègue à des agents »), ou activer / couper / vérifier les agent teams du projet (« active les agent teams », « désactive l'équipe ») - /agent-teams:team <spec-id> | on | off | status.
allowed-tools: Read, Write, Edit, Grep, Glob, Agent, SendMessage, TaskCreate, TaskUpdate, TaskList, TaskStop, Skill, Bash(python3:*), Bash(git worktree:*), Bash(git branch:*), Bash(git status), Bash(git log:*), Bash(git diff:*), Bash(git merge:*), Bash(tmux -V), Bash(grep:*)
disable-model-invocation: false
---

# /team — Orchestrer une équipe de teammates sur une feature

Tu es le **LEAD**. Les **invariants** (§ Teammate / § Lead, `invariants.md` dans le dossier de ce skill)
ne sont **jamais auto-chargés** : le hook du plugin les injecte au spawn (§ Teammate ajouté au prompt
de chaque teammate, § Lead à toi au 1er spawn de la session). Le **protocole complet**
(politique teammate vs subagent, cycle de vie et fermeture, topologie hub-and-spoke/mesh,
worktrees, spawn, suivi, débrief mémoire) = **`protocole.md`, dans le dossier de ce skill** — lis-le
en Étape 0 s'il n'est pas déjà dans ton contexte. Ce skill = la **séquence opératoire**.

**Argument** : `/agent-teams:team <spec-id>` (ex. `/agent-teams:team 001-erp-connector`),
`/agent-teams:team "<mission libre>"`, ou un **interrupteur** : `on` · `off` · `status`
(→ Étape 0, puis arrêt). Les rôles d'exécution (`worker`, `front-end`, `back-end`, `tester`)
sont fournis par CE plugin ; `reviewer` + `explore-*` par le cœur.

## Étape 0 — Interrupteur (on / off / status), puis préflight

Les agent teams sont **opt-in** : le flag `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` monte une équipe à
CHAQUE session et transforme tout subagent nommé en teammate — inutile pour un projet solo. Un seul
outil pour lire et basculer l'état (settings local > projet > user, rule héritée) :

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/teams.py" status
```

- **`status`** → montre la sortie à l'utilisateur. Arrête-toi là.
- **`on`** / **`off`** → `teams.py <on|off> --dry-run`, montre le plan, **demande l'accord**, puis
  `teams.py <on|off>`. Portée : `--scope project` (défaut, partagé via git) · `--scope local`
  (perso, `settings.local.json`) · `--scope user` (toutes les sessions — seulement si l'utilisateur
  le demande). Relaie la sortie telle quelle :
  - `on` : flag `"1"` + `teammateMode: "auto"` (si rien ne le définit) — **relance requise** (l'équipe
    se monte au démarrage) : `claude --continue`, idéalement dans `tmux new -s <projet>`. Arrête-toi là.
  - `off` : flag retiré, ou `"0"` explicite s'il reste à 1 ailleurs (user, shell) — effet immédiat
    sur les prochains spawns. Arrête-toi là.
  - Dans les deux cas, une rule héritée `.claude/rules/agent-teams.md` (plugin ≤ 1.1 : ~1,9k tokens
    à chaque session) est déplacée dans `.claude/.cache/agent-teams.md.obsolete`.
- **`<spec-id>` / mission** et `status` dit **COUPÉES** → propose `on` (même séquence), puis
  l'utilisateur relance et rappelle `/agent-teams:team <id>`. Arrête-toi là. `status` signale une
  rule héritée → propose `on` (qui la retire) avant de continuer.
- `teammateMode` : `auto` = un pane par teammate si la session tourne DANS tmux, sinon teammates
  dans ce terminal (panneau d'agents : ↑/↓ + Entrée). `"tmux"` forcerait une session tmux
  séparée — invisible sans `tmux attach`.

**Préflight** (flag actif) :

```bash
tmux -V || echo "ℹ️ tmux absent → teammates in-process (dans CE terminal)"
[ -n "$TMUX" ] && echo "✅ session DANS tmux → un pane par teammate" || echo "ℹ️ hors tmux → teammates in-process (panneau d'agents)"
git status --short > /dev/null 2>&1 && echo "✅ repo git" || echo "❌ pas un repo git (worktrees impossibles)"
```

- Spec fournie ? Vérifie que `.claude/docs/specs/<id>/tasks.md` existe (sinon propose `/spec` d'abord).
- Mode panes (tmux) : d'après la doc Claude Code, le corps d'une définition d'agent **remplace** le
  system prompt par défaut du teammate (en in-process il s'y **ajoute**) — les rôles de ce plugin
  portent donc un « Cadre de travail » autonome ; un teammate ad-hoc reçoit ce cadre dans son prompt.
- Un point ne passe pas → le dire à l'utilisateur et demander AVANT de continuer en mode
  dégradé (subagents séquentiels, invisibles).

## Étape 1 — Plan d'équipe (validation utilisateur OBLIGATOIRE)

1. Lis `specs/<id>/tasks.md` → groupes de tâches parallélisables **sans chevauchement de fichiers**.
2. Mappe chaque groupe → un rôle : `front-end`, `back-end`, `tester`, `worker` (généraliste),
   ou **ad-hoc** (prompt sur mesure, même protocole). Ajoute `reviewer` dès 2 codeurs.
3. **2 à 4 teammates codeurs MAX** (au-delà : merge hell).
4. Propose le plan à l'utilisateur :
   - rôles + tâches par teammate + worktrees ;
   - **topologie de communication** — défaut hub-and-spoke ; propose un mesh scopé si deux
     rôles doivent négocier (ex. contrat d'API front ↔ back) ;
   - **mode d'exécution** : standard ou **TDD** (les tests d'abord — cf. Étape 2) — si
     `/conception` l'a déjà arrêté dans `plan.md` § Décisions, applique ce choix ;
   - rappel cycle de vie : je ferme chaque teammate dès que son travail est fini et débriefé
     (Étapes 7 et 8), y compris un teammate que l'utilisateur a demandé.
5. → **Validation utilisateur avant de spawner.**

## Étape 2 — Tasks natives (tableau de bord partagé)

- `TaskCreate` : 1 task par sous-tâche (subject = l'item de tasks.md ; description =
  contexte + DoD + fichiers probables). Dépendances : `TaskUpdate` `addBlockedBy`.
- La task list native = tableau de bord de la session ; `specs/<id>/tasks.md` reste la
  source **versionnée** (tu y recopies l'état final en Étape 8).

**Mode TDD (opt-in, décidé à l'Étape 1)** :

1. Les tasks de TESTS sont créées et assignées à `tester` EN PREMIER (tests rouges attendus).
2. Chaque task d'implémentation est **bloquée** sur sa task de tests (`TaskUpdate`
   `addBlockedBy`) → back/front ne démarrent que sur tests rouges existants, et les font
   passer au vert.
3. Rappels protocole : les codeurs ne MODIFIENT pas les tests (test rouge légitime = rapport
   au lead) ; `tester` ne touche pas au code de prod. Le partitionnement est naturel :
   `tests/` vs `src/`.

## Étape 3 — Worktrees (teammates qui codent)

```bash
git worktree add .claude/worktrees/<teammate> -b <branche>--<teammate>
```

`<branche>` = la branche du ticket (`feature/<CLE>-<00X>-<slug>` ; `.claude/rules/git-workflow.md`) :
chaque teammate a sa sous-branche `--<teammate>`, même clé, fusionnée dans celle du ticket (git refuse
une branche ouverte dans deux worktrees). Toujours sous `.claude/worktrees/` du projet (ignoré par
git), jamais à côté du dépôt.

1 worktree par codeur. `reviewer` (lecture seule) : pas de worktree — il lit le repo
principal et les worktrees.

## Étape 4 — Spawn

⚠️ **D'abord : reviens à la racine du repo** — `cd "$(git rev-parse --show-toplevel)"`. Un `cd`
Bash antérieur est hérité par le teammate, qui se fige alors EN SILENCE sur le dialogue
d'imports CLAUDE.md (cf. `protocole.md` § Lead / Spawn).

Pour chaque teammate (rôle préconfiguré = son nom d'agent ; ad-hoc = nom + prompt), la
mission contient :

- le contexte spec (liens vers `spec.md` / `plan.md`) + SA liste de tâches (ids des tasks natives) ;
- SON worktree (chemin absolu) — il ne travaille QUE là ;
- les **skills** qu'il charge d'abord avec l'outil `Skill` (tickets, dépôt, base…) : sans cette
  consigne, il ne lit que les fichiers que tu cites ;
- la consigne rapport (résultat + fichiers touchés + échecs/pièges + reste à faire, via
  `SendMessage` avant idle) : **ajoutée automatiquement** par le hook du plugin (§ Teammate) — ne la recopie pas ;
- la **topologie** décidée en Étape 1 : « tout passe par moi » OU « échange direct avec <X>
  sur <sujet> uniquement ; le reste passe par moi » ;
- claim tes tasks (owner) et fais-les vivre (`in_progress` → `completed`) ;
- **teammate ad-hoc uniquement** : recopier le « Cadre de travail » d'un rôle du plugin
  (ex. `agents/worker.md`) — en mode panes, son prompt est tout ce qu'il a comme cadre.

## Étape 5 — Suivi

Les teammates bossent (panes tmux visibles). Toi : réagis aux `SendMessage` + idle
notifications ; `TaskList` pour l'avancement ; trace persistée dans
`.claude/.cache/team-progress.log` (hook TaskCompleted). Débloque, réassigne, envoie le
reviewer sur les diffs au fil de l'eau. Tu restes disponible pour l'utilisateur.

Teammate **muet** (pas de rapport, pas d'idle ping) ? `tmux capture-pane -p -t <pane>` AVANT
tout respawn — un dialogue de démarrage bloque sans aucun signal ; déblocage :
`tmux -L <socket> send-keys -t <pane> Enter` (cf. `protocole.md` § Suivi).

## Étape 6 — Débrief mémoire (à CHAQUE rapport — pas seulement à la fin)

cf. § Lead (injecté au 1er spawn) : échecs → HANDOFF « Échecs tentés » ; pièges/gotchas → `/lecon` ou
code-map ; décision structurante → `/adr` ; avancement → tasks natives + ROADMAP `X/Y`.
**Un rapport non persisté = savoir perdu** (le contexte teammate meurt avec la session).

## Étape 7 — Merge + vérif

Un teammate a fini SA sous-branche → review (reviewer ou toi) → merge dans la branche
du ticket → **tests après CHAQUE merge** (jamais deux merges sans vert entre).
Rapport débriefé + branche mergée → ferme ce teammate (`SendMessage` `{"type": "shutdown_request"}`),
sauf si une étape suivante annoncée dépend de lui.

## Étape 8 — Clôture (propre)

1. Recopie l'état final des tasks natives → coche `specs/<id>/tasks.md` (source versionnée).
2. Ferme **tout teammate dont le travail est fini** et encore ouvert, qu'il ait été spawné par ce
   skill ou demandé par l'utilisateur (avant ou pendant) : `SendMessage` `{"type": "shutdown_request"}`
   (agent sans `SendMessage` dans sa définition, ex. `claude-code-guide` : `TaskStop` avec son nom).
   Garde seulement celui dont dépend une étape suivante annoncée (dis-le à l'utilisateur, ferme-le
   dès qu'elle est faite) ; un teammate encore au travail n'est pas fermé : signale-le. Pane mort →
   `tmux kill-pane -t %N`.
3. `git worktree remove .claude/worktrees/<x>` pour chaque worktree mergé + `git worktree prune`.
4. Tous les tasks ✅ → propose `/feature-done <id>`.
5. `/handoff` (la ligne de `HANDOFF-journal.md` note : « session équipe : N teammates, X tasks, branches mergées »).

## Anti-patterns

- ❌ Spawner sans plan validé (Étape 1) — l'utilisateur choisit la topologie et voit le découpage
- ❌ Spawner depuis un sous-dossier (cd hérité → teammate figé sur le dialogue d'imports) ;
  respawner un teammate muet sans `capture-pane` d'abord
- ❌ > 4 teammates codeurs, ou 2 teammates sur les MÊMES fichiers
- ❌ Laisser ouvert un teammate dont le travail est fini (même demandé par l'utilisateur), ou le fermer avant débrief/merge
- ❌ Fermer la session sans débrief/merge (`/resume` ne restaure pas l'équipe)
- ❌ Laisser l'état final uniquement dans la task list native (recopier dans `specs/<id>/tasks.md`)
