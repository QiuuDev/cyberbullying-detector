# Cyberbullying Detector (Bahasa Indonesia)

Aplikasi eksperimen deteksi teks *cyberbullying* berbahasa Indonesia menggunakan pendekatan hibrida **Rule-Based (kamus kata kasar)** dan **Machine Learning (SVM + TF-IDF + NLP Sastrawi)**, dilengkapi REST API **Flask**, antarmuka web, serta **Chrome Extension** untuk pengujian langsung di browser.

## Fitur Utama

- **Deteksi Hibrida 2 Tahap (`app.py`):**
  1. **Rule-Based Check:** memeriksa keberadaan kata kasar eksplisit menggunakan kamus `toxic_dictionary.json` dengan pencocokan batas kata (*word boundary*).
  2. **Prediksi Machine Learning (SVM + TF-IDF):** melakukan normalisasi teks (lowercase, pembersihan URL/simbol, normalisasi slang lewat `merged_slang.json`, dan stemming Bahasa Indonesia menggunakan **PySastrawi**), lalu memprediksi kelas beserta skor kepercayaan (*confidence*).
- **REST API & Antarmuka Web (`templates/index.html`):**
  - `GET /` untuk halaman pengujian teks berbasis web.
  - `POST /predict` menerima payload JSON `{"text": "..."}` dan mengembalikan hasil klasifikasi (`is_bullying`, `label`, `confidence`, `method`, dan `clean_text`).
- **Chrome Extension (`chrome_extension/`):** skrip latar (`background.js` & `manifest.json`) yang terhubung ke endpoint lokal Flask (dengan dukungan CORS via `flask-cors`).

## Tech Stack

- **Backend & NLP:** Python, Flask, Flask-CORS, scikit-learn / Joblib (SVM & TF-IDF), PySastrawi
- **Frontend & Browser:** HTML/CSS/JS (`templates/index.html`), Chrome Extension Manifest

## Struktur Proyek

```text
cyberbullying-detector/
├── app.py                      # Server Flask, pipeline NLP Sastrawi, & endpoint /predict
├── requirements.txt            # Dependensi Python
├── templates/index.html        # Antarmuka web pengujian
├── chrome_extension/           # Ekstensi Chrome (manifest.json, background.js)
├── model/README.md             # Panduan berkas artefak model yang perlu disiapkan
└── GITHUB_SETUP.md             # Catatan batas publikasi dataset & model
```

## Cara Menjalankan

1. Clone repositori dan siapkan virtual environment:
   ```bash
   git clone https://github.com/QiuuDev/cyberbullying-detector.git
   cd cyberbullying-detector
   python -m venv venv
   venv\Scripts\activate      # Windows
   pip install -r requirements.txt
   ```
2. **Siapkan artefak model:** berkas model dan kamus (`model/svm_cyberbullying.pkl`, `model/tfidf_vectorizer.pkl`, `model/merged_slang.json`, `model/toxic_dictionary.json`) tidak disertakan di repositori ini. Lihat [model/README.md](model/README.md) dan [GITHUB_SETUP.md](GITHUB_SETUP.md) untuk format berkas yang dibutuhkan.
3. Jalankan server Flask dari root repositori:
   ```bash
   python app.py
   ```
4. Akses antarmuka web di `http://127.0.0.1:5000`, atau muat folder `chrome_extension/` lewat `chrome://extensions` (Developer Mode -> Load unpacked).

---

Proyek oleh [Muhammad Qodri (@QiuuDev)](https://github.com/QiuuDev)
