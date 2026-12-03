#!/usr/bin/env python3
"""Garde-fou anti-fuite : ce dépôt est PUBLIC.

Règles génériques (dans ce fichier) : refuse, dans le contenu ET le nom des fichiers suivis par git
(plus les nouveaux fichiers non ignorés, pour attraper une fuite avant le `git add`) :
- un domaine GitHub Enterprise Cloud (`<org>.ghe` suivi de `.com`) ;
- un site Atlassian autre que `exemple.atlassian.net`, le seul site des exemples.

Règles et exceptions en plus, fournies de l'extérieur, facultatives, jamais dans ce dépôt :
- un fichier local : chemin dans CLAUDE_SETUP_FUITES, défaut ~/.config/claude-setup/fuites.txt ;
- en CI, la variable FUITES_MOTIFS, alimentée par un secret du dépôt (absente ou vide : règles
  génériques seules).
Même format pour les deux, une entrée par ligne (valeurs fictives) :

    # un commentaire
    \\bDEMO-\\d+                                  un motif : expression régulière Python
    (?i)\\bdemo-org\\b                            `(?i)` en tête : sans casse
    \\b(DEMO|ESSAI)-\\d+                          un motif peut contenir des « | » sans espaces
    docs/exemple.md | DEMO-12 | ticket fictif    une exception : chemin | mot exact | justification

Une ligne qui contient deux fois « | » entouré d'espaces ( | ) est une exception ; toute autre ligne
est un motif, dont l'alternance s'écrit sans espaces autour du « | ». Le « mot exact » est le mot
entier qui contient la trouvaille. Une exception qui ne sert plus fait échouer le test.

Sortie : ni un motif, ni une trouvaille, ni un mot d'exception ne sont jamais écrits, seulement le nom
de la règle et l'endroit (les journaux de CI d'un dépôt public sont publics). Un fichier dont le nom
lui-même est refusé est désigné par son rang dans `git ls-files`.

Exceptions des règles génériques : test/fuites-exceptions.txt (même format, seul fichier non scanné).
Usage : python3 test/test_fuites.py   (exit 0 = vert ; git requis)
"""
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXCEPTIONS = ROOT / "test" / "fuites-exceptions.txt"
LOCAL = Path(os.environ.get("CLAUDE_SETUP_FUITES") or Path.home() / ".config" / "claude-setup" / "fuites.txt")
GENERIQUES = [
    ("GitHub Enterprise", re.compile(r"ghe\.com", re.I)),
    ("site Atlassian", re.compile(r"\b(?!exemple\.)[a-z0-9-]+\.atlassian\.net", re.I)),
]
MOT = re.compile(r"[\w.-]+")
PASS = FAIL = 0


