#!/usr/bin/env python3
"""Tickets Jira de la barre de statut : réglages, cache, rafraîchissement détaché.

La barre (statusline.py) ne lit que le cache, jamais Jira : une entrée absente ou périmée lance
`python3 tickets.py rafraichir <CLE>…` en processus détaché (nouvelle session, sorties fermées),
qui remonte les `parent` par l'API REST v3 de Jira et écrit une entrée par clé (fichier temporaire
puis renommage). Un verrou `flock` par clé, tenu par le rafraîchisseur, évite deux appels pour la
même clé ; il tombe avec le processus. Les échecs (401, 404, délai, réseau…) sont mis en cache
comme les succès, pour une durée plus courte.

Accès : `~/.netrc`, entrée de l'hôte réellement contacté ; jamais de jeton dans un réglage, un
argument, une sortie ou le cache. Les redirections sont refusées (urllib y recopie l'en-tête
Authorization). Bibliothèque standard seulement ; `tomllib` demande Python 3.11 ou plus.

Variables d'environnement :
  CLAUDE_STATUSLINE_CONFIG    fichier de réglages (défaut : ${CLAUDE_CONFIG_DIR:-~/.claude}/statusline.toml)
  CLAUDE_STATUSLINE_JIRA_API  adresse de l'API, à la place du `site` des réglages (tests, proxy)
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
from pathlib import Path

ENV_CONFIG = "CLAUDE_STATUSLINE_CONFIG"
ENV_API = "CLAUDE_STATUSLINE_JIRA_API"
PROFONDEUR_MAX = 6  # niveaux remontés au plus (et garde contre un cycle de `parent`)
CHAMPS = "summary,issuetype,parent,status"
ICI = Path(__file__).resolve()


class ReglagesInvalides(Exception):
    """Fichier de réglages présent mais inutilisable (le message ne cite aucune valeur secrète)."""


class Reglages:
    def __init__(self, data: dict, chemin: Path):
        self.chemin = chemin
        jira = data.get("jira") or {}
        site = jira.get("site")
        motif = jira.get("motif")
        if not isinstance(site, str) or not re.match(r"^https?://[^/\s]+", site):
            raise ReglagesInvalides("jira.site manquant (ex. https://exemple.atlassian.net)")
        if not isinstance(motif, str) or not motif:
            raise ReglagesInvalides("jira.motif manquant (ex. '\\bDEMO-\\d+\\b')")
        try:
            self.motif = re.compile(motif)
        except re.error:
            raise ReglagesInvalides("jira.motif n'est pas une expression régulière valide")
        self.site = site.rstrip("/")
        self.api = (os.environ.get(ENV_API) or self.site).rstrip("/")
        self.delai = _nombre(jira.get("delai", 2.0), "jira.delai")

        racine = data.get("racine") or {}
        self.racine_fichier = str(racine.get("fichier", ".claude/jira.toml"))
        self.racine_cle = str(racine.get("cle", "action"))

        cache = data.get("cache") or {}
        defaut = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "claude-statusline"
        dossier = Path(os.path.expanduser(str(cache.get("dossier", defaut))))
        self.duree_ok = _nombre(cache.get("duree_ticket", 600), "cache.duree_ticket")
        self.duree_echec = _nombre(cache.get("duree_echec", 120), "cache.duree_echec")
        hote = re.sub(r"^https?://", "", self.api).split("/")[0]
        self.cache = dossier / re.sub(r"[^A-Za-z0-9.-]", "_", hote)

        self.types = {}
        for nom, t in (data.get("types") or {}).items():
            if not isinstance(t, dict):
                raise ReglagesInvalides(f"types.{nom} : table attendue (libelle, icone, racine)")
            self.types[nom] = {
                "libelle": str(t.get("libelle", nom)),
                "icone": str(t.get("icone", "")),
                "racine": bool(t.get("racine", False)),
            }
        neutre = data.get("neutre") or {}
        self.icone_neutre = str(neutre.get("icone", "🎫"))

    def type_connu(self, nom):
        return self.types.get(nom) if nom else None

    def icone(self, nom):
        t = self.type_connu(nom)
        return t["icone"] if t and t["icone"] else self.icone_neutre

    def libelle_racine(self):
        for t in self.types.values():
            if t["racine"]:
                return t["libelle"]
        return "racine"

    def est_racine(self, nom):
        t = self.type_connu(nom)
        return bool(t and t["racine"])

    def lien(self, cle):
        return f"{self.site}/browse/{cle}"


def _nombre(v, nom):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or v <= 0:
        raise ReglagesInvalides(f"{nom} : nombre positif attendu")
    return float(v)


def chemin_reglages() -> Path:
    if os.environ.get(ENV_CONFIG):
        return Path(os.path.expanduser(os.environ[ENV_CONFIG]))
    base = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(Path.home(), ".claude")
    return Path(base) / "statusline.toml"


def charger_reglages(chemin: Path | None = None) -> Reglages | None:
    """None sans fichier (la barre n'a alors aucune partie ticket) ; ReglagesInvalides s'il est faux."""
    chemin = chemin or chemin_reglages()
    if not chemin.is_file():
        return None
    try:
        import tomllib
    except ImportError:
        raise ReglagesInvalides("Python 3.11 ou plus requis (tomllib)")
    try:
        data = tomllib.loads(chemin.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError):
        raise ReglagesInvalides(f"{chemin.name} illisible (TOML)")
    return Reglages(data, chemin)


def racine_declaree(reglages: Reglages, sommet: str | None) -> str | None:
    """Clé racine déclarée par le dépôt (`<sommet git>/.claude/jira.toml`, clé `action` par défaut)."""
    if not sommet:
        return None
    f = Path(sommet) / reglages.racine_fichier
    if not f.is_file():
        return None
    try:
        import tomllib

        v = tomllib.loads(f.read_text(encoding="utf-8")).get(reglages.racine_cle)
    except Exception:
        return None
    if isinstance(v, str) and reglages.motif.fullmatch(v.strip()):
        return v.strip()
    return None


def cles_dans(reglages: Reglages, texte: str) -> list[str]:
    vues = []
    for m in reglages.motif.finditer(texte or ""):
        if m.group(0) not in vues:
            vues.append(m.group(0))
    return vues


# ── Cache ────────────────────────────────────────────────────────────────────────────────────


def _fichier(reglages, cle, ext):
    return reglages.cache / f"{re.sub(r'[^A-Za-z0-9_-]', '_', cle)}.{ext}"


def lire_entree(reglages: Reglages, cle: str) -> dict | None:
    """Entrée du cache, ou None (absente, vide ou corrompue : jamais d'exception)."""
    try:
        e = json.loads(_fichier(reglages, cle, "json").read_text(encoding="utf-8"))
    except Exception:
        return None
    if not isinstance(e, dict) or not isinstance(e.get("lu_a"), (int, float)):
        return None
    return e


def fraiche(reglages: Reglages, e: dict | None, maintenant: float | None = None) -> bool:
    if not e:
        return False
    duree = reglages.duree_ok if e.get("ok") else reglages.duree_echec
    return (maintenant or time.time()) - e["lu_a"] < duree


def ecrire_entree(reglages: Reglages, cle: str, e: dict) -> None:
    import tempfile

    reglages.cache.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, tmp = tempfile.mkstemp(dir=reglages.cache, prefix=f".{cle}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(e, f, ensure_ascii=False)
        os.replace(tmp, _fichier(reglages, cle, "json"))
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def verrou_pris(reglages: Reglages, cle: str) -> bool:
    """Vrai si un rafraîchisseur tient la clé (test non bloquant, aussitôt relâché)."""
    import fcntl

    try:
        fd = os.open(_fichier(reglages, cle, "lock"), os.O_RDONLY)
    except OSError:
        return False
    try:
        fcntl.flock(fd, fcntl.LOCK_SH | fcntl.LOCK_NB)
        fcntl.flock(fd, fcntl.LOCK_UN)
        return False
    except OSError:
        return True
    finally:
        os.close(fd)


# ── Lecture par la barre (cache seulement) ─────────────────────────────────────────────────


class Chaine:
    """Niveaux du plus large au plus fin : (clé, type ou None). `complete` : le haut est atteint
    (pas de parent, type racine, racine déclarée ou garde de profondeur) ; sinon un « ? » au-dessus."""

    def __init__(self):
        self.niveaux: list[tuple[str, str | None]] = []
        self.complete = False
        self.erreur: str | None = None
        self.a_rafraichir: list[str] = []


def lire_chaine(reglages: Reglages, cle: str, racine: str | None = None, maintenant=None) -> Chaine:
    c, vus, n = Chaine(), set(), []
    while True:
        if cle in vus or len(n) >= PROFONDEUR_MAX:
            c.complete = True
            break
        vus.add(cle)
        e = lire_entree(reglages, cle)
        if not fraiche(reglages, e, maintenant) and not c.a_rafraichir:
            c.a_rafraichir.append(cle)  # le rafraîchisseur remonte depuis la plus basse
        if not e or not e.get("ok"):
            n.append((cle, None))
            c.erreur = e.get("erreur") if e else None
            c.complete = cle == racine  # on ne remonte jamais au-dessus de la racine déclarée
            break
        n.append((e.get("cle") or cle, e.get("type")))
        parent = e.get("parent")
        if not parent or cle == racine or reglages.est_racine(e.get("type")):
            c.complete = True
            break
        cle = parent
    c.niveaux = n[::-1]
    return c


def lancer_rafraichissement(reglages: Reglages, cles: list[str], racine: str | None) -> bool:
    """Lance le rafraîchisseur DÉTACHÉ (nouvelle session, sorties fermées) si aucune clé n'est déjà
    tenue. La barre peut être tuée à tout moment : le rafraîchisseur lui survit."""
    cles = [k for k in cles if not verrou_pris(reglages, k)]
    if not cles:
        return False
    import subprocess

    args = [sys.executable, "-S", str(ICI), "rafraichir", *cles]  # -S : stdlib seule, démarrage rapide
    if racine:
        args += ["--racine", racine]
    env = dict(os.environ, **{ENV_CONFIG: str(reglages.chemin)})
    subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                     stderr=subprocess.DEVNULL, start_new_session=True, close_fds=True,
                     cwd="/", env=env)
    return True


# ── Rafraîchisseur (processus détaché) ─────────────────────────────────────────────────────


def _authentification(hote: str) -> str | None:
    """En-tête Basic depuis ~/.netrc (chemin par défaut : contrôle des droits du module), entrée de
    l'hôte contacté seulement (pas l'entrée `default`). Aucune erreur netrc n'est affichée."""
    import base64
    import netrc

    try:
        entree = netrc.netrc().hosts.get(hote)
    except Exception:
        return None
    if not entree or not entree[0] or not entree[2]:
        return None
    return "Basic " + base64.b64encode(f"{entree[0]}:{entree[2]}".encode()).decode()


def interroger(reglages: Reglages, cle: str) -> dict:
    """Une lecture Jira → entrée du cache. Codes d'échec fixes, jamais le texte d'une exception."""
    import socket
    import urllib.error
    import urllib.parse
    import urllib.request

    maintenant = time.time()
    echec = lambda code: {"cle": cle, "ok": False, "erreur": code, "lu_a": maintenant}  # noqa: E731
    url = f"{reglages.api}/rest/api/3/issue/{urllib.parse.quote(cle)}?fields={CHAMPS}"
    hote = urllib.parse.urlsplit(reglages.api).hostname or ""
    auth = _authentification(hote)
    if not auth:
        return echec("netrc")

    class SansRedirection(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k):
            return None  # → HTTPError 3xx : l'en-tête Authorization ne part jamais ailleurs

    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    req.add_unredirected_header("Authorization", auth)
    ouvreur = urllib.request.build_opener(SansRedirection)
    try:
        with ouvreur.open(req, timeout=reglages.delai) as r:
            corps = json.loads(r.read(1_000_000).decode("utf-8"))
    except urllib.error.HTTPError as e:
        return echec("redirection" if 300 <= e.code < 400 else str(e.code))
    except (TimeoutError, socket.timeout):
        return echec("délai")
    except urllib.error.URLError as e:
        return echec("délai" if isinstance(e.reason, (TimeoutError, socket.timeout)) else "réseau")
    except (ValueError, UnicodeDecodeError):
        return echec("réponse")
    except Exception:
        return echec("réseau")
    champs = corps.get("fields") if isinstance(corps, dict) else None
    if not isinstance(champs, dict):
        return echec("réponse")
    parent = (champs.get("parent") or {}).get("key")
    return {
        "cle": corps.get("key") or cle,
        "ok": True,
        "lu_a": maintenant,
        "type": (champs.get("issuetype") or {}).get("name"),
        "parent": parent if isinstance(parent, str) else None,
        "resume": champs.get("summary"),
        "statut": (champs.get("status") or {}).get("name"),
    }


def rafraichir(reglages: Reglages, departs: list[str], racine: str | None = None) -> None:
    import fcntl

    reglages.cache.mkdir(parents=True, exist_ok=True, mode=0o700)
    vus = set()
    for cle in departs:
        profondeur = 0
        while cle and cle not in vus and profondeur < PROFONDEUR_MAX:
            vus.add(cle)
            profondeur += 1
            e = lire_entree(reglages, cle)
            if not fraiche(reglages, e):
                fd = os.open(_fichier(reglages, cle, "lock"), os.O_RDWR | os.O_CREAT, 0o600)
                try:
                    try:
                        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    except OSError:
                        break  # un autre rafraîchisseur tient cette clé et remontera depuis elle
                    e = lire_entree(reglages, cle)
                    if not fraiche(reglages, e):
                        try:
                            e = interroger(reglages, cle)
                        except Exception:
                            e = {"cle": cle, "ok": False, "erreur": "interne", "lu_a": time.time()}
                        ecrire_entree(reglages, cle, e)
                finally:
                    os.close(fd)  # libère le verrou
            if not e or not e.get("ok") or cle == racine or reglages.est_racine(e.get("type")):
                break
            cle = e.get("parent")


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[0] != "rafraichir":
        print("usage : tickets.py rafraichir CLE [CLE…] [--racine CLE]", file=sys.stderr)
        return 2
    racine = None
    if "--racine" in argv:
        i = argv.index("--racine")
        racine = argv[i + 1] if i + 1 < len(argv) else None
        argv = argv[:i] + argv[i + 2:]
    try:
        reglages = charger_reglages()
    except ReglagesInvalides:
        return 1
    if not reglages:
        return 1
    import signal

    # Garde-fou : un rafraîchisseur bloqué ne doit pas tenir un verrou pour toujours.
    signal.alarm(int(reglages.delai * (PROFONDEUR_MAX + 1)) + 5)
    rafraichir(reglages, [c for c in argv[1:] if reglages.motif.fullmatch(c)], racine)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
