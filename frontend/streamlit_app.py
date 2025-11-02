# frontend/streamlit_app.py
import streamlit as st
import requests
import pandas as pd
import plotly.express as px

API_BASE = "http://127.0.0.1:8000/api"

st.title('AI Nutrition Analyzer')
text = st.text_area('Paste recipe / food description', height=200)

if st.button('Analyze'):
    if not text.strip():
        st.warning("Please enter a recipe or food description first.")
    else:
        with st.spinner('Analyzing...'):
            try:
                r = requests.post(f"{API_BASE}/analyze", json={"text": text})
                if r.ok:
                    data = r.json()

                    # --- Totals section ---
                    st.subheader('Nutritional Totals')
                    totals = data.get('totals', {})
                    st.write(totals if totals else "No totals available.")

                    # --- Breakdown section ---
                    st.subheader('Ingredient Breakdown')
                    breakdown = data.get('breakdown', [])
                    st.write("Debug breakdown data:", breakdown)  # Debug info

                    if breakdown:
                        df = pd.DataFrame(breakdown)
                        st.dataframe(df)

                        # Only plot if dataframe has required columns
                        if not df.empty and 'name' in df.columns:
                            fig = px.bar(
                                df,
                                x='name',
                                y=['calories', 'protein', 'fat', 'carbs'],
                                barmode='group',
                                title="Ingredient-wise Nutrition Breakdown"
                            )
                            st.plotly_chart(fig)
                        else:
                            st.warning("No valid ingredient data found to plot.")
                    else:
                        st.warning("No ingredients found. Try rephrasing your recipe.")
                else:
                    st.error(f'API call failed with status code: {r.status_code}')
            except Exception as e:
                st.error(f"An error occurred: {e}")

# --- Semantic Search ---
st.markdown("---")
st.subheader("Ask Nutrition Questions")
q = st.text_input('Ask about nutrition (e.g., high-protein vegan breakfast)')
if st.button('Search') and q:
    r = requests.post(f"{API_BASE}/agent/semantic", json={"query": q})
    if r.ok:
        st.write(r.json())
    else:
        st.error("Semantic search failed.")

# --- Agent-driven swap ---
st.markdown("---")
st.subheader("Ingredient Swap Suggestions")
constraint = st.text_input('Dietary constraint for swaps (e.g., low sodium)')
if st.button('Suggest swap'):
    if not text.strip():
        st.warning("Please provide a recipe first.")
    else:
        r = requests.post(f"{API_BASE}/agent/swap", json={"text": text, "constraint": constraint})
        if r.ok:
            st.write(r.json())
        else:
            st.error("Ingredient swap generation failed.")
