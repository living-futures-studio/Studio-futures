"""AI-assisted local-only responsive image candidate. No network or deployment."""
import argparse
import hashlib
import json
import math
from pathlib import Path
from PIL import Image, ImageChops

ORIGINAL = '<img src="assets/wolf-snow.jpg" alt="Gray wolf standing in snow" width="1440" height="962" loading="lazy">'
SIZES = "(max-width: 679px) 89vw, (max-width: 960px) 43vw, 430px"
WIDTHS = (480, 768)
BASE_SHA = "a01afa65a45dd04cc4fe6de6ea862a7ae6033cf9b5f35c874ed019bea0af5462"
NEW = ORIGINAL[:-1] + ' srcset="' + ", ".join(
    [f"assets/wolf-snow-w{w}.jpg {w}w" for w in WIDTHS]
    + ["assets/wolf-snow.jpg 1440w"]
) + f'" sizes="{SIZES}">'

def patch_html(text):
    """Exact single-tag match; preserve every other byte, including attribution."""
    if text.count(ORIGINAL) != 1:
        raise ValueError("Expected exactly one matching current wolf image tag; re-review source.")
    return text.replace(ORIGINAL, NEW, 1)

def psnr(ref, actual):
    hist = ImageChops.difference(ref, actual).histogram()
    mse = sum((i % 256) ** 2 * n for i, n in enumerate(hist)) / (ref.width * ref.height * 3)
    return 10 * math.log10(255 ** 2 / mse) if mse else 100.0

def candidate_width(slot, dpr):
    """Idealized smallest candidate at/above demand, not browser selection evidence."""
    return next((w for w in (*WIDTHS, 1440) if w >= slot*dpr), 1440)

def generate(html, photo, out):
    source = photo.read_bytes()
    if hashlib.sha256(source).hexdigest() != BASE_SHA:
        raise ValueError("Photo bytes changed since audited revision; re-review.")
    patched = patch_html(html.read_bytes().decode("utf-8"))
    with Image.open(photo) as image:
        base = image.convert("RGB")
    if base.size != (1440, 962):
        raise ValueError("Unexpected source dimensions")
    if out.exists():
        raise FileExistsError("Use a new output directory; will not overwrite existing files")
    out.mkdir()
    assets = out / "assets"
    assets.mkdir()
    rows = []
    for width in WIDTHS:
        height = round(base.height * width / base.width)
        ref = base.resize((width, height), Image.Resampling.LANCZOS)
        dest = assets / f"wolf-snow-w{width}.jpg"
        ref.save(dest, quality=93, subsampling=0, optimize=True)
        with Image.open(dest) as saved:
            decoded = saved.convert("RGB")
        score = psnr(ref, decoded)
        count = dest.stat().st_size
        if decoded.size != ref.size or score < 38 or count >= len(source):
            raise ValueError(f"Candidate {width} failed quality or byte guard; do not use staged files.")
        rows.append(dict(width=width,height=height,bytes=count,psnr_db=round(score,2),
                         saved_bytes=len(source)-count,saved_percent=round((1-count/len(source))*100,1)))
    # Preserve original raster as the high-density and no-srcset fallback.
    (assets/"wolf-snow.jpg").write_bytes(source)
    (out/"index.html").write_bytes(patched.encode("utf-8"))
    metrics = dict(source_bytes=len(source),source_sha256=BASE_SHA,source_dimensions=[1440,962],
                   variants=rows,quality_guard_db=38,
                   note="PSNR against resized reference, not subjective visual validation.")
    (out/"metrics.json").write_text(json.dumps(metrics,indent=2)+"\n")
    return metrics

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--html", type=Path, required=True)
    parser.add_argument("--photo", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args=parser.parse_args()
    print(json.dumps(generate(args.html,args.photo,args.out),indent=2))
