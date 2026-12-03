import os, re, html, math, threading
from pathlib import Path
from collections import Counter
from functools import lru_cache
import pandas as pd
import lucene
_vm = lucene.getVMEnv()
if _vm is None:
    _vm = lucene.initVM(vmargs=['-Djava.awt.headless=true'])
_vm.attachCurrentThread()
from java.nio.file import Paths
from org.apache.lucene.store import FSDirectory
from org.apache.lucene.index import DirectoryReader, Term
from org.apache.lucene.analysis.standard import StandardAnalyzer
from org.apache.lucene.analysis.core import WhitespaceAnalyzer
from org.apache.lucene.search import IndexSearcher, TermQuery, BooleanQuery, BooleanClause, BoostQuery
from org.apache.lucene.search.similarities import BM25Similarity, LMDirichletSimilarity
from org.apache.lucene.util import BytesRef
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory

PROJECT = Path(os.environ.get('SEHATSEARCH_PROJECT', '/content/drive/MyDrive/UASPI'))

def attach_jvm():
    vm = lucene.getVMEnv()
    if vm is None:
        vm = lucene.initVM(vmargs=['-Djava.awt.headless=true'])
    vm.attachCurrentThread()
    return vm

attach_jvm()
DATA = PROJECT / 'data'
CLEAN_FILE = next((p for p in [DATA/'corpus_clean.json', PROJECT/'corpus_clean.json'] if p.is_file()), None)
if CLEAN_FILE is None:
    raise FileNotFoundError(f'corpus_clean.json tidak ditemukan di {DATA} atau {PROJECT}')
df = pd.read_json(CLEAN_FILE)
df['id'] = df['id'].astype(str)
if df['id'].duplicated().any():
    raise ValueError('ID artikel duplikat')
META = df.set_index('id').to_dict('index')
INDEX_ROOT = PROJECT / 'lucene_index'
SEARCH_CONTEXT = {}
for kind in ('standard', 'custom'):
    path = INDEX_ROOT / kind
    if not path.exists():
        raise FileNotFoundError(f'Indeks {kind} tidak ditemukan: {path}')
    directory = FSDirectory.open(Paths.get(str(path)))
    if not DirectoryReader.indexExists(directory):
        raise ValueError(f'Indeks {kind} tidak valid: {path}')
    reader = DirectoryReader.open(directory)
    SEARCH_CONTEXT[kind] = (directory, reader)
    if reader.numDocs() != len(df):
        raise ValueError(f'Jumlah dokumen indeks {kind} tidak sesuai dataset')

ANALYZERS = {'standard_bm25': StandardAnalyzer(), 'custom_bm25': WhitespaceAnalyzer(), 'custom_lmdirichlet': WhitespaceAnalyzer()}
SIMILARITIES = {'standard_bm25': BM25Similarity(), 'custom_bm25': BM25Similarity(), 'custom_lmdirichlet': LMDirichletSimilarity(2000.0)}

def get_searcher(model):
    attach_jvm()
    if model not in SIMILARITIES:
        raise ValueError(f'Model tidak dikenal: {model}')
    kind = 'standard' if model == 'standard_bm25' else 'custom'
    # Buat searcher sendiri agar pilihan model antar sesi tidak saling mengubah similarity.
    searcher = IndexSearcher(SEARCH_CONTEXT[kind][1])
    searcher.setSimilarity(SIMILARITIES[model])
    return searcher

import re, html
from functools import lru_cache
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
stopword_sastrawi = set(StopWordRemoverFactory().get_stop_words())
protected_words = {'tidak', 'bukan', 'tanpa', 'belum', 'jangan', 'hindari'}
# Kandidat: periksa hasil audit sebelum mengubah daftar ini.
custom_stopwords = {'simak', 'selengkapnya'}
stopword_final = (stopword_sastrawi | custom_stopwords) - protected_words
stemmer = StemmerFactory().create_stemmer()

# Token medis yang tidak boleh diubah oleh stemming.
protected_medical_tokens = {'diabetes', 'hipertensi', 'covid-19', 'b12', 'vitamin', 'insulin'}

# Urutan cleaning: lowercase → hapus HTML/URL → normalisasi istilah → hapus simbol → tokenisasi.
SITE_NOISE_PATTERNS = [
    r'\bbaca\s+juga\s*:',
    r'\bsimak\s+selengkapnya\s*:',
]

# Mengganti beberapa bentuk istilah menjadi satu token yang stabil.
MEDICAL_NORMALIZATION = [
    (r'\bcovid[\s\-]?19\b', 'covid-19'),
    (r'\bvitamin\s+b[\s\-]?12\b', 'vitamin b12'),
]

