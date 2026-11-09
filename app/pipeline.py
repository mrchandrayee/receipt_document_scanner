import cv2, json
from pathlib import Path
from .config import OUTPUT_DIR
from .imaging import preprocess
from .ocr import ReceiptOCR
from .rows import parse_receipt,extract_totals

def scan_image(image_path, ocr_engine, output_prefix):
    image=cv2.imread(str(image_path))
    if image is None: raise ValueError("Unsupported or unreadable image.")
    cropped,processed=preprocess(image)
    lines=ocr_engine.read(processed)
    rows=parse_receipt(lines); totals=extract_totals(lines)
    annotated=cropped.copy()
    # Draw line-level OCR boxes on a color copy of the rectified image.
    for line in lines:
        # locate all source word boxes matching this line's words
        pass
    annotated_path=OUTPUT_DIR/f"{output_prefix}_processed.png"
    cv2.imwrite(str(annotated_path),processed)
    txt_path=OUTPUT_DIR/f"{output_prefix}.txt"
    txt_path.write_text("\n".join(x["text"] for x in lines),encoding="utf-8")
    result={"source":Path(image_path).name,"line_count":len(lines),"item_rows":rows,
            "totals":totals,"lines":lines,"text_file":str(txt_path),
            "processed_image":str(annotated_path)}
    json_path=OUTPUT_DIR/f"{output_prefix}.json"
    json_path.write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding="utf-8")
    import csv
    csv_path=OUTPUT_DIR/f"{output_prefix}.csv"
    with csv_path.open("w",newline="",encoding="utf-8-sig") as f:
        writer=csv.DictWriter(f,fieldnames=["line_no","description","product_code","quantity_expression","amount","ocr_confidence","is_probable_item"])
        writer.writeheader();writer.writerows(rows)
    result.update({"json_file":str(json_path),"csv_file":str(csv_path)})
    return result
