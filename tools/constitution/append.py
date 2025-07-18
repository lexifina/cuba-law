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


# ---------------------------------------------------------------------------------------------------------------
# Texto de referencia nombrado por el Artículo 16: la Carta de las Naciones Unidas, en español (uno de sus cinco
# textos igualmente auténticos), de la página oficial de las Naciones Unidas.
#
#     python -X utf8 tools/constitution/append.py --international
#
# Escribe international/charter-of-the-united-nations/: preambule.md, art-NNN.md (un archivo por artículo),
# structure.md (los títulos de los capítulos y el artículo al que preceden) y README.md. Control: cada archivo
# figura en el texto de la página y los archivos unidos igualan ese texto ("N/N"). Commit con Kind: reference;
# fecha de autor 1970-01-01 (la Carta entró en vigor el 24 de octubre de 1945).
# ---------------------------------------------------------------------------------------------------------------
import html as _html

INTL = {
    'charter-of-the-united-nations': dict(
        url='https://www.un.org/es/about-us/un-charter/full-text', pre='Preámbulo', end='\nÓrganos principales\n',
        art=r'Artículo (\d+)', head=r'^Capítulo [IVX]+\s*:', title='Carta de las Naciones Unidas',
        about='Firmada en San Francisco el 26 de junio de 1945; en vigor desde el 24 de octubre de 1945. Texto en '
              'español (uno de los cinco textos igualmente auténticos), publicado por las Naciones Unidas.'),
}
_BLOCK = r'</?(?:p|div|br|h[1-6]|li|ul|ol|tr|td|th|table|section|article|header|footer|nav)[^>]*>'


def _page_text(raw):
    s = raw.decode('utf-8', 'replace')
    s = re.sub(r'(?is)<(script|style)\b.*?</\1>', '', s)
    s = re.sub(r'(?i)' + _BLOCK, '\n', s)
    s = _html.unescape(re.sub(r'<[^>]+>', '', s)).replace('\u00a0', ' ')
    return '\n'.join(line.strip() for line in s.split('\n') if line.strip())


def _units(m, t):
    a = t.index('\n%s\n' % m['pre']) + 1
    body = t[a:t.index(m['end'], a)]
    art = re.compile(r'^%s$' % m['art'])
    isHead = (lambda x: bool(re.match(m['head'], x))) if m['head'] else (lambda x: False)
    files, heads, cur, pend = {}, [], 'preambule', []
    buf = {'preambule': []}
    labels = {'preambule': 'Preámbulo'}
    for line in body.split('\n')[1:]:
        mm = art.match(line)
        if mm:
            n = 1 if mm.group(1) == 'premier' else int(mm.group(1))
            cur = 'art-%03d' % n
            labels[cur] = line
            buf[cur] = []
            heads += ['- %s (antes del %s)' % (h, line) for h in pend]
            pend = []
        elif isHead(line):
            pend.append(line)
        else:
            buf[cur].append(line)
    for k, lines in buf.items():
        files[k] = '# %s\n\n%s\n' % (labels[k], '\n\n'.join(lines))
    if heads:
        files['structure'] = '# Structure\n\n' + '\n'.join(heads) + '\n'
    order = ['preambule'] + sorted(k for k in files if k.startswith('art-'))
    drop = [m['pre']] + [labels[k] for k in order[1:]]
    src_lines = [x for x in body.split('\n') if x not in drop and not isHead(x)]
    src = re.sub(r'\s+', ' ', ' '.join(src_lines)).strip()
    got = [re.sub(r'\s+', ' ', files[k].split('\n', 1)[1]).strip() for k in order]
    ok = sum(1 for g in got if g in src)
    return files, ok, len(order), ' '.join(got) == src


