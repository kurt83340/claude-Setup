#!/usr/bin/env python3
"""Barre de statut de Claude Code, sur trois lignes (JSON de Claude Code sur l'entrée standard).

Ligne 1 : dépôt │ ⎇ branche (* si fichiers suivis modifiés) │ 🌳 worktree │ PR
Ligne 2 : tickets Jira, du plus large au plus fin, et leurs ⚠ (absente sans réglages ou hors git)
Ligne 3 : contexte │ modèle · effort │ limite des 5 h │ semaine │ coût │ lignes ajoutées et retirées

Dépôt, branche et worktree se lisent depuis `workspace.current_dir` (`git -C`), jamais depuis
`project_dir` : un `cd` dans un worktree ou dans un dépôt imbriqué est suivi. Les tickets viennent
du cache de tickets.py (jamais de Jira) ; sans fichier de réglages, la barre n'a pas de partie
ticket. Champs : https://code.claude.com/docs/en/statusline.md
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tickets  # noqa: E402

RST, DIM, BOLD = "\033[0m", "\033[2m", "\033[1m"
CYAN, YELLOW, GREEN, RED, MAGENTA, WHITE = (f"\033[{n}m" for n in (36, 33, 32, 31, 35, 37))
ORANGE = "\033[38;2;255;158;100m"
BAR = f"{DIM} │ {RST}"
SEP = f"{DIM} › {RST}"
# Espace insécable après une jauge : WezTerm agrandit un symbole carré suivi d'une espace simple
# (allow_square_glyphs_to_overflow_width, « WhenFollowedBySpace » par défaut).
NBSP = " "
JOURS = ("lun.", "mar.", "mer.", "jeu.", "ven.", "sam.", "dim.")
ETATS_PR = {"approved": " validée", "pending": " en revue", "changes_requested": " à corriger",
            "draft": " brouillon"}
GIT_ENV = dict(os.environ, GIT_OPTIONAL_LOCKS="0", LC_ALL="C")


def lien(url: str, texte: str) -> str:
    """Lien cliquable OSC 8."""
    return f"\033]8;;{url}\033\\{texte}\033]8;;\033\\"


def pourcent(v) -> int | None:
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return None


def couleur(p: int) -> str:
    return RED if p >= 80 else YELLOW if p >= 50 else GREEN


def jauge(p: int) -> str:
    plein = min(8, max(0, (p * 8 + 50) // 100))
    return "▰" * plein + "▱" * (8 - plein)


def mesure(nom: str, v) -> str:
    p = pourcent(v)
    return f"{DIM}{nom}{RST} {couleur(p)}{jauge(p)}{NBSP}{p} %{RST}"


def heure(t) -> str:
    try:
        return time.strftime("%H:%M", time.localtime(float(t)))
    except (TypeError, ValueError, OverflowError, OSError):
        return ""


def jour(t) -> str:
    try:
        return f"{JOURS[time.localtime(float(t)).tm_wday]} {heure(t)}"
    except (TypeError, ValueError, OverflowError, OSError):
        return ""


# ── git (depuis le dossier courant de la session) ──────────────────────────────────────────


def git(cwd: str, *args: str, delai: float = 2.0) -> str | None:
    try:
        r = subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True,
                           timeout=delai, env=GIT_ENV)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout if r.returncode == 0 else None


def nom_origin(commun: Path) -> str | None:
    """Nom du dépôt d'après l'URL du remote `origin` (lu dans la config, sans processus)."""
    try:
        lignes = (commun / "config").read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return None
    dans = False
    for ligne in lignes:
        s = ligne.strip()
        if s.startswith("["):
            dans = re.fullmatch(r'\[\s*remote\s+"origin"\s*\]', s, re.I) is not None
        elif dans:
            m = re.match(r"url\s*=\s*(.+)$", s, re.I)
            if m:
                url = m.group(1).strip().strip('"').rstrip("/")
                nom = re.split(r"[/:]", url)[-1]
                nom = nom[:-4] if nom.endswith(".git") else nom
                return nom or None
    return None


def branche_par_head(gitdir: str) -> tuple[str, bool]:
    """Branche lue dans le fichier HEAD, sans processus (« ? » si illisible ou reftable)."""
    try:
        tete = (Path(gitdir) / "HEAD").read_text(encoding="utf-8").strip()
    except OSError:
        return "?", False
    if tete.startswith("ref: refs/heads/") and not tete.endswith("/.invalid"):
        return tete[16:], False
    if re.fullmatch(r"[0-9a-f]{40,64}", tete):
        return tete[:7], True
    return "?", False


def infos_git(cwd: str) -> dict | None:
    out = git(cwd, "rev-parse", "--path-format=absolute", "--show-toplevel", "--git-dir",
              "--git-common-dir")
    if not out or len(out.splitlines()) < 3:
        return None
    sommet, gitdir, commun = out.splitlines()[:3]
    commun_p = Path(commun)
    depot = nom_origin(commun_p)
    if not depot:
        depot = commun_p.parent.name if commun_p.name == ".git" else commun_p.name.removesuffix(".git")
    principal = os.path.realpath(gitdir) == os.path.realpath(commun)
    info = {"sommet": sommet, "depot": depot, "worktree": "principal" if principal else Path(sommet).name,
            "branche": None, "detache": False, "sale": False}
    st = git(cwd, "status", "--porcelain=v2", "--branch", "--untracked-files=no")
    if st is None:  # délai dépassé (gros dépôt, poste chargé) : la branche sans l'état des fichiers
        info["branche"], info["detache"] = branche_par_head(gitdir)
        return info
    oid = ""
    for ligne in st.splitlines():
        if ligne.startswith("# branch.oid "):
            oid = ligne[13:].strip()
        elif ligne.startswith("# branch.head "):
            info["branche"] = ligne[14:].strip()
        elif ligne and not ligne.startswith("#"):
            info["sale"] = True
    if info["branche"] == "(detached)":
        info["detache"] = True
        info["branche"] = oid[:7] if oid and oid != "(initial)" else "?"
    return info


def messages_hors_defaut(cwd: str) -> str | None:
    """Messages des commits de HEAD absents de la branche par défaut du remote (`origin/HEAD`).
    None si `origin/HEAD` manque : on ne devine pas `main`."""
    base = git(cwd, "symbolic-ref", "-q", "refs/remotes/origin/HEAD")
    if not base or not base.strip():
        return None
    return git(cwd, "log", "--no-color", "--format=%B", "-n", "200", "HEAD", "--not", base.strip(), "--")


# ── Tickets ────────────────────────────────────────────────────────────────────────────────


def partie_tickets(r: tickets.Reglages, cwd: str, g: dict) -> str:
    branche = "" if g["detache"] else (g["branche"] or "")
    m = r.motif.search(branche)
    racine = tickets.racine_declaree(r, g["sommet"])
    cle = m.group(0) if m else racine
    if not cle:
        return ""
    c = tickets.lire_chaine(r, cle, racine)
    if c.a_rafraichir:
        tickets.lancer_rafraichissement(r, c.a_rafraichir, racine)

    morceaux = [] if c.complete else [f"{YELLOW}?{RST}"]
    morceaux += [f"{ORANGE}{r.icone(t)} {lien(r.lien(k), k)}{RST}" for k, t in c.niveaux]
    s = SEP.join(morceaux)
    if c.erreur:
        s += f" {DIM}(jira : {c.erreur}){RST}"

    alertes = []
    if c.complete:
        haut = c.niveaux[0][0] if c.niveaux else None
        if racine and haut and haut != racine:
            alertes.append(f"{r.libelle_racine()} du dépôt : {lien(r.lien(racine), racine)}")
        msgs = messages_hors_defaut(cwd)
        if msgs:
            chaine = {k for k, _ in c.niveaux} | ({racine} if racine else set())
            hors = [k for k in tickets.cles_dans(r, msgs) if k not in chaine]
            if hors:
                vus = ", ".join(lien(r.lien(k), k) for k in hors[:3]) + (" …" if len(hors) > 3 else "")
                alertes.append(f"commits : {vus}")
    for a in alertes:
        s += f" {RED}⚠ {a}{RST}"
    return s


# ── Rendu ──────────────────────────────────────────────────────────────────────────────────


def rendre(d: dict) -> str:
    """Ligne 1 : git et PR. Ligne 2 : les tickets et leurs ⚠ (absente sans réglages ou hors git).
    Ligne 3 : la jauge de contexte en tête, puis modèle, limites, coût, lignes."""
    ws = d.get("workspace") or {}
    cwd = ws.get("current_dir") or d.get("cwd") or os.getcwd()
    g = infos_git(cwd)

    t = ""
    if g:
        l1 = [f"{CYAN}{BOLD}{g['depot']}{RST}",
              f"{YELLOW}⎇ {g['branche']}{'*' if g['sale'] else ''}{RST}",
              f"{MAGENTA}🌳 {g['worktree']}{RST}"]
        try:
            r = tickets.charger_reglages()
            t = partie_tickets(r, cwd, g) if r else ""
        except tickets.ReglagesInvalides as e:
            t = f"{RED}⚠ réglages tickets : {e}{RST}"
        except Exception:
            t = f"{RED}⚠ tickets : erreur interne{RST}"
    else:
        maison = str(Path.home())
        court = "~" + cwd[len(maison):] if cwd == maison or cwd.startswith(maison + "/") else cwd
        l1 = [f"{CYAN}{BOLD}{court}{RST}"]

    pr = d.get("pr") or {}
    if pr.get("number"):
        texte = f"PR #{pr['number']}{ETATS_PR.get(pr.get('review_state') or '', '')}"
        l1.append(f"{WHITE}{lien(pr['url'], texte) if pr.get('url') else texte}{RST}")

    # Ligne 3 : le contexte en tête
    ctx = (d.get("context_window") or {}).get("used_percentage")
    l3 = [mesure("contexte", ctx) if pourcent(ctx) is not None else f"{DIM}contexte –{RST}"]
    modele = f"{WHITE}{BOLD}{(d.get('model') or {}).get('display_name') or '?'}{RST}"
    effort = (d.get("effort") or {}).get("level")
    if effort:
        modele += f" {DIM}·{RST} {MAGENTA}{effort}{RST}"
    elif (d.get("thinking") or {}).get("enabled"):
        modele += f" {DIM}·{RST} {MAGENTA}réflexion{RST}"
    l3.append(modele)
    rl = d.get("rate_limits") or {}
    cinq, sem = rl.get("five_hour") or {}, rl.get("seven_day") or {}
    limites = []
    if pourcent(cinq.get("used_percentage")) is not None:
        s = mesure("5 h", cinq["used_percentage"])
        if heure(cinq.get("resets_at")):
            s += f" {DIM}→ {heure(cinq['resets_at'])}{RST}"
        limites.append(s)
    if pourcent(sem.get("used_percentage")) is not None:
        s = mesure("semaine", sem["used_percentage"])
        if jour(sem.get("resets_at")):
            s += f" {DIM}→ {jour(sem['resets_at'])}{RST}"
        limites.append(s)
    l3 += limites or [f"{DIM}limites 5 h et semaine : pas encore reçues{RST}"]
    cout = (d.get("cost") or {}).get("total_cost_usd") or 0
    if isinstance(cout, (int, float)) and cout > 0:
        l3.append(f"{GREEN}{cout:.2f} $".replace(".", ",") + RST)
    ajout = (d.get("cost") or {}).get("total_lines_added") or 0
    retrait = (d.get("cost") or {}).get("total_lines_removed") or 0
    if ajout or retrait:
        l3.append(f"{GREEN}+{ajout}{RST} {RED}−{retrait}{RST}")
    return "\n".join([BAR.join(l1)] + ([t] if t else []) + [BAR.join(l3)])


def main() -> int:
    try:
        d = json.loads(sys.stdin.read() or "{}")
        if not isinstance(d, dict):
            d = {}
    except ValueError:
        d = {}
    try:
        sortie = rendre(d)
    except Exception:  # jamais une trace ni une barre vide
        sortie = f"{RED}⚠ barre de statut : erreur interne{RST}"
    sys.stdout.buffer.write(sortie.encode("utf-8"))  # UTF-8 quelle que soit la locale
    return 0


if __name__ == "__main__":
    sys.exit(main())
