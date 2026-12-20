# Proyek Akhir: Menyelesaikan Permasalahan Institusi Pendidikan Jaya Jaya Institut

- Nama: Ali Musthafa Kamal
- Email: alimusthafakamal@gmail.com
- Id Dicoding: **alimusthafakamal**

## Business Understanding

Jaya Jaya Institut adalah institusi pendidikan tinggi yang berdiri sejak tahun 2000 dan telah mencetak banyak lulusan bereputasi baik. Namun, banyak mahasiswanya tidak menyelesaikan pendidikan (**dropout**). Tingkat dropout yang tinggi merugikan institusi: pendapatan uang kuliah hilang, akreditasi dan reputasi turun, dan sumber daya yang sudah diinvestasikan pada mahasiswa terbuang. Institut ingin mendeteksi mahasiswa yang berisiko dropout **sedini mungkin** agar dapat diberi bimbingan khusus.

### Permasalahan Bisnis

1. Berapa tingkat dropout Jaya Jaya Institut saat ini?
2. Faktor apa saja (akademik, finansial, demografis) yang paling memengaruhi mahasiswa untuk dropout?
3. Bagaimana pihak institut dapat memonitor performa mahasiswa dan faktor-faktor tersebut dengan mudah?
4. Bagaimana institut dapat mengidentifikasi lebih awal mahasiswa yang berisiko dropout?

### Cakupan Proyek

1. **Data understanding dan EDA** dataset performa mahasiswa untuk menemukan faktor pendorong dropout.
2. **Data preparation:** menerjemahkan kode kategori menjadi label, membuat kolom turunan, dan menyimpan tabel siap-dashboard ke SQLite.
3. **Business dashboard** di **Metabase** untuk memonitor dropout rate dan faktor-faktornya, dengan filter per jurusan.
4. **Model machine learning** (Random Forest) untuk memprediksi risiko dropout.
5. **Prototype** Streamlit (`app.py`) yang dapat dijalankan di lokal maupun Streamlit Community Cloud.
6. Kesimpulan dan rekomendasi action items.

### Persiapan

Sumber data: dataset **students' performance** dari Dicoding: https://github.com/dicodingacademy/dicoding_dataset/blob/main/students_performance/README.md (salinannya ada di `data/data.csv`, pemisah `;`). Dataset ini berasal dari UCI Machine Learning Repository, [Predict Students' Dropout and Academic Success](https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success). Dataset berisi 4.424 mahasiswa dan 37 kolom, tanpa missing value maupun duplikat. Kode kategori diterjemahkan dengan `labels.py` sesuai deskripsi dataset di UCI.

Struktur proyek:

```
├── data/
│   ├── data.csv                  # dataset mentah
│   └── students.db               # SQLite (tabel `students`), sumber data dashboard Metabase
├── model/
│   └── rf_dropout_model.joblib   # model Random Forest + daftar fitur
├── notebook.ipynb                # seluruh proses data science (sudah dijalankan)
├── app.py                        # prototype Streamlit
├── labels.py                     # peta kode kategori -> label
├── metabase.db.mv.db             # database Metabase berisi dashboard
├── alimusthafakamal-dashboard.png  # screenshot dashboard
├── requirements.txt              # library Python (notebook + prototype)
├── Dockerfile                    # image prototype Streamlit
├── docker-compose.yml            # menjalankan Metabase (dengan dashboard) + prototype
└── README.md
```

Setup environment:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

