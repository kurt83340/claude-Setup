# {{PROJECT_NAME}} — Méthode (template claude-Setup)

> Comment ce projet est outillé pour Claude Code. Le [`CLAUDE.md` racine](../CLAUDE.md) décrit le
> **projet** (résumé, doc, conventions). Les deux sont chargés à chaque session : ce fichier reste court
> (les skills et agents sont déjà listés nativement par Claude Code, avec leur description).

## Où est quoi

- **Doc projet** (`.claude/docs/`) : la rule [template-maintenance](rules/template-maintenance.md) (invariants
  d'écriture) se charge d'elle-même dès qu'un fichier de doc est lu (scopée `paths:` — jamais en `@`).
- **Skills** : inventaire + conventions → [skills/README.md](skills/README.md). Un skill ajouté au projet s'y recense.
- Nouveau skill / agent / pipeline conforme aux conventions → `/scaffold`.
- **Guides humains** (lus à la demande) : [USAGE.md](USAGE.md) (workflows) · [STRUCTURE.md](STRUCTURE.md) (arborescence, conventions).

## 🔁 Pipelines récurrents (orchestrés par `/feature`)

- `/feature "<titre>" [standard|tdd|n8n]` : Planifier (`/spec` + `/conception`) → Coder → Tester → Review adverse → Vérifier → Persister (`/feature-done`). 1 pipeline = 1 fichier de `skills/feature/pipelines/`.
- Bug non trivial → `/debug` : reproduire (test rouge) → explorer → hypothèses discriminées → fix minimal → leçon.

## Agent perso (`.claude/agents/`)

- `explore-code` · `explore-docs` · `explore-memoire` : explorateurs lecture seule (étape Explore de `/conception`, toute investigation) ; `reviewer` : revue adverse (plans et diffs).
- `doc-maintainer` : maintenance doc **en lot** (plusieurs livraisons, audit + actions) — jamais le HANDOFF (il faut la conversation). Détail : [agents/README.md](agents/README.md).

## Plugins (stack et options — marketplace `claude-setup`)

- Marketplace (une fois) : `/plugin marketplace add kurt83340/claude-Setup`
- n8n → plugin officiel `n8n-mcp-skills` (check-first `claude plugin list` : souvent déjà en user-scope)
- BDD Alembic → `claude plugin install db-migration@claude-setup --scope project`
- Équipe d'agents (opt-in) → `claude plugin install agent-teams@claude-setup --scope project`, puis `/agent-teams:team on` (relance requise) · `off` · `status`. Plugin absent → le dire à l'utilisateur avec cette commande, jamais monter une équipe en silence.

## Façon de travailler

- **Tickets** (projet suivi dans Jira, Linear, GitHub Issues…) : un ticket qu'on commence passe à l'état « en cours » de son outil (In Progress, On track…), puis à « terminé » une fois livré ; jamais directement de « à faire » à « terminé ».
- **Agents** (session principale ; un agent, lui, ne délègue pas) : déléguer au maximum à des agents bornés (lectures larges, relevés, exécutions), qui rendent un résumé court : la session principale orchestre et dure. Agent teams actives → **toujours** un `name` au spawn : l'agent s'ouvre dans son pane tmux et l'utilisateur le voit travailler (sans nom, ou avec l'option `isolation`, il tourne invisible en arrière-plan : son worktree se crée à la main, dans le projet : `git worktree add .claude/worktrees/<nom>`) ; fermé dès son travail fini et débriefé. Sa consigne nomme les skills qu'il charge d'abord avec l'outil `Skill` (sinon il ne lit que les fichiers cités).
- **La session dans son worktree** : quand la session écrit sur une branche à elle (une autre session est active, ou le dossier principal doit rester sur `main`), son worktree se crée aussi dans le projet (`git worktree add .claude/worktrees/<sujet> -b <branche>`), jamais à côté (`../<repo>--<sujet>`), et la session y fait un `cd` : son dossier courant y reste, et la ligne d'état montre sa branche et son worktree. Un `cd` **hors du projet** (autre dépôt, scratchpad, dossier mémoire) ramène la session à son dossier de lancement : y passer par un sous-shell `( cd … && … )` ou par `git -C`. Un autre dépôt piloté depuis cette session (le code d'une app, vu de son dossier de pilotage) se travaille par des agents nommés, chacun dans un worktree `.claude/worktrees/<nom>` de ce dépôt.
- **Enchaîner sans redemander** : plan validé et rien ne bloque → enchaîner les étapes prévues et rendre compte après coup (fait, publié, reste). S'arrêter et demander sur une erreur, une décision qui n'est pas dans le plan, un écart avec ce qui a été montré, ou une action irréversible ou visible de l'extérieur (suppression, push, merge, publication, ouverture d'accès) que l'utilisateur n'a pas déjà autorisée pour ce projet.

## Permissions

- Toute commande `rm` demande l'accord de l'utilisateur (règle `ask` de `settings.json`, même en bypassPermissions) : avant un `rm`, annoncer le chemin, le contenu et la raison.

## Version du template

`.claude/template-version`. Mise à jour des fichiers de méthode (hooks, skills, agents, rules, settings) sans toucher à la doc projet → `/upgrade-template` (merge 3 voies, conflits signalés, jamais d'écrasement silencieux).
