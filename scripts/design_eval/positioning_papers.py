#!/usr/bin/env python3
"""Files the papers of the PhD's positioning read that the review does not hold (ELSA, ByITFL, and FLTrust from the old corpus) into design-evaluation/positioning/papers/, with provenance, and writes the manifest for the extraction pipeline.

The positioning read (the author, 30 November 2026: "yes make N004 the anchor and start the positioning read. read it - upload it to
cloud - whatever it takes. get it done") compares the anchor design, Kalapaaking et al. 2024 (N004), with the closest work inside and
outside the review. Open-access versions are downloaded (ELSA from the IACR ePrint or, where ePrint refuses an automated download, the accepted version in the
NSF Public Access Repository; ByITFL as published at IEEE ITW 2024, from the author's download, with the arXiv version kept beside it); FLTrust is copied from corpus/oldcorpus. Each paper gets its own folder, a PROVENANCE.json (source URL,
date, SHA-256, pages, whether the expected title is on the first page) and an entry in design-evaluation/positioning/MANIFEST-PAPERS.json.
A folder that already holds its PDF is left alone. Then:
    ./scripts/run_extraction.sh --manifest design-evaluation/positioning/MANIFEST-PAPERS.json

Usage: python3 scripts/design_eval/positioning_papers.py
"""
import datetime
import hashlib
import json
import pathlib
import re
import shutil
import urllib.request

import pymupdf

ROOT = pathlib.Path(__file__).resolve().parents[2]
BASE = ROOT / 'design-evaluation' / 'positioning'
PAPERS = [
    {'id': 'P-ELSA', 'title': 'ELSA: Secure Aggregation for Federated Learning with Malicious Actors',
     'key': 'secure aggregation for federated learning with malicious actors',
     'cite': 'M. Rathee, C. Shen, S. Wagh, R. A. Popa, IEEE S&P 2023 (accepted version, NSF Public Access Repository); full version IACR ePrint 2022/1695',
     'urls': ['https://eprint.iacr.org/2022/1695.pdf', 'https://par.nsf.gov/servlets/purl/10523941']},
    {'id': 'P-BYITFL', 'title': 'Byzantine-Resilient Secure Aggregation for Federated Learning Without Privacy Compromises (ByITFL)',
     'key': 'byzantine-resilient secure aggregation for federated learning',
     'cite': 'Y. Xia, C. Hofmeister, M. Egger, R. Bitar, Proc. IEEE Information Theory Workshop (ITW) 2024, pp. 223-228, doi:10.1109/ITW61385.2024.10807034 (published version, downloaded by the author)',
     'copy_from': '/Volumes/Stuff/Downloads/Byzantine-Resilient_Secure_Aggregation_for_Federated_Learning_Without_Privacy_Compromises.pdf'},
    {'id': 'P-BYITFL-ARXIV', 'title': 'Byzantine-Resilient Secure Aggregation for Federated Learning Without Privacy Compromises (ByITFL), arXiv version',
     'key': 'byzantine-resilient secure aggregation for federated learning',
     'cite': 'Y. Xia, C. Hofmeister, M. Egger, R. Bitar, 2024; arXiv 2405.08698',
     'urls': ['https://arxiv.org/pdf/2405.08698', 'https://mediatum.ub.tum.de/doc/1743807/1743807.pdf']},
    {'id': 'P-FLTRUST', 'title': 'FLTrust: Byzantine-robust Federated Learning via Trust Bootstrapping',
     'key': 'fltrust',
     'cite': 'X. Cao, M. Fang, J. Liu, N. Z. Gong, NDSS 2021',
     'copy_from': 'corpus/oldcorpus/5may2026/[29] Cao_2021_FLTrust_Byzantine_Robust_FL_Trust_Bootstrapping/'
                  '[29] Cao_2021_FLTrust_Byzantine_Robust_FL_Trust_Bootstrapping.pdf'},
]
UA = {'User-Agent': 'Mozilla/5.0 (research paper retrieval)'}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def norm(text):
    return re.sub(r'\s+', ' ', text or '').lower()


def fetch(url, out):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = resp.read()
    if not data.startswith(b'%PDF'):
        raise ValueError(f'not a PDF ({len(data)} bytes)')
    out.write_bytes(data)


def main():
    BASE.mkdir(parents=True, exist_ok=True)
    entries = []
    for p in PAPERS:
        folder = BASE / 'papers' / p['id']
        folder.mkdir(parents=True, exist_ok=True)
        pdf = folder / f"{p['id']}.pdf"
        prov_path = folder / 'PROVENANCE.json'
        if not pdf.exists():
            prov = {'id': p['id'], 'title': p['title'], 'cite': p['cite'], 'date': datetime.date.today().isoformat()}
            if 'copy_from' in p:
                shutil.copy2(ROOT / p['copy_from'], pdf)
                prov['source'] = p['copy_from']
            else:
                errors = []
                for url in p['urls']:
                    try:
                        fetch(url, pdf)
                        prov['source'] = url
                        break
                    except Exception as exc:                      # the next source is tried
                        errors.append(f'{url}: {exc}')
                if not pdf.exists():
                    print(f"{p['id']}: NOT FILED; {errors}")
                    continue
                prov['failed_sources'] = errors
            doc = pymupdf.open(pdf)
            prov.update({'pages': doc.page_count, 'pdf_sha256': sha(pdf),
                         'title_on_first_page': p['key'] in norm(doc[0].get_text())})
            prov_path.write_text(json.dumps(prov, indent=1, ensure_ascii=False), encoding='utf-8')
        prov = json.loads(prov_path.read_text(encoding='utf-8'))
        print(f"{p['id']}: {prov['pages']} pages, from {prov['source']}, title on first page: {prov['title_on_first_page']}")
        entries.append({'id': p['id'], 'corpus': 'design-evaluation', 'group': 'positioning',
                        'folder': '../' + str(folder.relative_to(ROOT)), 'pdf': pdf.name,
                        'pages': prov['pages'], 'sha256': prov['pdf_sha256']})
    manifest = {'root': 'corpus', 'count': len(entries),
                'about': 'Papers of the positioning read that the review does not hold; folders relative to corpus/ for the extraction pipeline.',
                'papers': entries}
    (BASE / 'MANIFEST-PAPERS.json').write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding='utf-8')
    print(f'{len(entries)} papers filed; manifest design-evaluation/positioning/MANIFEST-PAPERS.json')


if __name__ == '__main__':
    main()
