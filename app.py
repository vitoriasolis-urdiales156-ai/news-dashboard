# -*- coding: utf-8 -*-
import streamlit as st
from dotenv import load_dotenv
import os
import requests
import anthropic

load_dotenv()
NEWSAPI_KEY = os.getenv("NEWSAPI_KEY")
ANTHROPIC_KEY = os.getenv("ANTHROPIC_KEY")

client = anthropic.Anthropic(api_key=ANTHROPIC_KEY)

def get_news(country_code):
    if country_code == "es":
        url = "https://newsapi.org/v2/everything"
        params = {
            "q": "España",
            "language": "es",
            "sortBy": "publishedAt",
            "pageSize": 10,
            "apiKey": NEWSAPI_KEY
        }
    else:
        url = "https://newsapi.org/v2/top-headlines"
        params = {
            "country": country_code,
            "pageSize": 10,
            "apiKey": NEWSAPI_KEY
        }
    response = requests.get(url, params=params)
    response.encoding = "utf-8"
    data = response.json()
    return data.get("articles", [])

def analyze_news(articles, language="en"):
    titles = "\n".join([f"- {a['title']}" for a in articles if a.get("title")])
    if language == "en":
        prompt = f"""Analyze these news headlines and for each one provide:
1. A 2-sentence summary in English
2. A relevance score from 1-10 (10 = most important)

Headlines:
{titles}

Respond in this exact format for each headline:
TITLE: [exact headline]
SUMMARY: [2-sentence summary]
SCORE: [number]
---"""
    else:
        prompt = f"""Analiza estos titulares y para cada uno proporciona:
1. Un resumen de 2 frases en español
2. Una puntuacion de relevancia del 1 al 10

Titulares:
{titles}

Responde en este formato exacto:
TITLE: [titular exacto]
SUMMARY: [resumen de 2 frases]
SCORE: [numero]
---"""

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}]
    )
    return message.content[0].text

def parse_analysis(text):
    results = []
    blocks = text.split("---")
    for block in blocks:
        block = block.strip()
        if not block:
            continue
        lines = block.split("\n")
        item = {}
        for line in lines:
            if line.startswith("TITLE:"):
                item["title"] = line.replace("TITLE:", "").strip()
            elif line.startswith("SUMMARY:"):
                item["summary"] = line.replace("SUMMARY:", "").strip()
            elif line.startswith("SCORE:"):
                try:
                    item["score"] = int(line.replace("SCORE:", "").strip())
                except:
                    item["score"] = 5
        if item:
            results.append(item)
    return results

st.set_page_config(page_title="News Dashboard", layout="wide")

lang = st.toggle("Español", value=False)
language = "es" if lang else "en"

st.title("Daily News Dashboard" if language == "en" else "Panel de Noticias")
st.caption("Your AI-powered news summary for Spain & USA" if language == "en" else "Tu resumen de noticias con IA para España y EEUU")

if st.button("Load News" if language == "en" else "Cargar Noticias"):
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🇪🇸 España")
        with st.spinner("Loading..." if language == "en" else "Cargando..."):
            articles_es = get_news("es")
            if articles_es:
                analysis_es = analyze_news(articles_es, language)
                parsed_es = parse_analysis(analysis_es)
                for item in sorted(parsed_es, key=lambda x: x.get("score", 0), reverse=True):
                    score = item.get("score", 0)
                    color = "🔴" if score >= 8 else "🟡" if score >= 5 else "🟢"
                    st.markdown(f"{color} **{item.get('title', '')}**")
                    st.write(item.get("summary", ""))
                    st.caption(f"Relevance: {score}/10" if language == "en" else f"Relevancia: {score}/10")
                    st.divider()
            else:
                st.warning("No news found" if language == "en" else "No se encontraron noticias")

    with col2:
        st.subheader("🇺🇸 USA")
        with st.spinner("Loading..." if language == "en" else "Cargando..."):
            articles_us = get_news("us")
            if articles_us:
                analysis_us = analyze_news(articles_us, language)
                parsed_us = parse_analysis(analysis_us)
                for item in sorted(parsed_us, key=lambda x: x.get("score", 0), reverse=True):
                    score = item.get("score", 0)
                    color = "🔴" if score >= 8 else "🟡" if score >= 5 else "🟢"
                    st.markdown(f"{color} **{item.get('title', '')}**")
                    st.write(item.get("summary", ""))
                    st.caption(f"Relevance: {score}/10" if language == "en" else f"Relevancia: {score}/10")
                    st.divider()
            else:
                st.warning("No news found" if language == "en" else "No se encontraron noticias")