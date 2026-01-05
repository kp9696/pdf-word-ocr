📄 PDFTOOL

Internal PDF Automation Tool with OCR
An internal web-based PDF processing tool developed for Ciel et Terre India Solar Pvt. Ltd. to securely handle document conversions without using public online tools.

🚀 Features

✅ PDF → Word (OCR Enabled)
Converts scanned and digital PDFs into editable Word documents using OCR.

✅ Merge PDFs
Combine multiple PDF files into a single document in the selected order.

✅ Compress PDF
Reduce PDF file size with multiple compression levels while maintaining readability.
🔒 Internal Network Usage
Designed for internal deployment to prevent data leakage to external services.
📱 Responsive UI
Mobile and desktop compatible modern UI.

Installation & Setup
1️⃣ Clone the repository
git clone git@github.com:kp9696/pdf-word-ocr.git
cd pdf-word-ocr
2️⃣ Create virtual environment
python3 -m venv venv
source venv/bin/activate
3️⃣ Install dependencies
pip install -r requirements.txt
4️⃣ Install system dependencies (Ubuntu)
sudo apt update
sudo apt install -y tesseract-ocr ghostscript libreoffice poppler-utils
5️⃣ Run the application
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
Access the tool at:
http://<server-ip>:8000

👨‍💻 Author
Mratunjay Kumar
IT – Ciel et Terre India Solar Pvt. Ltd.
