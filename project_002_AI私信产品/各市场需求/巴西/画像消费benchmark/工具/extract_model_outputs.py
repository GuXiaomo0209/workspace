import argparse
import csv
from pathlib import Path

from openpyxl import load_workbook


def find_header(headers, candidates):
    normalized = {str(h).strip().lower(): idx for idx, h in enumerate(headers) if h is not None}
    for candidate in candidates:
        key = candidate.strip().lower()
        if key in normalized:
            return normalized[key]
    return None


def main():
    parser = argparse.ArgumentParser(description="Extract model output column from an Excel file for batch translation.")
    parser.add_argument("input_excel", help="Path to the source .xlsx file.")
    parser.add_argument("--sheet", default=None, help="Sheet name. Defaults to the active sheet.")
    parser.add_argument("--output-column", default=None, help="Exact header name of the model output column.")
    parser.add_argument("--id-column", default=None, help="Optional exact header name of the case id column.")
    parser.add_argument("--out-dir", default="待翻译输出", help="Output directory.")
    args = parser.parse_args()

    input_path = Path(args.input_excel)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    workbook = load_workbook(input_path, read_only=True, data_only=True)
    worksheet = workbook[args.sheet] if args.sheet else workbook.active

    rows = worksheet.iter_rows(values_only=True)
    headers = list(next(rows))

    output_idx = None
    if args.output_column:
        output_idx = find_header(headers, [args.output_column])
    else:
        output_idx = find_header(headers, [
            "模型回答",
            "模型原始回答",
            "model_output",
            "model output",
            "answer",
            "response",
            "output",
        ])

    if output_idx is None:
        available = ", ".join(str(h) for h in headers if h is not None)
        raise SystemExit(f"Cannot find model output column. Available headers: {available}")

    id_idx = None
    if args.id_column:
        id_idx = find_header(headers, [args.id_column])
    else:
        id_idx = find_header(headers, ["case_id", "case id", "id", "编号", "样本编号"])

    extracted = []
    for excel_row_number, row in enumerate(rows, start=2):
        value = row[output_idx] if output_idx < len(row) else None
        if value is None or str(value).strip() == "":
            continue

        case_id = row[id_idx] if id_idx is not None and id_idx < len(row) else excel_row_number
        extracted.append({
            "row_number": excel_row_number,
            "case_id": str(case_id),
            "model_output": str(value).replace("\r\n", "\n").strip(),
        })

    base_name = input_path.stem
    csv_path = out_dir / f"{base_name}_待翻译.csv"
    txt_path = out_dir / f"{base_name}_豆包待翻译.txt"

    with csv_path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=["row_number", "case_id", "model_output"])
        writer.writeheader()
        writer.writerows(extracted)

    with txt_path.open("w", encoding="utf-8") as file:
        for item in extracted:
            file.write(f"[{item['row_number']}|{item['case_id']}]\n")
            file.write(item["model_output"])
            file.write("\n\n")

    print(f"Extracted {len(extracted)} rows.")
    print(f"CSV: {csv_path.resolve()}")
    print(f"Doubao text: {txt_path.resolve()}")


if __name__ == "__main__":
    main()
