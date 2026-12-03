# Git workflow

## Commits — Conventional Commits

Format : `<type>(<scope>): <description>` (+ ` (<CLE>)` avec un outil de tickets)

Types : `feat` (nouvelle feature) · `fix` · `docs` · `refactor` (sans changement de comportement) · `test` ·
`chore` (tooling, deps, config) · `perf`

Exemple :

```
feat(api): add service-layer client for the external API (DEMO-12)
```

## Branches — un ticket = une PR = une branche ; une branche = un worktree

- `main` : prod-ready, protégée ; le dossier principal y reste
- Outil de tickets : `<type>/<CLE>-<00X>-<slug>` (`feature/DEMO-12-004-export-csv`), `<CLE>` = clé telle que l'outil
  l'écrit (forme `PROJET-123`) du ticket le plus fin servi, créé avant la branche ; la barre de statut la lit.
  Sans outil de tickets : `<type>/<00X>-<slug>`
- Plusieurs agents sur un ticket : sous-branches `<branche>--<x>` (même clé, un worktree chacune), fusionnées dans celle du ticket
- `<00X>-` pour une spec seulement ; branche d'un robot (synchro…) : sans clé
- `<type>` : `feature` (une spec `00X` ; livrée en plusieurs PR → une branche, un ticket et une PR par morceau, même `00X`)
  · `fix` · `hotfix` (urgence prod : merge direct dans main + tag)

## PR / merge

- Titre = sujet du commit, clé comprise ; squash merge (1 commit par PR)
- Description PR : lien vers `specs/00X-*/spec.md`
- CI verte obligatoire (tests + lint + type check) — si le projet a une CI

## Tags

- Tag sur main après chaque déploiement prod : `vYYYY.MM.DD-HHMM`
- Pas de SemVer (projet client, pas une lib)

## Interdictions

- ❌ Force push sur main (jamais)
- ❌ Commit direct sur main (toujours PR)
- ❌ Skip CI hooks (`--no-verify`) — si ça casse, fixer le hook
- ❌ Credentials commitées — garde-fou gitleaks en pre-commit (`.pre-commit-config.yaml`,
  à activer par clone : `pre-commit install`) ; `git add` sur des chemins explicites, jamais `git add .` à l'aveugle