def case_folding(text):
    return str(text if pd.notna(text) else '').lower()

def custom_cleaning(text):
    text = case_folding(text)
    text = html.unescape(text)
    text = re.sub(r'<[^>]+>', ' ', text)
    text = re.sub(r'https?://\S+|www\.\S+', ' ', text)
    for pattern in SITE_NOISE_PATTERNS:
        text = re.sub(pattern, ' ', text)
    for pattern, replacement in MEDICAL_NORMALIZATION:
        text = re.sub(pattern, replacement, text)
    # Simpan huruf, angka, dan tanda hubung di tengah token (misalnya covid-19).
    text = re.sub(r'[^a-z0-9\s-]', ' ', text)
    text = re.sub(r'(?<![a-z0-9])-|-(?![a-z0-9])', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def tokenize(text):
    return text.split()

def remove_stopwords(tokens):
    return [token for token in tokens if token not in stopword_final]

def stem_tokens(tokens):
    # Stemmer Sastrawi bisa lambat; cache agar kata berulang tidak diproses ulang.
    result = []
    for token in tokens:
        if token in protected_words or token in protected_medical_tokens or any(ch.isdigit() for ch in token):
            result.append(token)
        else:
            result.append(stem_cached(token))
    return result

from functools import lru_cache
@lru_cache(maxsize=100000)
def stem_cached(token):
    return stemmer.stem(token)

def preprocessing_steps(text):
    folded = case_folding(text)
    cleaned = custom_cleaning(text)
    tokens = tokenize(cleaned)
    without_stopwords = remove_stopwords(tokens)
    stemmed = stem_tokens(without_stopwords)
    return {
        'case_folding': folded,
        'cleaning': cleaned,
        'tokens': tokens,
        'tanpa_stopword': without_stopwords,
        'stemming': stemmed,
        'hasil_akhir': ' '.join(stemmed),
    }

def preprocess(text):
    """Fungsi utama untuk indexing DAN query; keluaran string token dipisah spasi."""
    return preprocessing_steps(text)['hasil_akhir']


synonym_dict = {
    "alergi": ["reaksi alergi", "hipersensitivitas"],
    "gejala": ["tanda", "ciri"],
    "penyebab": ["faktor pemicu", "pemicu"],
    "mengatasi": ["menangani", "meredakan"],
    "pengobatan": ["terapi", "perawatan"],
    "bayi": ["anak bayi", "infant"],
    "anak": ["kanak-kanak", "buah hati"],
    "gatal": ["pruritus", "rasa gatal"],
    "kulit": ["jaringan kulit", "permukaan kulit"],
    "kolik": ["nyeri kolik", "kolik infantil"],
    "susu": ["produk susu", "susu sapi"],
    "lebah": ["serangga lebah", "sengatan lebah"],
    "tangan": ["telapak tangan", "bagian tangan"],
    "keputihan": ["fluor albus", "cairan vagina"],
    "kelelahan": ["letih", "kecapekan"],
    "pencegahan": ["prevensi", "upaya mencegah"],
    "kesehatan": ["kondisi sehat", "kebugaran"],
    "nutrisi": ["gizi", "zat gizi"],
    "makanan": ["pangan", "asupan"],
    "demam": ["panas", "suhu tubuh meningkat"]
}


def expanded_phrases(query):
    phrases=[query]
    lower=query.lower()
    for key,values in synonym_dict.items():
        if re.search(r'(?<!\w)'+re.escape(key)+r'(?!\w)',lower):
            phrases.extend(values)
    return list(dict.fromkeys(p.strip() for p in phrases if p.strip()))


def build_query(text, model, expanded=False):
    attach_jvm()
    from org.apache.lucene.queryparser.classic import QueryParser
    phrases = expanded_phrases(text) if expanded else [text]
    parts = []
    for phrase in phrases:
        processed = phrase if model == 'standard_bm25' else preprocess(phrase)
        if not processed.strip():
            continue
        parser = QueryParser('contents', ANALYZERS[model])
        parts.append(parser.parse(QueryParser.escape(processed)))
    if not parts:
        return None
    if len(parts) == 1:
        return parts[0]
    builder = BooleanQuery.Builder()
    for part in parts:
        builder.add(part, BooleanClause.Occur.SHOULD)
    return builder.build()

def retrieve(query_text, model='custom_bm25', top_k=10, expanded=False):
    attach_jvm()
    columns = ['Peringkat', 'ID', 'Judul', 'Score', 'Cuplikan', 'URL']
    q = build_query(query_text, model, expanded)
    if q is None:
        return pd.DataFrame(columns=columns)
    searcher = get_searcher(model)
    hits = searcher.search(q, int(top_k)).scoreDocs
    rows = []
    for rank, hit in enumerate(hits, 1):
        stored = searcher.storedFields().document(hit.doc)
        did = str(stored.get('id'))
        meta = META.get(did, {})
        rows.append({'Peringkat': rank, 'ID': did, 'Judul': meta.get('judul', stored.get('judul')),
                     'Score': float(hit.score), 'Cuplikan': str(meta.get('isi', ''))[:200],
                     'URL': str(meta.get('url', ''))})
    return pd.DataFrame(rows, columns=columns)


reader = SEARCH_CONTEXT['custom'][1]
N = reader.numDocs()
doc_tokens = {str(row['id']): set(str(row['teks_clean']).split()) for _, row in df.iterrows()}
id_to_doc = {}
for i in range(reader.maxDoc()):
    doc = reader.storedFields().document(i)
    id_to_doc[str(doc.get('id'))] = i

def vector_from_lucene(docid, article_id):
    attach_jvm()
    tv = reader.termVectors().get(int(docid), 'contents')
    if tv is None:
        raise ValueError('Term vector tidak tersedia')
    enum = tv.iterator()
    out = {}
    for term in doc_tokens.get(str(article_id), set()):
        if enum.seekExact(BytesRef(term)):
            tf = enum.totalTermFreq()
            doc_freq = max(1, reader.docFreq(Term('contents', term)))
            out[term] = float(tf) * (math.log((N + 1) / (doc_freq + 1)) + 1)
    return out

def rocchio(query, relevant_ids, nonrelevant_ids=(), alpha=1.0, beta=0.75, gamma=0.15, top_terms=15):
    attach_jvm()
    relevant_ids = list(dict.fromkeys(str(x) for x in relevant_ids))
    nonrelevant_ids = list(dict.fromkeys(str(x) for x in nonrelevant_ids))
    if not relevant_ids:
        raise ValueError('Pilih minimal satu artikel relevan.')
    if set(relevant_ids) & set(nonrelevant_ids):
        raise ValueError('Artikel tidak boleh sekaligus relevan dan tidak relevan.')
    def centroid(ids):
        if not ids:
            return Counter()
        c = Counter()
        for article_id in ids:
            if article_id not in id_to_doc:
                raise ValueError(f'ID artikel tidak ditemukan: {article_id}')
            c.update(vector_from_lucene(id_to_doc[article_id], article_id))
        return Counter({term: value / len(ids) for term, value in c.items()})
    weights = Counter()
    for term in preprocess(query).split():
        weights[term] += alpha
    for term, value in centroid(relevant_ids).items():
        weights[term] += beta * value
    for term, value in centroid(nonrelevant_ids).items():
        weights[term] -= gamma * value
    return sorted(((term, float(value)) for term, value in weights.items() if value > 0),
                  key=lambda x: (-x[1], x[0]))[:top_terms]

def retrieve_weighted(weighted_terms, top_k=10, model="custom_bm25"):
    """Weighted Rocchio retrieval pada indeks custom dengan similarity sesuai model terpilih."""
    if model == "standard_bm25":
        raise ValueError("Rocchio berbasis indeks custom. Pilih Custom BM25 atau Custom LMDirichlet.")
    attach_jvm()
    columns = ['Peringkat', 'ID', 'Judul', 'Score', 'Cuplikan', 'URL']
    if not weighted_terms:
        return pd.DataFrame(columns=columns)
    builder = BooleanQuery.Builder()
    for term, weight in weighted_terms:
        builder.add(BoostQuery(TermQuery(Term('contents', term)), float(weight)), BooleanClause.Occur.SHOULD)
    searcher = get_searcher(model)
    hits = searcher.search(builder.build(), int(top_k)).scoreDocs
    rows = []
    for rank, hit in enumerate(hits, 1):
        stored = searcher.storedFields().document(hit.doc)
        did = str(stored.get('id'))
        meta = META.get(did, {})
        rows.append({'Peringkat': rank, 'ID': did, 'Judul': meta.get('judul', stored.get('judul')),
                     'Score': float(hit.score), 'Cuplikan': str(meta.get('isi', ''))[:200],
                     'URL': str(meta.get('url', ''))})
    return pd.DataFrame(rows, columns=columns)
