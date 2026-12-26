"""Regenerate the two compressed portraits after changing assets/portrait.webp."""
from pathlib import Path

from PIL import Image, ImageFilter, ImageOps

assets = Path(__file__).resolve().parent / 'assets'
photo = Image.open(assets / 'portrait.webp')
photo.resize((156, 156), Image.Resampling.LANCZOS).save(assets / 'small.webp', quality=80)

# Boost local contrast before dithering the face at one bit per pixel.
gray = ImageOps.grayscale(photo.crop((60, 0, 500, 440)))
soft = gray.filter(ImageFilter.GaussianBlur(26))
contrast = ImageOps.autocontrast(gray, cutoff=1)
detail = Image.blend(contrast, ImageOps.invert(soft), .5)
detail = detail.point(lambda x: round((x - 128) * 3.4 + 150))
face = Image.blend(contrast, detail, .55)
face = face.resize((80, 80), Image.Resampling.LANCZOS)
face = face.filter(ImageFilter.UnsharpMask(1.4, 130, 0))
face.convert('1').save(assets / 'one-bit.png', optimize=True)
