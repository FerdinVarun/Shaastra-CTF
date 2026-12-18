from PIL import Image, ExifTags
import pillow_heif, re
pillow_heif.register_heif_opener()
for fn in ['extracted/Pictures_flag','extracted/Pictures_window.png']:
    im=Image.open(fn)
    print('=====',fn,'=====')
    print('info',im.info)
    ex=im.getexif()
    for k,v in ex.items():
        print('EXIF',ExifTags.TAGS.get(k,k),repr(v))
    b=open(fn,'rb').read()
    # extract ASCII strings >=4
    strs=re.findall(rb'[\x20-\x7e]{5,}', b)
    print('strings count',len(strs))
    for s in strs[:100]:
        print(s.decode('latin1'))
