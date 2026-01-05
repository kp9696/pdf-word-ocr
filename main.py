from fastapi import FastAPI, UploadFile, File, Request, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

import os
import uuid
import subprocess

from pdf2docx import Converter
from pdf2image import convert_from_path
from docx import Document
from docx.shared import Pt
import pytesseract
from pypdf import PdfReader, PdfWriter

# -------------------------
# App Setup
# -------------------------
app = FastAPI(title="PDF Tool – CTSP")

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

UPLOAD_DIR = "uploads"
OUTPUT_DIR = "output"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

pytesseract.pytesseract.tesseract_cmd = "/usr/bin/tesseract"

# -------------------------
# Home
# -------------------------
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# -------------------------
# PDF → WORD (OCR)
# -------------------------
@app.post("/pdf-to-word")
async def pdf_to_word(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF allowed")

    fid = str(uuid.uuid4())
    pdf_path = f"{UPLOAD_DIR}/{fid}.pdf"
    docx_path = f"{OUTPUT_DIR}/{fid}.docx"

    with open(pdf_path, "wb") as f:
        f.write(await file.read())

    converted = False

    try:
        cv = Converter(pdf_path)
        cv.convert(docx_path)
        cv.close()
        if os.path.getsize(docx_path) > 2000:
            converted = True
    except:
        converted = False

    if not converted:
        images = convert_from_path(pdf_path, dpi=300)
        doc = Document()

        style = doc.styles["Normal"]
        style.font.name = "Calibri"
        style.font.size = Pt(11)

        for img in images:
            text = pytesseract.image_to_string(img, lang="eng", config="--psm 6")
            p = doc.add_paragraph(text)
            p.paragraph_format.space_after = Pt(8)

        doc.save(docx_path)

    return FileResponse(
        docx_path,
        filename="converted.docx",
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )

# -------------------------
# PDF COMPRESS
# -------------------------
@app.post("/compress-pdf")
async def compress_pdf(file: UploadFile = File(...), level: str = "ebook"):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF allowed")

    fid = str(uuid.uuid4())
    in_path = f"{UPLOAD_DIR}/{fid}.pdf"
    out_path = f"{OUTPUT_DIR}/{fid}_compressed.pdf"

    with open(in_path, "wb") as f:
        f.write(await file.read())

    profiles = {
        "screen": "/screen",
        "ebook": "/ebook",
        "printer": "/printer",
        "prepress": "/prepress"
    }

    subprocess.run([
        "gs",
        "-sDEVICE=pdfwrite",
        "-dCompatibilityLevel=1.4",
        f"-dPDFSETTINGS={profiles.get(level, '/ebook')}",
        "-dNOPAUSE", "-dBATCH", "-dQUIET",
        f"-sOutputFile={out_path}",
        in_path
    ], check=True)

    return FileResponse(out_path, filename="compressed.pdf")

# -------------------------
# MERGE PDF
# -------------------------
# -------------------------
# MERGE PDFs (pypdf NEW VERSION)
# -------------------------
@app.post("/merge-pdf")
async def merge_pdf(files: list[UploadFile] = File(...)):

    if not files or len(files) < 2:
        raise HTTPException(
            status_code=400,
            detail="Please upload at least two PDF files to merge"
        )

    output_file = os.path.join(
        OUTPUT_DIR,
        f"{uuid.uuid4()}_merged.pdf"
    )

    writer = PdfWriter()
    temp_files = []

    try:
        for upload in files:
            if not upload.filename.lower().endswith(".pdf"):
                raise HTTPException(
                    status_code=400,
                    detail="Only PDF files are allowed"
                )

            temp_path = os.path.join(
                UPLOAD_DIR, f"{uuid.uuid4()}.pdf"
            )
            temp_files.append(temp_path)

            with open(temp_path, "wb") as f:
                f.write(await upload.read())

            reader = PdfReader(temp_path)
            for page in reader.pages:
                writer.add_page(page)

        with open(output_file, "wb") as out:
            writer.write(out)

    finally:
        # cleanup temp files
        for f in temp_files:
            if os.path.exists(f):
                os.remove(f)

    return FileResponse(
        output_file,
        filename="merged.pdf",
        media_type="application/pdf"
    )

