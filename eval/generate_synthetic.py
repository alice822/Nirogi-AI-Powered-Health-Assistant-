"""Generate synthetic lab reports plus exact ground truth.

No real patient data is used. Every page is stamped SYNTHETIC SAMPLE.

Run (from the repo root, using the api virtual environment):
    api/.venv/bin/python eval/generate_synthetic.py

Output:
    eval/samples/pdf/<id>.pdf        digital PDFs (text layer present)
    eval/samples/images/<id>.jpg     photo-style degraded copies (no text layer)
    eval/ground_truth/<id>.json      the correct answers
"""
from __future__ import annotations

import io
import json
import random
from pathlib import Path

import pymupdf
from PIL import Image, ImageChops, ImageFilter

from common import status

ROOT = Path(__file__).parent
PDF_DIR = ROOT / "samples" / "pdf"
IMG_DIR = ROOT / "samples" / "images"
GT_DIR = ROOT / "ground_truth"

# (name, unit, low, high, decimals, low_strict, high_strict)
PANELS: dict[str, list[tuple]] = {
    "cbc": [
        ("Hemoglobin", "g/dL", 12.0, 15.5, 1, False, False),
        ("RBC Count", "10^12/L", 4.0, 5.2, 2, False, False),
        ("WBC Count", "10^9/L", 4.0, 11.0, 1, False, False),
        ("Platelets", "10^9/L", 150, 400, 0, False, False),
        ("Hematocrit", "%", 36.0, 46.0, 1, False, False),
        ("MCV", "fL", 80.0, 100.0, 1, False, False),
        ("MCH", "pg", 27.0, 33.0, 1, False, False),
    ],
    "lipid": [
        ("Total Cholesterol", "mg/dL", None, 200, 0, False, True),
        ("LDL Cholesterol", "mg/dL", None, 100, 0, False, True),
        ("HDL Cholesterol", "mg/dL", 40, None, 0, True, False),
        ("Triglycerides", "mg/dL", None, 150, 0, False, True),
    ],
    "metabolic": [
        ("Glucose (Fasting)", "mg/dL", 70, 99, 0, False, False),
        ("Creatinine", "mg/dL", 0.6, 1.1, 2, False, False),
        ("Urea Nitrogen (BUN)", "mg/dL", 7, 20, 0, False, False),
        ("Sodium", "mmol/L", 135, 145, 0, False, False),
        ("Potassium", "mmol/L", 3.5, 5.1, 1, False, False),
        ("Calcium", "mg/dL", 8.6, 10.2, 1, False, False),
    ],
    "thyroid": [
        ("TSH", "mIU/L", 0.4, 4.0, 2, False, False),
        ("Free T4", "ng/dL", 0.8, 1.8, 2, False, False),
        ("Free T3", "pg/mL", 2.3, 4.2, 1, False, False),
    ],
    "liver": [
        ("ALT (SGPT)", "U/L", 7, 35, 0, False, False),
        ("AST (SGOT)", "U/L", 8, 33, 0, False, False),
        ("Alkaline Phosphatase", "U/L", 40, 130, 0, False, False),
        ("Total Bilirubin", "mg/dL", 0.2, 1.2, 1, False, False),
        ("Albumin", "g/dL", 3.5, 5.0, 1, False, False),
    ],
    "diabetes": [
        ("HbA1c", "%", 4.0, 5.6, 1, False, False),
        ("Glucose (Fasting)", "mg/dL", 70, 99, 0, False, False),
        ("Glucose (Post-meal 2h)", "mg/dL", None, 140, 0, False, True),
    ],
}

PANEL_TITLES = {
    "cbc": "COMPLETE BLOOD COUNT",
    "lipid": "LIPID PROFILE",
    "metabolic": "BASIC METABOLIC PANEL",
    "thyroid": "THYROID FUNCTION",
    "liver": "LIVER FUNCTION TESTS",
    "diabetes": "DIABETES SCREENING",
}

TEMPLATES = ["table", "compact", "cards", "reorder"]


def fmt(v: float, dec: int) -> str:
    return f"{v:.{dec}f}"


def range_text(low, high, dec, rng: random.Random) -> tuple[str, bool, bool]:
    """Return (printed text, low_strict, high_strict).

    Strictness follows the printed wording: 'a - b' and 'up to x' include the
    bound; '< x' and '> x' exclude it.
    """
    if low is not None and high is not None:
        a, b = fmt(low, dec), fmt(high, dec)
        return rng.choice([f"{a} - {b}", f"{a}-{b}", f"{a} to {b}"]), False, False
    if high is not None:
        if rng.random() < 0.5:
            return f"< {fmt(high, dec)}", False, True
        return f"up to {fmt(high, dec)}", False, False
    return f"> {fmt(low, dec)}", True, False


