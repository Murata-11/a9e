"""Import the checked-in Greengrass PDF as searchable, page-addressable Markdown.

Requires Poppler pdftotext and PyMuPDF. The generated documents require neither.
"""

from collections import defaultdict
from hashlib import sha256
from io import BytesIO, StringIO
from pathlib import Path
import re
import subprocess
from urllib.parse import quote

import fitz
from PIL import Image
from greengrass_pdf_figures import FIGURE_TEXT


ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / "greengrass-v2-developer-guide.pdf"
DOCS = ROOT / "docs/aws/greengrass-v2"
SOURCE = DOCS / "source"
OFFSET = 24
SLICES = (
    (1, 127), (128, 223), (224, 278), (279, 339), (340, 483), (484, 623),
    (624, 696), (697, 939), (940, 1170), (1171, 1374), (1375, 1537),
    (1538, 1626), (1627, 1661), (1662, 1815), (1816, 1921), (1922, 2013),
    (2014, 2128), (2129, 2320), (2321, 2499), (2500, 2645),
)


def build_ranges():
    ranges = [(106, 1, OFFSET)]
    for issue, (first, last) in enumerate(SLICES, 106):
        for start in range(first, last + 1, 45):
            ranges.append((issue, start + OFFSET, min(start + 44, last) + OFFSET))
    return ranges


def chunk_name(first, last):
    return f"pdf-{first:04d}-{last:04d}.md"


def page_reference(number):
    if number > OFFSET:
        return f"本文 p. {number - OFFSET}（PDF p. {number}）"
    return f"前付け（PDF p. {number}）"


def quote_label(label):
    return label.replace("\\", "\\\\").replace("[", "\\[").replace("]", "\\]").replace("|", "\\|")


def markdown_link(label, target):
    return f"[{quote_label(label)}](<{target}>)"


def source_link(page, anchor=""):
    return f"{PAGE_CHUNK[page]}#{anchor or f'pdf-{page}'}"


def save_image(block, directory):
    data, mask = block["image"], block.get("mask") or b""
    key = sha256(data + mask).hexdigest()[:12]
    filename = f"figure-{key}.png"
    target = directory / filename
    if not target.exists():
        original = Image.open(BytesIO(data)).convert("RGBA")
        if mask:
            original.putalpha(Image.open(BytesIO(mask)).convert("L"))
        if original.width > 100:
            background = Image.new("RGBA", original.size, "white")
            background.alpha_composite(original)
            original = background.convert("RGB")
        original.save(target, optimize=True)
    return key, f"figures/{filename}"


def annotations(page, targets):
    rows = []
    textpage = page.get_textpage()
    for link in page.get_links():
        label = " ".join(page.get_textbox(link["from"], textpage=textpage).split()) or "原典のリンク"
        if link["kind"] == fitz.LINK_GOTO and 0 <= link["page"] < len(PAGE_CHUNK):
            number = link["page"] + 1
            coordinate = link.get("to")
            anchor = targets.get((number, round(coordinate.y, 1))) if coordinate else None
            rows.append(markdown_link(label, source_link(number, anchor)))
        elif link["kind"] == fitz.LINK_URI:
            rows.append(markdown_link(label, quote(link["uri"], safe=":/?#[]@!$&'()*+,;=%")))
        else:
            rows.append(f"{quote_label(label)}（原典のリンク先 {link.get('file', '')}）")
    return rows


def write_page(out, page, text, entries, targets, figure_dir):
    number = page.number + 1
    out.write(f"## PDF {number}\n\n{page_reference(number)}\n\n")
    for anchor, _, title in entries:
        out.write(f'<a name="{anchor}"></a>\n')
        out.write(f"- {quote_label(title)}\n")
    if entries:
        out.write("\n")

    digest = sha256(text.encode("utf-8")).hexdigest()
    longest_run = max((len(run) for run in re.findall(r"\x60+", text)), default=0)
    delimiter = chr(96) * max(3, longest_run + 1)
    out.write(f"<!-- pdf-text-sha256: {digest} -->\n")
    out.write(f"{delimiter}text\n{text}\n{delimiter}\n\n")

    images = [
        block for block in page.get_text("dict", flags=fitz.TEXT_PRESERVE_IMAGES)["blocks"]
        if block["type"] == 1
    ]
    for index, block in enumerate(images, 1):
        key, path = save_image(block, figure_dir)
        out.write(f"![原典の画像 {number}-{index}](<{path}>)\n\n")
        if key in FIGURE_TEXT:
            out.write(f"{FIGURE_TEXT[key]}\n\n出典 {page_reference(number)}、原典の画像 {index}。\n\n")

    links = annotations(page, targets)
    if links:
        out.write("<details>\n<summary>原典のリンク</summary>\n\n")
        out.write("\n".join(f"- {link}" for link in links))
        out.write("\n\n</details>\n\n")


