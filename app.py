"""Interface : streamlit run app.py"""
import streamlit as st

from air.assistant import Assistant
from air.donnees import charger, comparer, episodes, indicateurs_journaliers

st.set_page_config(page_title="Assistant Qualité de l'Air", layout="wide")
st.title("Assistant technique RAG : qualité de l'air")
st.caption("Données italiennes 2004-2005 comparées à titre pédagogique. "
           "Seuils marocains : version 2009, à vérifier (décret modifié en 2024).")


@st.cache_data
def donnees():
    return charger()


try:
    df = donnees()
except FileNotFoundError as e:
    st.error(str(e))
    st.stop()

onglet_chat, onglet_episodes = st.tabs(["Assistant", "Épisodes de pollution"])

with onglet_episodes:
    top = episodes(df, 15)
    st.subheader("Jours les plus au-dessus des seuils")
    st.dataframe(top, hide_index=True)
    table = indicateurs_journaliers(df)
    polluant = st.selectbox("Moyenne journalière", ["NO2", "CO", "C6H6"])
    st.line_chart(table[f"{polluant}_24h"])
    date = st.date_input("Détail d'un jour", table.index[0], table.index[0], table.index[-1])
    st.dataframe(comparer(table.loc[str(date)]), hide_index=True)

with onglet_chat:
    rag = st.toggle("Activer le RAG", value=True)
    question = st.text_input("Question (indiquez la date, ex. : Que s'est-il passé le 15/12/2004 ?)")
    if question:
        try:
            res = Assistant(df, rag=rag).repondre(question)
        except Exception as e:
            st.error(f"Le LLM ne répond pas : {e}")
        else:
            st.write(res["reponse"])
            if res["suspects"]:
                st.warning(f"Nombres absents des sources, à vérifier : {res['suspects']}")
            with st.expander("Sources utilisées"):
                st.text(res["contexte"])
