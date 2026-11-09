import re

MONEY=re.compile(r"(?<![A-Z0-9])(?:\$|USD\s*)?\d{1,5}[.,]\d{2}(?!\d)",re.I)
CODE=re.compile(r"(?<!\d)\d{6,14}(?!\d)")
QTY=re.compile(r"\b\d+(?:\.\d+)?\s*(?:@|x)\s*\$?\d+[.,]\d{2}\b",re.I)

def parse_receipt(lines):
    """Best-effort row parser; original OCR lines are always retained separately."""
    rows=[]
    for index,line in enumerate(lines):
        raw=line["text"].strip()
        if not raw: continue
        prices=MONEY.findall(raw)
        codes=CODE.findall(raw)
        qty=QTY.findall(raw)
        # Keep every OCR line, even when it is not a product row.
        rows.append({"line_no":index+1,"description":raw,"product_code":codes[0] if codes else "",
                     "quantity_expression":qty[0] if qty else "",
                     "amount":prices[-1].replace("$","").replace("USD","").strip() if prices else "",
                     "ocr_confidence":line["confidence"],"is_probable_item":bool(prices or codes)})
    return rows

def extract_totals(lines):
    totals={}
    for line in lines:
        text=line["text"].strip()
        low=text.lower()
        if any(k in low for k in ("subtotal","sub total")): key="subtotal"
        elif re.search(r"\btotal\b",low): key="total"
        elif "tax" in low: key="tax"
        elif "change due" in low: key="change_due"
        elif "cash" in low or "debit" in low or "visa" in low or "mastercard" in low: key="payment"
        else: continue
        vals=MONEY.findall(text)
        if vals: totals[key]=vals[-1].replace("$","").strip()
    return totals