jupyter notebook notebook.ipynb  # menjalankan ulang analisis, membuat data/students.db dan model
```

## Business Dashboard

Dashboard **Student Dropout Monitoring - Jaya Jaya Institut** dibuat dengan **Metabase v0.66.2** (image Docker `metabase/metabase:v0.66.2`, versi stable yang lebih baru dari v0.46.4 di latihan). Sumber datanya adalah tabel `students` di `data/students.db` (SQLite). Screenshot: `alimusthafakamal-dashboard.png`.

**Tujuan dashboard:** membantu manajemen dan staf akademik Jaya Jaya Institut untuk
1. memonitor kondisi dropout saat ini (dropout rate, jumlah dropout, graduation rate);
2. memahami faktor akademik, finansial, dan demografis yang paling berkaitan dengan dropout;
3. menentukan prioritas intervensi, baik per kelompok mahasiswa maupun per jurusan (dengan filter **Course**).

![Dashboard](alimusthafakamal-dashboard.png)

Isi dashboard (semua kartu dapat difilter per **Course/jurusan**):

| Bagian | Visualisasi | Tujuan |
|---|---|---|
| KPI | Total mahasiswa, dropout rate, jumlah dropout, graduation rate | Gambaran umum kondisi institut |
| Status | Donut distribusi Dropout / Enrolled / Graduate | Proporsi tiap status |
| Akademik | Rata-rata MK lulus dan nilai per semester menurut status; dropout rate per jumlah MK lulus semester 2 | Faktor terkuat: performa akademik semester berjalan |
| Finansial | Dropout rate menurut uang kuliah up to date, debtor, beasiswa | Faktor finansial |
| Demografi | Dropout rate menurut kelompok usia saat mendaftar, gender dan waktu kuliah (pagi/malam) | Kelompok rentan |
| Jurusan | Dropout rate per jurusan | Prioritas program studi |

**Insight utama dari dashboard:**
- **Dropout rate 32,1%** (1.421 dari 4.424 mahasiswa) dan graduation rate hanya 49,9%.
- **Performa akademik adalah sinyal paling jelas.** Rata-rata MK lulus mahasiswa dropout hanya 2,55 (semester 1) dan 1,94 (semester 2), dibanding 6,23 dan 6,18 pada graduate. Rata-rata nilainya juga turun dari 7,26 ke 5,90, sedangkan nilai graduate stabil sekitar 12,6–12,7. Mahasiswa yang tidak lulus satu MK pun di semester 2 dropout **83,6%**, dan yang lulus 6 MK atau lebih hanya **7,4%**.
- **Finansial:** dropout rate mahasiswa yang uang kuliahnya tidak up to date **86,6%** (vs 24,7%), debtor **62,0%** (vs 28,3%), dan penerima beasiswa hanya **12,2%** (vs 38,7%).
- **Demografi:** dropout rate naik dari 21,2% (usia daftar ≤ 20) ke 59,8% (usia 26–30). Laki-laki kelas malam paling rentan (55,6%), perempuan kelas pagi paling aman (23,9%).
- **Jurusan:** dropout tertinggi di Biofuel Production Technologies (66,7%), Equinculture (55,3%), Informatics Engineering (54,1%), dan Management evening (50,7%). Terendah di Nursing (15,4%).

Akses dashboard dengan Metabase (dari folder proyek):

```bash
docker compose up -d metabase
```

Compose langsung memakai `metabase.db.mv.db` di folder proyek sebagai database Metabase (`MB_DB_FILE`), sehingga dashboard langsung tersedia.

Alternatif tanpa compose:

```bash
docker create --name metabase -p 3000:3000 \
  -v "$(pwd)/data:/data" metabase/metabase:v0.66.2
