"""Applies the Ley de Reforma Constitucional of 18 July 2025 to the Constitution in the cuba-law repository
(append-only: one new commit on main).

    python -X utf8 append.py --repo DIR [--src DIR] [--offline] [--dry-run]

The National Assembly of People's Power approved on 18 July 2025 a constitutional reform law that removes the second
paragraph of Article 127 (the requirement to be at most sixty years old to be elected President for a first term).
Its first final provision puts it in force on approval, 2025-07-18. It was published in the Gaceta Oficial
No. 56 Extraordinaria of 16 September 2025 (GOC-2025-418-EX56, pages 284-285).

The script fetches that Gaceta issue (or reads it from --src, default: a src/ folder beside the repository) and
checks its sha256; when pdftotext is installed it also checks that the issue carries the article's new wording
word for word. It then rewrites constitucion/art-127.md as the reform states it, updates the folder's README.md and
commits with the In-force trailer.

The official site refuses automated requests from some networks; the same PDF is then read from a copy of the
Gaceta file (MIRROR below), identified by its sha256.

The commit is dated noon America/Havana on the in-force day; the committer is Lexifina, dated now.
"""
import argparse
import datetime as dt
import hashlib
import os
import re
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

OFFICIAL = 'https://www.gacetaoficial.gob.cu/sites/default/files/goc-2025-ex56_0.pdf'
MIRROR = 'https://www.cibercuba.com/s/gacetaoficial/pdf/goc-2025-ex56_0.pdf'
SHA = 'c0d561730ee96e55646b4ab601fa87bbb3e4c0f0a2c89d5093f84d5e2c748052'
DAY = '2025-07-18'
AUTHOR = ('Ley de Reforma Constitucional 2025', 'ley-de-reforma-constitucional-2025@cuba-law.invalid')
NEW = ('Para ser Presidente de la República se requiere haber cumplido treinta y cinco años de edad, hallarse en pleno '
       'goce de los derechos civiles y políticos, ser ciudadano cubano por nacimiento y no tener otra ciudadanía.')
REMOVED = 'Se exige además tener hasta sesenta años de edad para ser elegido en este cargo en un primer período.'


def fetch(path: Path, offline: bool) -> bytes:
    if not path.exists() and not offline:
        path.parent.mkdir(parents=True, exist_ok=True)
        for url in (OFFICIAL, MIRROR):
            try:
                data = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}),
                                              timeout=120).read()
            except OSError:
                continue
            if hashlib.sha256(data).hexdigest() == SHA:
                path.write_bytes(data)
                break
    if not path.exists():
        sys.exit(f'missing {path}')
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == SHA, 'not the Gaceta issue expected'
    return data


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', required=True, type=Path)
    ap.add_argument('--src', type=Path)
    ap.add_argument('--offline', action='store_true')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    repo = a.repo.resolve()
    src = (a.src or repo.parent / 'src').resolve()
    pdf = src / 'goc-2025-ex56_0.pdf'
    fetch(pdf, a.offline)
    if shutil.which('pdftotext'):
        t = subprocess.run(['pdftotext', '-enc', 'UTF-8', str(pdf), '-'], capture_output=True).stdout.decode('utf-8')
        t = re.sub(r'\s+', ' ', t)
        assert '“Artículo 127: ' + NEW[:-1] + '”' in t, 'new wording not found in the Gaceta'
        assert 'entra en vigor a partir de su aprobación' in t and '18 días del mes de julio de 2025' in t

    rel = repo / 'constitucion/art-127.md'
    old = [x.rstrip('\r') for x in rel.read_text(encoding='utf-8').rstrip('\r\n').split('\n')]
    assert old == ['# Artículo 127', NEW, REMOVED], old
    rel.write_text('# Artículo 127\n' + NEW + '\n', encoding='utf-8', newline='\n')

    rp = repo / 'constitucion/README.md'
    readme = rp.read_text(encoding='utf-8').replace('\r\n', '\n')
    readme, k = re.subn(r'(\d+) versions, from 2019-04-10 \(latest in force: [\d-]+\)',
                        lambda m: f'{int(m.group(1)) + 1} versions, from 2019-04-10 (latest in force: {DAY})', readme, count=1)
    row = '| Artículo 127 | [art-127.md](art-127.md) | 0 |  |'
    assert k == 1 and row in readme
    readme = readme.replace(row, f'| Artículo 127 | [art-127.md](art-127.md) | 1 | {DAY} |')
    readme = readme.rstrip('\n') + (f'\n\nArtículo 127 as reformed by the Ley de Reforma Constitucional of 18 July 2025 (in force on approval): '
                                    f'official text from the Gaceta Oficial No. 56 Extraordinaria of 16 September 2025 '
                                    f'(GOC-2025-418-EX56, <{OFFICIAL}>, sha256 {SHA}).\n')
    rp.write_text(readme, encoding='utf-8', newline='\n')

    msg = f'''Constitución: Artículo 127 (Ley de Reforma Constitucional, GOC-2025-418-EX56)

Ley de Reforma Constitucional, approved by the Asamblea Nacional del Poder Popular on 18 July 2025:
the second paragraph of Artículo 127 (at most sixty years of age to be elected President for a first
term) is removed. In force from 2025-07-18, the day its first final provision sets ("entra en vigor a
partir de su aprobación"). Published in the Gaceta Oficial No. 56 Extraordinaria of 16 September 2025,
pages 284-285.

Text: official text from the Gaceta Oficial PDF (sha256 {SHA}); the official site
refused the request, so the identical file was read from a copy at {MIRROR}.

Kind: constitution
In-force: {DAY}
Law: Ley de Reforma Constitucional (GOC-2025-418-EX56)
Enacted: {DAY}
Published: 2025-09-16
Affecting: Constitución Artículo 127
Source: {OFFICIAL}
Source-sha256: {SHA}
'''
    paths = ['constitucion/art-127.md', 'constitucion/README.md', 'tools/constitution/append.py']
    me, tool = Path(__file__).resolve(), repo / 'tools/constitution/append.py'
    if me != tool:
        tool.parent.mkdir(parents=True, exist_ok=True)
        tool.write_bytes(me.read_bytes())
    if a.dry_run:
        print(msg)
        return
    subprocess.run(['git', 'add', '--', *paths], cwd=repo, check=True)
    env = {**os.environ, 'GIT_AUTHOR_NAME': AUTHOR[0], 'GIT_AUTHOR_EMAIL': AUTHOR[1],
           'GIT_AUTHOR_DATE': f'{DAY}T12:00:00-0400', 'GIT_COMMITTER_NAME': 'Lexifina',
           'GIT_COMMITTER_EMAIL': 'cuba-law@lexifina.com',
           'GIT_COMMITTER_DATE': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S+0000')}
    subprocess.run(['git', '-c', 'user.name=Lexifina', '-c', 'user.email=cuba-law@lexifina.com', 'commit', '-q',
                    '-F', '-'], cwd=repo, input=msg, text=True, encoding='utf-8', env=env, check=True)


if __name__ == '__main__':
    main()
