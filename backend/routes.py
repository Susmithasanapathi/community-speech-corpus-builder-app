import os
import csv
import random
from datetime import datetime
from flask import render_template, request, redirect, jsonify, send_file
from backend.database import get_all_recordings, save_recording, delete_recording, get_statistics
from io import StringIO, BytesIO

# Sentence corpus organized by language and difficulty level
SENTENCES = {
    "English": {
        "Easy": [
            "Technology improves our daily life.",
            "The weather is nice today.",
            "I enjoy reading books.",
            "Coffee is my favorite drink."
        ],
        "Medium": [
            "Machine learning algorithms can analyze large datasets efficiently.",
            "The conference will be held in the downtown convention center.",
            "Climate change requires immediate global action and cooperation.",
            "Artificial intelligence is transforming multiple industries rapidly."
        ],
        "Hard": [
            "Quantum computing represents a paradigm shift in computational methodology.",
            "Socioeconomic disparities continue to influence educational outcomes significantly.",
            "Interdisciplinary approaches facilitate comprehensive understanding of complex phenomena.",
            "Cryptocurrency technologies leverage distributed ledger systems for decentralized transactions."
        ]
    },
    "Bhojpuri": {
        "Easy": [
            "राम घर जात बा।",
            "आज मोसम बढ़िया बा।",
            "हमरा किताब पढ़ल अच्छा लागत बा।",
            "चाय पीयत मजा अयल।"
        ],
        "Medium": [
            "मशीन लर्निंग के द्वारा बड़का डाटा के विश्लेषण हो सकत बा।",
            "सम्मेलन शहर के बड़का हॉल में होई।",
            "पृथ्वी के तपमान बढ़त बा, एकरा रोकल जरूरी बा।",
            "कृत्रिम बुद्धिमता सब इंडस्ट्री में बदलाव ला रहल बा।"
        ],
        "Hard": [
            "क्वांटम कंप्यूटिंग एक नया दिशा है गणना के क्षेत्र में।",
            "समाज के विभिन्न वर्गन के बीच अंतर बढ़त बा जेकर से शिक्षा प्रभावित हो रहल बा।",
            "विभिन्न विषय को एक साथ पढ़ल से जटिल समस्या का समाधान हो सकत बा।",
            "डिजिटल मुद्रा एक नया तरीका है लेनदेन करे के बिना किसे बीचले के।"
        ]
    },
    "Maithili": {
        "Easy": [
            "राम घर जा रहल छथि।",
            "आज मौसम बहुत राम छल।",
            "मैं किताब पढ़न सब भलक लगत छी।",
            "चाय पीबी सब राम छल।"
        ],
        "Medium": [
            "कंप्यूटर के द्वारा बड़ पइबर डाटा के विश्लेषण कयल जा सकत छी।",
            "सभा सहर के बड़ संथाल में भेल।",
            "धरती के तापमान बढ़ि रहल छै आओ एकरा रोकब आवश्यक छी।",
            "कृत्रिम बुद्धि सब इंडस्ट्री मे सुधार ला रहल छल।"
        ],
        "Hard": [
            "क्वांटम कंप्यूटर एक नवीन प्रविधि अछि गणना के क्षेत्र मे।",
            "समाज के विभिन्न वर्गन मे अंतर बढि रहल अछि।",
            "विविध विषय के संयुक्त अध्ययन जटिल समस्या के समाधान करत अछि।",
            "डिजिटल करेंसी फेरी एक नवीन तरीका अछि लेनदेन के लेल।"
        ]
    },
    "Konkani": {
        "Easy": [
            "राम घरा वता।",
            "आज हवामान बरोबर आसा।",
            "मी पुस्तक वाचप घोडी खुप मजा येता।",
            "चहा पिवप आसा खुप आनंद येता।"
        ],
        "Medium": [
            "मशीन लर्निंग वापरून मोठ डाटा विश्लेषण करिता येता।",
            "संमेलन शहरांतले मोठ कक्षात आयोजित येता।",
            "पृथ्वीचे तापमान वाडत आसा, हें रोखप अत्यंत गरजेचे।",
            "कृत्रिम बुद्धिमता सर्व उद्योगांत परिवर्तन आनत आसा।"
        ],
        "Hard": [
            "क्वांटम संगणक हें गणनांच क्षेत्रांत नवीन दिशा आसा।",
            "समाजांतले विविध वर्गांत फरक वाडत आसा।",
            "विविध विषयांचो संयुक्त अभ्यास जटिल समस्या सुटकारीत करीत आसा।",
            "डिजिटल चलन हें लेनदेनांत नवीन पद्धती आसा।"
        ]
    },
    "Tulu": {
        "Easy": [
            "राम घरुक्क गत्तु।",
            "अज्ज मोसम बार् आसे।",
            "नान् ग्रंथ पडि बार्य मज्जाय।",
            "चाय पिय बार्य आनंद आसे।"
        ],
        "Medium": [
            "मेशीन लर्निंग उपये मोत्त डाटा विश्लेषण पडय।",
            "संमेलन नगरासे मोत्त पदर्सनांतु आयोजन आसे।",
            "पृथ्वीने ताप वडय मुने, हेक रोकपु अति गरजे।",
            "कृत्रिम बुद्धि सर्व व्यापारसे परिवर्तन आनय।"
        ],
        "Hard": [
            "क्वांटम संगणक गणनासे क्षेत्रासे नवीन दिशा आसे।",
            "समाजसे विविध वर्गसे भेद वडय मुने।",
            "विविध विषयसे संयुक्त अभ्यास जटिल समस्या समाधान पडय।",
            "डिजिटल चलन लेनदेनसे नवीन पद्धती आसे।"
        ]
    }
}

