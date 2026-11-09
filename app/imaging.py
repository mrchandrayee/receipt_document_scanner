import cv2, numpy as np
from .config import CONFIG

def resize_image(image):
    h,w=image.shape[:2]; limit=CONFIG["image"]["max_dimension"]
    scale=min(1.0,limit/max(h,w))
    return cv2.resize(image,None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA) if scale<1 else image

def order_points(points):
    pts=np.asarray(points,dtype="float32")
    s=pts.sum(axis=1); d=np.diff(pts,axis=1).ravel()
    return np.array([pts[np.argmin(s)],pts[np.argmin(d)],pts[np.argmax(s)],pts[np.argmax(d)]],dtype="float32")

def four_point_transform(image, points):
    rect=order_points(points); tl,tr,br,bl=rect
    width=max(int(np.linalg.norm(br-bl)),int(np.linalg.norm(tr-tl)))
    height=max(int(np.linalg.norm(tr-br)),int(np.linalg.norm(tl-bl)))
    if width<2 or height<2: return image
    dst=np.array([[0,0],[width-1,0],[width-1,height-1],[0,height-1]],dtype="float32")
    return cv2.warpPerspective(image,cv2.getPerspectiveTransform(rect,dst),(width,height))

def find_document(image):
    """Try to find a page boundary; fall back to the full image when uncertain."""
    original=image.copy()
    gray=cv2.cvtColor(image,cv2.COLOR_BGR2GRAY)
    blur=cv2.GaussianBlur(gray,(5,5),0)
    edges=cv2.Canny(blur,50,150)
    edges=cv2.dilate(edges,None,iterations=2)
    contours,_=cv2.findContours(edges,cv2.RETR_LIST,cv2.CHAIN_APPROX_SIMPLE)
    contours=sorted(contours,key=cv2.contourArea,reverse=True)[:12]
    for c in contours:
        perimeter=cv2.arcLength(c,True)
        approx=cv2.approxPolyDP(c,.02*perimeter,True)
        if len(approx)==4 and cv2.contourArea(approx)>.12*image.shape[0]*image.shape[1]:
            return four_point_transform(original,approx.reshape(4,2))
    return original

def preprocess(image):
    image=resize_image(image)
    if CONFIG["image"]["auto_crop_document"]:
        image=find_document(image)
    gray=cv2.cvtColor(image,cv2.COLOR_BGR2GRAY)
    # Local contrast enhancement improves thermal receipt text.
    clahe=cv2.createCLAHE(clipLimit=2.2,tileGridSize=(8,8))
    gray=clahe.apply(gray)
    denoised=cv2.fastNlMeansDenoising(gray,None,10,7,21)
    if CONFIG["image"]["adaptive_threshold"]:
        clean=cv2.adaptiveThreshold(denoised,255,cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                    cv2.THRESH_BINARY,31,11)
    else:
        clean=cv2.threshold(denoised,0,255,cv2.THRESH_BINARY+cv2.THRESH_OTSU)[1]
    return image,clean
