#!/usr/bin/env python3
"""Régression de la barre de statut (statusline/) : git, tickets Jira, rendu, durée.

Git (depuis `workspace.current_dir`, jamais `project_dir`) : dépôt principal, fichiers modifiés,
sous-dossier, worktree lié, HEAD détaché, dépôt imbriqué (les deux côtés), chemins avec espaces,
dépôt sans commit, dossier hors git. Tickets : un faux Jira HTTP local (réponses calquées sur
GET /rest/api/3/issue/{cle} : `key`, `fields.issuetype.name`, `fields.parent.key`), un faux
`.netrc` dans un HOME temporaire ; 3 niveaux, 2 niveaux, formes de branche de la convention
(`<type>/<CLE>-<00X>-<slug>`, suffixe de teammate `--<x>`, branche sans clé avec des chiffres),
branche sans clé, racine différente (⚠), clé de commit hors chaîne (⚠), type absent des réglages,
404, 401, lent, muet, injoignable, redirection refusée, cache chaud puis périmé, verrou déjà pris,
réglages absents ou faux, jeton jamais écrit, rafraîchisseur qui survit à la barre.

Rendu (choix du 2026-12-03) : ligne 1 git et PR, ligne 2 les tickets seuls (absente sans réglages
ou hors git, jamais vide), ligne 3 la jauge de contexte en tête puis modèle, limites, coût, lignes.
Les autres contrôles portent sur des SEGMENTS (texte entre deux « │ », toutes lignes confondues).
Durée : la barre rend la main vite, cache chaud comme froid (médianes affichées).

Environnement construit de zéro (HOME, cache, git sans config globale) : rien du poste n'est lu.
Stdlib pur. Usage : python3 test/test_statusline.py   (exit 0 = vert ; git requis)
"""
import base64
import fcntl
import http.server
import json
import os
import re
import signal
import socket
import statistics
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True  # pas de __pycache__ dans statusline/ du dépôt
BARRE = ROOT / "statusline" / "statusline.py"
PASS = FAIL = 0

ANSI = re.compile(r"\x1b\]8;;[^\x1b]*\x1b\\|\x1b\[[0-9;]*m")
SITE = "https://exemple.atlassian.net"
LOGIN, JETON = "robot@exemple.invalid", "jeton-factice-0451"
AUTH = "Basic " + base64.b64encode(f"{LOGIN}:{JETON}".encode()).decode()

# Faux Jira : clé → (type, parent). DEMO-40 a un type absent des réglages.
ISSUES = {
    "DEMO-1": ("Epic", None), "DEMO-2": ("Epic", None), "DEMO-7": ("Story", "DEMO-1"),
    "DEMO-12": ("Sub-task", "DEMO-7"), "DEMO-20": ("Story", "DEMO-1"), "DEMO-30": ("Story", "DEMO-2"),
    "DEMO-40": ("Bug", "DEMO-1"), "DEMO-70": ("Story", "DEMO-1"), "DEMO-71": ("Story", "DEMO-1"),
}
LENTS = {"DEMO-70": 4.0, "DEMO-71": 2.5}  # secondes avant de répondre (bien au-dessus d'un rendu)
REFUSES = {"DEMO-60"}  # 401
REDIRIGES = {"DEMO-80"}  # 302 vers un autre hôte
CHAINE_12 = "🎯 DEMO-1 › 🏁 DEMO-7 › ✅ DEMO-12"


def ok(label, cond, vu=None):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  ✅ {label}")
    else:
        FAIL += 1
        print(f"  ❌ {label}" + (f"\n     vu : {vu!r}" if vu is not None else ""))


def visible(s):
    return ANSI.sub("", s)


def segments(vis):
    return [s for ligne in vis.split("\n") for s in ligne.split(" │ ")]


