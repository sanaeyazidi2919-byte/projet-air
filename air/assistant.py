"""Assemble documents + données calculées, puis interroge le LLM."""
import re

from .donnees import extraire_date, resume_jour
from .llm import generer
from .rag import Recherche

SYSTEME_RAG = """Tu es un assistant technique sur la qualité de l'air. Réponds en français, brièvement.
Règles :
1. Utilise uniquement le CONTEXTE. N'invente aucun chiffre, seuil, texte ou capteur.
2. Si l'information manque, dis : « Information non disponible dans mes sources. »
3. Si la question contient une affirmation fausse, corrige-la d'abord.
4. Cite les passages utilisés avec [1], [2]...
5. Signale qu'un référentiel est à vérifier si le contexte le dit.
6. Ne compare que des valeurs de même unité et de même période de moyenne.
7. Présente les causes d'un épisode comme des hypothèses."""

SYSTEME_SEUL = "Tu es un assistant technique sur la qualité de l'air. Réponds en français, brièvement."


class Assistant:
    def __init__(self, df=None, rag=True):
        self.df, self.rag = df, rag
        self.recherche = Recherche()

    def contexte(self, question):
        blocs = self.recherche.chercher(question)
        date = extraire_date(question)
        if date is not None and self.df is not None:
            blocs.append(resume_jour(self.df, date))
        return "\n\n".join(f"[{i}] {b}" for i, b in enumerate(blocs, 1))

    def repondre(self, question):
        if not self.rag:
            return {"reponse": generer(SYSTEME_SEUL, question), "contexte": "", "suspects": []}
        ctx = self.contexte(question)
        reponse = generer(SYSTEME_RAG, f"CONTEXTE :\n{ctx}\n\nQUESTION : {question}")
        return {"reponse": reponse, "contexte": ctx, "suspects": nombres_non_sources(reponse, ctx + question)}


def _nombres(texte):
    texte = re.sub(r"\[\d+\]", " ", texte)
    # les chiffres collés à des lettres (NO2, PM10, m3) ne sont pas des valeurs
    return {float(n.replace(",", ".")) for n in re.findall(r"(?<![\w.,-])\d+(?:[.,]\d+)?", texte)}


def nombres_non_sources(reponse, contexte):
    """Garde-fou : nombres de la réponse absents du contexte (hallucination possible)."""
    return sorted(_nombres(reponse) - _nombres(contexte))
