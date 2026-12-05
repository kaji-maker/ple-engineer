# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Multimodal image normalization and PDF visual/text inspection helpers."""

from __future__ import annotations

import base64
import io
import json
import shlex
from typing import Any

import pymupdf
from PIL import Image

# Engineering drawing sheets can be high-resolution; disable Pillow's low default
# decompression limit while bounding rendered dimensions explicitly.
Image.MAX_IMAGE_PIXELS = 200_000_000

DEFAULT_MAX_DIM = 1600
DEFAULT_MAX_BYTES = 4_500_000
DEFAULT_MAX_PDF_PAGES = 4
MIN_DPI = 72
MAX_DPI = 400


def detect_image_mime(data: bytes) -> str | None:
  """Detects supported raster image MIME types from magic bytes."""
  if data.startswith(b"\x89PNG\r\n\x1a\n"):
    return "image/png"
  if data.startswith(b"\xff\xd8\xff"):
    return "image/jpeg"
  if data.startswith((b"GIF87a", b"GIF89a")):
    return "image/gif"
  if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
    return "image/webp"
  return None


def normalize_crop(crop: Any) -> tuple[float, float, float, float] | None:
  """Validates a normalized `[x0, y0, x1, y1]` crop box in `[0.0, 1.0]`."""
  if crop is None:
    return None
  if not isinstance(crop, (list, tuple)) or len(crop) != 4:
    raise ValueError("crop must be a 4-element list [x0, y0, x1, y1] in [0, 1]")
  x0, y0, x1, y1 = (float(v) for v in crop)
  if not (0.0 <= x0 < x1 <= 1.0 and 0.0 <= y0 < y1 <= 1.0):
    raise ValueError(
        "crop coordinates must satisfy 0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1"
    )
  return (x0, y0, x1, y1)


def prepare_image_bytes(
    data: bytes,
    max_dim: int = DEFAULT_MAX_DIM,
    max_bytes: int = DEFAULT_MAX_BYTES,
    crop: Any = None,
) -> tuple[str, str, str]:
  """Crops/resizes an image if needed and returns `(b64, mime_type, info)`.

  Keeps PNG encoding when compact (preserving crisp CAD/drawing lines) and falls
  back to downscaling or JPEG compression if the encoded image exceeds
  `max_bytes`.
  """
  crop_box = normalize_crop(crop)
  max_dim = max(256, min(int(max_dim), 4096))
  with Image.open(io.BytesIO(data)) as img:
    orig_w, orig_h = img.size
    orig_fmt = (img.format or "PNG").upper()
    if crop_box is not None:
      x0, y0, x1, y1 = crop_box
      px_box = (
          int(round(x0 * orig_w)),
          int(round(y0 * orig_h)),
          max(int(round(x0 * orig_w)) + 1, int(round(x1 * orig_w))),
          max(int(round(y0 * orig_h)) + 1, int(round(y1 * orig_h))),
      )
      work = img.crop(px_box)
    else:
      work = img.copy()

  w, h = work.size
  if max(w, h) > max_dim:
    scale = max_dim / float(max(w, h))
    work = work.resize(
        (max(1, int(round(w * scale))), max(1, int(round(h * scale)))),
        Image.Resampling.LANCZOS,
    )

  # Preserve crisp PNG for engineering graphics unless JPEG was smaller or
  # PNG stays above max_bytes.
  target_mime = "image/jpeg" if orig_fmt == "JPEG" else "image/png"
  encoded = _encode_image(work, target_mime)
  if len(encoded) > max_bytes and target_mime != "image/jpeg":
    encoded = _encode_image(work, "image/jpeg", quality=90)
    target_mime = "image/jpeg"

  scale_step = 0
  while len(encoded) > max_bytes and scale_step < 4:
    scale_step += 1
    nw = max(256, int(work.width * 0.75))
    nh = max(256, int(work.height * 0.75))
    work = work.resize((nw, nh), Image.Resampling.LANCZOS)
    encoded = _encode_image(work, "image/jpeg", quality=82)
    target_mime = "image/jpeg"

  if len(encoded) > max_bytes:
    raise ValueError(
        f"Image remains {len(encoded)} bytes (> {max_bytes}) after resizing"
    )

  crop_note = f", crop={crop_box}" if crop_box else ""
  info = (
      f"original={orig_w}x{orig_h} ({orig_fmt}), delivered={work.width}x{work.height} "
      f"({target_mime}, {len(encoded)} bytes{crop_note})"
  )
  return base64.b64encode(encoded).decode("ascii"), target_mime, info