class Serveur(http.server.ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, autre=None):
        super().__init__(("127.0.0.1", 0), Gestion)
        self.appels, self.auths, self.autre = {}, [], autre
        threading.Thread(target=self.serve_forever, daemon=True).start()

    @property
    def url(self):
        return f"http://127.0.0.1:{self.server_address[1]}"

    def handle_error(self, request, client_address):
        pass  # client parti (délai dépassé) : sans bruit


class Gestion(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def envoyer(self, code, corps=None, entetes=()):
        self.send_response(code)
        for k, v in entetes:
            self.send_header(k, v)
        data = json.dumps(corps or {}).encode()
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        s = self.server
        m = re.match(r"^/rest/api/3/issue/([A-Z]+-\d+)\?fields=([a-z,]+)$", self.path)
        cle = m.group(1) if m else self.path
        s.appels[cle] = s.appels.get(cle, 0) + 1
        s.auths.append(self.headers.get("Authorization"))
        if not m or self.headers.get("Authorization") != AUTH or cle in REFUSES:
            return self.envoyer(401, {"errorMessages": ["Client must be authenticated"]})
        time.sleep(LENTS.get(cle, 0))
        if cle in REDIRIGES and s.autre:
            return self.envoyer(302, {}, [("Location", f"{s.autre.url}/rest/api/3/issue/{cle}")])
        if cle not in ISSUES:
            return self.envoyer(404, {"errorMessages": ["Issue does not exist"], "errors": {}})
        typ, parent = ISSUES[cle]
        champs = {"summary": f"Ticket fictif {cle}", "issuetype": {"id": "1", "name": typ},
                  "status": {"name": "En cours"}}
        if parent:
            champs["parent"] = {"id": "9", "key": parent, "fields": {"summary": "Parent fictif"}}
        self.envoyer(200, {"id": "10001", "key": cle, "self": f"{s.url}/x", "fields": champs})


def attendre(cond, delai=8.0):
    fin = time.monotonic() + delai
    while time.monotonic() < fin:
        if cond():
            return True
        time.sleep(0.05)
    return cond()


tmp_obj = tempfile.TemporaryDirectory(prefix="barre-statut ")
tmp = Path(tmp_obj.name)
base = tmp / "essais barre"  # espace dans tous les chemins
home = tmp / "home"
(home / ".claude").mkdir(parents=True)
(home / ".netrc").write_text(f"machine 127.0.0.1\n  login {LOGIN}\n  password {JETON}\n", encoding="utf-8")
(home / ".netrc").chmod(0o600)
jira, espion = Serveur(), Serveur()
jira.autre = espion
ENV = {
    "PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(home), "LANG": "C.UTF-8", "TZ": "UTC",
    "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CEILING_DIRECTORIES": str(tmp),
    "GIT_AUTHOR_NAME": "Essai", "GIT_AUTHOR_EMAIL": "essai@exemple.invalid",
    "GIT_COMMITTER_NAME": "Essai", "GIT_COMMITTER_EMAIL": "essai@exemple.invalid",
    "CLAUDE_STATUSLINE_JIRA_API": jira.url, "PYTHONDONTWRITEBYTECODE": "1",
}
SORTIES = []  # tout ce que la barre a écrit (contrôle du jeton)


def git(cwd, *args):
    r = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, env=ENV)
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} : {r.stderr}")
    return r.stdout.strip()


def barre(cwd, projet=None, env=None, **champs):
    d = {"workspace": {"current_dir": str(cwd), "project_dir": str(projet or cwd)},
         "model": {"display_name": "Opus"}, "effort": {"level": "high"},
         "context_window": {"used_percentage": 42.6},
         "rate_limits": {"five_hour": {"used_percentage": 55, "resets_at": 1767225600},
                         "seven_day": {"used_percentage": 12, "resets_at": 1767225600}},
         "cost": {"total_cost_usd": 4.2, "total_lines_added": 120, "total_lines_removed": 8}}
    d.update(champs)
    t0 = time.monotonic()
    r = subprocess.run([sys.executable, "-S", str(BARRE)], input=json.dumps(d), capture_output=True,
                       encoding="utf-8", env=env or ENV, timeout=30)
    dt = time.monotonic() - t0
    SORTIES.extend([r.stdout, r.stderr])
    return r.stdout, visible(r.stdout), r.stderr, dt


