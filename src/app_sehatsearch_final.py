import html
import os
import re
from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="SehatSearch | Information Retrieval", page_icon="🔎", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');

:root {
  --navy: #17324D;
  --teal: #087E83;
  --mint: #E9F5F2;
  --ink: #243746;
  --muted: #718096;
  --line: #E3ECEB;
}
html, body, [class*="css"] {
  font-family: 'DM Sans', sans-serif;
  color: var(--ink);
}
.stApp { background: #F6F9F8; }
.block-container { padding-top: 1.7rem; max-width: 1180px; }
/* Sidebar gelap dengan seluruh tulisan berwarna putih */
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #17324D 0%, #10283B 100%);
  border-right: 1px solid #294B63;
}
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] .stMarkdown,
[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] {
  color: #FFFFFF !important;
}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] * {
  color: #E0EAF0 !important;
}
/* Kolom input dan pilihan model */
[data-testid="stSidebar"] input,
[data-testid="stSidebar"] textarea {
  background-color: #24465F !important;
  color: #FFFFFF !important;
  border: 1px solid #648095 !important;
  border-radius: 9px !important;
}
[data-testid="stSidebar"] input::placeholder,
[data-testid="stSidebar"] textarea::placeholder {
  color: #D4E0E8 !important;
  opacity: 1 !important;
}
[data-testid="stSidebar"] [data-baseweb="select"] > div {
  background-color: #24465F !important;
  border-color: #648095 !important;
}
[data-testid="stSidebar"] [data-baseweb="select"] * {
  color: #FFFFFF !important;
}
/* Slider dan checkbox */
[data-testid="stSidebar"] [data-testid="stSlider"] *,
[data-testid="stSidebar"] [data-testid="stCheckbox"] * {
  color: #FFFFFF !important;
}
[data-testid="stSidebar"] hr {
  border-color: #648095 !important;
}
/* Daftar pilihan dropdown saat dibuka */
[data-baseweb="popover"] [role="option"] {
  color: #17324D !important;
}
.hero {
  background: linear-gradient(115deg, #15364F 0%, #087E83 72%, #32A69A 100%);
  padding: 30px 34px; border-radius: 22px; color: white;
  box-shadow: 0 12px 30px rgba(17, 69, 76, .13);
  margin-bottom: 25px;
}
.hero h1 { color: white !important; font: 800 34px 'Manrope', sans-serif; margin: 0 0 6px 0; }
.hero p { color: #E2F5F1 !important; margin: 0; font-size: 15px; }
.eyebrow { color: #BCE9DE; font-size: 11px; letter-spacing: 2px; font-weight: 700; margin-bottom: 9px; }
.section-title { color: #17324D; font: 800 22px 'Manrope', sans-serif; margin: 10px 0 4px; }
.helper { color: #718096; font-size: 14px; margin-bottom: 14px; }
.metric-card {
  background: white; border: 1px solid var(--line); border-radius: 15px;
  padding: 15px 18px; box-shadow: 0 4px 14px rgba(28,60,70,.035);
}
.metric-label { color: #758995; font-size: 12px; font-weight: 600; }
.metric-value { color: #087E83; font: 800 23px 'Manrope', sans-serif; margin-top: 3px; }
.result-card {
  background: white; border: 1px solid #E1EBE9; border-left: 4px solid #15918D;
  border-radius: 15px; padding: 19px 21px; margin: 13px 0;
  box-shadow: 0 5px 18px rgba(27,64,72,.045);
}
.result-title { color: #173B53; font: 700 17px 'Manrope', sans-serif; margin-bottom: 7px; }
.result-meta { color: #84939C; font-size: 12px; margin-bottom: 9px; }
.result-snippet { color: #435966; font-size: 14px; line-height: 1.65; }
.score {
  display: inline-block; background: #E5F4F1; color: #087E83;
  border-radius: 20px; padding: 5px 10px; font-size: 11px; font-weight: 700;
  margin-top: 10px;
}
div.stButton > button[kind="primary"], div.stFormSubmitButton > button {
  background: #087E83; border: 0; color: white; border-radius: 10px;
  font-weight: 700; min-height: 43px;
}
div.stButton > button[kind="primary"]:hover, div.stFormSubmitButton > button:hover {
  background: #06676B; color: white;
}
a { color: #087E83 !important; font-weight: 700; }
div[data-testid="stAlert"] { border-radius: 12px; }
footer { visibility: hidden; }

/* Perbaikan keterbacaan isi expander Query Expansion dan Rocchio */
[data-testid="stExpander"] {
  background: #FFFFFF !important;
  border: 1px solid #DCE8E6 !important;
  border-radius: 12px !important;
  overflow: hidden !important;
}
[data-testid="stExpander"] details,
[data-testid="stExpander"] details > summary,
[data-testid="stExpander"] details > div {
  background-color: #FFFFFF !important;
}
[data-testid="stExpander"] details > summary {
  background-color: #17324D !important;
  color: #FFFFFF !important;
}
[data-testid="stExpander"] details > summary * {
  color: #FFFFFF !important;
}
[data-testid="stExpander"] [data-testid="stMarkdownContainer"],
[data-testid="stExpander"] [data-testid="stMarkdownContainer"] p,
[data-testid="stExpander"] [data-testid="stMarkdownContainer"] span,
[data-testid="stExpander"] [data-testid="stMarkdownContainer"] code {
  color: #243746 !important;
  opacity: 1 !important;
  font-size: 14px !important;
  line-height: 1.7 !important;
}
[data-testid="stExpander"] [data-testid="stMarkdownContainer"] {
  background-color: #FFFFFF !important;
  padding: 8px 4px !important;
}

</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero"><div class="eyebrow">HEALTH INFORMATION RETRIEVAL SYSTEM</div>
<h1>🔎 SehatSearch</h1>
<p>Temukan artikel kesehatan dari 625 dokumen HelloSehat dengan Apache PyLucene.</p></div>
""", unsafe_allow_html=True)

@st.cache_resource(show_spinner="Memuat indeks PyLucene...")
def load_backend():
    import sehatsearch_backend as backend
    return backend

try:
    backend = load_backend()
    backend.attach_jvm()
except Exception as exc:
    st.error("Backend PyLucene belum dapat dimuat.")
    st.exception(exc)
    st.stop()

MODEL_LABELS = {"Custom BM25": "custom_bm25", "Custom LMDirichlet": "custom_lmdirichlet", "Standard BM25 (baseline)": "standard_bm25"}

with st.sidebar:
    st.markdown("## ⚙️ Pengaturan")
    model_name = st.selectbox("Model retrieval", list(MODEL_LABELS), index=0)
    model = MODEL_LABELS[model_name]
    expansion = st.toggle("Aktifkan Query Expansion", value=False)
    top_k = st.slider("Jumlah hasil pencarian", 5, 20, 10)
    st.divider()
    st.markdown("### Rocchio Relevance Feedback")
    st.caption("Nilai artikel secara manual melalui tombol pada hasil pencarian. Minimal satu artikel relevan untuk menerapkan Rocchio.")
    if st.button("Reset feedback", use_container_width=True):
        st.session_state.feedback = {}
        st.session_state.rocchio_active = False
        st.session_state.terms = []
        st.rerun()
    st.divider()
    st.caption("SehatSearch · PyLucene 10.3.0")

for key, default in {"feedback": {}, "results": None, "query": "", "search_config": None, "rocchio_active": False, "terms": [], "last_search": ""}.items():
    if key not in st.session_state:
        st.session_state[key] = default

st.markdown('<div class="section-title">Cari Informasi Kesehatan</div>', unsafe_allow_html=True)
with st.form("search_form"):
    query_input = st.text_input("Kata kunci pencarian", value=st.session_state.query, placeholder="Contoh: gejala diabetes")
    submitted = st.form_submit_button("🔎 Cari Artikel", type="primary", use_container_width=True)

if submitted:
    if not query_input.strip():
        st.warning("Masukkan kata kunci terlebih dahulu.")
    else:
        try:
            backend.attach_jvm()
            st.session_state.results = backend.retrieve(query_input.strip(), model=model, top_k=top_k, expanded=expansion)
            st.session_state.query = query_input.strip()
            st.session_state.search_config = (model, expansion, top_k)
            st.session_state.feedback = {}
            st.session_state.rocchio_active = False
            st.session_state.terms = []
        except Exception as exc:
            st.error("Pencarian gagal.")
            st.exception(exc)

results = st.session_state.results
if results is not None:
    saved_model, saved_expansion, saved_k = st.session_state.search_config
    st.markdown('---')
    st.markdown('<div class="section-title">Hasil Pencarian</div>', unsafe_allow_html=True)
    a,b,c = st.columns(3)
    a.metric("Artikel ditampilkan", len(results))
    b.metric("Model", next((k for k,v in MODEL_LABELS.items() if v == saved_model), saved_model))
    c.metric("Query Expansion", "Aktif" if saved_expansion else "Nonaktif")
    st.caption(f"Query: {st.session_state.query}")
    if saved_expansion:
        with st.expander("Istilah Query Expansion"):
            st.write(" · ".join(backend.expanded_phrases(st.session_state.query)))
    if st.session_state.rocchio_active:
        st.success("Hasil setelah Rocchio — bobot term digunakan dalam pencarian ulang.")
        with st.expander("Lihat term dan bobot Rocchio"):
            st.dataframe(pd.DataFrame(st.session_state.terms, columns=["Term", "Bobot"]), hide_index=True)

    if results.empty:
        st.info("Tidak ditemukan artikel untuk query tersebut.")
    else:
        for _, item in results.iterrows():
            did = str(item["ID"])
            title = html.escape(str(item["Judul"]))
            snippet = html.escape(str(item.get("Cuplikan", "") or ""))
            score = float(item["Score"])
            st.markdown(f'<div class="result-card"><div class="result-title">{int(item["Peringkat"])}. {title}</div>'
                        f'<div class="result-meta">ID Dokumen: {html.escape(did)}</div>'
                        f'<div class="result-snippet">{snippet}</div>'
                        f'<span class="score">Relevance Score: {score:.4f}</span></div>', unsafe_allow_html=True)
            url = str(item.get("URL", "") or "").strip()
            if url.startswith(("https://", "http://")):
                st.markdown(f"[Baca artikel sumber]({url})")
            col1,col2,col3 = st.columns([1,1,3])
            current = st.session_state.feedback.get(did)
            with col1:
                if st.button("👍 Relevan" + (" ✓" if current == 1 else ""), key=f"rel_{did}", use_container_width=True):
                    st.session_state.feedback[did] = 1
                    st.rerun()
            with col2:
                if st.button("👎 Tidak relevan" + (" ✓" if current == 0 else ""), key=f"nonrel_{did}", use_container_width=True):
                    st.session_state.feedback[did] = 0
                    st.rerun()
            with col3:
                if current is not None:
                    st.caption("Pilihan manual: " + ("Relevan (1)" if current == 1 else "Tidak relevan (0)"))

        feedback = st.session_state.feedback
        rel = [did for did, val in feedback.items() if val == 1]
        nonrel = [did for did, val in feedback.items() if val == 0]
        st.markdown("### Terapkan Relevance Feedback")
        st.caption(f"Dinilai manual: {len(feedback)} artikel · Relevan: {len(rel)} · Tidak relevan: {len(nonrel)}")
        if saved_model == "standard_bm25":
            st.info("Rocchio menggunakan term vector indeks custom. Untuk perbandingan sebelum/sesudah, pilih Custom BM25 atau Custom LMDirichlet dan lakukan pencarian ulang.")
        if st.button("Terapkan Rocchio", type="primary", disabled=(not rel or saved_model == "standard_bm25")):
            try:
                backend.attach_jvm()
                weighted = backend.rocchio(st.session_state.query, rel, nonrel)
                if not weighted:
                    st.warning("Tidak ada term positif untuk pencarian ulang.")
                else:
                    st.session_state.results = backend.retrieve_weighted(weighted, top_k=saved_k, model=saved_model)
                    st.session_state.terms = weighted
                    st.session_state.rocchio_active = True
                    st.rerun()
            except Exception as exc:
                st.error("Rocchio gagal diterapkan.")
                st.exception(exc)
        st.download_button("⬇️ Unduh hasil pencarian CSV", data=results.to_csv(index=False).encode("utf-8-sig"), file_name="sehatsearch_hasil.csv", mime="text/csv")
else:
    st.info("Pilih model di sidebar, lalu cari artikel untuk memulai.")

with st.expander("Tentang evaluasi manual UAS"):
    st.write("Penilaian evaluasi 0/1 pada 10 query dilakukan secara manual di Notebook 03 & 04 dan tidak dihitung otomatis oleh GUI ini. Tombol pada kartu artikel dipakai untuk Rocchio saat demo; tidak mengubah file judgment evaluasi.")
