import easyocr, cv2, numpy as np
from .config import CONFIG

class ReceiptOCR:
    def __init__(self):
        self.reader=easyocr.Reader(CONFIG["ocr"]["languages"],gpu=CONFIG["ocr"]["gpu"])

    def read(self, image):
        results=self.reader.readtext(image,detail=1,paragraph=False)
        items=[]
        for bbox,text,confidence in results:
            confidence=float(confidence)
            if confidence < CONFIG["ocr"]["min_confidence"]: continue
            points=np.asarray(bbox,dtype=float)
            x=float(points[:,0].mean()); y=float(points[:,1].mean())
            height=float(points[:,1].max()-points[:,1].min())
            items.append({"text":str(text).strip(),"confidence":round(confidence,4),
                          "x":round(x,1),"y":round(y,1),"height":round(height,1),
                          "bbox":points.tolist()})
        return self.group_lines(items)

    @staticmethod
    def group_lines(items):
        """Group OCR words by vertical center while preserving left-to-right order."""
        items=sorted(items,key=lambda a:(a["y"],a["x"]))
        lines=[]
        for item in items:
            target=None
            for line in lines:
                avg_y=sum(x["y"] for x in line)/len(line)
                avg_h=max(10,sum(x["height"] for x in line)/len(line))
                if abs(item["y"]-avg_y)<=max(12,avg_h*.65):
                    target=line; break
            if target is None: lines.append([item])
            else: target.append(item)
        output=[]
        for line in lines:
            line.sort(key=lambda a:a["x"])
            output.append({"text":" ".join(x["text"] for x in line),
                           "confidence":round(sum(x["confidence"] for x in line)/len(line),4),
                           "words":[x["text"] for x in line]})
        return output
