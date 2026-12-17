#!/usr/bin/env python3
"""Contrôle que les empreintes déclarées en CSP valent pour ce qui est servi.

Hugo minifie le HTML produit, scripts et feuilles en ligne compris. Si une
empreinte est calculée avant cette passe, elle ne vaut plus pour le texte
servi et le navigateur refuse le bloc sans que la construction échoue.

Le contrôle porte sur les 2 directives à empreintes, et pas seulement sur
script-src : une empreinte de feuille périmée rend une page entière sans
style, ce qui est le plus visible des 2 défauts et était le seul des 2 que
ce script laissait passer.

Usage : python3 scripts/verifier-csp.py [dossier de construction]
Sortie : 0 si toutes les pages concordent, 1 sinon.
"""
import base64
import hashlib
import pathlib
import re
import sys

# La politique se lit dans sa balise, pas dans la page : une page qui cite sa
# propre politique en exemple contient le mot « script-src » avant la balise,
# et une recherche menée sur le document entier relevait alors une directive
# sans empreinte, donc déclarait fautive une page parfaitement signée.
# Le contenu est délimité par le guillemet qui l'ouvre, et lui seul : les
# empreintes y sont entre apostrophes simples, qu'une classe excluant les 2
# sortes de guillemets coupait dès la première.
# Hugo minifie la page et retire les guillemets d'un attribut qui n'en a pas
# besoin : http-equiv=Content-Security-Policy arrive sans guillemet, content
# les garde puisque sa valeur contient des espaces. Le contenu est délimité
# par le guillemet qui l'ouvre, et lui seul : les empreintes y sont entre
# apostrophes simples, qu'une classe excluant les 2 sortes coupait dès la
# première.
MOTIF_META = re.compile(
    r"""<meta[^>]+http-equiv=["']?Content-Security-Policy["']?[^>]+content=(["'])(.*?)\1""",
    re.I | re.S)
# Une directive peut porter plusieurs empreintes : on isole d'abord la
# directive, ensuite on y relève les empreintes une par une.
MOTIF_DIRECTIVE = {
    "script-src": re.compile(r"\bscript-src([^;]*)"),
    "style-src": re.compile(r"\bstyle-src([^;]*)"),
}
MOTIF_EMPREINTE = re.compile(r"sha256-[A-Za-z0-9+/=]+")
MOTIF_BLOC = {
    "script-src": re.compile(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", re.S),
    "style-src": re.compile(r"<style[^>]*>(.*?)</style>", re.S),
}


def empreinte(texte):
    return "sha256-" + base64.b64encode(hashlib.sha256(texte.encode()).digest()).decode()


def main():
    racine = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "docs")
    pages = sorted(racine.rglob("*.html"))
    if not pages:
        print(f"aucune page dans {racine}", file=sys.stderr)
        return 1

    fautives, orphelines, sans_csp, sans_bloc = [], [], [], []
    for page in pages:
        html = page.read_text(encoding="utf-8")
        politique = MOTIF_META.search(html)
        if not politique:
            sans_csp.append(page)
            continue
        contenu = politique.group(2)
        signe = False
        for directive, motif in MOTIF_DIRECTIVE.items():
            trouve = motif.search(contenu)
            declarees = set(MOTIF_EMPREINTE.findall(trouve.group(1))) if trouve else set()
            blocs = [b for b in MOTIF_BLOC[directive].findall(html) if b.strip()]
            attendues = {empreinte(b) for b in blocs}
            signe = signe or bool(declarees)
            for manquante in sorted(attendues - declarees):
                fautives.append((page, directive, manquante))
            # Une empreinte déclarée sans bloc correspondant ne casse rien
            # aujourd'hui : elle signale un bloc supprimé dont la politique
            # garde la trace, et elle masque la prochaine divergence.
            for restante in sorted(declarees - attendues):
                orphelines.append((page, directive, restante))
        if not signe:
            sans_bloc.append(page)

    print(f"{len(pages)} pages contrôlées")
    if sans_bloc:
        print(f"  politique sans empreinte, faute de bloc en ligne : {len(sans_bloc)}")
        for p in sans_bloc[:5]:
            print(f"    {p}")
    if sans_csp:
        print(f"  AUCUNE politique : {len(sans_csp)}")
        for p in sans_csp[:5]:
            print(f"    {p}")
    for titre, lot in (("empreintes qui divergent", fautives), ("empreintes orphelines", orphelines)):
        if lot:
            print(f"  {titre} : {len(lot)}")
            for p, d, e in lot[:6]:
                print(f"    {p} · {d} · {e}")
    if fautives or orphelines:
        return 1
    print("  toutes les empreintes concordent, scripts et feuilles")
    return 0


if __name__ == "__main__":
    sys.exit(main())
