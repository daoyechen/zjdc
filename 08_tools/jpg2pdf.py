#!/usr/bin/env python3
"""把 JPEG 序列无损拼成 PDF：/DCTDecode 原样嵌入，不重编码。
用法：jpg2pdf.py out.pdf img1.jpg img2.jpg ...
"""
import sys, os, struct


def jpeg_size(path):
    with open(path, 'rb') as f:
        data = f.read()
    i = 2
    while i < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            h, w = struct.unpack('>HH', data[i + 5:i + 9])
            return w, h
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        seglen = struct.unpack('>H', data[i + 2:i + 4])[0]
        i += 2 + seglen
    raise ValueError('no SOF in ' + path)


def build(out, images, dpi=150):
    n = len(images)
    objs = []          # 每个元素是 bytes（不含 obj 头尾）
    # 1 catalog, 2 pages
    kids = ' '.join(f'{3 + i * 3} 0 R' for i in range(n))
    objs.append(b'<< /Type /Catalog /Pages 2 0 R >>')
    objs.append(f'<< /Type /Pages /Kids [{kids}] /Count {n} >>'.encode())
    for idx, path in enumerate(images):
        w, h = jpeg_size(path)
        pw, ph = w * 72.0 / dpi, h * 72.0 / dpi
        raw = open(path, 'rb').read()
        page_no = 3 + idx * 3
        img_no = page_no + 1
        cont_no = page_no + 2
        objs.append((f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {pw:.2f} {ph:.2f}] '
                     f'/Resources << /XObject << /Im0 {img_no} 0 R >> >> '
                     f'/Contents {cont_no} 0 R >>').encode())
        objs.append((f'<< /Type /XObject /Subtype /Image /Width {w} /Height {h} '
                     f'/ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode '
                     f'/Length {len(raw)} >>\nstream\n').encode() + raw + b'\nendstream')
        content = f'q {pw:.2f} 0 0 {ph:.2f} 0 0 cm /Im0 Do Q'.encode()
        objs.append(f'<< /Length {len(content)} >>\nstream\n'.encode() + content + b'\nendstream')

    with open(out, 'wb') as f:
        f.write(b'%PDF-1.5\n%\xe2\xe3\xcf\xd3\n')
        offsets = []
        for i, body in enumerate(objs):
            offsets.append(f.tell())
            f.write(f'{i + 1} 0 obj\n'.encode())
            f.write(body)
            f.write(b'\nendobj\n')
        xref = f.tell()
        f.write(f'xref\n0 {len(objs) + 1}\n'.encode())
        f.write(b'0000000000 65535 f \n')
        for off in offsets:
            f.write(f'{off:010d} 00000 n \n'.encode())
        f.write(f'trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n'.encode())


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    build(sys.argv[1], sys.argv[2:])
    print('ok', sys.argv[1], len(sys.argv) - 2, '页', round(os.path.getsize(sys.argv[1]) / 1048576, 1), 'MB')
