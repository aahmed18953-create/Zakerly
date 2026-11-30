import os, io, json
from typing import List
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pypdf import PdfReader
from docx import Document
from pptx import Presentation
from PIL import Image
import pytesseract
from openai import OpenAI

app = FastAPI(title="Zakerly API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "*").split(","),
    allow_credentials=False, allow_methods=["POST", "GET"], allow_headers=["*"]
)

MAX_FILE_BYTES = int(os.getenv("MAX_FILE_BYTES", "15000000"))
MAX_TOTAL_CHARS = int(os.getenv("MAX_TOTAL_CHARS", "60000"))
ALLOWED = {".pdf", ".docx", ".pptx", ".ppt", ".doc", ".png", ".jpg", ".jpeg", ".webp"}

def extract_text(filename: str, data: bytes) -> str:
    ext = os.path.splitext(filename.lower())[1]
    if ext not in ALLOWED:
        raise ValueError(f"نوع الملف غير مدعوم: {ext}")
    if ext == ".pdf":
        reader = PdfReader(io.BytesIO(data))
        return "\\n".join(page.extract_text() or "" for page in reader.pages)
    if ext == ".docx":
        doc = Document(io.BytesIO(data))
        return "\\n".join(p.text for p in doc.paragraphs)
    if ext == ".pptx":
        prs = Presentation(io.BytesIO(data))
        return "\\n".join(
            shape.text for slide in prs.slides for shape in slide.shapes if hasattr(shape, "text")
        )
    if ext in {".png", ".jpg", ".jpeg", ".webp"}:
        # OCR requires Tesseract installed on the server with Arabic and English language packs.
        return pytesseract.image_to_string(Image.open(io.BytesIO(data)), lang="ara+eng")
    raise ValueError("ملفات DOC/PPT القديمة غير مدعومة في هذا الإصدار. احفظها بصيغة DOCX/PPTX.")

@app.get("/health")
def health():
    return {"ok": True, "service": "zakerly"}

@app.post("/api/study")
async def study(files: List[UploadFile] = File(...), language: str = Form("ar")):
    if not files:
        raise HTTPException(400, "ارفع ملفًا واحدًا على الأقل")
    chunks = []
    total_bytes = 0
    for f in files:
        data = await f.read()
        total_bytes += len(data)
        if len(data) > MAX_FILE_BYTES:
            raise HTTPException(413, f"الملف {f.filename} أكبر من الحد المسموح")
        try:
            extracted = extract_text(f.filename or "lecture.pdf", data)
        except Exception as e:
            raise HTTPException(400, str(e))
        if extracted.strip():
            chunks.append(f"\\n--- {f.filename} ---\\n{extracted}")
    source = "\\n".join(chunks)[:MAX_TOTAL_CHARS]
    if not source.strip():
        raise HTTPException(422, "لم أستطع استخراج نص. جرّب PDF نصي أو صورًا أوضح.")
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise HTTPException(503, "الخادم غير مجهز بمفتاح مزود الذكاء الاصطناعي بعد.")
    client = OpenAI(api_key=api_key)
    output_language = "Arabic (clear, simple Egyptian-friendly Arabic)" if language == "ar" else "English"
    try:
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            temperature=0.3,
            messages=[
                {"role": "system", "content":
                 "You are Zakerly, a careful study tutor. Use only the supplied lecture as the source for lecture-specific claims. "
                 "Explain clearly, define technical terms, flag uncertainty, and never invent missing facts. "
                 f"Write in {output_language}. Format with headings: 1) Explanation 2) Summary 3) 5 MCQ questions with answers 4) 5 flashcards."},
                {"role": "user", "content": "Teach me this lecture:\n\n" + source}
            ]
        )
        study_text = response.choices[0].message.content or "لم يصل محتوى."
        return {"study_text": study_text, "language": language, "files": [f.filename for f in files]}
    except Exception as e:
        raise HTTPException(502, "تعذر الاتصال بخدمة الذكاء الاصطناعي: " + str(e)[:300])
