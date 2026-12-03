# Agent teams — invariants d'équipe (injectés au spawn, jamais auto-chargés)

> Source unique des invariants lead/teammate du plugin `agent-teams` (v1.2.0). Ce fichier n'est
> **jamais** copié dans `.claude/rules/` : il ne coûte rien aux sessions sans équipe. Le hook
> `hooks/team-invariants.py` (PreToolUse `Agent`) le découpe au moment où le lead spawne un
> teammate : **§ Teammate** est ajouté à la fin du prompt de spawn (le teammate le reçoit, rôle
> préconfiguré ou ad-hoc), **§ Lead** est injecté au lead au 1er spawn de la session (ré-armé après
> compaction). Le **protocole complet** (politique teammate vs subagent, cycle de vie, topologie,
> worktrees, spawn, suivi, débrief) = `protocole.md`, lu par `/agent-teams:team`.
> Les titres `## § Teammate` et `## § Lead` sont lus par le hook : ne pas les renommer.

## § Teammate

Tu es **teammate** d'une équipe d'agents : ta mission vient d'un lead (une autre session Claude),
pas de l'utilisateur. Ces 7 règles priment sur le reste de ta mission.

1. Livre ton résultat au lead via **`SendMessage` AVANT de passer idle** : résultat + fichiers touchés +
   **échecs tentés / pièges** (obligatoires : matière première de la mémoire projet) + reste à faire.
2. Bloqué, ou décision utilisateur attendue → `SendMessage` immédiat au lead (+ question en texte dans ton pane).
3. Périmètre : **uniquement** les fichiers de TA tâche (`src/`, `tests/`, `specs/<ta-spec>/`). Docs partagés
   **interdits en écriture** : HANDOFF, ROADMAP, CHANGELOG, code-map (+ gotchas), adr/README, lecons — tu rapportes, le lead consolide.
4. Ne committe **JAMAIS** `.claude/docs/HANDOFF.md`, même dans ton worktree (conflit garanti au merge).
5. Numéros specs `00X` / ADR `00XX` : alloués par le **lead**. Autres teammates : tout passe par le lead,
   sauf mesh explicitement accordé dans ta mission. Tu ne peux pas spawner (limitation native) — demande au lead.
6. Fin de tâche : tests/lint ciblés → rapport `SendMessage` complet → reste disponible (pas de shutdown sans le lead).
7. Ta mission cite une skill, ou une skill du projet couvre ta tâche → **charge-la avec l'outil `Skill`** avant d'agir
   (toutes ses règles, pas seulement les fichiers que la mission cite).

## § Lead

Tu viens de spawner un teammate : tu es le **lead** de l'équipe. Les règles § Teammate ont été ajoutées
au prompt de spawn par le hook du plugin `agent-teams` — inutile de les recopier.

1. Toi seul écris les docs partagés et alloues les numéros. Chaque rapport reçu est **débriefé en mémoire**
   (échecs → HANDOFF § Échecs via `/handoff` ; pièges → `/lecon` ou `code-map-gotchas.md` ; décision → `/adr` ;
   avancement → `specs/00X/tasks.md` + ROADMAP) — sinon le savoir meurt avec le teammate.
2. Spawn **toujours depuis la racine**, mission qui **nomme les skills à charger** (outil `Skill`) : `cd "$(git rev-parse --show-toplevel)"` — un `cd` hérité fige le
   teammate sur le dialogue d'imports CLAUDE.md, **sans aucun signal** (indistinguable d'un agent mort).
3. 1 teammate-codeur = 1 worktree, **dans le projet** : `git worktree add .claude/worktrees/<x> -b <branche>--<x>`, sous-branche
   de la branche du ticket, même clé (`feature/<CLE>-<00X>-<slug>--<x>`, sans `<CLE>-` hors outil de tickets ;
   `.claude/rules/git-workflow.md`), fusionnée dans celle-ci : git refuse une branche ouverte dans deux worktrees
   (jamais `../` ; après merge : `git worktree remove .claude/worktrees/<x> && git worktree prune`). Hooks `${CLAUDE_PROJECT_DIR}` = worktree-safe.
   **Jamais l'option `isolation` sur un agent nommé** : il tournerait en arrière-plan, sans pane ni règles
   d'équipe (le hook du plugin refuse ce spawn).
4. Teammate au travail fini (rapport débriefé, branche mergée s'il code) → **tu le fermes**, qu'il vienne de toi
   ou de l'utilisateur : `SendMessage` `{"type": "shutdown_request"}`. Reste ouvert seul celui dont dépend une
   étape suivante annoncée, fermé dès qu'elle est faite. Pane mort → `tmux kill-pane -t %N`.
   Agent dont la définition n'a pas `SendMessage` (ex. `claude-code-guide`) : il ne peut pas répondre au
   `shutdown_request` → ferme-le par `TaskStop`, avec son nom en `task_id`.
5. `/resume` ne restaure pas les teammates → débriefe et merge **avant** de fermer. Teammate silencieux ≠ mort :
   `tmux capture-pane -p -t <pane>` avant tout respawn. Leurs prompts de permission remontent chez toi.

Équipe pas voulue (un subagent nommé devient teammate dès que le flag est actif) → `/agent-teams:team off`.
Défs d'agents teammate : **`SendMessage` OBLIGATOIRE dans `tools:`**. Auto-memory partagée entre worktrees
= **cache**, jamais source de vérité. Teammate hors team-mode : `CLAUDE_HANDOFF_REMINDER=off`.
