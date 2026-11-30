# DANA Review Insights
 
Sistem analisis tren ulasan aplikasi **DANA** di Google Play untuk Product Manager (PM): mengelompokkan ulasan ke dalam topik secara otomatis (LDA), menilai sentimen, meringkas tiap topik, lalu menyajikannya dalam dasbor Streamlit.
 
## Ringkasan
 
- **Data:** 18.000 ulasan DANA (bahasa Indonesia, 31 Okt – 17 Nov 2026) hasil scraping mandiri; setelah pembersihan menjadi **11.136 ulasan**. Nama pengguna tidak diambil.
- **Topik (LDA, k = 8):** coherence c_v = 0,452. Topik terbesar: Gangguan Jaringan (21,8%) dan Pujian Umum (20,7%).
- **Sentimen:** model pre-trained `w11wo/indonesian-roberta-base-sentiment-classifier` (positif / netral / negatif).
- **Ringkasan:** extractive TextRank per topik, lengkap dengan contoh ulasan asli.
- **Dasbor:** Streamlit + Plotly dengan filter tanggal, versi, rating, sentimen, dan topik.
## Pembagian tahap
 
| No. | Tahap | Berkas utama |
|---|---|---|
| **01** | Pengumpulan, pembersihan, dan EDA data | `01_scraper.ipynb` |
| **02** | NLP: topic modeling, sentimen, ringkasan, evaluasi | `02_nlp_topik_sentimen_ringkasan.ipynb` |
| **03** | Analisis, visualisasi, dan dasbor untuk PM | `03_starter_analisis_visualisasi.ipynb`, `app/app.py` |
 
Arah data: `raw → clean → processed → dasbor`.
 
## Struktur repo
 
```
dana-review-insights/
├── 01_scraper.ipynb                              scraping, cleaning, EDA
├── 02_nlp_topik_sentimen_ringkasan.ipynb         LDA, sentimen, ringkasan, evaluasi
├── 03_starter_analisis_visualisasi.ipynb         analisis dan grafik dari hasil NLP
├── app/
│   ├── app.py                                    dasbor Streamlit
│   └── requirements.txt                          dependensi dasbor (ringan)
├── .streamlit/config.toml                        tema dasbor
├── data/
│   ├── raw/reviews_raw.csv                       data mentah (18.000)
│   ├── clean/reviews_clean.csv                   data bersih (11.136), input NLP
│   ├── labels/label_manual.csv                   100 ulasan berlabel manual (evaluasi)
│   └── processed/reviews_topics_sentiment.csv    hasil NLP, input dasbor
├── reports/
│   ├── eda_overview.png, eda_per_hari.png        hasil EDA
│   ├── coherence_k.png                           pemilihan jumlah topik
│   ├── ringkasan_per_topik.md                    ringkasan per topik
│   └── evaluasi_nlp.md                           evaluasi terhadap label manual
└── requirements.txt                              dependensi lengkap (notebook + dasbor)
```
 
## Cara menjalankan
 
Semua perintah dijalankan dari **folder utama repo**.
 
### Dasbor 
 
```bash
pip install -r app/requirements.txt
streamlit run app/app.py
```
 
Dasbor membaca `data/processed/reviews_topics_sentiment.csv` dan `reports/ringkasan_per_topik.md`. 
 
### Notebook
 
```bash
pip install -r requirements.txt
jupyter notebook
```
 
| Notebook | Catatan |
|---|---|
| `01_scraper.ipynb` | Scraping membutuhkan internet. Data mentah dan bersih sudah ada di `data/`, jadi tidak wajib diulang. |
| `02_nlp_topik_sentimen_ringkasan.ipynb` | Disarankan di Google Colab dengan GPU T4 untuk IndoBERT (di CPU bisa 20–40 menit). Hasil topik dapat diulang karena `random_state` dikunci. |
| `03_starter_analisis_visualisasi.ipynb` | Hanya membaca hasil NLP; selesai dalam hitungan detik. Grafik disimpan ke `reports/figures/`. |
 
## Metode
 
