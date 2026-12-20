"""Cached page-level OCR for 2020 raster stems (p.1-16) and 2007-2011 p.1 header provenance."""
import hashlib
import json
from pathlib import Path

import numpy as np
import pymupdf
from rapidocr_onnxruntime import RapidOCR

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / 'documents'
CACHE_DIR = ROOT / 'cache' / 'ocr'


def sha256_file(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()


def cache_page(ocr, doc, pdf_sha, pno, dpi=150, clip_fraction=1.0):
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    tag = f'{pdf_sha[:12]}_p{pno:03d}_dpi{dpi}' + (f'_top{int(clip_fraction*100)}' if clip_fraction < 1.0 else '')
    cf = CACHE_DIR / f'{tag}.json'
    if cf.exists():
        return json.loads(cf.read_text(encoding='utf-8'))
    page = doc[pno - 1]
    clip = pymupdf.Rect(0, 0, page.rect.width, page.rect.height * clip_fraction) if clip_fraction < 1.0 else None
    pix = page.get_pixmap(dpi=dpi, clip=clip, colorspace=pymupdf.csRGB)
    arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
    res, _ = ocr(arr, use_cls=False)
    boxes = []
    for poly, txt, conf in (res or []):
        xs = [float(pt[0]) for pt in poly]
        ys = [float(pt[1]) for pt in poly]
        boxes.append({'x0': min(xs), 'y0': min(ys), 'xc': sum(xs) / 4.0, 'yc': sum(ys) / 4.0, 'text': txt.strip(), 'conf': float(conf)})
    payload = {'page': pno, 'dpi': dpi, 'boxes': boxes}
    cf.write_text(json.dumps(payload, ensure_ascii=False), encoding='utf-8')
    return payload


def main():
    ocr = RapidOCR(use_angle_cls=False)
    # 1. 2020 stems p.1..16 @ 150 DPI
    p20 = DOC / '2020-paper-cs_2020.pdf'
    s20 = sha256_file(p20)
    with pymupdf.open(p20) as doc:
        for pno in range(1, 17):
            res = cache_page(ocr, doc, s20, pno, dpi=150)
            print(f'2020 p{pno:02d}: {len(res["boxes"])} OCR boxes', flush=True)

    # 2. 2007-2011 page 1 top 25% header provenance check
    for fn in ('2007-paper-CS2007.pdf', '2008-paper-CS2008.pdf', '2009-paper-CS2009.pdf', '2010-paper-CS2010.pdf', '2011-paper-cs_2011.pdf'):
        p = DOC / fn
        sh = sha256_file(p)
        with pymupdf.open(p) as doc:
            res = cache_page(ocr, doc, sh, 1, dpi=150, clip_fraction=0.25)
            sample = ' | '.join(b['text'] for b in res['boxes'][:5])
            print(f'{fn}: {sample[:100]}', flush=True)


if __name__ == '__main__':
    main()
