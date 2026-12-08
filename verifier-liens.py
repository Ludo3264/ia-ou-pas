#!/usr/bin/env python3
"""Teste tous les liens de index.html et affiche ceux à revoir.
Se lance en double-cliquant (fichier index.html dans le même dossier) ou : python3 verifier-liens.py
Le résultat est aussi enregistré dans resultat-liens.txt (même dossier).
Les codes 401/403/429 viennent souvent de sites qui bloquent les robots : ouvrez-les à la main."""
import os, re, sys, urllib.request, urllib.parse, urllib.error, traceback
from concurrent.futures import ThreadPoolExecutor

DOSSIER = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) verifier-liens/1.0", "Accept-Language": "fr,en;q=0.8"}

def test(u):
    u0 = u
    u = urllib.parse.quote(u, safe=":/?&=%#+@~;,$!*'()-._")   # caractères accentués ou spéciaux
    for m in ("HEAD", "GET"):
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, headers=UA, method=m), timeout=20)
            return u0, r.status, ""
        except urllib.error.HTTPError as e:
            if m == "HEAD" and e.code in (403, 405, 400, 501): continue
            return u0, e.code, str(e.reason)
        except Exception as e:
            if m == "HEAD": continue
            return u0, 0, str(e)[:80]
    return u0, 0, ""

def main():
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(DOSSIER, "index.html")
    if not os.path.exists(src):
        print("Fichier introuvable :", src)
        print("Placez verifier-liens.py dans le même dossier que index.html.")
        return
    h = open(src, encoding="utf-8").read()
    urls = sorted(set(re.findall(r'https?://[^\s"<>)\\]+', h)))
    urls = [u for u in urls if re.match(r"https?://[\w.-]+\.\w{2,}", u) and not re.search(r"w3\.org|localhost|exemple|example\.", u)]
    print(f"{len(urls)} liens à tester, patientez une à deux minutes…\n")
    with ThreadPoolExecutor(8) as ex: res = list(ex.map(test, urls))
    bons = [r for r in res if 200 <= r[1] < 400]
    lignes = [f"{len(bons)} / {len(res)} liens répondent correctement.", ""]
    for u, c, m in res:
        if not 200 <= c < 400:
            lignes.append(("À OUVRIR À LA MAIN" if (c in (401, 403, 429) or (c == 0 and "timed out" in m)) else "À REVOIR            ") + f" {c or '-'} {u} {m}")
    if len(lignes) == 2: lignes.append("Aucun problème détecté.")
    texte = "\n".join(lignes)
    print(texte)
    sortie = os.path.join(DOSSIER, "resultat-liens.txt")
    open(sortie, "w", encoding="utf-8").write(texte + "\n")
    print("\nRésultat enregistré dans :", sortie)

try:
    main()
except Exception:
    traceback.print_exc()
input("\nAppuyez sur Entrée pour fermer cette fenêtre…")