def _encode_image(
    img: Image.Image, mime_type: str, quality: int = 88
) -> bytes:
  """Encodes a Pillow `Image` to PNG, JPEG, GIF, or WEBP bytes."""
  buf = io.BytesIO()
  if mime_type == "image/jpeg":
    if img.mode in ("RGBA", "LA", "P"):
      bg = Image.new("RGB", img.size, (255, 255, 255))
      rgba = img.convert("RGBA")
      bg.paste(rgba, mask=rgba.split()[-1])
      bg.save(buf, format="JPEG", quality=quality, optimize=True)
    else:
      img.convert("RGB").save(buf, format="JPEG", quality=quality, optimize=True)
  else:
    img.save(buf, format="PNG", optimize=True)
  return buf.getvalue()


def parse_page_spec(
    spec: str | int | None, num_pages: int, max_pages: int = DEFAULT_MAX_PDF_PAGES
) -> list[int]:
  """Parses a 1-based page specification like `'1'`, `'1-3'`, or `'1,4,6'`."""
  if num_pages <= 0:
    raise ValueError("PDF has 0 pages")
  if spec is None or str(spec).strip() == "":
    raw = "1"
  else:
    raw = str(spec).strip()
  pages: list[int] = []
  seen: set[int] = set()
  for part in raw.split(","):
    token = part.strip()
    if not token:
      continue
    if "-" in token:
      pieces = token.split("-", 1)
      start, end = int(pieces[0]), int(pieces[1])
      if start > end:
        raise ValueError(f"invalid page range {token!r}")
      seq = range(start, end + 1)
    else:
      seq = (int(token),)
    for p in seq:
      if p < 1 or p > num_pages:
        raise ValueError(
            f"page {p} out of range (PDF has {num_pages} page(s))"
        )
      if p not in seen:
        seen.add(p)
        pages.append(p)
      if len(pages) > max_pages:
        raise ValueError(
            f"requested more than {max_pages} pages in one inspect_pdf call; "
            "inspect in batches (e.g. '1-4', then '5-8')"
        )
  if not pages:
    raise ValueError(f"no valid pages in spec {spec!r}")
  return pages


def inspect_pdf_bytes(
    data: bytes,
    pages: str | int | None = "1",
    dpi: int = 150,
    crop: Any = None,
    extract_text: bool = True,
    max_pages: int = DEFAULT_MAX_PDF_PAGES,
) -> tuple[str, list[dict[str, str]]]:
  """Renders requested PDF pages/crops as PNG blocks and extracts text."""
  crop_box = normalize_crop(crop)
  dpi_val = max(MIN_DPI, min(int(dpi), MAX_DPI))
  scale = dpi_val / 72.0
  doc = pymupdf.open(stream=data, filetype="pdf")
  try:
    total = doc.page_count
    selected = parse_page_spec(pages, total, max_pages=max_pages)
    header = [f"PDF pages={total}, rendered={selected}, dpi={dpi_val}"]
    images: list[dict[str, str]] = []
    text_chunks: list[str] = []
    for pno in selected:
      page = doc.load_page(pno - 1)
      rect = page.rect
      clip = None
      if crop_box is not None:
        cx0, cy0, cx1, cy1 = crop_box
        clip = pymupdf.Rect(
            rect.x0 + cx0 * rect.width,
            rect.y0 + cy0 * rect.height,
            rect.x0 + cx1 * rect.width,
            rect.y0 + cy1 * rect.height,
        )
      pix = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), clip=clip, alpha=False)
      png_bytes = pix.tobytes("png")
      b64, mime, info = prepare_image_bytes(
          png_bytes, max_dim=2048 if crop_box else 1600
      )
      images.append(
          {"base64": b64, "mime_type": mime, "label": f"page {pno}"}
      )
      header.append(
          f"- page {pno}: {rect.width:.0f}x{rect.height:.0f} pt -> {info}"
      )
      if extract_text:
        page_text = (page.get_text("text", clip=clip) or "").strip()
        if page_text:
          text_chunks.append(
              f"--- Page {pno} text ---\n{page_text[:6000]}"
          )
        else:
          text_chunks.append(f"--- Page {pno} text ---\n(no embedded text; inspect image)")
    summary = "\n".join(header)
    if text_chunks:
      summary += "\n\n" + "\n\n".join(text_chunks)
    return summary, images
  finally:
    doc.close()


