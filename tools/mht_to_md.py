#!/usr/bin/env python3
"""Convert an MHTML (.mht) web archive to Markdown.

The parser works on the raw MIME bytes so binary attachments (e.g. PNGs) are
preserved exactly.  It picks the main document part (the HTML part containing
an <article> element, or the largest HTML part as fallback), extracts embedded
images referenced from that part, and converts the article HTML to Markdown
with markdownify.

Usage:
    python tools/mht_to_md.py archive.mht -o out.md \
        --assets-dir assets --prefix walkthrough-

Embedded images are written to --assets-dir and linked relatively from the
Markdown file.
"""

import argparse
import base64
import mimetypes
import quopri
import re
from collections import Counter
from pathlib import Path

from bs4 import BeautifulSoup
from markdownify import markdownify


def parse_headers(raw: bytes):
    """Parse a MIME header block into a case-insensitive dict."""
    text = raw.decode("utf-8", "replace")
    headers = {}
    last = None
    for line in text.splitlines():
        if line[:1] in (" ", "\t") and last is not None:
            headers[last] += " " + line.strip()
            continue
        if ":" not in line:
            continue
        name, value = line.split(":", 1)
        last = name.strip().lower()
        headers[last] = value.strip()
    return headers


def decode_body(headers, body: bytes) -> bytes:
    encoding = headers.get("content-transfer-encoding", "binary").lower().strip()
    if encoding == "base64":
        return base64.b64decode(re.sub(rb"\s+", b"", body))
    if encoding == "quoted-printable":
        return quopri.decodestring(body)
    return body


def parse_mht(path: Path):
    """Return a list of MIME parts as dicts with headers and decoded body."""
    raw = path.read_bytes()
    match = re.search(rb"\r?\n\r?\n", raw)
    if not match:
        raise ValueError("not an MHTML file (no header/body separator)")
    top_headers = parse_headers(raw[: match.start()])
    body = raw[match.end():]
    content_type = top_headers.get("content-type", "")
    bmatch = re.search(r'boundary="?([^";\r\n]+)"?', content_type, re.I)
    if not bmatch:
        raise ValueError("top-level Content-Type has no multipart boundary")
    boundary = bmatch.group(1).strip().encode()
    delimiter = b"--" + boundary

    parts = []
    for chunk in body.split(delimiter)[1:]:
        if chunk.startswith(b"--"):
            break
        if chunk.startswith(b"\r\n"):
            chunk = chunk[2:]
        elif chunk.startswith(b"\n"):
            chunk = chunk[1:]
        # The CRLF immediately before the next boundary belongs to the boundary.
        if chunk.endswith(b"\r\n"):
            chunk = chunk[:-2]
        elif chunk.endswith(b"\n"):
            chunk = chunk[:-1]
        sep = re.search(rb"\r?\n\r?\n", chunk)
        if not sep:
            continue
        headers = parse_headers(chunk[: sep.start()])
        payload = decode_body(headers, chunk[sep.end():])
        parts.append({"headers": headers, "body": payload})
    return parts


def decode_text(part) -> str:
    ctype = part["headers"].get("content-type", "text/html")
    charset = "utf-8"
    cm = re.search(r"charset=([\w.-]+)", ctype, re.I)
    if cm:
        charset = cm.group(1).strip("\"'")
    try:
        return part["body"].decode(charset)
    except UnicodeDecodeError:
        return part["body"].decode("utf-8", "replace")


def slugify(text: str) -> str:
    text = text.lower().replace("π", "pi")
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-") or "image"


def find_part(parts, ref: str):
    """Find a part by Content-Location or Content-ID reference."""
    ref = ref.strip()
    cid = ref[4:] if ref.startswith("cid:") else ref
    for part in parts:
        loc = part["headers"].get("content-location", "")
        if loc == ref or loc == cid:
            return part
        pid = part["headers"].get("content-id", "").strip("<>")
        if pid and pid == cid.strip("<>"):
            return part
    return None


