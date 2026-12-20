"""Parallel cached RapidOCR runner for remaining scanned/raster official PDFs."""
import argparse
import hashlib
import json
import os
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

os.environ.setdefault('OMP_NUM_THREADS', '2')
os.environ.setdefault('OPENBLAS_NUM_THREADS', '2')

import numpy as np
import pymupdf
from rapidocr_onnxruntime import RapidOCR

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / 'documents'
OCR_CACHE = ROOT / 'cache' / 'ocr'

_WORKER_OCR = None


def _get_ocr():
    global _WORKER_OCR
    if _WORKER_OCR is None:
        _WORKER_OCR = RapidOCR(use_angle_cls=False)
    return _WORKER_OCR


def sha256_file(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()


def _ocr_one_page(task):
    pdf_path_str, sha12, pno, dpi = task
    OCR_CACHE.mkdir(parents=True, exist_ok=True)
    cache_path = OCR_CACHE / f'{sha12}_p{pno:03d}_dpi{dpi}.json'
    if cache_path.exists():
        return (pdf_path_str, pno, True, len(json.loads(cache_path.read_text(encoding='utf-8')).get('boxes', [])))

    ocr = _get_ocr()
    with pymupdf.open(pdf_path_str) as doc:
        page = doc[pno - 1]
        pix = page.get_pixmap(dpi=dpi)
        arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
        if pix.n == 4:
            arr = arr[:, :, :3]
        elif pix.n == 1:
            arr = np.repeat(arr, 3, axis=2)
        res, _ = ocr(arr)

    boxes = []
    for item in (res or []):
        poly, text, conf = item
        xs = [p[0] for p in poly]
        ys = [p[1] for p in poly]
        boxes.append({
            'x0': float(min(xs)),
            'y0': float(min(ys)),
            'x1': float(max(xs)),
            'y1': float(max(ys)),
            'xc': float(sum(xs) / 4.0),
            'yc': float(sum(ys) / 4.0),
            'text': str(text),
            'conf': float(conf),
        })
    payload = {'page': pno, 'dpi': dpi, 'width': pix.width, 'height': pix.height, 'boxes': boxes}
    cache_path.write_text(json.dumps(payload, ensure_ascii=False), encoding='utf-8')
    return (pdf_path_str, pno, False, len(boxes))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--files', nargs='+', required=True)
    parser.add_argument('--dpi', type=int, default=140)
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()

    tasks = []
    for fn in args.files:
        p = DOC / fn
        sh = sha256_file(p)[:12]
        with pymupdf.open(p) as doc:
            for pno in range(1, len(doc) + 1):
                cache_path = OCR_CACHE / f'{sh}_p{pno:03d}_dpi{args.dpi}.json'
                if not cache_path.exists():
                    tasks.append((str(p), sh, pno, args.dpi))

    print(f'Total uncached pages to OCR: {len(tasks)} (workers={args.workers}, dpi={args.dpi})', flush=True)
    if not tasks:
        return

    done = 0
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futs = [pool.submit(_ocr_one_page, t) for t in tasks]
        for fut in as_completed(futs):
            pdf_s, pno, cached, nboxes = fut.result()
            done += 1
            if done % 20 == 0 or done == len(tasks):
                print(f'Progress: {done}/{len(tasks)} ({Path(pdf_s).name} p{pno}: {nboxes} boxes)', flush=True)


if __name__ == '__main__':
    main()
