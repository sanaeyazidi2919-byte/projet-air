"""Base documentaire + recherche TF-IDF."""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel

from .donnees import RACINE, SEUILS, sans_accents


def charger_passages():
    passages = []
    for fichier in sorted((RACINE / "kb").glob("*.md")):
        for bloc in fichier.read_text(encoding="utf-8").split("\n# "):
            passages.append(bloc.lstrip("# ").strip())
    # Les seuils viennent d'une seule source de vérité : config/seuils.json
    for code, ref in SEUILS["referentiels"].items():
        lignes = [f"Seuils {code} : {ref['nom']}", f"Source : {ref['source']}", f"Statut : {ref['statut']}"]
        lignes += [f"{s['polluant']}, période {s['periode']} : {s['valeur']} {s['unite']} ({s['note']})"
                   for s in ref["seuils"]]
        passages.append("\n".join(lignes))
    return passages


class Recherche:
    def __init__(self):
        self.passages = charger_passages()
        self.vect = TfidfVectorizer(preprocessor=sans_accents, analyzer="char_wb",
                                    ngram_range=(3, 5), sublinear_tf=True)
        self.matrice = self.vect.fit_transform(self.passages)

    def chercher(self, question, k=5):
        scores = linear_kernel(self.vect.transform([question]), self.matrice)[0]
        return [self.passages[i] for i in scores.argsort()[::-1][:k]]