def image_ext(content_type: str, fallback: str = "png") -> str:
    content_type = content_type.split(";")[0].strip().lower()
    known = {
        "image/png": "png",
        "image/jpeg": "jpg",
        "image/gif": "gif",
        "image/webp": "webp",
        "image/svg+xml": "svg",
    }
    if content_type in known:
        return known[content_type]
    return mimetypes.guess_extension(content_type or "") or fallback


def choose_document_part(parts):
    """Pick the HTML part that holds the main document."""
    best = None
    best_score = (-1, -1)
    for part in parts:
        if part["headers"].get("content-type", "").split(";")[0].strip().lower() != "text/html":
            continue
        soup = BeautifulSoup(decode_text(part), "lxml")
        article = soup.find("article")
        if article is not None:
            score = (2, len(article.get_text(" ", strip=True)))
            candidate = (part, soup, article)
        else:
            score = (1, len(soup.get_text(" ", strip=True)))
            candidate = (part, soup, None)
        if score > best_score:
            best_score = score
            best = candidate
    if best is None:
        raise ValueError("no text/html part found in MHTML file")
    return best


def convert(mht_path: Path, output_path: Path, assets_dir: Path, prefix: str):
    parts = parse_mht(mht_path)
    part, soup, article = choose_document_part(parts)
    if article is None:
        article = soup.body or soup

    # Drop layout separator images, keep real images.
    for img in list(article.find_all("img")):
        if not img.get("src"):
            img.decompose()

    images = [img for img in article.find_all("img") if img.get("src")]

    # Work out descriptive names from the preceding section heading.
    heading_for_img = []
    for img in images:
        heading = img.find_previous(["h1", "h2", "h3", "h4"])
        heading_for_img.append(slugify(heading.get_text(" ", strip=True)) if heading else "image")
    totals = Counter(heading_for_img)
    seen = Counter()

    assets_dir.mkdir(parents=True, exist_ok=True)
    rel_dir = None
    try:
        rel_dir = assets_dir.resolve().relative_to(output_path.parent.resolve()).as_posix()
    except ValueError:
        rel_dir = assets_dir.as_posix().rstrip("/")

    saved = []
    for img, base in zip(images, heading_for_img):
        src = img["src"]
        seen[base] += 1
        name = base if totals[base] == 1 else f"{base}-{seen[base]}"
        if src.startswith("data:"):
            header, _, data = src.partition(",")
            ctype = header[5:].split(";")[0]
            if ";base64" in header:
                payload = base64.b64decode(data)
            else:
                payload = data.encode()
        else:
            img_part = find_part(parts, src)
            if img_part is None:
                print(f"warning: no MIME part for image reference {src!r}; skipping")
                img.decompose()
                continue
            ctype = img_part["headers"].get("content-type", "image/png")
            payload = img_part["body"]
        filename = f"{prefix}{name}.{image_ext(ctype)}"
        (assets_dir / filename).write_bytes(payload)
        img["src"] = f"{rel_dir}/{filename}" if rel_dir not in ("", ".") else filename
        saved.append(filename)

    markdown = markdownify(str(article), heading_style="ATX", bullets="-")
    markdown = re.sub(r"\n{3,}", "\n\n", markdown).strip() + "\n"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(markdown, encoding="utf-8")
    return saved, len(markdown)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mht", type=Path)
    ap.add_argument("-o", "--output", type=Path, required=True)
    ap.add_argument("--assets-dir", type=Path, default=None,
                    help="where to save embedded images (default: <output dir>/assets)")
    ap.add_argument("--prefix", default="", help="filename prefix for saved images")
    args = ap.parse_args()
    if args.assets_dir is None:
        args.assets_dir = args.output.parent / "assets"
    saved, length = convert(args.mht, args.output, args.assets_dir, args.prefix)
    print(f"wrote {args.output} ({length} chars)")
    for name in saved:
        print(f"  image: {args.assets_dir / name}")


if __name__ == "__main__":
    main()
