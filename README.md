# Assistant technique RAG et veille réglementaire, qualité de l'air

## Lancer le projet
1. Installer Python 3.10 ou plus, puis : `pip install -r requirements.txt`
2. Télécharger le dataset sur https://archive.ics.uci.edu/dataset/360/air+quality et placer `AirQualityUCI.csv` dans `data/`.
3. Choisir un LLM :
   - **Local et gratuit** : installer Ollama (https://ollama.com), puis `ollama pull llama3.2`.
   - **API compatible OpenAI** : définir `LLM_PROVIDER=openai`, `LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL`.
4. Interface : `streamlit run app.py`
5. Évaluation : `python evaluer.py`, relire `resultats/evaluation.csv`, puis `python evaluer.py --score`

## Architecture
```
question ──> recherche TF-IDF (kb/ + config/seuils.json) ──┐
         └─> date détectée ? calculs Python sur le CSV ────┼─> LLM ─> réponse citée
                                                           └─> contrôle des nombres
```
Les moyennes et les dépassements sont calculés en Python. Le LLM explique, il ne calcule pas.

## Évaluation des hallucinations
20 questions pièges (`eval/questions.json`) : capteur brut, donnée absente, date hors période,
fausse prémisse, unités, période de moyenne, invention, causalité, santé, conformité, dérive.
Chaque question passe en deux modes, `llm_seul` et `llm_rag`.

La note `auto` repose sur des mots-clés : elle est **approximative**. `a_verifier` ne veut pas dire
hallucination, et `correct` peut être trop indulgent (un refus systématique obtient déjà environ 50 %) :
relisez les 40 réponses. Le résultat à présenter est celui obtenu après relecture humaine.
`nombres_suspects` n'est rempli qu'en mode RAG ; un nombre calculé (conversion) peut y apparaître à tort.

## Veille réglementaire
Les seuils sont dans `config/seuils.json` (source, statut, date de consultation).
La veille est manuelle : vérifier le Bulletin officiel et le site de l'OMS, puis mettre le fichier à jour.

**À faire avant de rendre le projet** : le décret n° 2-09-286 a été modifié par le n° 2-23-244
(BO n° 7318 du 18/07/2024). Récupérer le nouveau tableau et remplacer le bloc `MAROC`.
Adapter alors la question 9.

## Plan du rapport
1. Problématique et objectifs
2. Dataset, capteurs et leurs limites
3. Seuils OMS et marocains
4. Architecture RAG
5. Protocole des 20 questions, résultats avec et sans RAG
6. Analyse des erreurs, limites, améliorations (embeddings, veille automatisée, plus de questions)

## Limites
- Base documentaire petite ; recherche lexicale (TF-IDF), sans embeddings.
- Une seule date reconnue par question.
- 20 questions donnent une indication, pas une mesure statistique solide.