def write_index(outline):
    index = DOCS / "guide-index.md"
    with index.open("w", encoding="utf-8", newline="\n") as out:
        out.write("# AWS IoT Greengrass V2 デベロッパーガイド 原典索引\n\n")
        out.write("[本文の収録形式](source/README.md) ｜ [原典PDF](../../../greengrass-v2-developer-guide.pdf)\n\n")
        for number, (issue, first, last) in enumerate(RANGES):
            if number == 0 or RANGES[number - 1][0] != issue:
                out.write(f"\n## #{issue} の収録範囲\n\n")
            label = f"{page_reference(first)}–{page_reference(last)}"
            out.write(f"- {markdown_link(label, f'source/{chunk_name(first, last)}#pdf-{first}')}\n")
        out.write("\n## 原典PDFのしおり\n\n")
        for anchor, level, title, page in outline:
            depth = "  " * (level - 1)
            label = f"{title}（{page_reference(page)}）"
            out.write(f"{depth}- {markdown_link(label, f'source/{source_link(page, anchor)}')}\n")


RANGES = build_ranges()
PAGE_CHUNK = {
    page: chunk_name(first, last)
    for _, first, last in RANGES
    for page in range(first, last + 1)
}


def main():
    pdf = fitz.open(PDF)
    if len(pdf) != len(PAGE_CHUNK):
        raise ValueError("The checked-in PDF differs from the page ranges of issues #106–#125")

    # Each page retains the original text extraction in reading order and fixed-width layout.
    extracted = subprocess.check_output(["pdftotext", "-layout", str(PDF), "-"], encoding="utf-8")
    pieces = extracted.split("\f")
    if pieces[-1] == "":
        pieces.pop()
    if len(pieces) != len(pdf):
        raise ValueError("Poppler returned a different page count")
    normalized = ["\n".join(line.rstrip() for line in piece.splitlines()).strip("\n") for piece in pieces]

    outline = []
    entries = defaultdict(list)
    targets = {}
    for index, (level, title, page, metadata) in enumerate(pdf.get_toc(simple=False), 1):
        if not title.strip() or page not in PAGE_CHUNK:
            continue
        anchor = f"section-{index:04d}"
        outline.append((anchor, level, title.strip(), page))
        entries[page].append((anchor, level, title.strip()))
        coordinate = metadata.get("to")
        if coordinate:
            targets.setdefault((page, round(coordinate.y, 1)), anchor)

    SOURCE.mkdir(exist_ok=True)
    figures = SOURCE / "figures"
    figures.mkdir(exist_ok=True)
    for issue, first, last in RANGES:
        out = StringIO()
        out.write(f"# Greengrass V2 デベロッパーガイド PDF pp. {first}–{last}\n\n")
        navigation = [
            "[原典索引](../guide-index.md)",
            f"[原典PDF](../../../../greengrass-v2-developer-guide.pdf#page={first})",
            f"対象 Issue #{issue}",
        ]
        if first > 1:
            navigation.append(markdown_link("前のPDFページ", source_link(first - 1)))
        if last < len(pdf):
            navigation.append(markdown_link("次のPDFページ", source_link(last + 1)))
        out.write(" ｜ ".join(navigation) + "\n\n")
        for number in range(first, last + 1):
            write_page(out, pdf[number - 1], normalized[number - 1], entries[number], targets, figures)
        (SOURCE / chunk_name(first, last)).write_text(
            out.getvalue().rstrip("\n") + "\n", encoding="utf-8", newline="\n"
        )

    write_index(outline)
    print(f"{len(pdf)} PDF pages, {len(RANGES)} Markdown files, {len(outline)} bookmark entries")


if __name__ == "__main__":
    main()