docker cp metabase.db.mv.db metabase:/metabase.db/metabase.db.mv.db
docker start metabase
```

Buka http://localhost:3000 lalu login dengan:

- Email: `root@mail.com`
- Password: `root123`

Koneksi database di Metabase memakai path `/data/students.db`, sehingga folder `data/` harus di-mount ke `/data` seperti perintah di atas.

## Menjalankan Sistem Machine Learning

Prototype (`app.py`) adalah aplikasi Streamlit untuk staf akademik. Isi data mahasiswa (data diri, kondisi finansial, dan hasil akademik semester 1 dan 2), lalu tekan **Prediksi**. Aplikasi menampilkan:

- **probabilitas dropout** beserta kategori risiko (rendah < 40%, sedang 40–70%, tinggi ≥ 70%) dan saran tindakan;
- **faktor risiko yang terdeteksi** (misalnya uang kuliah belum lunas atau tidak ada MK yang lulus), beserta dropout rate historisnya.

Model yang dipakai adalah Random Forest dengan 17 fitur. Untuk kelas Dropout pada test set: recall 0,81, precision 0,80, F1 0,80. ROC-AUC-nya 0,93.

Menjalankan di lokal:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Atau dengan Docker:

```bash
docker compose up -d app
```

Aplikasi terbuka di http://localhost:8501. Perintah `docker compose up -d` menjalankan dashboard dan prototype sekaligus.

Link prototype di Streamlit Community Cloud: **https://education-kamaldev.streamlit.app/**

## Conclusion

Jawaban atas setiap permasalahan bisnis (angka dari `notebook.ipynb` dan dashboard):

**1. Berapa tingkat dropout saat ini?**
Tingkat dropout Jaya Jaya Institut adalah **32,1%** (1.421 dari 4.424 mahasiswa), dengan 49,9% lulus dan 17,9% masih terdaftar. Hampir satu dari tiga mahasiswa tidak menyelesaikan studinya.

**2. Faktor apa yang paling memengaruhi dropout?**
- **Akademik (paling kuat):** jumlah MK lulus dan nilai semester 1 dan 2 memiliki korelasi terkuat dengan dropout (sekitar −0,48 sampai −0,57) dan menjadi 4 fitur terpenting di model. Dropout rate **83,6%** jika tidak lulus satu MK pun di semester 2, dan **7,4%** jika lulus 6 MK atau lebih. Sebaliknya, median nilai masuk hanya sedikit berbeda (123,6 dropout vs 127,4 graduate), jadi risiko lebih terlihat dari performa selama kuliah.
- **Finansial:** uang kuliah tidak up to date → dropout **86,6%** (vs 24,7%), debtor → **62,0%** (vs 28,3%), penerima beasiswa → **12,2%** (vs 38,7%).
- **Demografis:** usia saat mendaftar di atas 25 tahun → **55,9%**, laki-laki → **45,1%** (perempuan 25,1%), kelas malam → **42,9%** (kelas pagi 30,8%). Jurusan dengan dropout di atas 50%: Biofuel Production Technologies, Equinculture, Informatics Engineering, dan Management (evening).

**Profil mahasiswa dengan risiko dropout tertinggi:** mahasiswa yang memiliki **gabungan beberapa faktor risiko**, yaitu tidak lulus MK di semester 2, uang kuliah tidak up to date atau berstatus debtor, mendaftar di usia di atas 25 tahun, laki-laki, dan tanpa beasiswa. Menurut notebook:
- uang kuliah tidak up to date dan tidak lulus satu MK pun di semester 2 → dropout **97,0%** (265 mahasiswa);
- usia daftar di atas 25 dan tidak lulus satu MK pun di semester 2 → dropout **96,2%** (346 mahasiswa);
- memiliki 4 dari 6 faktor risiko atau lebih → dropout **92,1%** (470 mahasiswa), dibanding **5,3%** tanpa faktor risiko;
- bahkan sebelum ada nilai kuliah, laki-laki, usia daftar di atas 25, dan tanpa beasiswa → dropout **66,8%** (455 mahasiswa).

**3. Bagaimana memonitor performa mahasiswa?**
Dashboard Metabase **Student Dropout Monitoring** menampilkan KPI dropout serta dropout rate menurut faktor akademik, finansial, demografis, dan jurusan, dengan filter per jurusan. Dengan dashboard ini, institut dapat memantau kelompok mana yang paling berisiko dan menilai dampak intervensi dari waktu ke waktu.

**4. Bagaimana mengidentifikasi mahasiswa berisiko lebih awal?**
Model **Random Forest** dengan 17 fitur dipilih dari perbandingan dengan Logistic Regression dan Gradient Boosting (ROC-AUC cross-validation 0,913, tertinggi). Pada test set (885 mahasiswa), performa untuk kelas **Dropout** adalah:
- **recall 0,81:** 229 dari 284 mahasiswa dropout terdeteksi;
- **precision 0,80:** dari 285 mahasiswa yang diprediksi dropout, 229 benar dropout (56 sebenarnya tidak);
- **F1-score 0,80**;
- **ROC-AUC 0,93** dan akurasi 0,87.

Model ini dipakai lewat prototype Streamlit (https://education-kamaldev.streamlit.app/). Staf akademik cukup memasukkan data mahasiswa setelah semester berjalan untuk mendapatkan probabilitas dropout, kategori risiko, dan faktor risikonya, lalu memprioritaskan bimbingan untuk mahasiswa berisiko tinggi. Salah prediksi pada mahasiswa yang sebenarnya aman hanya berarti bimbingan tambahan, jadi kesalahan jenis ini masih dapat diterima.

### Rekomendasi Action Items

- **Early warning setelah semester 1:** jalankan model untuk semua mahasiswa setiap akhir semester. Mahasiswa dengan probabilitas dropout ≥ 70%, atau yang lulus kurang dari setengah MK yang diambil, wajib mengikuti konseling akademik dan mendapat dosen pembimbing atau tutor sebaya.
- **Intervensi finansial:** buat sistem peringatan otomatis untuk mahasiswa yang uang kuliahnya terlambat atau berstatus debtor, lalu tawarkan skema cicilan, keringanan, atau bantuan beasiswa. Faktor ini paling mudah diintervensi dan dampaknya besar (dropout rate 87% vs 25%).
- **Perluas beasiswa dan bantuan kerja paruh waktu di kampus** dengan prioritas pada mahasiswa berprestasi yang kesulitan finansial, karena penerima beasiswa memiliki dropout rate terendah (12%).
- **Program pendampingan mahasiswa dewasa (usia > 25) dan kelas malam:** jadwal yang fleksibel, kelas hybrid/online, dan pendampingan khusus, karena kelompok ini kemungkinan besar harus menyeimbangkan kuliah dengan pekerjaan atau keluarga.
- **Evaluasi kurikulum jurusan dengan dropout tertinggi** (Biofuel Production Technologies, Equinculture, Informatics Engineering, Management evening): tinjau beban MK semester awal, tambahkan kelas remedial atau matrikulasi, dan pelajari praktik jurusan Nursing yang dropout-nya terendah.
- **Monitor dashboard secara rutin** (misalnya bulanan per jurusan) untuk melihat apakah intervensi menurunkan dropout rate, dan latih ulang model setiap tahun akademik dengan data terbaru.