def segs(cwd, **k):
    return segments(barre(cwd, **k)[1])


def git_vu(s, depot, branche, worktree):
    """Les trois segments git, dans cet ordre (dépôt, branche, worktree)."""
    try:
        i = s.index(depot)
    except ValueError:
        return False
    return s[i + 1:i + 3] == [f"⎇ {branche}", f"🌳 {worktree}"]


def depot(chemin, cle_racine=None):
    chemin.mkdir(parents=True)
    git(chemin, "init", "-q", "-b", "main")
    (chemin / "README.md").write_text("# essai\n", encoding="utf-8")
    if cle_racine:
        (chemin / ".claude").mkdir()
        (chemin / ".claude" / "jira.toml").write_text(f'action = "{cle_racine}"\n', encoding="utf-8")
    git(chemin, "add", "-A")
    git(chemin, "commit", "-q", "-m", "init")
    return chemin


def avec_origin(chemin, nom):
    nu = base / "remotes" / f"{nom}.git"
    nu.parent.mkdir(parents=True, exist_ok=True)
    git(base, "clone", "-q", "--bare", str(chemin), str(nu))
    git(chemin, "remote", "add", "origin", str(nu))
    git(chemin, "fetch", "-q", "origin")
    git(chemin, "remote", "set-head", "origin", "main")
    return nu


