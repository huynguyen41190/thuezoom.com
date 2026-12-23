# Tự điền ô URL (slug) cho bài viết, sản phẩm, chuyên mục. Không đổi URL đã có.
import glob, os, re, subprocess, sys, unicodedata

SLUG = re.compile(r'^slug:(.*)\n((?:[ \t]+.*\n)*)', re.M)

def slugify(s):
    s = unicodedata.normalize('NFD', s.lower().replace('đ', 'd'))
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')

def read_slug(text):
    m = SLUG.search(text.split('\n---', 1)[0] + '\n')
    if not m:
        return ''
    v = (m.group(1) + ' ' + m.group(2)).strip()
    return re.sub(r'^[>|][+-]?', '', v).strip().strip('"\'')

def old_text(before, path):
    r = subprocess.run(['git', 'show', f'{before}:{path}'], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None

def run(folder, before):
    files = []
    for path in sorted(glob.glob(folder + '/*.md')):
        text = open(path, encoding='utf-8').read()
        if not text.startswith('---\n'):
            continue
        slug = read_slug(text)
        old = old_text(before, path)
        # Bài đang giữ URL được ưu tiên trước bài mới, để link đã đăng không bị đổi
        rank = 2 if old is None else (0 if read_slug(old) == slug else 1)
        files.append((rank, path, text, slug))
    used = set()
    for rank, path, text, slug in sorted(files):
        name = os.path.basename(path)[:-3]
        if folder == '_posts':
            name = re.sub(r'^\d{4}-\d{2}-\d{2}-', '', name)
        base = slugify(slug or name) or 'bai-viet'
        new, n = base, 2
        while new in used:
            new, n = f'{base}-{n}', n + 1
        used.add(new)
        if new == slug:
            continue
        head, rest = text[4:].split('\n---', 1)
        head = SLUG.sub('', head + '\n')
        open(path, 'w', encoding='utf-8').write('---\nslug: ' + new + '\n' + head.rstrip('\n') + '\n---' + rest)
        print(path, '->', new)

before = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] else 'HEAD'
for f in ('_posts', '_sanpham', '_chuyenmuc'):
    run(f, before)
