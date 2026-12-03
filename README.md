# SehatSearch — Mesin Pencari Artikel Kesehatan

SehatSearch adalah proyek UAS mata kuliah **Information Retrieval** untuk mencari artikel kesehatan dari [HelloSehat](https://hellosehat.com/). Proyek ini menggunakan **Apache PyLucene 10.3.0** sebagai mesin indexing dan retrieval, serta **Streamlit** untuk antarmuka web.

## Anggota Kelompok

| No. | Nama | NPM |
|---|---|---|
| 1 | [Illiza Khairamisa] | [2408107010017] |
| 2 | [Hani Huriyah Ahmad] | [2408107010020] |
| 3 | [Dedek Saleha] | [2408107010023] |
| 4 | [Dara Ramadhani] | [2408107010028] |

## Dataset

- **Sumber:** artikel kesehatan dari HelloSehat.
- **Jumlah:** 625 artikel pada korpus mentah dan 625 artikel pada korpus hasil preprocessing.
- **Korpus mentah:** `data/corpus_raw.json`.
- **Korpus preprocessing:** `data/corpus_clean.json`.
- **Kategori:** mengikuti nilai `kategori` yang tersimpan di korpus; kategori artikel dapat dilihat langsung pada dataset.
- **Duplicate checking:** dilakukan pada notebook crawling, termasuk pemeriksaan URL, hash isi, dan kemiripan dokumen. Bukti pemeriksaan dapat dilihat pada output `01_Crawling.ipynb`. Jika tersedia, tambahkan `results/duplicate_top10_pasangan_termirip.csv` dari hasil notebook tersebut.

## Metode dan Fitur

**Model retrieval:**
1. Standard BM25
2. Custom BM25
3. Custom LMDirichlet

**Fitur:** pencarian artikel, pemilihan model, pengaturan jumlah hasil, Query Expansion, serta Rocchio Relevance Feedback (penandaan artikel relevan/tidak relevan).

## Struktur Repository

```text
SehatSearch/
├── notebooks/
│   ├── 01_Crawling.ipynb
│   ├── 02_Preprocessing.ipynb
│   ├── 03_Indexing_Retrieval_Akurat.ipynb
│   └── 05_SehatSearch_Final.ipynb
├── data/
│   ├── corpus_raw.json
│   ├── corpus_clean.json
│   ├── relevance_judgments.csv
│   ├── hasil_retrieval.csv
│   ├── evaluasi_per_query.csv
│   └── perbandingan_model.csv
├── results/
│   └── duplicate_top10_pasangan_termirip.csv  # jika sudah diekspor
├── src/
│   ├── app_sehatsearch_final.py
│   └── sehatsearch_backend_final.py
├── README.md
├── requirements.txt
└── .gitignore
```

**Catatan:** Notebook `04_Query_Evaluasi_Interface_Akurat.ipynb` adalah versi lama dan tidak disertakan dalam repository final karena fungsi yang diperlukan sudah terdapat pada notebook 03. Folder `lucene_index/` tidak wajib diunggah; indeks dapat dibuat ulang dengan notebook 03.

## Dependencies

- Python, Java/JDK, Apache PyLucene 10.3.0, dan Google Colab (lingkungan yang digunakan pada proyek).
- Streamlit, pandas, NumPy, Requests, Beautiful Soup, scikit-learn, Sastrawi, tqdm, dan ipywidgets.
- Cloudflare Tunnel (`cloudflared`) untuk membuka Streamlit dari Google Colab.

Instal library Python umum:

```bash
pip install -r requirements.txt
```

**Penting:** `requirements.txt` **tidak menginstal PyLucene**. PyLucene menggunakan Java/JCC dan proses build khusus; ikuti bagian instalasi di notebook `03_Indexing_Retrieval_Akurat.ipynb` atau `05_SehatSearch_Final.ipynb`. Versi Python dan JDK harus kompatibel dengan PyLucene yang dibangun.

## Cara Menjalankan di Google Colab

### A. Siapkan folder proyek

1. Buat folder `UASPI` di Google Drive (`MyDrive/UASPI`).
2. Letakkan `corpus_clean.json` di folder tersebut atau dalam subfolder `data/`.
3. Pastikan folder indeks `lucene_index/standard` dan `lucene_index/custom` tersedia. Jika belum, jalankan notebook `03_Indexing_Retrieval_Akurat.ipynb` untuk membuat indeks. Proses ini memerlukan PyLucene yang sudah berhasil diinstal.
4. Buka `05_SehatSearch_Final.ipynb` di Colab.

### B. Hubungkan Google Drive

```python
from google.colab import drive
drive.mount('/content/drive')
```

Jalankan cell instalasi dependencies ringan dan pemeriksaan PyLucene pada notebook 05. Jika `import lucene` sudah berhasil, **lewati cell build PyLucene**. Jika belum, ikuti cell build opsional pada notebook secara berurutan. Instalasi/build PyLucene dapat memakan waktu cukup lama.

### C. Jalankan backend dan interface

Notebook 05 memiliki cell yang menyiapkan `/content/sehatsearch_backend.py` dan `/content/app.py` serta menjalankan Streamlit. Jalankan cell persiapan, pengujian backend, dan peluncuran Streamlit sesuai urutan notebook.

Alternatif menggunakan dua file Python yang ada di repository:

```python
import shutil
shutil.copy('/content/drive/MyDrive/UASPI/app_sehatsearch_final.py', '/content/app.py')
shutil.copy('/content/drive/MyDrive/UASPI/sehatsearch_backend_final.py', '/content/sehatsearch_backend.py')
```

Jika memakai alternatif tersebut, pastikan kedua file sumber sudah berada pada lokasi Drive di atas dan indeks tersedia. Jalankan Streamlit di Colab:

```bash
streamlit run /content/app.py --server.port 8501 --server.address 0.0.0.0 --server.headless true
```

Pada Colab, jalankan server sebagai proses latar belakang melalui cell notebook 05 agar cell berikutnya tetap dapat digunakan.

### D. Buka GUI dengan Cloudflare Tunnel

Jika file `cloudflared` belum ada di direktori kerja Colab:

```bash
wget -q https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 -O cloudflared
chmod +x cloudflared
```

Setelah Streamlit aktif pada port 8501, jalankan:

```bash
./cloudflared tunnel --protocol http2 --url http://127.0.0.1:8501
```

Buka URL sementara `https://...trycloudflare.com` yang muncul. **Biarkan proses Streamlit dan tunnel tetap berjalan** selama demo. URL tunnel bersifat sementara dan dapat diakses pihak yang mengetahui link-nya; jangan gunakan untuk data rahasia.

## Contoh Query dan Hasil Pencarian

Contoh query uji yang terdapat pada hasil evaluasi:

```text
Alergi susu sapi pada anak
```

Contoh hasil yang tercatat pada `data/hasil_retrieval.csv` untuk **Standard BM25**:

- **Peringkat 1:** *Mengulik Anak Alergi Susu Sapi, Penyebab hingga Alternatif Susu*
- **Sumber:** https://hellosehat.com/alergi/gejala-dan-tanda-anak-alergi-susu-sapi/

Hasil dan peringkat dapat berbeda jika model, query expansion, atau Rocchio diubah. Untuk membandingkan metode, jalankan query yang sama dengan model berbeda.

## Evaluasi

Evaluasi menggunakan **10 query**, dengan **164 pasangan query–dokumen** yang diberi label relevansi manual (`1` relevan; `0` tidak relevan). Metrik yang digunakan adalah Precision@10, Recall, F1, dan MAP@10 berbasis dokumen yang telah dinilai (*pooled judgments*).

| Model | Precision@10 | Recall | F1 | MAP@10 (pooled) |
|---|---:|---:|---:|---:|
| Standard BM25 | 0.380 | 0.773 | 0.445 | 0.637 |
| Custom BM25 | 0.420 | 0.797 | 0.485 | 0.710 |
| Custom LMDirichlet | **0.440** | **0.886** | **0.524** | **0.735** |

File pendukung:

- `data/relevance_judgments.csv` — label relevansi manual.
- `data/hasil_retrieval.csv` — hasil pencarian untuk query uji.
- `data/evaluasi_per_query.csv` — evaluasi per query.
- `data/perbandingan_model.csv` — ringkasan metrik setiap model.

Pada kumpulan query dan penilaian ini, **Custom LMDirichlet** memperoleh nilai tertinggi di keempat metrik. Hasil ini tidak berarti model tersebut selalu paling baik untuk semua query.

## Catatan Reproduksibilitas

- Notebook dan aplikasi menggunakan path Google Drive `/content/drive/MyDrive/UASPI`; ubah path atau environment variable `SEHATSEARCH_PROJECT` jika lokasi proyek berbeda.
- File indeks Lucene adalah keluaran dari proses indexing dan tidak dibuat otomatis saat menjalankan GUI.
- PyLucene dijalankan dalam proses Python yang memiliki JVM; jika runtime Colab di-reset, instalasi dan proses server mungkin perlu diulang.
- Sebelum pengumpulan, lengkapi nama/NPM anggota dan sertakan bukti duplicate checking yang benar-benar diekspor dari notebook.
