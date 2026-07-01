import argparse
import csv
import re
from pathlib import Path

from openpyxl import Workbook


BLOCK_PATTERN = re.compile(r"^\[(?P<row_number>\d+)\|(?P<case_id>[^\]]*)\]\s*$")


def parse_translations(text):
    records = []
    current = None
    buffer = []

    for line in text.splitlines():
        match = BLOCK_PATTERN.match(line.strip())
        if match:
            if current is not None:
                records.append({
                    **current,
                    "translation_cn": "\n".join(buffer).strip(),
                })
            current = {
                "row_number": int(match.group("row_number")),
                "case_id": match.group("case_id"),
            }
            buffer = []
        else:
            if current is not None:
                buffer.append(line)

    if current is not None:
        records.append({
            **current,
            "translation_cn": "\n".join(buffer).strip(),
        })

    return [record for record in records if record["translation_cn"]]


def main():
    parser = argparse.ArgumentParser(description="Convert Doubao translated text into paste-ready CSV and xlsx.")
    parser.add_argument("translation_txt", help="Path to Doubao translated text.")
    parser.add_argument("--out-dir", default="翻译回填输出", help="Output directory.")
    args = parser.parse_args()

    input_path = Path(args.translation_txt)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    records = parse_translations(input_path.read_text(encoding="utf-8"))
    if not records:
        raise SystemExit("No translation blocks found. Keep block headers like [2|case001].")

    base_name = input_path.stem
    csv_path = out_dir / f"{base_name}_翻译列.csv"
    xlsx_path = out_dir / f"{base_name}_翻译列.xlsx"

    with csv_path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=["row_number", "case_id", "translation_cn"])
        writer.writeheader()
        writer.writerows(records)

    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "翻译列"
    worksheet.append(["row_number", "case_id", "translation_cn"])
    for record in records:
        worksheet.append([record["row_number"], record["case_id"], record["translation_cn"]])
    workbook.save(xlsx_path)

    print(f"Parsed {len(records)} translated rows.")
    print(f"Paste-ready CSV: {csv_path.resolve()}")
    print(f"XLSX: {xlsx_path.resolve()}")


if __name__ == "__main__":
    main()
