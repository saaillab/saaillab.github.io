#!/usr/bin/env python3
"""Scientific validation of the in-browser OOD abstention gate used by the /tools/ live ONNX demo.

The gate combines four closed-set uncertainty signals (free energy, max logit, top-2 logit margin,
normalized entropy) with five cheap image-domain statistics (white, blue UI, green foliage, warm
organic tones, flat synthetic regions). The thresholds below MUST match GATES in src/pages/tools.astro.

Checks (exit code 1 if any fails):
  1. Every held-out demo specimen (and +/-12% brightness variants) is accepted and classified correctly.
  2. Every out-of-distribution input is abstained: cross-crop swaps, team portraits, gallery slides,
     paper figures, logos, and synthetic noise or solid color images.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageEnhance

try:
    import onnxruntime as ort
except ImportError:  # pragma: no cover
    print("onnxruntime is required: pip install onnxruntime")
    sys.exit(2)

ROOT = pathlib.Path(__file__).resolve().parents[1] / "public"

GATES = {
    "cloves": dict(energy=-3.05, max_logit=3.00, margin=4.20, entropy=0.18, blue_ui=0.08, green=0.18, white=0.82, flat=0.84),
    "cassava": dict(energy=-2.75, max_logit=2.60, margin=3.30, entropy=0.28, white=0.28, blue_ui=0.08, organic_min=0.35, flat=0.72),
}

MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)


def preprocess(im):
    im = im.convert("RGB")
    w, h = im.size
    s = min(w, h)
    im = im.crop(((w - s) // 2, (h - s) // 2, (w + s) // 2, (h + s) // 2)).resize((224, 224), Image.BILINEAR)
    arr = np.asarray(im, dtype=np.float32) / 255.0
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    sat = np.where(mx > 1e-6, (mx - mn) / (mx + 1e-6), 0.0)
    stats = dict(
        white=float(np.mean((r > 0.88) & (g > 0.88) & (b > 0.88))),
        blue_ui=float(np.mean((b > r + 0.12) & (b > g + 0.06))),
        green=float(np.mean((g > r * 0.95) & (g > b * 1.08) & (mx > 0.15) & (sat > 0.12))),
        warm=float(np.mean((r >= b + 0.04) & (mx > 0.08) & (mx < 0.85))),
        flat=float(np.mean(np.abs(arr[:, 1:, :] - arr[:, :-1, :]).mean(axis=2) < 0.004)),
    )
    x = ((arr - MEAN) / STD).transpose(2, 0, 1)[None, ...].astype(np.float32)
    return x, stats


def evaluate(model_key, logits, stats):
    ex = np.exp(logits - logits.max())
    probs = ex / ex.sum()
    entropy = float(-np.sum(probs * np.log(probs + 1e-12)) / np.log(len(probs)))
    energy = float(-(logits.max() + np.log(ex.sum())))
    max_logit = float(logits.max())
    srt = np.sort(logits)
    margin = float(srt[-1] - srt[-2])
    g = GATES[model_key]
    fails = []
    if energy > g["energy"]:
        fails.append("energy")
    if max_logit < g["max_logit"]:
        fails.append("max_logit")
    if margin < g["margin"]:
        fails.append("margin")
    if entropy > g["entropy"]:
        fails.append("entropy")
    if model_key == "cloves":
        if stats["blue_ui"] > g["blue_ui"] or stats["green"] > g["green"]:
            fails.append("chromatic")
        if stats["white"] > g["white"] or stats["flat"] > g["flat"]:
            fails.append("synthetic")
    else:
        if stats["white"] > g["white"] or stats["blue_ui"] > g["blue_ui"] or (stats["green"] + stats["warm"]) < g["organic_min"]:
            fails.append("chromatic")
        if stats["flat"] > g["flat"]:
            fails.append("synthetic")
    return len(fails) == 0, fails, int(np.argmax(logits))


def main():
    demo = ROOT / "images/demo"
    clove_files = sorted(demo.glob("clove_grade*.jpg"))
    cassava_files = sorted(demo.glob("cassava_*.jpg"))
    ood_dirs = [
        sorted((ROOT / "images/people").glob("*.*")),
        sorted((ROOT / "images/gallery/slides").glob("*.webp")),
        sorted((ROOT / "images/logo").glob("*.png")),
        [ROOT / "images/papers/etri2026/fig1_pipeline.png", ROOT / "images/papers/dgs2026/fig_multiseed_dgs.png"],
    ]
    ood_real = [p for group in ood_dirs for p in group if p.exists()]

    rng = np.random.default_rng(42)
    synthetic = [
        ("noise", Image.fromarray(rng.uniform(0, 255, (224, 224, 3)).astype(np.uint8))),
        ("solid_white", Image.fromarray(np.full((224, 224, 3), 250, dtype=np.uint8))),
        ("solid_blue", Image.fromarray(np.tile(np.array([30, 100, 220], dtype=np.uint8), (224, 224, 1)))),
        ("solid_green", Image.fromarray(np.tile(np.array([40, 160, 60], dtype=np.uint8), (224, 224, 1)))),
        ("solid_black", Image.fromarray(np.zeros((224, 224, 3), dtype=np.uint8))),
    ]

    failed = False
    summary = []
    for key, onnx_name, id_files, cross_files in [
        ("cloves", "cloves_mobilenetv3s.onnx", clove_files, cassava_files),
        ("cassava", "cassava_mobilenetv3s.onnx", cassava_files, clove_files),
    ]:
        sess = ort.InferenceSession(str(ROOT / "models" / onnx_name), providers=["CPUExecutionProvider"])
        in_name = sess.get_inputs()[0].name

        id_total = id_ok = top1_total = top1_ok = 0
        id_fail_msgs = []
        for idx, path in enumerate(id_files):
            base = Image.open(path).convert("RGB")
            for tag, img in [("orig", base), ("bright+12", ImageEnhance.Brightness(base).enhance(1.12)), ("bright-12", ImageEnhance.Brightness(base).enhance(0.88))]:
                x, st = preprocess(img)
                logits = sess.run(None, {in_name: x})[0][0]
                ok, fails, pred = evaluate(key, logits, st)
                id_total += 1
                id_ok += int(ok)
                if not ok:
                    id_fail_msgs.append(f"{path.name}:{tag} rejected by {fails}")
                if tag == "orig":
                    top1_total += 1
                    top1_ok += int(pred == idx)
        ood_total = ood_rejected = 0
        leaks = []
        for path in cross_files + ood_real:
            x, st = preprocess(Image.open(path))
            logits = sess.run(None, {in_name: x})[0][0]
            ok, fails, _ = evaluate(key, logits, st)
            ood_total += 1
            ood_rejected += int(not ok)
            if ok:
                leaks.append(path.name)
        for name, img in synthetic:
            x, st = preprocess(img)
            logits = sess.run(None, {in_name: x})[0][0]
            ok, fails, _ = evaluate(key, logits, st)
            ood_total += 1
            ood_rejected += int(not ok)
            if ok:
                leaks.append(name)

        summary.append((key, id_ok, id_total, top1_ok, top1_total, ood_rejected, ood_total))
        if id_ok != id_total or top1_ok != top1_total or ood_rejected != ood_total:
            failed = True
            for m in id_fail_msgs:
                print(f"  [{key}] ID REJECTED: {m}")
            for m in leaks:
                print(f"  [{key}] OOD LEAK: {m}")

    print(f"{'model':8s} {'ID accepted':>14s} {'top-1':>10s} {'OOD rejected':>16s}")
    for key, ido, idt, t1o, t1t, oor, oot in summary:
        print(f"{key:8s} {ido:>7d}/{idt:<6d} {t1o:>5d}/{t1t:<4d} {oor:>9d}/{oot:<6d}")
    print("PASS" if not failed else "FAIL")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
