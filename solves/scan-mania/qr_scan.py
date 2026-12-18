import cv2, numpy as np
for fn in ['flag.png','window.png']:
    img=cv2.imread(fn)
    print(fn, img.shape)
    det=cv2.QRCodeDetector()
    for scale in [1.0,0.5,0.25]:
        im=img if scale==1.0 else cv2.resize(img,None,fx=scale,fy=scale)
        data,pts,_=det.detectAndDecode(im)
        print(' scale',scale,'data',repr(data),'pts',None if pts is None else pts.shape)