def make_value(low, high, dec, want_out: bool, rng: random.Random) -> float:
    if want_out:
        sides = []
        if low is not None:
            sides.append("low")
        if high is not None:
            sides.append("high")
        side = rng.choice(sides)
        if side == "low":
            v = rng.uniform(low * 0.72, low * 0.95)
        else:
            v = rng.uniform(high * 1.05, high * 1.4)
    else:
        if low is not None and high is not None:
            v = rng.uniform(low + (high - low) * 0.1, high - (high - low) * 0.1)
        elif high is not None:
            v = rng.uniform(high * 0.5, high * 0.93)
        else:
            v = rng.uniform(low * 1.1, low * 1.8)
    return round(v, dec)


def build_results(panel: str, rng: random.Random, template: str) -> list[dict]:
    out = []
    for name, unit, low, high, dec, _ls, _hs in PANELS[panel]:
        # Roughly one result in three is outside the printed range.
        v = make_value(low, high, dec, rng.random() < 0.34, rng)
        ref_text, ls, hs = range_text(low, high, dec, rng)
        st = status(v, low, high, ls, hs)
        if template == "table":
            printed = {"high": "H", "low": "L"}.get(st, "")
        elif template == "compact":
            printed = {"high": "HIGH", "low": "LOW"}.get(st, "")
        elif template == "cards":
            printed = "*" if st in ("high", "low") else ""
        else:  # reorder: bold value, no flag column
            printed = "bold" if st in ("high", "low") else ""
        out.append(
            {
                "name": name,
                "value": v,
                "value_text": fmt(v, dec),
                "unit": unit,
                "ref_low": low,
                "ref_high": high,
                "ref_low_strict": ls,
                "ref_high_strict": hs,
                "ref_text": ref_text,
                "status": st,
                "printed_flag": printed or None,
            }
        )
    return out


# ---------- drawing ----------

def T(page, x, y, s, size=10, bold=False, color=(0, 0, 0)):
    page.insert_text((x, y), s, fontsize=size, fontname="hebo" if bold else "helv", color=color)


def header(page, title: str, lab: str, collected: str, pid: str):
    T(page, 40, 52, lab, 16, True, (0.05, 0.3, 0.27))
    T(page, 40, 68, "12 Example Road, Sampletown  |  Tel 000-000-0000", 8, color=(0.35, 0.35, 0.35))
    page.draw_line((40, 78), (555, 78), color=(0.05, 0.3, 0.27), width=1.2)
    T(page, 40, 102, f"Patient: SAMPLE PATIENT {pid}", 10, True)
    T(page, 40, 116, "Sex/Age: -- / --", 9)
    T(page, 360, 102, f"Collected: {collected}", 9)
    T(page, 360, 116, f"Report ID: SYN-{pid}", 9)
    T(page, 40, 150, title, 12, True)


def footer(page):
    T(page, 40, 800, "SYNTHETIC SAMPLE - NOT A REAL PATIENT. For software testing only.", 8, True, (0.6, 0.1, 0.1))
    T(page, 40, 812, "Reference ranges are those printed by the laboratory and may differ between laboratories.", 7.5, color=(0.35, 0.35, 0.35))


def draw_table(page, results):
    xs = [40, 235, 315, 400, 505]
    y = 178
    for x, h in zip(xs, ["Test", "Result", "Unit", "Reference Range", "Flag"]):
        T(page, x, y, h, 9, True)
    page.draw_line((40, y + 6), (555, y + 6), width=0.8)
    y += 26
    for r in results:
        T(page, xs[0], y, r["name"], 10)
        T(page, xs[1], y, r["value_text"], 10, bold=bool(r["printed_flag"]))
        T(page, xs[2], y, r["unit"], 9)
        T(page, xs[3], y, r["ref_text"], 9)
        T(page, xs[4], y, r["printed_flag"] or "", 10, True)
        y += 24
        page.draw_line((40, y - 14), (555, y - 14), color=(0.85, 0.85, 0.85), width=0.4)


def draw_compact(page, results):
    y = 182
    for r in results:
        T(page, 50, y, r["name"], 10)
        T(page, 235, y, r["value_text"], 11, True)
        T(page, 285, y, r["unit"], 9)
        T(page, 375, y, f"Ref: {r['ref_text']}", 9)
        T(page, 500, y, r["printed_flag"] or "", 9, True, (0.7, 0.1, 0.1))
        y += 20