def ok(label, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  ✅ {label}")
    else:
        FAIL += 1
        print(f"  ❌ {label}" + (f"\n{detail}" if detail else ""))


def lire(texte, source, premier=1):
    """(règles, exceptions, erreurs) d'un texte au format ci-dessus. Les règles extérieures sont
    nommées « règle extérieure n » ; une exception est ((chemin, mot), où), `où` sans son contenu."""
    regles, exceptions, erreurs = [], {}, []
    for n, ligne in enumerate(texte.splitlines(), 1):
        s = ligne.strip()
        if not s or s.startswith("#"):
            continue
        if s.count(" | ") >= 2:  # « | » sans espaces : l'alternance d'un motif
            champs = [c.strip() for c in s.split(" | ", 2)]
            if all(champs):
                exceptions[(champs[0], champs[1])] = f"{source}, ligne {n}"
            else:
                erreurs.append(f"     {source}, ligne {n} : exception incomplète (chemin | mot | justification)")
            continue
        try:
            regles.append((f"règle extérieure {premier + len(regles)}", re.compile(s)))
        except re.error:
            erreurs.append(f"     {source}, ligne {n} : motif invalide")
    return regles, exceptions, erreurs


def trouver(texte, regles):
    """[(règle, mot entier, position)] pour chaque trouvaille du texte."""
    out = []
    for nom, rx in regles:
        for m in rx.finditer(texte):
            mot = next((w.group(0) for w in MOT.finditer(texte, max(0, m.start() - 200), m.end() + 200)
                        if w.start() <= m.start() and w.end() >= m.end()), m.group(0))
            out.append((nom, mot, m.start()))
    return out


def scanner(fichiers, regles, exceptions):
    """Lignes de rapport (sans aucun mot trouvé) et compteur d'usage des exceptions."""
    vues = {k: 0 for k in exceptions}
    fuites = []
    for i, rel in enumerate(fichiers, 1):
        nom_refuse = bool(trouver(rel, regles))
        etiquette = f"fichier n° {i} de git ls-files" if nom_refuse else rel
        chemin = ROOT / rel
        texte = rel + "\n"
        if chemin.is_file() and not chemin.is_symlink():
            texte += chemin.read_bytes().decode("utf-8", "replace")
        for regle, mot, pos in trouver(texte, regles):
            if (rel, mot) in vues:
                vues[(rel, mot)] += 1
                continue
            ligne = texte.count("\n", 0, pos)
            fuites.append(f"     {etiquette} : {'son nom' if ligne == 0 else f'ligne {ligne}'} — {regle}")
    return fuites, vues


def sources_exterieures():
    regles, exceptions, erreurs = [], {}, []
    for source, texte in (("fichier local", LOCAL.read_text(encoding="utf-8") if LOCAL.is_file() else ""),
                          ("FUITES_MOTIFS", os.environ.get("FUITES_MOTIFS", ""))):
        r, e, err = lire(texte, source, premier=len(regles) + 1)
        regles += r
        exceptions.update(e)
        erreurs += err
    return regles, exceptions, erreurs


if not os.environ.get("FUITES_SANS_AUTOTEST"):
    print("== autotest (chaînes synthétiques, motifs extérieurs fictifs) ==")
    refus = ["git.exemple-org." + "ghe" + ".com", "https://acme" + ".atlassian" + ".net/browse/X-1"]
    ok("règles génériques : les deux motifs refusés sont vus", all(trouver(s, GENERIQUES) for s in refus))
    acceptes = ["https://exemple" + ".atlassian" + ".net/browse/DEMO-12", "DEMO-12", "github.com/exemple/depot"]
    ok("règles génériques : le site d'exemple, une clé DEMO, github.com acceptés",
       not any(trouver(s, GENERIQUES) for s in acceptes))
    r, e, err = lire("# commentaire\n\\bZZQ-\\d+\n(?i)\\bzzorg\\b\n\\b(ZZA|ZZB|ZZC)-\\d+\n"
                     "docs/x.md | ZZQ-1 | essai\n[invalide\n", "essai")
    ok("format extérieur : 3 motifs (dont une alternance « a|b|c »), 1 exception, 1 erreur sans le motif",
       [n for n, _ in r] == ["règle extérieure 1", "règle extérieure 2", "règle extérieure 3"]
       and list(e) == [("docs/x.md", "ZZQ-1")]
       and len(err) == 1 and "invalide" in err[0] and "[" not in err[0].split(":")[-1])
    ok("motifs extérieurs : trouvés, avec ou sans casse, alternance comprise",
       {n for n, _, _ in trouver("voir ZZQ-12, ZzOrg et ZZB-4", r)}
       == {"règle extérieure 1", "règle extérieure 2", "règle extérieure 3"})
    # Bout en bout : un motif extérieur qui trouve quelque chose dans le dépôt ne s'affiche jamais.
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "fuites.txt"
        f.write_text("(?i)marketplace\n", encoding="utf-8")
        for env in ({"CLAUDE_SETUP_FUITES": str(f)},
                    {"CLAUDE_SETUP_FUITES": str(Path(td) / "absent.txt"), "FUITES_MOTIFS": "(?i)marketplace"}):
            propre = {k: v for k, v in os.environ.items() if k not in ("FUITES_MOTIFS", "CLAUDE_SETUP_FUITES")}
            p = subprocess.run([sys.executable, __file__], capture_output=True, text=True,
                               env=dict(propre, FUITES_SANS_AUTOTEST="1", **env))
            source = "fichier local" if "FUITES_MOTIFS" not in env else "FUITES_MOTIFS"
            ok(f"{source} : la fuite fait échouer, sans jamais écrire le motif ni le mot trouvé",
               p.returncode == 1 and "règle extérieure 1" in p.stdout
               and "marketplace" not in (p.stdout + p.stderr).lower())
    print()

print("== fichiers suivis (contenu et noms) ==")
ls = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                    capture_output=True, check=True).stdout.decode("utf-8", "replace")
fichiers = sorted({f for f in ls.split("\0") if f} - {EXCEPTIONS.relative_to(ROOT).as_posix()})
reg_ext, exc_ext, err_ext = sources_exterieures()
motifs_depot, exc_depot, err_depot = lire(EXCEPTIONS.read_text(encoding="utf-8"), EXCEPTIONS.relative_to(ROOT).as_posix())
ok("fichier d'exceptions du dépôt : bien formé, aucun motif", not err_depot and not motifs_depot, "\n".join(err_depot))
ok(f"sources extérieures lues ({len(reg_ext)} motif(s), {len(exc_ext)} exception(s))", not err_ext, "\n".join(err_ext))
exceptions = {**exc_depot, **exc_ext}
fuites, vues = scanner(fichiers, GENERIQUES + reg_ext, exceptions)
ok(f"aucune fuite dans les {len(fichiers)} fichiers", not fuites, "\n".join(fuites))
mortes = [f"     {exceptions[k]}" for k, n in vues.items() if n == 0]
ok(f"chaque exception sert encore ({len(exceptions)} listées)", not mortes, "\n".join(mortes))

print(f"\n{'🎉 PAS DE FUITE' if FAIL == 0 else '💥 ÉCHECS'} — {PASS} pass, {FAIL} fail")
sys.exit(0 if FAIL == 0 else 1)