1. **Praproses.** Huruf kecil, hapus URL/angka/emoji/tanda baca, normalisasi kata tidak baku dengan kamus slang, stopword Sastrawi ditambah stopword khusus. `text_norm` (masih memuat negasi) dipakai untuk sentimen, `text_clean` untuk LDA.
2. **Topic modeling.** LDA Gensim, k = 4–10 diuji, dipilih k = 8 (c_v tertinggi). Kata negasi digabung dengan kata berikutnya (`tidak_login`). Label topik diberikan manual dari kata kunci teratas. Hari lonjakan 6 Nov diuji dengan dan tanpa.
3. **Sentimen.** IndoBERT/RoBERTa pada `text_norm`; baseline TF-IDF + Logistic Regression disimpan sebagai pembanding.
4. **Ringkasan.** Hingga 150 ulasan berprobabilitas topik tertinggi per topik, lalu TextRank memilih 3 ulasan paling representatif.
## Hasil
 
| Topik | % ulasan | % negatif |
|---|---|---|
| Gangguan Jaringan | 21,8% | 83% |
| Pujian Umum | 20,7% | 23% |
| Login, Akun & Update | 11,4% | 79% |
| Saldo Hilang/Mendadak | 11,3% | 84% |
| Cicilan, Limit & Fitur | 10,8% | 67% |
| Event/Danapoly Error | 8,0% | 92% |
| Event Hadiah & Scam | 7,3% | 77% |
| Transfer/Top-up Tidak Masuk | 7,2% | 78% |
| Tidak terklasifikasi | 1,5% | 62% |
 
Temuan utama:
 
- **68,1%** ulasan bersentimen negatif (59,8% tanpa hari lonjakan).
- **6 Nov 2026** terjadi lonjakan 3.691 ulasan (33% data); 41,9% di antaranya masuk topik Gangguan Jaringan, dibanding 11,9% pada hari biasa.
- **Versi 2.151.0** berindikasi lebih bermasalah (tanpa hari lonjakan: 61,8% negatif vs 51,0% pada versi 2.150.1). Selisih porsi topiknya kecil, sehingga ini indikasi, bukan bukti bug.
## Evaluasi (100 ulasan berlabel manual)
 
| | Hasil |
|---|---|
| Coherence c_v (k = 8) | 0,452 |
| Topik cocok label manual | 49,0% (54,4% untuk ulasan yang yakin) |
| Sentimen IndoBERT/RoBERTa | accuracy 0,72, macro-F1 0,678 |
| Sentimen baseline TF-IDF | accuracy 0,67, macro-F1 0,647 |
 
Detail dan tabel silang ada di [`reports/evaluasi_nlp.md`](reports/evaluasi_nlp.md).
 
## Kolom hasil NLP (`reviews_topics_sentiment.csv`)
 
| Kolom | Arti |
|---|---|
| `topic_id`, `topic_label`, `topic_prob` | topik dominan LDA (k = 8) dan keyakinannya |
| `low_conf` | `True` = topik kurang yakin (±28% data, umumnya ulasan sangat pendek) |
| `sentimen` | **sentimen final** (IndoBERT/RoBERTa): positif / netral / negatif |
| `sentimen_bert`, `sentimen_bert_skor`, `sentimen_tfidf` | hasil tiap model dan skor keyakinan; `sentimen_tfidf` hanya pembanding |
| `versi_grp` | versi aplikasi yang dikelompokkan |
| `is_spike` | `True` = ulasan pada hari lonjakan 6 Nov |
| `bertopic_id`, `pseudo` | kolom pendukung, tidak dipakai di analisis utama |
 
## Keterbatasan
 
- Topik adalah perkiraan; label ditafsirkan manusia dari kata kunci LDA. Ulasan "Login/Akun" sering tertukar dengan "Saldo/Transfer" karena kata *masuk* ambigu, dan topik UI/fitur tidak terbentuk sendiri.
- Kelas netral lemah, sehingga porsi sentimen negatif cenderung terlalu tinggi. Gunakan hasil untuk menentukan prioritas, bukan sebagai angka mutlak.
- Lonjakan 6 Nov (±33% data) memengaruhi topik dan perbandingan versi; bandingkan juga tanpa hari lonjakan (filter tersedia di dasbor).
- Rentang data hanya ±17 hari, sehingga tren jangka panjang tidak dapat disimpulkan.
- Evaluasi memakai 100 ulasan, jadi selisih kecil antar model belum tentu nyata. Rating tidak selalu sesuai isi ulasan.
 