def draw_cards(page, results):
    y = 182
    for r in results:
        page.draw_rect(pymupdf.Rect(40, y - 14, 555, y + 28), color=(0.8, 0.8, 0.8), width=0.6)
        T(page, 50, y, r["name"], 11, True)
        star = " *" if r["printed_flag"] else ""
        T(page, 50, y + 18, f"Result: {r['value_text']} {r['unit']}{star}", 10)
        T(page, 300, y + 18, f"Normal: {r['ref_text']} {r['unit']}", 10)
        y += 52


def draw_reorder(page, results):
    xs = [40, 215, 340, 430]
    y = 178
    for x, h in zip(xs, ["Investigation", "Normal values", "Observed", "Units"]):
        T(page, x, y, h, 9, True)
    page.draw_line((40, y + 6), (555, y + 6), width=0.8)
    y += 26
    for r in results:
        T(page, xs[0], y, r["name"], 10)
        T(page, xs[1], y, r["ref_text"], 9)
        T(page, xs[2], y, r["value_text"], 10, bold=bool(r["printed_flag"]))
        T(page, xs[3], y, r["unit"], 9)
        y += 24


DRAW = {"table": draw_table, "compact": draw_compact, "cards": draw_cards, "reorder": draw_reorder}
LABS = ["Sample Diagnostics Lab", "Example Pathology Centre", "Demo Clinical Laboratory", "Test Health Labs"]


def make_pdf(path: Path, template: str, panel: str, results: list[dict], lab: str, pid: str, date: str) -> bytes:
    doc = pymupdf.open()
    page = doc.new_page(width=595, height=842)
    header(page, PANEL_TITLES[panel], lab, date, pid)
    DRAW[template](page, results)
    footer(page)
    doc.save(path)
    png = page.get_pixmap(dpi=150).tobytes("png")
    doc.close()
    return png


def degrade(png: bytes, level: int, rng: random.Random) -> Image.Image:
    """Make a page look like a phone photo. level 1 = light, 2 = medium, 3 = heavy."""
    img = Image.open(io.BytesIO(png)).convert("L")
    angle = rng.uniform(-1.0, 1.0) * level
    bg = 190
    img = img.rotate(angle, expand=True, fillcolor=bg, resample=Image.BICUBIC)
    img = img.filter(ImageFilter.GaussianBlur(radius=0.4 + 0.5 * level))
    # Uneven lighting: a left-to-right brightness gradient.
    grad = Image.linear_gradient("L").rotate(90, expand=True).resize(img.size)
    floor = 255 - 38 * level
    grad = grad.point(lambda p: int(floor + (255 - floor) * p / 255))
    img = ImageChops.multiply(img, grad)
    noise = Image.effect_noise(img.size, 8 * level)
    # effect_noise is centred on 128, so subtract 128 to add zero-mean noise.
    img = ImageChops.add(img, noise, scale=1.0, offset=-128)
    return img.convert("RGB")


def main() -> None:
    rng = random.Random(7)
    for d in (PDF_DIR, IMG_DIR, GT_DIR):
        d.mkdir(parents=True, exist_ok=True)
        for old in d.glob("*"):
            if old.is_file():
                old.unlink()

    n = 0
    for pi, panel in enumerate(PANELS):
        for ti, template in enumerate(TEMPLATES):
            n += 1
            rid = f"r{n:02d}_{panel}_{template}"
            pid = f"{n:03d}"
            lab = LABS[(pi + ti) % len(LABS)]
            date = f"{rng.randint(1, 28):02d} {rng.choice(['Jan', 'Mar', 'May', 'Aug', 'Nov'])} 2026"
            results = build_results(panel, rng, template)
            png = make_pdf(PDF_DIR / f"{rid}.pdf", template, panel, results, lab, pid, date)

            level = (n % 3) + 1
            degrade(png, level, rng).save(IMG_DIR / f"{rid}.jpg", quality=72 - 8 * level)

            gt = {
                "id": rid,
                "panel": panel,
                "template": template,
                "lab": lab,
                "collected": date,
                "pdf": f"samples/pdf/{rid}.pdf",
                "image": f"samples/images/{rid}.jpg",
                "image_degradation_level": level,
                "results": results,
            }
            (GT_DIR / f"{rid}.json").write_text(json.dumps(gt, indent=2), encoding="utf-8")

    total = sum(len(json.loads(p.read_text())["results"]) for p in GT_DIR.glob("*.json"))
    print(f"Generated {n} reports, {total} results.")


if __name__ == "__main__":
    main()
