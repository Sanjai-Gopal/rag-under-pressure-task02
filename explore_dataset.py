"""Explore and verify the NCERT Biology dataset for RAG Under Pressure Task 02."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
import sys
import fitz


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Verify NCERT Biology PDFs, page counts, and Page IDs."
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        default=Path("data/manifest.json"),
        help="Path to data/manifest.json",
    )
    parser.add_argument(
        "--pages",
        type=Path,
        default=Path("data/pages.jsonl"),
        help="Path to data/pages.jsonl",
    )
    parser.add_argument(
        "--dataset-root",
        type=Path,
        default=Path("."),
        help="Directory containing the NCERT_RAG_DATA/ folder",
    )
    parser.add_argument(
        "--inspect",
        nargs="*",
        default=[],
        help="Optional Page IDs to inspect and print a brief summary of",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    with args.manifest.open("r", encoding="utf-8") as f:
        manifest = json.load(f)

    corpus_version = manifest.get("corpus_version", "unknown")
    documents = manifest.get("documents", [])

    class_stats: dict[int, dict[str, int]] = defaultdict(
        lambda: {"pdfs_opened": 0, "pages_counted": 0}
    )
    missing_pdfs: list[str] = []
    count_mismatches: list[str] = []
    doc_by_id: dict[str, dict] = {}

    for doc in documents:
        doc_id = doc["document_id"]
        doc_by_id[doc_id] = doc
        cls_num = int(doc["class"])
        expected_pages = int(doc["physical_page_count"])
        pdf_path = args.dataset_root / doc["relative_path"]

        if not pdf_path.is_file():
            missing_pdfs.append(f"{doc_id}: missing file at {pdf_path}")
            continue

        with fitz.open(pdf_path) as pdf:
            actual_pages = pdf.page_count

        class_stats[cls_num]["pdfs_opened"] += 1
        class_stats[cls_num]["pages_counted"] += actual_pages

        if actual_pages != expected_pages:
            count_mismatches.append(
                f"{doc_id}: expected {expected_pages}, got {actual_pages}"
            )

    page_id_counts: Counter[str] = Counter()
    pages_by_doc: dict[str, list[int]] = defaultdict(list)
    page_records: dict[str, dict] = {}

    with args.pages.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            pid = rec["page_id"]
            page_id_counts[pid] += 1
            pages_by_doc[rec["document_id"]].append(int(rec["physical_page_number"]))
            page_records[pid] = rec

    duplicate_page_ids = [pid for pid, cnt in page_id_counts.items() if cnt > 1]
    position_issues: list[str] = []

    for doc_id, doc in doc_by_id.items():
        expected_positions = list(range(1, int(doc["physical_page_count"]) + 1))
        actual_positions = sorted(pages_by_doc.get(doc_id, []))
        if actual_positions != expected_positions:
            missing_pos = sorted(set(expected_positions) - set(actual_positions))
            dup_pos = [
                p for p, c in Counter(pages_by_doc.get(doc_id, [])).items() if c > 1
            ]
            position_issues.append(
                f"{doc_id}: missing={missing_pos}, duplicates={dup_pos}"
            )

    print(f"Dataset version: {corpus_version}")
    total_pdfs = 0
    total_pages = 0
    for cls_num in sorted(set(class_stats.keys()) | {11, 12}):
        pdfs = class_stats[cls_num]["pdfs_opened"]
        pages = class_stats[cls_num]["pages_counted"]
        total_pdfs += pdfs
        total_pages += pages
        print(f"Class {cls_num}: PDFs opened={pdfs}, Physical pages counted={pages}")
    print(f"Total: PDFs opened={total_pdfs}, Physical pages counted={total_pages}")
    print(f"Unique Page IDs: {len(page_id_counts)}")

    if missing_pdfs:
        print(f"Missing PDFs ({len(missing_pdfs)}):")
        for item in missing_pdfs[:5]:
            print(f"  - {item}")
        if len(missing_pdfs) > 5:
            print(f"  ... and {len(missing_pdfs) - 5} more")
    else:
        print("Missing PDFs: None")

    print(
        f"Page count mismatches: {count_mismatches if count_mismatches else 'None'}"
    )
    print(
        f"Duplicate Page IDs: {duplicate_page_ids if duplicate_page_ids else 'None'}"
    )
    print(
        f"Missing or duplicate page positions: {position_issues if position_issues else 'None'}"
    )

    for pid in args.inspect:
        rec = page_records.get(pid)
        if not rec:
            print(f"[INSPECT] {pid}: not found in pages.jsonl")
            continue
        doc = doc_by_id[rec["document_id"]]
        pno = int(rec["physical_page_number"])
        pdf_path = args.dataset_root / doc["relative_path"]
        with fitz.open(pdf_path) as pdf:
            page = pdf[pno - 1]
            snippet = " ".join(page.get_text("text").split())[:240]
        print(
            f"[INSPECT] {pid} -> doc={rec['document_id']} class={doc['class']} "
            f"page={pno} file={doc['relative_path']} text_preview={snippet!r}"
        )

    return 1 if (missing_pdfs or count_mismatches or duplicate_page_ids or position_issues) else 0


if __name__ == "__main__":
    sys.exit(main())
