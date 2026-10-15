from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import re
import json
import joblib
import os
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory

app = Flask(__name__)
CORS(app)

# --- CONFIG ---
MODEL_PATH = 'model/svm_cyberbullying.pkl'
VECTORIZER_PATH = 'model/tfidf_vectorizer.pkl'
SLANG_PATH = 'model/merged_slang.json'
TOXIC_PATH = 'model/toxic_dictionary.json'

# --- LOAD RESOURCES ---
model = None
vectorizer = None
slang_dict = {}
toxic_words = []

# Init Sastrawi
factory_stem = StemmerFactory()
stemmer = factory_stem.create_stemmer()
factory_stop = StopWordRemoverFactory()
stopword_remover = factory_stop.create_stop_word_remover()

try:
    # Load Model AI
    if os.path.exists(MODEL_PATH) and os.path.exists(VECTORIZER_PATH):
        model = joblib.load(MODEL_PATH)
        vectorizer = joblib.load(VECTORIZER_PATH)
        print("✅ Model AI Loaded.")

    # Load Kamus Slang
    if os.path.exists(SLANG_PATH):
        with open(SLANG_PATH, 'r') as f:
            slang_dict = json.load(f)
            print("✅ Slang Dict Loaded.")

    # Load Kamus Toxic
    if os.path.exists(TOXIC_PATH):
        with open(TOXIC_PATH, 'r') as f:
            toxic_words = json.load(f)
            print(f"✅ Toxic Dict Loaded ({len(toxic_words)} words).")

except Exception as e:
    print(f"❌ Error loading resources: {e}")

def clean_text_input(text):
    if not isinstance(text, str): return ""
    text = text.lower()
    text = re.sub(r'http\S+', '', text)
    text = re.sub(r'[^a-zA-Z\s]', '', text)

    # Slang Correction
    words = text.split()
    if slang_dict:
        words = [slang_dict[word] if word in slang_dict else word for word in words]

    final_words = []
    for word in words:
        if word in toxic_words:
            final_words.append(word)
        else:
            # Lakukan stemming untuk kata biasa
            processed = stemmer.stem(word)
            if processed:
                final_words.append(processed)

    return ' '.join(final_words)

def check_toxic_rule(text):
    """
    Mengecek apakah ada kata kotor eksplisit di dalam teks.
    Mengembalikan (True, Word) jika ada, (False, None) jika bersih.
    """
    text = text.lower()
    found_words = []
    for word in toxic_words:
        if re.search(r'\b' + re.escape(word) + r'\b', text):
            found_words.append(word)
    
    if found_words:
        return True, found_words
    return False, []

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    data = request.json
    raw_text = data.get('text', '')

    if not raw_text.strip():
        return jsonify({'error': 'Teks kosong'}), 400

    # 1. CEK ATURAN MANUAL
    is_explicit_toxic, found_bad_words = check_toxic_rule(raw_text)

    if is_explicit_toxic:
        # Jika ketemu kata kotor, LANGSUNG VONIS BULLYING
        # Kita set confidence 100% atau 99%
        return jsonify({
            'original_text': raw_text,
            'clean_text': raw_text,
            'is_bullying': True,
            'label': 'bullying',
            'confidence': 99.9,
            'method': 'Rule-Based (Detected: ' + ', '.join(found_bad_words) + ')'
        })

    # 2. JIKA BERSIH DARI KATA KOTOR, BARU TANYA AI (Machine Learning)
    if not model or not vectorizer:
        return jsonify({'error': 'Model belum siap'}), 503

    try:
        clean_text = clean_text_input(raw_text)
        vec_input = vectorizer.transform([clean_text])
        prediction_class = model.predict(vec_input)[0]

        confidence = 0
        if hasattr(model, "predict_proba"):
            probs = model.predict_proba(vec_input)[0]
            confidence = round(max(probs) * 100, 1)

        is_bullying = (prediction_class == 'bullying')

        return jsonify({
            'original_text': raw_text,
            'clean_text': clean_text,
            'is_bullying': is_bullying,
            'label': prediction_class,
            'confidence': confidence,
            'method': 'AI Prediction'
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)