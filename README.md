# RAG Under Pressure — Task 02 (`Explore the NCERT Biology Dataset`)

Python 3.12 script to verify the NCERT Biology dataset (`32` PDFs, `480` physical pages, and `480` unique Page IDs) using PyMuPDF (`fitz`).

## Prerequisites
- Python 3.12+
- `pymupdf` (`pip install -r requirements.txt`)
- `data/manifest.json`, `data/pages.jsonl`, and `NCERT_RAG_DATA/` from the [RAGUnderPressure](https://github.com/opencodeiiita/RAGUnderPressure) repository.

## Run Command

```bash
python explore_dataset.py \
  --manifest /path/to/RAGUnderPressure/data/manifest.json \
  --pages /path/to/RAGUnderPressure/data/pages.jsonl \
  --dataset-root /path/to/folder-containing-NCERT_RAG_DATA
```
