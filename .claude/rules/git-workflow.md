# Git workflow

## Commits — Conventional Commits

Format : `<type>(<scope>): <description>` (+ ` (<CLE>)` avec un outil de tickets)

Types : `feat` (nouvelle feature) · `fix` · `docs` · `refactor` (sans changement de comportement) · `test` ·
`chore` (tooling, deps, config) · `perf`

Exemples :

```
feat(api): add service-layer client for the external API (DEMO-12)
fix(client): handle 429 rate limit with exponential backoff
docs(runbook): add rollback procedure
```

## Branches — une branche = un worktree (`.claude/worktrees/<nom>`) = un ticket

- `main` : prod-ready, protégée ; le dossier principal y reste
- Outil de tickets : `<type>/<CLE>-<00X>-<slug>` (`feature/DEMO-12-004-export-csv`), `<CLE>` = le ticket le plus fin
  servi (en général une PR = un ticket), donc créé avant la branche ; la barre de statut du template la lit
- Sans outil : `<type>/<00X>-<slug>` ; `<00X>-` pour une spec seulement ; branche d'un robot (synchro…) : sans clé
- `<type>` : `feature` (1 spec = 1 branche) · `fix` · `hotfix` (urgence prod : merge direct dans main + tag)

## PR / merge

- 1 spec terminée = 1 PR, titrée comme son commit, clé comprise
- Squash merge (1 commit par feature dans main)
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