try:
    # ── Git, sans réglages ─────────────────────────────────────────────────────────────────
    print("== git (sans réglages : aucune partie ticket) ==")
    A = depot(base / "projet-a", "DEMO-1")
    avec_origin(A, "projet-a")
    brut, vis, err, _ = barre(A)
    s = segments(vis)
    ok("dépôt principal : « projet-a │ ⎇ main │ 🌳 principal »", git_vu(s, "projet-a", "main", "principal"), s)
    ok("sans réglages : ni ticket, ni « ? », ni cache créé",
       "DEMO" not in vis and "?" not in vis and not (home / ".cache").exists())
    lignes = [l.split(" │ ") for l in vis.split("\n")]
    JAUGES = ["contexte ▰▰▰▱▱▱▱▱ 42 %", "Opus · high", "5 h ▰▰▰▰▱▱▱▱ 55 % → 00:00",
              "semaine ▰▱▱▱▱▱▱▱ 12 % → jeu. 00:00", "4,20 $", "+120 −8"]
    ok("sans réglages : deux lignes (git, jauges), pas de ligne de tickets, rien sur stderr",
       lignes == [["projet-a", "⎇ main", "🌳 principal"], JAUGES] and err == "", lignes)
    ok("ligne des jauges : contexte en tête, puis modèle · effort, 5 h, semaine, coût, lignes",
       lignes[-1] == JAUGES, lignes[-1])

    (A / "brouillon.txt").write_text("x", encoding="utf-8")
    ok("fichier non suivi seul : pas de « * »", "⎇ main" in segs(A))
    (A / "README.md").write_text("# modifié\n", encoding="utf-8")
    ok("fichier suivi modifié : « ⎇ main* »", "⎇ main*" in segs(A))
    git(A, "checkout", "-q", "--", "README.md")

    sous = A / "src" / "profond"
    sous.mkdir(parents=True)
    ok("sous-dossier : même dépôt, même branche", git_vu(segs(sous), "projet-a", "main", "principal"))

    w1 = A / ".claude" / "worktrees" / "w1"
    git(A, "worktree", "add", "-q", str(w1), "-b", "feature/DEMO-12-001-essai")
    ok("worktree lié (current_dir ≠ project_dir) : « ⎇ feature/DEMO-12-001-essai │ 🌳 w1 »",
       git_vu(segs(w1, projet=A), "projet-a", "feature/DEMO-12-001-essai", "w1"))

    det = A / ".claude" / "worktrees" / "det"
    git(A, "worktree", "add", "-q", "--detach", str(det), "HEAD")
    court = git(A, "rev-parse", "--short=7", "HEAD")
    ok(f"HEAD détaché : « ⎇ {court} │ 🌳 det »", git_vu(segs(det), "projet-a", court, "det"))
    sys.path.insert(0, str(BARRE.parent))
    import statusline as sl  # repli quand `git status` dépasse son délai : HEAD lu sans processus

    ok("repli sur le fichier HEAD : branche d'un worktree, puis HEAD détaché",
       sl.branche_par_head(git(w1, "rev-parse", "--absolute-git-dir")) == ("feature/DEMO-12-001-essai", False)
       and sl.branche_par_head(git(det, "rev-parse", "--absolute-git-dir")) == (court, True))

    P = depot(base / "pilotage essai")
    B = depot(base / "sources" / "app-demo", "DEMO-2")
    nu_b = avec_origin(B, "app-demo")
    git(P, "clone", "-q", str(nu_b), "app")
    (P / ".git" / "info" / "exclude").write_text("/app/\n", encoding="utf-8")
    app = P / "app"
    (app / "README.md").write_text("# imbriqué modifié\n", encoding="utf-8")
    ok("dépôt imbriqué, côté intérieur : nom du remote « app-demo », sa branche, modifié",
       git_vu(segs(app, projet=P), "app-demo", "main*", "principal"))
    ok("dépôt imbriqué, côté extérieur : « pilotage essai », non marqué « * »",
       git_vu(segs(P), "pilotage essai", "main", "principal"))
    ok("chemins avec espaces (dossier temporaire, « essais barre », « pilotage essai ») : tout ce qui précède",
       " " in str(tmp) and " " in str(A) and " " in str(P))

    neuf = base / "neuf"
    neuf.mkdir()
    git(neuf, "init", "-q", "-b", "main")
    ok("dépôt sans commit : « ⎇ main »", git_vu(segs(neuf), "neuf", "main", "principal"))

    hors = base / "hors git"
    hors.mkdir()
    s = segs(hors)
    ok("hors git : le chemin, sans branche ni worktree", str(hors) in s and not any("⎇" in x for x in s), s)
    perso = home / "notes perso"
    perso.mkdir()
    ok("hors git sous HOME : « ~/notes perso »", "~/notes perso" in segs(perso))

    brut, vis, _, _ = barre(A, pr={"number": 12, "url": "https://exemple.invalid/pr/12", "review_state": "pending"})
    ok("PR : « PR #12 en revue », lien cliquable",
       "PR #12 en revue" in segments(vis) and "\x1b]8;;https://exemple.invalid/pr/12\x1b\\" in brut)

    # ── Tickets ────────────────────────────────────────────────────────────────────────────
    print("\n== tickets (faux Jira local) ==")
    cache = home / ".cache" / "claude-statusline"
    reglages = home / ".claude" / "statusline.toml"
    reglages.write_text(f"""[jira]
site = "{SITE}"
motif = '\\bDEMO-\\d+\\b'
delai = 0.5

[cache]
dossier = "{cache}"
duree_ticket = 600
duree_echec = 120

[types]
"Epic" = {{ libelle = "Projet", icone = "🎯", racine = true }}
"Story" = {{ libelle = "Jalon", icone = "🏁" }}
"Sub-task" = {{ libelle = "Tâche", icone = "✅" }}
""", encoding="utf-8")
    hote = re.sub(r"[^A-Za-z0-9.-]", "_", jira.url.split("://")[1])

    def entree(cle, dossier=cache / hote):
        try:
            return json.loads((dossier / f"{cle}.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None

    brut, vis, _, dt = barre(w1, projet=A)
    ok(f"cache froid : « ? › 🎫 DEMO-12 », rendu en {dt * 1000:.0f} ms", "? › 🎫 DEMO-12" in segments(vis))
    ok("3 niveaux remontés en arrière-plan (DEMO-12 → DEMO-7 → DEMO-1)", attendre(lambda: entree("DEMO-1")))
    brut, vis, _, _ = barre(w1, projet=A)
    ok(f"3 niveaux : « {CHAINE_12} », sans ⚠", CHAINE_12 in segments(vis) and "⚠" not in vis, segments(vis))
    lignes = [l.split(" │ ") for l in barre(w1, projet=A, pr={"number": 12, "review_state": "draft"})[1].split("\n")]
    ok("trois lignes : git et PR, puis les tickets seuls, puis les jauges (contexte en tête)",
       lignes == [["projet-a", "⎇ feature/DEMO-12-001-essai", "🌳 w1", "PR #12 brouillon"], [CHAINE_12], JAUGES],
       lignes)
    ok("hors git, même avec des réglages : pas de ligne de tickets (git, puis jauges)",
       [l.split(" │ ") for l in barre(hors)[1].split("\n")] == [[str(hors)], JAUGES])
    ok("chaque clé est un lien OSC 8 vers le site réglé",
       all(f"\x1b]8;;{SITE}/browse/{k}\x1b\\{k}\x1b]8;;\x1b\\" in brut for k in ("DEMO-1", "DEMO-7", "DEMO-12")))
    ok("API : la racine Epic arrête la remontée, une lecture par clé",
       jira.appels == {"DEMO-12": 1, "DEMO-7": 1, "DEMO-1": 1}, jira.appels)
    barre(w1, projet=A)
    time.sleep(0.3)
    ok("cache chaud : aucun nouvel appel", sum(jira.appels.values()) == 3)

    def branche(nom):
        w = A / ".claude" / "worktrees" / nom.split("/")[-1]
        git(A, "worktree", "add", "-q", str(w), "-b", nom)
        return w

    w2 = branche("feature/DEMO-20-002-deux")
    barre(w2)
    attendre(lambda: entree("DEMO-20"))
    ok("2 niveaux : « 🎯 DEMO-1 › 🏁 DEMO-20 », la racine déjà en cache n'est pas relue",
       "🎯 DEMO-1 › 🏁 DEMO-20" in segs(w2) and jira.appels["DEMO-1"] == 1)

    ok("branche sans clé (main) : la racine du dépôt seule « 🎯 DEMO-1 »", "🎯 DEMO-1" in segs(A))
    neuve = tmp / "reglages-racine-froide.toml"
    neuve.write_text(reglages.read_text(encoding="utf-8").replace(str(cache), str(tmp / "cache-racine")),
                     encoding="utf-8")
    env = dict(ENV, CLAUDE_STATUSLINE_CONFIG=str(neuve))
    s = segs(A, env=env)
    ok("racine du dépôt pas encore lue : « 🎫 DEMO-1 », sans « ? » (rien au-dessus de la racine)",
       "🎫 DEMO-1" in s and not any("?" in x for x in s), s)
    ok("puis lue : « 🎯 DEMO-1 »",
       attendre(lambda: (entree("DEMO-1", tmp / "cache-racine" / hote) or {}).get("ok")) and "🎯 DEMO-1" in segs(A, env=env))
    R = depot(base / "racine fausse", "DEMO-55")
    barre(R)
    attendre(lambda: entree("DEMO-55"))
    s = segs(R)
    ok("racine déclarée introuvable : « 🎫 DEMO-55 (jira : 404) », sans « ? »",
       "🎫 DEMO-55 (jira : 404)" in s and not any("?" in x for x in s), s)
    for nom in ("feature/DEMO-12-004-export-csv", "feature/DEMO-12-004-export-csv--t1"):
        ok(f"convention « {nom} » : clé DEMO-12", CHAINE_12 in segs(branche(nom)))
    s = segs(branche("feature/004-export-csv"))
    ok("« feature/004-export-csv » : aucune clé, la racine du dépôt seule",
       "🎯 DEMO-1" in s and not any("›" in x for x in s), s)

    w3 = branche("feature/DEMO-30-003-autre")
    barre(w3)
    attendre(lambda: entree("DEMO-2"))
    s = segs(w3)
    ok("racine différente : « 🎯 DEMO-2 › 🏁 DEMO-30 ⚠ Projet du dépôt : DEMO-1 »",
       "🎯 DEMO-2 › 🏁 DEMO-30 ⚠ Projet du dépôt : DEMO-1" in s, s)

    (w1 / "a.txt").write_text("a\n", encoding="utf-8")
    git(w1, "add", "a.txt")
    git(w1, "commit", "-q", "-m", "feat: essai (DEMO-7)", "-m", "Voir aussi DEMO-99 et DEMO-12.")
    s = segs(w1, projet=A)
    ok("clé de commit hors chaîne : « ⚠ commits : DEMO-99 » (DEMO-7 et DEMO-12 tus)",
       f"{CHAINE_12} ⚠ commits : DEMO-99" in s, s)
    C = depot(base / "sans remote")
    git(C, "switch", "-q", "-c", "feature/DEMO-12-x")
    (C / "b.txt").write_text("b\n", encoding="utf-8")
    git(C, "add", "b.txt")
    git(C, "commit", "-q", "-m", "fix: DEMO-99")
    s = segs(C)
    ok("sans origin/HEAD : pas de contrôle des commits (rien de deviné)",
       CHAINE_12 in s and not any("⚠" in x for x in s), s)

    barre(app, projet=P)
    attendre(lambda: entree("DEMO-2"))
    ok("dépôt imbriqué : l'intérieur lit son propre .claude/jira.toml (« 🎯 DEMO-2 »)",
       "🎯 DEMO-2" in segs(app, projet=P))
    ok("dépôt imbriqué : l'extérieur, sans jira.toml, n'a aucune partie ticket", "DEMO" not in barre(P)[1])

    w404 = branche("feature/DEMO-50-absent")
    barre(w404)
    attendre(lambda: entree("DEMO-50"))
    ok("404 : « ? › 🎫 DEMO-50 (jira : 404) »", "? › 🎫 DEMO-50 (jira : 404)" in segs(w404))
    barre(w404)
    time.sleep(0.3)
    ok("404 en cache négatif : pas de nouvel appel", jira.appels.get("DEMO-50") == 1)

    w401 = branche("feature/DEMO-60-refuse")
    barre(w401)
    attendre(lambda: entree("DEMO-60"))
    ok("401 : « (jira : 401) », mis en cache", "? › 🎫 DEMO-60 (jira : 401)" in segs(w401))
    barre(w401)
    time.sleep(0.3)
    ok("401 en cache négatif : pas de nouvel appel", jira.appels.get("DEMO-60") == 1)

    wlent = branche("feature/DEMO-70-lent")
    _, _, _, dt = barre(wlent)
    ok(f"Jira lent (4 s, délai réglé 0,5 s) : la barre rend la main en {dt * 1000:.0f} ms", dt < 3.0)
    attendre(lambda: entree("DEMO-70"))
    ok("Jira lent : « (jira : délai) », mis en cache", "? › 🎫 DEMO-70 (jira : délai)" in segs(wlent))

    wbug = branche("feature/DEMO-40-bug")
    verrou = cache / hote / "DEMO-40.lock"
    fd = os.open(verrou, os.O_RDWR | os.O_CREAT, 0o600)
    fcntl.flock(fd, fcntl.LOCK_EX)
    s = segs(wbug)
    time.sleep(1.0)
    ok("verrou déjà pris : aucun appel, « ? › 🎫 DEMO-40 »", "? › 🎫 DEMO-40" in s and "DEMO-40" not in jira.appels)
    os.close(fd)
    barre(wbug)
    attendre(lambda: entree("DEMO-40"))
    ok("verrou relâché : rafraîchi ; type absent des réglages → icône neutre « 🎯 DEMO-1 › 🎫 DEMO-40 »",
       "🎯 DEMO-1 › 🎫 DEMO-40" in segs(wbug))

    vieux = entree("DEMO-7")
    vieux["lu_a"] -= 10_000
    (cache / hote / "DEMO-7.json").write_text(json.dumps(vieux), encoding="utf-8")
    ok("cache périmé : l'ancienne valeur reste affichée pendant le rafraîchissement",
       any(x.startswith(CHAINE_12) for x in segs(w1, projet=A)))
    ok("cache périmé : relu en arrière-plan",
       attendre(lambda: (entree("DEMO-7") or {}).get("lu_a", 0) > vieux["lu_a"] + 5000))
    ok("cache périmé : seul DEMO-7 est relu", jira.appels["DEMO-7"] == 2 and jira.appels["DEMO-12"] == 1, jira.appels)

    wredir = branche("feature/DEMO-80-redirige")
    barre(wredir)
    attendre(lambda: entree("DEMO-80"))
    ok("redirection refusée : « (jira : redirection) », l'autre hôte n'a rien reçu",
       "? › 🎫 DEMO-80 (jira : redirection)" in segs(wredir) and not espion.appels)

    # Jira muet (accepte la connexion, ne répond jamais) et injoignable (port fermé)
    muet = socket.socket()
    muet.bind(("127.0.0.1", 0))
    muet.listen(8)
    ferme = socket.socket()
    ferme.bind(("127.0.0.1", 0))
    port_ferme = ferme.getsockname()[1]
    ferme.close()
    for nom, port, code in (("muet", muet.getsockname()[1], "délai"), ("injoignable", port_ferme, "réseau")):
        env = dict(ENV, CLAUDE_STATUSLINE_JIRA_API=f"http://127.0.0.1:{port}")
        _, _, _, dt = barre(w1, projet=A, env=env)
        d = cache / f"127.0.0.1_{port}"
        attendre(lambda: entree("DEMO-12", d))
        ok(f"Jira {nom} : rendu en {dt * 1000:.0f} ms, puis « ? › 🎫 DEMO-12 (jira : {code}) »",
           any(x.startswith(f"? › 🎫 DEMO-12 (jira : {code})") for x in segs(w1, projet=A, env=env)))
    muet.close()

    # Rafraîchisseur détaché : la barre rend la main sans attendre, et son groupe tué ne l'emporte pas.
    autre = tmp / "reglages-detache.toml"
    autre.write_text(reglages.read_text(encoding="utf-8").replace(str(cache), str(tmp / "cache-detache"))
                     .replace("delai = 0.5", "delai = 6"), encoding="utf-8")
    wdet = branche("feature/DEMO-71-detache")
    env = dict(ENV, CLAUDE_STATUSLINE_CONFIG=str(autre))
    d = {"workspace": {"current_dir": str(wdet)}, "model": {"display_name": "Opus"}}
    t0 = time.monotonic()
    p = subprocess.Popen([sys.executable, "-S", str(BARRE)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, env=env, start_new_session=True)
    p.communicate(json.dumps(d).encode(), timeout=30)
    dt = time.monotonic() - t0
    try:
        os.killpg(p.pid, signal.SIGKILL)
        groupe_vide = False
    except ProcessLookupError:
        groupe_vide = True
    ok(f"détaché : sorties de la barre fermées en {dt * 1000:.0f} ms malgré un Jira à 2,5 s", dt < 2.0)
    ok("détaché : le rafraîchisseur n'est pas dans le groupe de la barre", groupe_vide)
    ok("détaché : il écrit le cache après la fin de la barre",
       attendre(lambda: (entree("DEMO-71", tmp / "cache-detache" / hote) or {}).get("ok")))

    import tickets as tk

    ex = tk.charger_reglages(ROOT / "statusline" / "exemple-statusline.toml")
    ok("l'exemple de réglages du dépôt est valide (site fictif, motif DEMO, racine Epic)",
       ex.site == SITE and ex.motif.fullmatch("DEMO-12") and not ex.motif.search("UTF-8")
       and not ex.motif.search("feature/004-export-csv")
       and ex.motif.search("feature/DEMO-12-004-export-csv--t1").group(0) == "DEMO-12"
       and ex.est_racine("Epic") and ex.icone("Bug") == "🎫")
    faux = tmp / "reglages-faux.toml"
    faux.write_text(f'[jira]\nsite = "{SITE}"\n', encoding="utf-8")
    s = segs(A, env=dict(ENV, CLAUDE_STATUSLINE_CONFIG=str(faux)))
    ok("réglages sans motif : « ⚠ réglages tickets : jira.motif manquant », la barre reste là",
       any(x.startswith("⚠ réglages tickets : jira.motif manquant") for x in s)
       and git_vu(s, "projet-a", "main", "principal"), s)

    # ── Durée ──────────────────────────────────────────────────────────────────────────────
    print("\n== durée (passages chauds et froids alternés ; froid = cache neuf et Jira à 4 s) ==")
    chaud, froid = [], []
    for i in range(12):
        chaud.append(barre(w1, projet=A)[3])
        f = tmp / f"reglages-froid-{i}.toml"
        f.write_text(reglages.read_text(encoding="utf-8").replace(str(cache), str(tmp / f"cache-froid-{i}"))
                     .replace("delai = 0.5", "delai = 6"), encoding="utf-8")
        froid.append(barre(wlent, env=dict(ENV, CLAUDE_STATUSLINE_CONFIG=str(f)))[3])
    for nom, v in (("chaud", chaud), ("froid", froid)):
        print(f"  ⏱  cache {nom} : médiane {statistics.median(v) * 1000:.0f} ms, max {max(v) * 1000:.0f} ms ({len(v)} passages)")
    # Seuils larges (poste ou runner chargé) : un rendu qui attendrait Jira prendrait 4 s au moins.
    ok("cache chaud : médiane < 1 s", statistics.median(chaud) < 1.0)
    ok("cache froid : médiane < 1 s, Jira (4 s) jamais attendu", statistics.median(froid) < 1.0)

    # ── Jeton ──────────────────────────────────────────────────────────────────────────────
    print("\n== jeton ==")

    def rafraichisseurs_finis():
        for v in tmp.rglob("*.lock"):
            fd = os.open(v, os.O_RDONLY)
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:
                return False
            finally:
                os.close(fd)
        return True

    ok("tous les rafraîchisseurs ont fini", attendre(rafraichisseurs_finis, 20))
    caches = [f for f in tmp.rglob("*") if f.is_file() and "cache" in str(f.relative_to(tmp))]
    ok(f"jeton absent des sorties et des {len(caches)} fichiers de cache",
       not any(JETON in s for s in SORTIES)
       and not any(JETON.encode() in f.read_bytes() for f in caches))
    ok("Jira n'a reçu que l'en-tête attendu (entrée netrc de l'hôte contacté)", set(jira.auths) == {AUTH})
finally:
    jira.shutdown()
    espion.shutdown()
    tmp_obj.cleanup()

print(f"\n{'🎉 BARRE DE STATUT OK' if FAIL == 0 else '💥 ÉCHECS'} — {PASS} pass, {FAIL} fail")
sys.exit(0 if FAIL == 0 else 1)
