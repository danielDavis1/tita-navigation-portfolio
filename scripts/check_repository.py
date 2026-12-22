#!/usr/bin/env python3
"""Check the exact staged files; does not upload anything.

Uses Pillow. Pixel-level privacy requires the documented visual review as well.
"""
import io
from pathlib import Path
import re
import subprocess

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def main():
    files = [p.decode() for p in git('ls-files', '-z').split(b'\0') if p]
    if not files:
        raise SystemExit('Stage the intended files before running this check.')
    errors = []
    text_patterns = {
        'IPv4 address': r'(?<![\w.])(?:\d{1,3}\.){3}\d{1,3}(?![\w.])',
        'MAC address': r'\b(?:[0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2}\b',
        'private key': r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',
        'GitHub token': r'\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b',
        'access key': r'\b(?:AKIA|ASIA)[A-Z0-9]{16}\b',
        'numeric device identifier': r'(?<![\w.])\d{12}(?![\w.])',
        'literal credential': r'''(?i)(?:password|wifi_ssid|wifi_password|api_key|access_token)\s*[:=]\s*["'][^"'\n]+["']''',
        'local home path': r'/home/[A-Za-z0-9_-]+/',
    }
    total = 0
    for name in files:
        parts = Path(name).parts
        if parts[0] in ('notes', 'raw', 'originals') or re.search(r'\.(?:db|sqlite3?)(?:[.-]|$)', name):
            errors.append(f'{name}: private artifact is staged')
        content = git('show', ':' + name)
        total += len(content)
        if name.endswith('.gif') and len(content) >= 10_000_000:
            errors.append(f'{name}: GIF must be smaller than 10 MB')
        if name.endswith(('.jpg', '.jpeg', '.gif', '.png')):
            with Image.open(io.BytesIO(content)) as image:
                if image.getexif() or image.info.get('comment') or image.info.get('xmp'):
                    errors.append(f'{name}: unexpected image metadata')
                frames, duration = 0, 0
                for index in range(getattr(image, 'n_frames', 1)):
                    image.seek(index)
                    image.load()
                    frames += 1
                    duration += image.info.get('duration', 0)
                print(f'{name}: {len(content):,} bytes; {image.size}; {frames} frames; {duration} ms')
            continue
        try:
            text = content.decode('utf-8')
        except UnicodeDecodeError:
            errors.append(f'{name}: unexpected binary file')
            continue
        for label, pattern in text_patterns.items():
            if re.search(pattern, text):
                errors.append(f'{name}: review {label}')
        if name.endswith('.md'):
            text = re.sub(r'<!--[\s\S]*?-->', '', text)
            if text.count('```') % 2:
                errors.append(f'{name}: unbalanced code fence')
            targets = re.findall(r'\[[^\]]*\]\(([^\s)]+)\)', text)
            targets += re.findall(r'<img\b[^>]*\bsrc="([^"]+)"', text)
            for target in targets:
                if '://' in target or target.startswith('#'):
                    continue
                path = Path(name).parent / target.split('#')[0]
                if path.as_posix() not in files:
                    errors.append(f'{name}: link is not in staged files: {target}')
    ignored = ['notes/private.md', 'maps/session.db', 'maps/session.db-wal',
               'maps/session.db.bad-old', '.env', 'raw/original.webm']
    for name in ignored:
        result = subprocess.run(['git', 'check-ignore', '-q', name], cwd=ROOT)
        if result.returncode:
            errors.append(f'.gitignore does not protect {name}')
    if errors:
        raise SystemExit('\n'.join(errors))
    print(f'PASS: {len(files)} staged files, {total:,} bytes; text patterns, links, image decoding and ignore rules.')
    print('This is a targeted check, not a guarantee of no secrets. Review visible media before publishing.')


if __name__ == '__main__':
    main()
