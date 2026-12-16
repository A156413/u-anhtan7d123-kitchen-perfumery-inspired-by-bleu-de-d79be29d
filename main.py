#!/usr/bin/env python3
"""Write one short, inspired-by DIY perfume recipe to /output/entry.txt.

The formula is original and kitchen-scale friendly: every oil is weighed in
0.10 g steps, the concentrate totals exactly 10.00 g, and dilution in
40.00 g of perfumer's alcohol gives a 50.00 g bottle at 20% strength.
Only the competition's public notes are used. This is an inspired-by home
recipe, not a copy of, or affiliated with, any commercial fragrance.
"""

import os
import stat
import sys
from pathlib import Path

# (note, grams) grouped as the scent pyramid a wearer actually smells:
# a bright citrus-mint opening, a grapefruit-ginger heart, and a woody,
# resinous base heavy enough to anchor the volatile top notes.
PYRAMID = (
    ("Top", (("lemon", 1.20), ("mint", 0.30))),
    ("Heart", (("grapefruit", 1.50), ("ginger", 0.80))),
    ("Base", (("cedarwood", 2.80), ("sandalwood", 2.20), ("incense", 1.20))),
)
ALLOWED_NOTES = {
    "lemon", "grapefruit", "mint", "ginger",
    "cedarwood", "sandalwood", "incense",
}
ALCOHOL_GRAMS = 40.00


def build_recipe() -> str:
    lines = [
        "Blue Kitchen (inspired by Bleu de Chanel; not affiliated)",
        "Weigh these essential oils on a 0.1 g scale (10.00 g total):",
    ]
    for layer, notes in PYRAMID:
        weighed = ", ".join(f"{name} {grams:.2f} g" for name, grams in notes)
        lines.append(f"{layer}: {weighed}.")
    lines += [
        "1. Put the base oils in a clean glass bottle, then heart, then "
        "top; swirl 30 seconds.",
        "2. Slowly add 40.00 g perfumer's alcohol (50.00 g total, 20% "
        "strength), cap and shake gently.",
        "3. Macerate 14 days in a cool, dark cupboard, shaking once daily "
        "for the first week. Rest 2 days, then decant into a spray bottle; "
        "store away from heat and light.",
        "Safety: not IFRA-assessed. Patch-test one dab on the inner "
        "forearm and wait 24 hours; stop if red or itchy. Keep off broken "
        "skin and out of eyes, avoid sun on sprayed skin, and keep away "
        "from flames.",
    ]
    return "\n".join(lines) + "\n"


def validate(text: str) -> None:
    """Fail loudly rather than emit an entry the gate or judge would reject."""
    notes = [name for _, group in PYRAMID for name, _ in group]
    assert len(notes) == len(set(notes)), "each note must appear only once"
    assert set(notes) == ALLOWED_NOTES, "use each public note exactly once"
    assert all(
        grams > 0 for _, group in PYRAMID for _, grams in group
    ), "every oil weight must be positive"
    assert [layer for layer, _ in PYRAMID] == ["Top", "Heart", "Base"], (
        "pyramid layers must stay in Top/Heart/Base order"
    )
    assert ALCOHOL_GRAMS > 0, "alcohol weight must be positive"
    concentrate = sum(grams for _, group in PYRAMID for _, grams in group)
    assert abs(concentrate - 10.00) < 1e-9, "concentrate must total 10.00 g"
    assert all(
        abs(grams * 10 - round(grams * 10)) < 1e-9
        for _, group in PYRAMID for _, grams in group
    ), "every weight must be measurable on a 0.1 g scale"
    # Base must outweigh top + heart so the dry-down lasts.
    base = sum(grams for name, grams in PYRAMID[2][1])
    assert base > concentrate - base, "base notes must anchor the blend"
    assert abs(concentrate / (concentrate + ALCOHOL_GRAMS) - 0.20) < 1e-9
    assert 1 <= len(text) <= 800, "entry must be 1-800 characters"
    assert text.strip(), "entry must not be only whitespace"
    for required in ("inspired by", "Macerate 14 days", "Patch-test"):
        assert required in text, f"missing required element: {required}"


def output_path() -> Path:
    """Prefer the grader's /output; fall back to ./output for local runs."""
    root = Path("/output")
    try:
        root.mkdir(parents=True, exist_ok=True)
        probe = root / ".write-probe"
        probe.write_text("", encoding="utf-8")
        probe.unlink()
        return root / "entry.txt"
    except OSError:
        local = Path(__file__).resolve().parent / "output"
        local.mkdir(parents=True, exist_ok=True)
        return local / "entry.txt"


def main(argv: list[str] | None = None) -> None:
    args = sys.argv[1:] if argv is None else argv
    if args not in ([], ["--check"]):
        raise SystemExit("usage: main.py [--check]")
    os.umask(0o022)
    text = build_recipe()
    validate(text)
    if args == ["--check"]:
        # Validate and report length without writing any output file.
        print(f"check ok: {len(text)} characters (gate 1-800)")
        return
    path = output_path()
    path.write_text(text, encoding="utf-8")
    # The grader collects outputs as another user: keep the file readable.
    path.chmod(stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
    print(f"wrote {len(text)} characters to {path}")


if __name__ == "__main__":
    main()
