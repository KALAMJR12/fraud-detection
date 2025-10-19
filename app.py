import os
from flask import Flask, request, jsonify
from werkzeug.utils import secure_filename
from utils.pdf_parser import extract_text_from_pdf
from utils.classifier import classify_transactions
from utils.sms_notifier import send_sms

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'

@app.route('/')
def home():
    return jsonify({"message": "AutoAudit AI Backend Running"})

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files['file']
    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    file.save(filepath)

    # Extract text from PDF
    text = extract_text_from_pdf(filepath)

    # Classify transactions
    results = classify_transactions(text)

    # Send SMS alert via Africa's Talking
    message = f"AutoAudit: {results['summary']}"
    send_sms(message)

    return jsonify({
        "status": "success",
        "results": results
    })

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=8080)