def register_routes(app):
    """Register all routes for the Flask app"""
    
    @app.route("/")
    def index():
        stats = get_statistics()
        return render_template("index.html", stats=stats)

    @app.route("/record")
    def record():
        language = request.args.get("language", "English")
        difficulty = request.args.get("difficulty", "Easy")
        
        # Validate language
        if language not in SENTENCES:
            language = "English"
        
        # Validate difficulty
        if difficulty not in SENTENCES[language]:
            difficulty = "Easy"
        
        sentence = random.choice(SENTENCES[language][difficulty])
        return render_template("record.html", sentence=sentence, difficulty=difficulty, language=language)

    @app.route("/upload", methods=["POST"])
    def upload():
        try:
            # Validate inputs
            name = request.form.get("name", "").strip()
            sentence = request.form.get("sentence", "").strip()
            language = request.form.get("language", "English")
            age = request.form.get("age", "")
            accent = request.form.get("accent", "")
            
            if not name or len(name) < 2:
                return jsonify({"success": False, "message": "Please enter a valid name"}), 400
            
            if not sentence:
                return jsonify({"success": False, "message": "Sentence is missing"}), 400
            
            if "audio" not in request.files:
                return jsonify({"success": False, "message": "No audio file provided"}), 400
            
            audio = request.files["audio"]
            
            if audio.filename == "":
                return jsonify({"success": False, "message": "No audio file selected"}), 400
            
            # Generate unique filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]  # Include milliseconds
            filename = f"{name}_{timestamp}_recording.wav"
            
            # Sanitize filename
            filename = "".join(c for c in filename if c.isalnum() or c in ('_', '-', '.'))
            
            path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            audio.save(path)
            
            # Get audio duration (simplified)
            duration = 0
            try:
                import wave
                with wave.open(path, 'rb') as wav_file:
                    frames = wav_file.getnframes()
                    rate = wav_file.getframerate()
                    duration = frames / float(rate)
            except:
                pass
            
            save_recording(name, sentence, filename, duration, age, accent, language)
            
            return jsonify({"success": True, "message": "Recording uploaded successfully!"}), 200
        
        except Exception as e:
            return jsonify({"success": False, "message": f"Error: {str(e)}"}), 500

    @app.route("/admin")
    def admin():
        data = get_all_recordings()
        stats = get_statistics()
        return render_template("admin.html", data=data, stats=stats)

    @app.route("/delete/<int:record_id>", methods=["POST"])
    def delete_rec(record_id):
        try:
            recordings = get_all_recordings()
            for row in recordings:
                if row[0] == record_id:
                    filename = row[3]
                    filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
                    if os.path.exists(filepath):
                        os.remove(filepath)
                    delete_recording(record_id)
                    return jsonify({"success": True, "message": "Recording deleted"}), 200
            return jsonify({"success": False, "message": "Recording not found"}), 404
        except Exception as e:
            return jsonify({"success": False, "message": f"Error: {str(e)}"}), 500

    @app.route("/download/<int:record_id>")
    def download(record_id):
        try:
            recordings = get_all_recordings()
            for row in recordings:
                if row[0] == record_id:
                    filename = row[3]
                    filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
                    if os.path.exists(filepath):
                        return send_file(filepath, as_attachment=True, download_name=filename)
            return "File not found", 404
        except Exception as e:
            return f"Error: {str(e)}", 500

    @app.route("/export-csv")
    def export_csv():
        try:
            data = get_all_recordings()
            
            # Create CSV in memory
            output = StringIO()
            writer = csv.writer(output)
            writer.writerow(['ID', 'Speaker Name', 'Sentence', 'Filename', 'Timestamp', 'Duration (sec)', 'Age', 'Accent'])
            
            for row in data:
                writer.writerow(row)
            
            # Convert to bytes
            output.seek(0)
            mem = BytesIO()
            mem.write(output.getvalue().encode('utf-8'))
            mem.seek(0)
            
            return send_file(mem, mimetype='text/csv', as_attachment=True, download_name='corpus_data.csv')
        except Exception as e:
            return f"Error: {str(e)}", 500
