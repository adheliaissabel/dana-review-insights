import pandas as pd, re

D = pd.read_csv("data/processed/reviews_topics_sentiment.csv")
md = open("reports/ringkasan_per_topik.md", encoding="utf8").read()

ringkasan = {}
for blok in re.split(r"^## ", md, flags=re.M)[1:]:
    topik = blok.split("\n")[0].strip()
    ringkasan[topik] = re.search(r"Ringkasan \(TextRank\): (.+)", blok).group(1)

N = 14
HANYA_YAKIN = True   # False = semua ulasan topik; True = hanya yang yakin (bukan low_conf)

for topik, g in D[D.topic_label != "Tidak terklasifikasi"].groupby("topic_label"):
    if HANYA_YAKIN:
        g = g[~g.low_conf]
    print(f"\n===== {topik}  (n={len(g)})\nRINGKASAN: {ringkasan[topik]}\n")
    for i, (_, r) in enumerate(g.sample(N, random_state=7).iterrows(), 1):
        teks = re.sub(r"\s+", " ", str(r.text_raw))
        tanda = " [kurang yakin]" if r.low_conf else ""
        print(f"{i}. ({len(teks.split())} kata, p={r.topic_prob:.2f}){tanda} {teks}")