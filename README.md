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

Sumber data: dataset students' performance dari Dicoding (salinannya ada di `data/data.csv`, pemisah `;`). Dataset berisi 4.424 mahasiswa dan 37 kolom, tanpa missing value maupun duplikat. Kode kategori diterjemahkan dengan `labels.py` sesuai deskripsi dataset UCI *Predict Students' Dropout and Academic Success*.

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
├── alimusthafakamal_dicoding-dashboard.png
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

Dashboard **Student Dropout Monitoring - Jaya Jaya Institut** dibuat dengan Metabase, dengan sumber data tabel `students` di `data/students.db` (SQLite). Screenshot: `alimusthafakamal_dicoding-dashboard.png`.

![Dashboard](alimusthafakamal_dicoding-dashboard.png)

Isi dashboard (semua kartu dapat difilter per **Course/jurusan**):

| Bagian | Visualisasi | Tujuan |
|---|---|---|
| KPI | Total mahasiswa, dropout rate, jumlah dropout, graduation rate | Gambaran umum kondisi institut |
| Status | Donut distribusi Dropout / Enrolled / Graduate | Proporsi tiap status |
| Akademik | Rata-rata MK lulus dan nilai per semester menurut status; dropout rate per jumlah MK lulus semester 2 | Faktor terkuat: performa akademik semester berjalan |
| Finansial | Dropout rate menurut uang kuliah up to date, debtor, beasiswa | Faktor finansial |
| Demografi | Dropout rate menurut kelompok usia saat mendaftar, gender dan waktu kuliah (pagi/malam) | Kelompok rentan |
| Jurusan | Dropout rate per jurusan | Prioritas program studi |

Akses dashboard dengan Metabase (dari folder proyek):

```bash
docker compose up -d metabase
```

Compose langsung memakai `metabase.db.mv.db` di folder proyek sebagai database Metabase (`MB_DB_FILE`), sehingga dashboard langsung tersedia.

Alternatif tanpa compose:

```bash
docker create --name metabase -p 3000:3000 \
  -v "$(pwd)/data:/data" metabase/metabase:latest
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

Model yang dipakai adalah Random Forest dengan 17 fitur (ROC-AUC 0,93 dan recall dropout 81% pada test set).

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

1. **Tingkat dropout Jaya Jaya Institut adalah 32,1%** (1.421 dari 4.424 mahasiswa). Hampir satu dari tiga mahasiswa tidak menyelesaikan studinya.
2. **Performa akademik semester berjalan adalah faktor terkuat.** Mahasiswa yang tidak lulus satu pun MK di semester 2 memiliki dropout rate **83,6%**, sedangkan yang lulus 6 MK atau lebih hanya **7,4%**. Nilai masuk (admission grade) hanya sedikit berbeda antar status, jadi risiko dropout lebih terlihat dari performa selama kuliah daripada saat masuk.
3. **Kondisi finansial sangat berpengaruh.** Dropout rate mahasiswa dengan uang kuliah tidak up to date adalah **86,6%** (vs 24,7%), debtor **62,0%** (vs 28,3%), sedangkan penerima beasiswa hanya **12,2%** (vs 38,7%).
4. **Kelompok demografis yang rentan:** mahasiswa yang mendaftar di usia **di atas 25 tahun** (dropout rate di atas 50%), **laki-laki** (45%, terutama kelas malam 55,6%), serta jurusan **Biofuel Production Technologies, Equinculture, Informatics Engineering, dan Management (evening)** (dropout rate di atas 50%). Nursing adalah yang terendah (15,4%).
5. **Model Random Forest** dapat mendeteksi calon dropout dengan **ROC-AUC 0,93**, **recall 81%** dan akurasi 87% pada test set, hanya memakai 17 fitur yang tersedia di sistem akademik. Model ini dipakai di prototype Streamlit agar staf dapat langsung menilai risiko setiap mahasiswa.

### Rekomendasi Action Items

- **Early warning setelah semester 1:** jalankan model untuk semua mahasiswa setiap akhir semester. Mahasiswa dengan probabilitas dropout ≥ 70%, atau yang lulus kurang dari setengah MK yang diambil, wajib mengikuti konseling akademik dan mendapat dosen pembimbing atau tutor sebaya.
- **Intervensi finansial:** buat sistem peringatan otomatis untuk mahasiswa yang uang kuliahnya terlambat atau berstatus debtor, lalu tawarkan skema cicilan, keringanan, atau bantuan beasiswa. Faktor ini paling mudah diintervensi dan dampaknya besar (dropout rate 87% vs 25%).
- **Perluas beasiswa dan bantuan kerja paruh waktu di kampus** dengan prioritas pada mahasiswa berprestasi yang kesulitan finansial, karena penerima beasiswa memiliki dropout rate terendah (12%).
- **Program pendampingan mahasiswa dewasa (usia > 25) dan kelas malam:** jadwal yang fleksibel, kelas hybrid/online, dan pendampingan khusus, karena kelompok ini kemungkinan besar harus menyeimbangkan kuliah dengan pekerjaan atau keluarga.
- **Evaluasi kurikulum jurusan dengan dropout tertinggi** (Biofuel Production Technologies, Equinculture, Informatics Engineering, Management evening): tinjau beban MK semester awal, tambahkan kelas remedial atau matrikulasi, dan pelajari praktik jurusan Nursing yang dropout-nya terendah.
- **Monitor dashboard secara rutin** (misalnya bulanan per jurusan) untuk melihat apakah intervensi menurunkan dropout rate, dan latih ulang model setiap tahun akademik dengan data terbaru.