def build_large_pdf_render_command(
    pdf_path: str,
    out_prefix: str,
    pages: str | int | None = "1",
    dpi: int = 150,
    crop: Any = None,
    extract_text: bool = True,
) -> str:
  """Builds a self-contained task-container Python script to render a >10 MB PDF."""
  crop_box = normalize_crop(crop)
  dpi_val = max(MIN_DPI, min(int(dpi), MAX_DPI))
  payload = json.dumps({
      "pdf_path": pdf_path,
      "out_prefix": out_prefix,
      "pages": str(pages or "1"),
      "dpi": dpi_val,
      "crop": list(crop_box) if crop_box else None,
      "extract_text": bool(extract_text),
  })
  script = f"""
import json, os, shutil, subprocess
cfg = json.loads({payload!r})
os.makedirs(os.path.dirname(cfg["out_prefix"]), exist_ok=True)
spec = cfg["pages"]
dpi = cfg["dpi"]
crop = cfg["crop"]
def parse_pages(total):
    out = []
    for part in spec.split(","):
        t = part.strip()
        if not t: continue
        if "-" in t:
            a, b = map(int, t.split("-", 1))
            seq = range(a, b + 1)
        else:
            seq = (int(t),)
        for p in seq:
            if 1 <= p <= total and p not in out:
                out.append(p)
            if len(out) >= 4:
                return out
    return out

rendered = []
texts = []
total = None
cropped = False
try:
    import fitz
    doc = fitz.open(cfg["pdf_path"])
    total = doc.page_count
    sel = parse_pages(total)
    cropped = bool(crop)
    for p in sel:
        page = doc.load_page(p - 1)
        r = page.rect
        clip = None
        if crop:
            clip = fitz.Rect(r.x0 + crop[0]*r.width, r.y0 + crop[1]*r.height, r.x0 + crop[2]*r.width, r.y0 + crop[3]*r.height)
        pix = page.get_pixmap(matrix=fitz.Matrix(dpi/72.0, dpi/72.0), clip=clip, alpha=False)
        out_png = f"{{cfg['out_prefix']}}_p{{p}}.png"
        pix.save(out_png)
        rendered.append((p, out_png))
        if cfg["extract_text"]:
            texts.append(f"--- Page {{p}} text ---\\n" + ((page.get_text("text", clip=clip) or "").strip()[:4000] or "(no embedded text)"))
    doc.close()
except ImportError:
    if shutil.which("pdftoppm"):
        for p in parse_pages(999):
            base = f"{{cfg['out_prefix']}}_p{{p}}"
            subprocess.run(["pdftoppm", "-png", "-r", str(dpi), "-f", str(p), "-l", str(p), "-singlefile", cfg["pdf_path"], base], check=False)
            if os.path.exists(base + ".png"):
                rendered.append((p, base + ".png"))
print(json.dumps({{"total": total, "cropped": cropped, "rendered": rendered, "text": "\\n\\n".join(texts)}}))
"""
  return f"python3 -c {shlex.quote(script)}"
