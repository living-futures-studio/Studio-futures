"""Generate review-only WebP candidates, not a Site edit."""
import argparse
import hashlib
import io
import json
import math
from pathlib import Path
from PIL import Image, ImageChops, ImageStat, features

NAMES = {"work.webp", "power.webp", "privacy.webp", "security.webp", "control.webp", "agi.webp"}
MIN_PSNR = 38.0    # proposed engineering guardrail, not human perceptual validation
MIN_SAVING = 0.10
QUALITIES = range(80, 85)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def decode(data, size):
    im = Image.open(io.BytesIO(data))
    if (im.format, im.mode, im.size, im.n_frames) != ("WEBP", "RGB", tuple(size), 1):
        raise ValueError("Unexpected format, mode, dimensions or animation")
    # The inspected source has no ICC, EXIF or XMP. Don't silently strip any
    # such metadata in a changed revision or assume ownership of other assets.
    if any(im.info.get(key) for key in ("icc_profile", "exif", "xmp")):
        raise ValueError("Metadata requires explicit review")
    return im.copy()


def psnr(original, candidate):
    if original.size != candidate.size or original.mode != candidate.mode:
        raise ValueError("Comparison dimensions or mode changed")
    mse = sum(v * v for v in ImageStat.Stat(ImageChops.difference(original, candidate)).rms) / 3
    return math.inf if mse == 0 else 10 * math.log10(255 ** 2 / mse)


def choose(raw, size):
    im = decode(raw, size)
    passing = []
    for quality in QUALITIES:
        out = io.BytesIO()
        im.save(out, format="WEBP", quality=quality, method=6)
        cand = out.getvalue()
        fidelity = psnr(im, decode(cand, size))
        saving = 1 - len(cand) / len(raw)
        if fidelity >= MIN_PSNR and saving >= MIN_SAVING:
            passing.append((len(cand), -quality, cand, fidelity))
    if not passing:
        raise ValueError("No candidate passes both fidelity and byte-saving gates")
    _, neg_quality, data, fidelity = min(passing)
    return data, -neg_quality, fidelity


def generate(manifest, input_dir, output_dir):
    if set(manifest["assets"]) != NAMES or manifest["size"] != [623, 414]:
        raise ValueError("Unexpected manifest scope")
    input_dir, output_dir = Path(input_dir).resolve(), Path(output_dir).resolve()
    if output_dir.exists() or output_dir == input_dir or input_dir in output_dir.parents:
        raise ValueError("Use a new directory outside the original asset directory")
    # Validate all inputs and generate in memory before writing any output.
    originals = {}
    for name in sorted(NAMES):
        raw = (input_dir / name).read_bytes()
        spec = manifest["assets"][name]
        if len(raw) != spec["bytes"] or digest(raw) != spec["sha256"]:
            raise ValueError("Original changed: " + name)
        decode(raw, manifest["size"])
        originals[name] = raw
    variants = {}
    rows = []
    for name, raw in originals.items():
        data, quality, fidelity = choose(raw, manifest["size"])
        variants[name] = data
        rows.append({
            "name": name, "originalBytes": len(raw), "candidateBytes": len(data),
            "savingPct": round(100 * (1 - len(data) / len(raw)), 2),
            "psnrDb": None if math.isinf(fidelity) else round(fidelity, 2),
            "identicalPixels": math.isinf(fidelity), "quality": quality,
            "originalSha256": digest(raw), "candidateSha256": digest(data)
        })
    old = sum(x["originalBytes"] for x in rows)
    new = sum(x["candidateBytes"] for x in rows)
    report = {
        "pillow": Image.__version__, "libwebp": features.version("webp"),
        "dimensions": manifest["size"], "minPsnrDb": MIN_PSNR,
        "minSavingPct": MIN_SAVING * 100, "assets": rows,
        "totalOriginalBytes": old, "totalCandidateBytes": new,
        "savingBytes": old - new, "savingPct": round(100 * (1 - new / old), 2),
        "notMeasured": ["browser transfer", "load time", "Core Web Vitals", "human visual preference"]
    }
    output_dir.mkdir()
    for name, data in variants.items():
        (output_dir / name).write_bytes(data)
    (output_dir / "results.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--manifest", type=Path, default=Path(__file__).with_name("manifest.json"))
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text())
    print(json.dumps(generate(manifest, args.input_dir, args.output_dir), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
