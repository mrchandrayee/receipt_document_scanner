from fastapi import FastAPI,UploadFile,File,HTTPException
from fastapi.responses import HTMLResponse,FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import uuid
from .config import CONFIG,UPLOAD_DIR,OUTPUT_DIR
from .ocr import ReceiptOCR
from .pipeline import scan_image

app=FastAPI(title=CONFIG["app"]["title"])
app.mount("/static",StaticFiles(directory=Path(__file__).parent/"static"),name="static")
ocr=None
@app.on_event("startup")
def startup():
    global ocr
    ocr=ReceiptOCR()

@app.get("/",response_class=HTMLResponse)
def home():
    return (Path(__file__).parent/"static"/"index.html").read_text(encoding="utf-8")

@app.post("/api/scan")
async def scan(file:UploadFile=File(...)):
    limit=CONFIG["app"]["max_upload_mb"]*1024*1024
    ext=Path(file.filename or "").suffix.lower()
    if ext not in {".jpg",".jpeg",".png",".webp",".bmp",".tif",".tiff"}:
        raise HTTPException(400,"Upload a receipt image (JPG, PNG, WEBP, BMP or TIFF). A photo is not a document scan.")
    path=UPLOAD_DIR/f"{uuid.uuid4().hex}{ext}"
    size=0
    with path.open("wb") as f:
        while chunk:=await file.read(1024*1024):
            size+=len(chunk)
            if size>limit:
                path.unlink(missing_ok=True);raise HTTPException(413,"Image exceeds upload limit.")
            f.write(chunk)
    try:
        result=scan_image(path,ocr,uuid.uuid4().hex)
        for key in ("text_file","csv_file","json_file","processed_image"):
            result[key+"_url"]="/api/files/"+Path(result[key]).name
        return result
    except Exception as e: raise HTTPException(400,f"Scan failed: {e}")
    finally: path.unlink(missing_ok=True)

@app.get("/api/files/{filename}")
def download(filename:str):
    p=OUTPUT_DIR/Path(filename).name
    if not p.exists():raise HTTPException(404,"File not found")
    media="image/png" if p.suffix==".png" else "application/octet-stream"
    return FileResponse(p,media_type=media,filename=p.name)
