# Artefak inferensi lokal

Model, vectorizer, dan kamus asli tidak dipublikasikan karena hak distribusi dataset/artefak belum diverifikasi.

Untuk mengaktifkan prediksi, tempatkan artefak milik sendiri yang kompatibel pada:
- `svm_cyberbullying.pkl`: classifier scikit-learn dengan metode predict.
- `tfidf_vectorizer.pkl`: vectorizer dengan metode transform.
- `merged_slang.json`: objek pemetaan kata slang ke kata normal (opsional).
- `toxic_dictionary.json`: array kata untuk aturan leksikal (opsional).

Gunakan sumber tepercaya untuk pickle/joblib. Tanpa model dan vectorizer, aplikasi menampilkan halaman web tetapi endpoint prediksi memberikan status 503 sebagaimana penanganan yang sudah ada di source.
