#!/usr/bin/env python3
"""Split the Jogye Order 2023 Pure and Fragrant ebook PDF into 50 per-essay PDFs + Bibliography.

Writes:
  texts/pf/01-encounters.pdf .. texts/pf/50-the-pleasure-of-living-alone.pdf
  texts/pf/bibliography.pdf
  tools/pf_pdf_map.json  (maps 1-based PDF page number -> relative URL 'texts/pf/...')

Vercel serves static files under texts/ with Content-Disposition: inline so every link
opens directly in the browser instead of triggering a save dialog for the full book.
"""
import json, os, re, sys
from pathlib import Path
import fitz

SITE = Path(__file__).resolve().parent.parent
OUT_DIR = SITE / "texts" / "pf"
MAP_PATH = SITE / "tools" / "pf_pdf_map.json"
DEFAULT_SRC = Path.home() / "Downloads/07. 맑고 향기롭게_Pure and Fragrant - The Prose Anthology of Korean Buddhist Master Beopjeong.pdf"

FRONT_MATTER = 24  # print page p -> 1-based PDF page p + 24

# Exact 50 essays in book order: (index, print_start, print_end, title)
ESSAYS = [
    (1, 43, 44, "Encounters"),
    (2, 45, 49, "Seeing Things from Upside Down"),
    (3, 50, 55, "A Healthy Regimen"),
    (4, 56, 59, "Waters Flow, Flowers Blossom"),
    (5, 60, 65, "Throwing Away and Leaving Behind"),
    (6, 66, 71, "The Forest the Birds Have All Left Is So Lonely"),
    (7, 72, 77, "Where Are You in Your World?"),
    (8, 78, 83, "Making Each Day Anew"),
    (9, 84, 89, "Chulga"),
    (10, 90, 95, "Fallen Leaves Return to Their Roots"),
    (11, 96, 99, "Close Your Mouth and Listen Carefully"),
    (12, 105, 109, "Intensifying the Everyday"),
    (13, 110, 115, "Pure Happiness"),
    (14, 116, 118, "The Fragrance of Honest Poverty"),
    (15, 119, 123, "With Whom to Share a Seat?"),
    (16, 124, 129, "Sound of Water, Sound of Wind"),
    (17, 130, 134, "Desert Fathers"),
    (18, 135, 139, "Are You Happy?"),
    (19, 140, 145, "Buds Sprouting in the Trees"),
    (20, 146, 151, "A Mountain Monk's Letter"),
    (21, 152, 154, "Listen Carefully at Dawn"),
    (22, 155, 159, "Living Outside Time"),
    (23, 165, 173, "Violet-like Violets"),
    (24, 174, 178, "The Winter Woods"),
    (25, 179, 182, "Be Satisfied with Less"),
    (26, 183, 187, "More Simply and Humbly"),
    (27, 188, 192, "The Poor Next Door"),
    (28, 193, 203, "Humans and Nature"),
    (29, 204, 209, "Simple Humble Living"),
    (30, 210, 212, "Kitchen Motto"),
    (31, 213, 217, "Getting Ready for Winter"),
    (32, 218, 223, "Letter at the Start of Summer"),
    (33, 229, 231, "Musoyu"),
    (34, 232, 235, "Unspoken Covenant"),
    (35, 236, 240, "An Abundant Prison"),
    (36, 241, 247, "From the Cabin of a Slash-and-Burn Farmer"),
    (37, 248, 251, "Light and Mirrors"),
    (38, 252, 255, "All Living Things Are One Life"),
    (39, 256, 260, "The Life I Love Living"),
    (40, 261, 265, "Soft Beats Hard"),
    (41, 266, 269, "Letters from the Cabin"),
    (42, 275, 276, "The Eye of Silence"),
    (43, 277, 281, "Living My Way for a Whole Day"),
    (44, 282, 285, "Opening the Notebook"),
    (45, 286, 288, "Walking Upright"),
    (46, 289, 292, "Even When You Are by My Side"),
    (47, 293, 299, "Two Faces Emerge"),
    (48, 300, 303, "Do What You Really Want to Do"),
    (49, 304, 308, "Stories from the Forest"),
    (50, 309, 311, "The Pleasure of Living Alone"),
]


def slugify(title: str) -> str:
    s = title.lower().replace("’", "").replace("'", "")
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s


def main():
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_SRC
    if not src.exists():
        sys.exit(f"Source PDF not found: {src}")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(src)
    pdf_map = {}
    total_bytes = 0

    for idx, p_start, p_end, title in ESSAYS:
        fname = f"{idx:02d}-{slugify(title)}.pdf"
        out_path = OUT_DIR / fname
        from_idx = p_start + FRONT_MATTER - 1
        to_idx = p_end + FRONT_MATTER - 1

        # Verify opening page actually contains title words
        first_txt = doc[from_idx].get_text("text").lower()
        key_word = re.findall(r"[a-z]{4,}", title.lower())[0]
        assert key_word in first_txt, f"Mismatch on essay {idx} ({title}) at PDF p.{from_idx+1}"

        out = fitz.open()
        out.insert_pdf(doc, from_page=from_idx, to_page=to_idx)
        out.set_metadata({
            "title": f"{title} — Beopjeong (Pure and Fragrant, pp. {p_start}–{p_end})",
            "author": "Beopjeong (trans. Matty Wegehaupt)",
            "subject": "Pure and Fragrant: The Prose Anthology of Korean Buddhist Master Beopjeong (Jogye Order of Korean Buddhism, 2021/2023)",
        })
        out.save(out_path, garbage=4, deflate=True)
        out.close()

        sz = out_path.stat().st_size
        total_bytes += sz
        pdf_map[str(p_start + FRONT_MATTER)] = f"texts/pf/{fname}"

    # Also split Bibliography (print pp. 313-317, PDF pp. 337-341)
    bib_path = OUT_DIR / "bibliography.pdf"
    bib = fitz.open()
    bib.insert_pdf(doc, from_page=313 + FRONT_MATTER - 1, to_page=317 + FRONT_MATTER - 1)
    bib.set_metadata({
        "title": "Bibliography — Pure and Fragrant (pp. 313–317)",
        "author": "Matty Wegehaupt",
    })
    bib.save(bib_path, garbage=4, deflate=True)
    bib.close()
    total_bytes += bib_path.stat().st_size
    pdf_map[str(313 + FRONT_MATTER)] = "texts/pf/bibliography.pdf"

    MAP_PATH.write_text(json.dumps(pdf_map, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    doc.close()
    print(f"Split {len(ESSAYS)} essays + bibliography -> {OUT_DIR} ({total_bytes / 1024 / 1024:.2f} MB total)")
    print(f"Wrote {MAP_PATH} ({len(pdf_map)} entries)")


if __name__ == "__main__":
    main()
