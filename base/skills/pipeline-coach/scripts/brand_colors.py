#!/usr/bin/env python3
"""Find brand colors in a .pptx, PDF, or image.

Usage: brand_colors.py <file>   prints JSON {"colors": [...], "theme": {...}}
"""
import json
import sys
import zipfile, re
from collections import Counter


def deck_colors(path, n=6):
    """Most-used colors on the slides of a .pptx, skipping white, black, and grays. Theme colors as a backup."""
    z = zipfile.ZipFile(path)
    counts = Counter()
    for name in z.namelist():
        if name.startswith('ppt/slides/slide') and name.endswith('.xml'):
            counts.update(c.upper() for c in re.findall(r'srgbClr val="([0-9A-Fa-f]{6})"', z.read(name).decode('utf8')))
    def colorful(h):
        r, g, b = int(h[:2], 16), int(h[2:4], 16), int(h[4:], 16)
        return not (min(r, g, b) > 220 or max(r, g, b) < 25 or max(r, g, b) - min(r, g, b) < 18)
    used = [h for h, _ in counts.most_common() if colorful(h)][:n]
    theme = {}
    t = [x for x in z.namelist() if x.startswith('ppt/theme/theme')]
    if t:
        xml = z.read(t[0]).decode('utf8')
        for nm in ['dk2', 'accent1', 'accent2']:
            m = re.search(r'<a:' + nm + r'>.*?(?:srgbClr val="|lastClr=")([0-9A-Fa-f]{6})', xml, re.S)
            if m: theme[nm] = m.group(1).upper()
    return {'most_used': used, 'theme': theme}


def image_colors(path, n=6):
    """Main colors in an image, PDF page, or screenshot, skipping near-white, near-black, and grays."""
    from PIL import Image
    if path.lower().endswith('.pdf'):
        import fitz  # PyMuPDF. If it's missing, ask for a screenshot instead
        page = fitz.open(path)[0]
        pix = page.get_pixmap(dpi=60)
        img = Image.frombytes('RGB', [pix.width, pix.height], pix.samples)
    else:
        img = Image.open(path).convert('RGB')
    img = img.resize((200, int(200 * img.height / img.width)))
    q = img.quantize(colors=12).convert('RGB')
    counts = Counter(q.get_flattened_data() if hasattr(q, 'get_flattened_data') else q.getdata())
    keep = []
    for (r, g, b), c in counts.most_common():
        if max(r, g, b) > 235 and min(r, g, b) > 220: continue  # near white
        if max(r, g, b) < 25: continue  # near black
        if max(r, g, b) - min(r, g, b) < 18: continue  # gray
        keep.append('%02X%02X%02X' % (r, g, b))
    return keep[:n]


def main(argv):
    if len(argv) != 1:
        print('usage: brand_colors.py <file>', file=sys.stderr)
        return 2
    path = argv[0]
    if path.lower().endswith('.pptx'):
        d = deck_colors(path)
        result = {'colors': d['most_used'], 'theme': d['theme']}
    else:
        try:
            import PIL  # noqa: F401
        except ImportError:
            print('missing package: Pillow', file=sys.stderr)
            return 3
        if path.lower().endswith('.pdf'):
            try:
                import fitz  # noqa: F401
            except ImportError:
                print('missing package: PyMuPDF', file=sys.stderr)
                return 3
        result = {'colors': image_colors(path), 'theme': {}}
    print(json.dumps(result))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
