#!/usr/bin/env python3
"""Contrôle que l'empreinte déclarée en CSP vaut pour le script réellement servi.

Hugo minifie le HTML produit, scripts en ligne compris. Si l'empreinte est
calculée avant cette passe, elle ne vaut plus pour le texte servi et le
navigateur refuse le script sans que la construction échoue : la page
clignote au chargement en mode sombre, et rien ne le signale.

Usage : python3 scripts/verifier-csp.py [dossier de construction]
Sortie : 0 si toutes les pages concordent, 1 sinon.
"""
import base64
import hashlib
import pathlib
import re
import sys

MOTIF_CSP = re.compile(r"script-src[^;\"]*?'(sha256-[A-Za-z0-9+/=]+)'")
MOTIF_INLINE = re.compile(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", re.S)
# Une page de redirection n'a aucun script : sa politique n'a donc pas de
# script-src à empreintes, ce qui la faisait compter comme « sans CSP ».
# Le contrôle distingue maintenant « aucune politique » de « une politique
# sans empreinte, parce qu'il n'y a rien à signer ».
MOTIF_POLITIQUE = re.compile(r"Content-Security-Policy", re.I)


def empreinte(texte):
    return "sha256-" + base64.b64encode(hashlib.sha256(texte.encode()).digest()).decode()


def main():
    racine = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "docs")
    pages = sorted(racine.rglob("*.html"))
    if not pages:
        print(f"aucune page dans {racine}", file=sys.stderr)
        return 1

    fautives = []
    sans_csp = []
    sans_script = []
    for page in pages:
        html = page.read_text(encoding="utf-8")
        declarees = set(MOTIF_CSP.findall(html))
        enlignes = [s for s in MOTIF_INLINE.findall(html) if s.strip()]
        if not declarees:
            if MOTIF_POLITIQUE.search(html) and not enlignes:
                sans_script.append(page)
            else:
                sans_csp.append(page)
            continue
        for script in enlignes:
            if empreinte(script) not in declarees:
                fautives.append((page, empreinte(script)))

    print(f"{len(pages)} pages contrôlées")
    if sans_script:
        print(f"  politique sans empreinte, faute de script en ligne : {len(sans_script)}")
        for p in sans_script[:5]:
            print(f"    {p}")
    if sans_csp:
        print(f"  AUCUNE politique : {len(sans_csp)}")
        for p in sans_csp[:5]:
            print(f"    {p}")
    if fautives:
        print(f"  empreintes qui divergent : {len(fautives)}")
        for p, e in fautives[:5]:
            print(f"    {p} attend {e}")
        return 1
    print("  toutes les empreintes concordent")
    return 0


if __name__ == "__main__":
    sys.exit(main())
