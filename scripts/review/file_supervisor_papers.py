#!/usr/bin/env python3
"""Files the review papers of the three current supervisors from supervisorcorpus/ into supervisorcorpus/papers/<ID>/, with provenance, and writes the manifest the extraction pipeline reads.

The author, 8 December 2026, asking why the paper's most-read parts do not read like a published review: "you even have all papers
from all my supervisors. So we can perhaps follow their styles and tones ... So do it, upload what is needed to cloud for reasing or
whatever". The five papers are those in which the review is the contribution and whose first or senior author group includes a
current supervisor (Dr Shailendra Rathore, Dr Laith Al-Jobouri, Dr Sanaz Kavianpour); the PDFs in supervisorcorpus/<supervisor>/
stay untouched, each paper is copied to its own folder as <ID>.pdf with PROVENANCE.json (source, SHA-256, pages), and
supervisorcorpus/MANIFEST-PAPERS.json lists them in the corpus manifest's form. A folder that already holds its PDF is left alone. Then:
    ./scripts/run_extraction.sh --manifest supervisorcorpus/MANIFEST-PAPERS.json
What is taken from these papers is how they are written (how they open, state the gap, present comparisons and close), recorded in
our own words in myliteraturereviewpaper/ppml2026/SUPERVISOR-STYLE-GUIDE.md; never their text.

Usage: python3 scripts/review/file_supervisor_papers.py
"""
import datetime
import hashlib
import json
import pathlib
import shutil

import pymupdf

ROOT = pathlib.Path(__file__).resolve().parents[2]
BASE = ROOT / 'supervisorcorpus'
PAPERS = [
    ('SV-RATHORE-2017', 'Shailendra Rathore', '2017 - Social network security - Issues, challenges, threats, and solutions (Rathore).pdf',
     'S. Rathore, P. K. Sharma, V. Loia, Y.-S. Jeong, J. H. Park, Information Sciences 421, 2017'),
    ('SV-KIM-2018', 'Shailendra Rathore', '2018 - A Survey on Cyber Physical System Security for IoT - Issues, Challenges, Threats, Solutions (Kim).pdf',
     'N. Y. Kim, S. Rathore, J. H. Ryu, J. H. Park, J. H. Park, Journal of Information Processing Systems 14(6), 2018'),
    ('SV-SALIM-2019', 'Shailendra Rathore', '2019 - Distributed denial of service attacks and its defenses in IoT - a survey (Salim).pdf',
     'M. M. Salim, S. Rathore, J. H. Park, The Journal of Supercomputing 76(7), 2020 (online 2019)'),
    ('SV-KAVIANPOUR-2019', 'Sanaz Kavianpour', '2019 - A Systematic Literature Review of Authentication in Internet of Things for Heterogeneous Devices (Kavianpour).pdf',
     'S. Kavianpour, B. Shanmugam, S. Azam, M. Zamani, G. Narayana Samy, F. De Boer, Journal of Computer Networks and Communications, 2019'),
    ('SV-HEENAN-2026', 'Laith Al-Jobouri', '2026 - An Analysis of Malware Threats Facing the IoT - A Taxonomy of IoT Malware (Heenan).pdf',
     'Heenan et al. with L. Al-Jobouri, CROSS-SEC 2026 (IARIA)'),
    # added 8 December 2026 for writing style (the author: "refer to one transation paper of dr shailendra"): his first-author
    # IEEE Transactions paper, from /Volumes/Stuff/Abertay/SuperPapers (not a review; read for the manner of a Transactions paper)
    ('SV-RATHORE-TII-2021', '/Volumes/Stuff/Abertay/SuperPapers/Shailendra Rathore/papers/2021 - A Blockchain-Based Deep Learning Approach for Cyber Security in Next Generation Industrial Cyber-Phy (Rathore)',
     '2021 - A Blockchain-Based Deep Learning Approach for Cyber Security in Next Generation Industrial Cyber-Phy (Rathore).pdf',
     'S. Rathore, J. H. Park, IEEE Transactions on Industrial Informatics 17(8), 5522-5532, 2021, doi:10.1109/TII.2020.3040968'),
]


def main():
    entries = []
    for pid, who, name, cite in PAPERS:
        src = (pathlib.Path(who) if who.startswith('/') else BASE / who) / name
        folder = BASE / 'papers' / pid
        folder.mkdir(parents=True, exist_ok=True)
        pdf = folder / f'{pid}.pdf'
        if not pdf.exists():
            shutil.copy2(src, pdf)
        digest = hashlib.sha256(pdf.read_bytes()).hexdigest()
        with pymupdf.open(pdf) as doc:
            pages = doc.page_count
        (folder / 'PROVENANCE.json').write_text(json.dumps(
            {'id': pid, 'supervisor': who, 'cite': cite, 'source': str(src.relative_to(ROOT)) if src.is_relative_to(ROOT) else str(src), 'sha256': digest, 'pages': pages,
             'date': datetime.date.today().isoformat()}, indent=1, ensure_ascii=False))
        entries.append({'id': pid, 'corpus': 'supervisorcorpus', 'group': 'Shailendra Rathore' if who.startswith('/') else who, 'folder': f'../supervisorcorpus/papers/{pid}',
                        'pdf': f'{pid}.pdf', 'pages': pages, 'sha256': digest})
        print(f'{pid}: {pages} pages')
    (BASE / 'MANIFEST-PAPERS.json').write_text(json.dumps(
        {'root': 'corpus', 'count': len(entries),
         'about': 'Review papers of the three current supervisors, read for how they are written; folders relative to corpus/ for the extraction pipeline.',
         'papers': entries}, indent=1, ensure_ascii=False))
    print(f'supervisorcorpus/MANIFEST-PAPERS.json: {len(entries)} papers, {sum(e["pages"] for e in entries)} pages')


if __name__ == '__main__':
    main()
