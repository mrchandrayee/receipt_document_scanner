import argparse,json
from .ocr import ReceiptOCR
from .pipeline import scan_image

def main():
    p=argparse.ArgumentParser(description="Scan one receipt/document image")
    p.add_argument("image");p.add_argument("--name",default="scan")
    a=p.parse_args()
    print(json.dumps(scan_image(a.image,ReceiptOCR(),a.name),indent=2,ensure_ascii=False))
if __name__=="__main__":main()
