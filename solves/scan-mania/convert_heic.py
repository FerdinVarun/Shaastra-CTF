from PIL import Image
import pillow_heif, os
pillow_heif.register_heif_opener()
for src,dst in [('extracted/Pictures_flag','flag.png'),('extracted/Pictures_window.png','window.png')]:
    im = Image.open(src)
    print(src, im.format, im.size, im.mode, getattr(im,'n_frames',1))
    im.save(dst)
    # also thumbnail
    im.thumbnail((1200,1200))
    im.save(dst.replace('.png','_small.png'))