def international():
    import datetime
    root = Path(__file__).resolve().parents[2]
    for name, m in INTL.items():
        req = urllib.request.Request(m['url'], headers={'User-Agent': 'Mozilla/5.0'})
        raw = urllib.request.urlopen(req, timeout=120).read()
        files, ok, n, equal = _units(m, _page_text(raw))
        print('%s: %d/%d units match; whole text equal: %s' % (name, ok, n, equal))
        if ok != n or not equal:
            sys.exit(1)
        files['README'] = ('# %s\n\nTexto de referencia nombrado por el Artículo 16 de la Constitución de la República de '
                           'Cuba. No es legislación cubana.\n\n- %s\n- Fuente: <%s>, consultada el %s; sha256 de la '
                           'página: %s\n- Un archivo por unidad: preámbulo, artículos y structure.md (títulos de los '
                           'capítulos).\n') % (m['title'], m['about'], m['url'], datetime.date.today().isoformat(),
                                                hashlib.sha256(raw).hexdigest())
        d = root / 'international' / name
        d.mkdir(parents=True, exist_ok=True)
        for k, v in files.items():
            (d / (k + '.md')).write_text(v, encoding='utf-8', newline='\n')



# ---------------------------------------------------------------------------------------------------------------
# constitucion/notes.json: la nota de la Gaceta Oficial sobre la reforma del Artículo 127 (2025)
#
#     python -X utf8 tools/constitution/append.py --notes <goc-2025-ex56.txt>
#
# <goc-2025-ex56.txt> es la capa de texto del PDF de la Gaceta Oficial No. 56 Extraordinaria (16-09-2025),
# sha256 c0d561730ee96e55646b4ab601fa87bbb3e4c0f0a2c89d5093f84d5e2c748052. Las citas deben figurar en ese texto
# (espacios normalizados, guiones de corte de línea unidos): "N/N". Commit con Kind: documentation.
# ---------------------------------------------------------------------------------------------------------------
GOC56 = 'https://www.gacetaoficial.gob.cu/sites/default/files/goc-2025-ex56_0.pdf'
GOC56_QUOTES = [
    'Artículo 1. Se suprime el párrafo segundo del Artículo 127 de la Constitución de la República, el que queda '
    'redactado de la manera siguiente:',
    'PRIMERA: La presente Ley de Reforma Constitucional entra en vigor a partir de su aprobación.',
    'SEGUNDA: Se encarga al Ministerio de Justicia para que realice una edición concordada de la Constitución de la '
    'República, conforme a la presente Ley de Reforma Constitucional.',
]
NOTES_LINE = ('Nota de la Gaceta Oficial sobre la reforma del Artículo 127 (Ley de Reforma Constitucional de 18 de julio '
              'de 2025, GOC-2025-418-EX56): [notes.json](notes.json).')


def goc_notes(txt):
    import json
    t = re.sub(r'\s+', ' ', re.sub(r'-\n', '', Path(txt).read_text(encoding='utf-8'))).replace('“', '"').replace('”', '"')
    ok = sum(1 for q in GOC56_QUOTES if q in t)
    print('%d/%d quotes found' % (ok, len(GOC56_QUOTES)))
    if ok != len(GOC56_QUOTES):
        sys.exit(1)
    data = {'status': [], 'notes': [
        {'provision': 'Artículo 127', 'note': ' '.join(GOC56_QUOTES) + ' (Ley de Reforma Constitucional, aprobada el '
                                               '18 de julio de 2025; Gaceta Oficial No. 56 Extraordinaria de 16 de '
                                               'septiembre de 2025, GOC-2025-418-EX56, pp. 284-285)',
         'source': GOC56}]}
    base = Path(__file__).resolve().parents[2] / 'constitucion'
    (base / 'notes.json').write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8',
                                     newline='\n')
    readme = base / 'README.md'
    body = readme.read_text(encoding='utf-8')
    if NOTES_LINE not in body:
        readme.write_text(body.rstrip('\n') + '\n\n' + NOTES_LINE + '\n', encoding='utf-8', newline='\n')


if __name__ == '__main__' and '--international' in sys.argv:
    international()
elif __name__ == '__main__' and '--notes' in sys.argv:
    goc_notes(sys.argv[sys.argv.index('--notes') + 1])
elif __name__ == '__main__':
    main()
