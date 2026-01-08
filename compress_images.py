# compress_images_big.py
from PIL import Image
from pathlib import Path
import os

INPUT_DIR = Path("input_images")
OUTPUT_DIR = Path("output_images")

MAX_SIDE = 3840        
TARGET_KB = 1500        
MIN_QUALITY = 50
START_QUALITY = 88
STEP = 4
FORMAT = "WEBP"          

def resize_if_needed(img: Image.Image) -> Image.Image:
    w, h = img.size
    m = max(w, h)
    if m <= MAX_SIDE:
        return img
    scale = MAX_SIDE / m
    new_size = (int(w * scale), int(h * scale))
    return img.resize(new_size, Image.LANCZOS)

def compress_one(src_path: Path, out_path: Path):
    with Image.open(src_path) as img:
        img = resize_if_needed(img)

        out_path.parent.mkdir(parents=True, exist_ok=True)

       
        has_alpha = img.mode in ("RGBA", "LA") or ("transparency" in img.info)

       
        if FORMAT.upper() == "JPEG" and img.mode != "RGB":
            img = img.convert("RGB")

        quality = START_QUALITY
        while True:
            if FORMAT.upper() == "WEBP":
                
                img.save(
                    out_path,
                    format="WEBP",
                    quality=quality,
                    method=6,
                    lossless=False
                )
            elif FORMAT.upper() == "JPEG":
                img.save(
                    out_path,
                    format="JPEG",
                    quality=quality,
                    optimize=True,
                    progressive=True
                )
            else:
                raise ValueError("FORMAT لازم يكون WEBP أو JPEG")

            size_kb = out_path.stat().st_size / 1024
            if size_kb <= TARGET_KB or quality <= MIN_QUALITY:
                break
            quality -= STEP

       

        print(f"{src_path.name} -> {out_path.name} | {size_kb:.1f}KB | q={quality} | {img.size} | alpha={has_alpha}")

def main():
    if not INPUT_DIR.exists():
        print(f"اعمل فولدر: {INPUT_DIR} وحط الصور جواه")
        return

    OUTPUT_DIR.mkdir(exist_ok=True)
    exts = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff"}

    for p in INPUT_DIR.rglob("*"):
        if p.is_file() and p.suffix.lower() in exts:
            out_ext = ".webp" if FORMAT.upper() == "WEBP" else ".jpg"
            out = OUTPUT_DIR / (p.stem + out_ext)
            compress_one(p, out)

if __name__ == "__main__":
    main()
