"""Minimal, deterministic PDF writer (ASCII text only).

The G1 report has to be a single merged PDF without pulling a PDF library into
the offline test environment. This writer emits a valid PDF 1.4 file with the
built-in Helvetica font. It contains no timestamps, so the same input always
produces byte-identical output.
"""

PAGE_WIDTH = 595
PAGE_HEIGHT = 842
MARGIN = 40
LEADING = 14
FONT_SIZE = 10
LINES_PER_PAGE = (PAGE_HEIGHT - 2 * MARGIN) // LEADING


def _escape(text: str) -> str:
    return text.encode('latin-1', 'replace').decode('latin-1') \
        .replace('\\', r'\\').replace('(', r'\(').replace(')', r'\)')


def _content(lines: list[str]) -> bytes:
    parts = ['BT', f'/F1 {FONT_SIZE} Tf', f'{LEADING} TL',
             f'{MARGIN} {PAGE_HEIGHT - MARGIN} Td']
    for line in lines:
        parts.append(f'({_escape(line)}) Tj')
        parts.append('T*')
    parts.append('ET')
    return '\n'.join(parts).encode('latin-1')


def render_pdf(lines: list[str]) -> bytes:
    pages = [lines[i:i + LINES_PER_PAGE] for i in range(0, len(lines), LINES_PER_PAGE)] or [[]]
    objects: list[bytes] = []
    page_ids = [4 + 2 * i for i in range(len(pages))]
    objects.append(b'<< /Type /Catalog /Pages 2 0 R >>')
    kids = ' '.join(f'{pid} 0 R' for pid in page_ids)
    objects.append(f'<< /Type /Pages /Kids [{kids}] /Count {len(pages)} >>'.encode())
    objects.append(b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>')
    for index, page in enumerate(pages):
        content_id = 5 + 2 * index
        objects.append(
            f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {PAGE_WIDTH} {PAGE_HEIGHT}] '
            f'/Resources << /Font << /F1 3 0 R >> >> /Contents {content_id} 0 R >>'.encode())
        stream = _content(page)
        objects.append(b'<< /Length ' + str(len(stream)).encode() + b' >>\nstream\n'
                       + stream + b'\nendstream')

    out = bytearray(b'%PDF-1.4\n')
    offsets = []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(out))
        out += f'{number} 0 obj\n'.encode() + body + b'\nendobj\n'
    xref = len(out)
    out += f'xref\n0 {len(objects) + 1}\n'.encode()
    out += b'0000000000 65535 f \n'
    for offset in offsets:
        out += f'{offset:010d} 00000 n \n'.encode()
    out += (f'trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n'
            f'startxref\n{xref}\n%%EOF\n').encode()
    return bytes(out)
