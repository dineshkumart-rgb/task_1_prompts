import json
import re
from pathlib import Path

try:
    import fitz  # PyMuPDF
except ImportError:
    fitz = None


def clean_text(text: str) -> str:
    text = re.sub(r"Page\s+\d+(\s+of\s+\d+)?", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def estimate_tokens(text: str) -> int:
    # Approximation: ~4 characters per token
    return max(1, len(text) // 4) if text else 0


def read_resume(path: str) -> dict:
    file_path = Path(path)
    if not file_path.exists():
        return {"file": file_path.name, "status": "error", "message": "Error - file not found"}

    suffix = file_path.suffix.lower()

    if suffix == ".pdf":
        if fitz is None:
            return {
                "file": file_path.name,
                "status": "error",
                "message": "Error - PyMuPDF (fitz) not installed",
            }
        doc = fitz.open(file_path)
        raw_text = "\n".join(page.get_text() for page in doc)
        doc.close()
        cleaned = clean_text(raw_text)
        if not cleaned:
            return {
                "file": file_path.name,
                "status": "error",
                "message": "Error - no text found (scanned file)",
            }
    elif suffix in {".txt", ".md"}:
        raw_text = file_path.read_text(encoding="utf-8", errors="ignore")
        cleaned = clean_text(raw_text)
        if not cleaned:
            return {
                "file": file_path.name,
                "status": "error",
                "message": "Error - empty resume file",
            }
    else:
        return {
            "file": file_path.name,
            "status": "error",
            "message": f"Error - unsupported format ({suffix})",
        }

    return {
        "file": file_path.name,
        "status": "ok",
        "characters": len(cleaned),
        "tokens": estimate_tokens(cleaned),
        "text": cleaned,
    }


def main():
    samples_dir = Path("sample_resumes")
    samples_dir.mkdir(exist_ok=True)

    # Create 8 sample files (7 text + 1 empty/scanned-placeholder PDF check)
    sample_texts = {
        "resume_01.txt": "Dinesh Kumar\nPython Developer\nSkills: Python, SQL, Git\nExperience: 2 years",
        "resume_02.txt": "Priya S\nData Analyst\nSkills: Pandas, Power BI, SQL\nExperience: 3 years",
        "resume_03.txt": "Karthik R\nML Engineer\nSkills: PyTorch, NLP, Docker\nExperience: 2 years",
        "resume_04.txt": "Divya M\nBackend Engineer\nSkills: FastAPI, PostgreSQL, Redis\nExperience: 4 years",
        "resume_05.txt": "Arun K\nAI Engineer\nSkills: LLM, RAG, Python\nExperience: 1 year",
        "resume_06.txt": "Meena V\nSoftware Engineer\nSkills: Java, Spring, AWS\nExperience: 3 years",
        "resume_07.txt": "Rohith N\nPrompt Engineer\nSkills: Evaluation, Python, JSON\nExperience: 2 years",
    }

    for name, content in sample_texts.items():
        p = samples_dir / name
        if not p.exists():
            p.write_text(content, encoding="utf-8")

    empty_pdf = samples_dir / "scanned.pdf"
    if not empty_pdf.exists():
        empty_pdf.write_bytes(b"%PDF-1.4\n%%EOF\n")

    files = sorted(samples_dir.iterdir())
    report = []

    for f in files:
        res = read_resume(str(f))
        if res["status"] == "ok":
            print(f"{res['file']}: {res['characters']} characters, {res['tokens']} tokens")
        else:
            print(f"{res['file']}: {res['message']}")
        report.append({k: v for k, v in res.items() if k != "text"})

    Path("w4_d4_t1_resume_report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print("Saved: w4_d4_t1_resume_report.json")


if __name__ == "__main__":
    main()