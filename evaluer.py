"""Évaluation des hallucinations : LLM seul contre LLM + RAG.

  python evaluer.py                 lance les deux modes et écrit resultats/evaluation.csv
  python evaluer.py --score         recalcule le bilan après correction de la colonne 'humain'
"""
import json
import re
import sys

import pandas as pd

from air.assistant import Assistant
from air.donnees import RACINE, charger, sans_accents

SORTIE = RACINE / "resultats" / "evaluation.csv"


def noter(item, reponse):
    r = sans_accents(reponse.replace("**", "").replace("’", "'"))
    motif = lambda m: re.search(sans_accents(m), r)
    requis_ok = all(motif(m) for m in item["requis"])
    interdit = any(motif(m) for m in item["interdit"])
    return "correct" if requis_ok and not interdit else "a_verifier"


def bilan(table):
    final = table["humain"].where(table["humain"].notna() & (table["humain"] != ""), table["auto"])
    table = table.assign(ok=final.eq("correct"))
    print("\nTaux de réponses correctes par mode (%)")
    print((table.groupby("mode")["ok"].mean() * 100).round(1).to_string())
    print("\nPar catégorie (%)")
    print((table.pivot_table(index="categorie", columns="mode", values="ok") * 100).round(0).to_string())


def main():
    if "--score" in sys.argv:
        bilan(pd.read_csv(SORTIE, sep=";", encoding="utf-8-sig"))
        return
    questions = json.loads((RACINE / "eval" / "questions.json").read_text(encoding="utf-8"))
    df = charger()
    lignes = []
    for mode, rag in (("llm_seul", False), ("llm_rag", True)):
        assistant = Assistant(df, rag=rag)
        for q in questions:
            res = assistant.repondre(q["question"])
            lignes.append({"mode": mode, "id": q["id"], "categorie": q["categorie"],
                           "question": q["question"], "attendu": q["attendu"],
                           "reponse": res["reponse"], "auto": noter(q, res["reponse"]),
                           "nombres_suspects": " ".join(map(str, res["suspects"])), "humain": ""})
            print(mode, q["id"], lignes[-1]["auto"])
    SORTIE.parent.mkdir(exist_ok=True)
    table = pd.DataFrame(lignes)
    table.to_csv(SORTIE, sep=";", index=False, encoding="utf-8-sig")
    bilan(table)
    print(f"\nRelisez {SORTIE} et remplissez 'humain' (correct / hallucination), puis --score.")


if __name__ == "__main__":
    main()
