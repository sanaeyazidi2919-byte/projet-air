"""Chargement du dataset et calculs déterministes (le LLM ne calcule jamais)."""
import json
import re
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
SEUILS = json.loads((RACINE / "config" / "seuils.json").read_text(encoding="utf-8"))
POLLUANTS = {"CO": "CO(GT)", "NO2": "NO2(GT)", "C6H6": "C6H6(GT)"}
UNITES = {"CO": "mg/m³", "NO2": "µg/m³", "C6H6": "µg/m³"}


def charger(chemin=None):
    if chemin is None:
        candidats = [RACINE / "data" / n for n in ("AirQualityUCI.csv", "AirQualityUCI.xlsx")]
        chemin = next((c for c in candidats if c.exists()), None)
        if chemin is None:
            raise FileNotFoundError("Placez AirQualityUCI.csv ou .xlsx dans le dossier data/")
    chemin = Path(chemin)
    if chemin.suffix == ".xlsx":
        df = pd.read_excel(chemin)
    else:
        df = pd.read_csv(chemin, sep=";", decimal=",")
    df = df.dropna(axis=1, how="all").dropna(subset=["Date", "Time"])
    if pd.api.types.is_datetime64_any_dtype(df["Date"]):
        jour = df["Date"].dt.strftime("%d/%m/%Y")
    else:
        jour = df["Date"].astype(str)
    heure = df["Time"].astype(str).str.replace(".", ":", regex=False).str[-8:]
    df.index = pd.to_datetime(jour + " " + heure, format="%d/%m/%Y %H:%M:%S")
    df = df.drop(columns=["Date", "Time"]).apply(pd.to_numeric, errors="coerce")
    return df.replace(-200, np.nan).sort_index()


def indicateurs_journaliers(df):
    """Moyenne 24 h, max horaire et max 8 h par jour, avec règle des 75 %."""
    sortie = {}
    for nom, col in POLLUANTS.items():
        s = df[col].asfreq("h")
        jours = s.resample("D")
        n = jours.count()
        sortie[f"{nom}_24h"] = jours.mean().where(n >= 18)
        sortie[f"{nom}_1h"] = jours.max()
        # fenêtre glissante de 8 h, rattachée au jour où elle se termine
        sortie[f"{nom}_8h"] = s.rolling(8, min_periods=6).mean().resample("D").max()
        sortie[f"{nom}_heures"] = n
    return pd.DataFrame(sortie)


def comparer(jour):
    """Compare une ligne journalière aux seuils de même période."""
    resultats = []
    for code, ref in SEUILS["referentiels"].items():
        for s in ref["seuils"]:
            if s["periode"] == "annuel":
                continue
            val = jour.get(f"{s['polluant']}_{s['periode']}")
            if val is None or pd.isna(val):
                etat = "données insuffisantes"
            else:
                etat = "DÉPASSÉ" if val > s["valeur"] else "non dépassé"
            resultats.append({"referentiel": code, "polluant": s["polluant"], "periode": s["periode"],
                              "valeur": None if val is None or pd.isna(val) else round(float(val), 1),
                              "seuil": s["valeur"], "unite": s["unite"], "etat": etat})
    return resultats


MOIS = ["janvier", "fevrier", "mars", "avril", "mai", "juin", "juillet", "aout",
        "septembre", "octobre", "novembre", "decembre"]


def sans_accents(t):
    return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if not unicodedata.combining(c))


def extraire_date(question):
    q = sans_accents(question)
    try:
        if m := re.search(r"\b(\d{4})-(\d{2})-(\d{2})\b", q):
            return pd.Timestamp(int(m[1]), int(m[2]), int(m[3]))
        if m := re.search(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", q):
            return pd.Timestamp(int(m[3]), int(m[2]), int(m[1]))
        if m := re.search(r"\b(\d{1,2})(?:er)? (" + "|".join(MOIS) + r") (\d{4})\b", q):
            return pd.Timestamp(int(m[3]), MOIS.index(m[2]) + 1, int(m[1]))
    except ValueError:
        return None
    return None


def resume_jour(df, date):
    """Texte factuel injecté dans le contexte du LLM."""
    debut, fin = df.index.min(), df.index.max()
    periode = f"Le dataset couvre du {debut:%d/%m/%Y} au {fin:%d/%m/%Y}."
    table = indicateurs_journaliers(df)
    if date not in table.index:
        return f"{periode} AUCUNE donnée pour le {date:%d/%m/%Y}."
    jour = table.loc[date]
    lignes = [periode, f"Indicateurs calculés pour le {date:%d/%m/%Y} :"]
    for p, u in UNITES.items():
        v = lambda k: "indisponible" if pd.isna(jour[f"{p}_{k}"]) else f"{jour[f'{p}_{k}']:.1f} {u}"
        lignes.append(f"- {p} : moyenne 24 h {v('24h')} ; max horaire {v('1h')} ; "
                      f"max 8 h {v('8h')} ; {int(jour[f'{p}_heures'])} heures valides")
    lignes.append("Comparaison aux seuils :")
    for r in comparer(jour):
        lignes.append(f"- {r['referentiel']} {r['polluant']} {r['periode']} : seuil {r['seuil']} "
                      f"{r['unite']}, mesuré {'-' if r['valeur'] is None else r['valeur']}, {r['etat']}")
    return "\n".join(lignes)


def episodes(df, n=10):
    """Jours classés par plus fort rapport mesure / seuil."""
    table = indicateurs_journaliers(df)
    ratios = []
    for ref in SEUILS["referentiels"].values():
        for s in ref["seuils"]:
            if s["periode"] != "annuel":
                ratios.append(table[f"{s['polluant']}_{s['periode']}"] / s["valeur"])
    pire = pd.concat(ratios, axis=1).max(axis=1)
    pire = pire[pire > 1].sort_values(ascending=False).head(n)
    return pd.DataFrame({"jour": pire.index.strftime("%d/%m/%Y"), "rapport_max_au_seuil": pire.round(2).values})
