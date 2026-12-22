#!/usr/bin/env python3
"""Create reviewed, redacted portfolio media from the supplied original layout.

Requires Pillow and ffmpeg. Original files are never modified.
Coordinates apply only to 1920x1080 screen captures and the 1280x1706 front photo.
"""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent.parent
START = 280
DURATION = 32
FPS = 8


def load_image(path, expected):
    image = ImageOps.exif_transpose(Image.open(path)).convert('RGB')
    if image.size != expected:
        raise ValueError(f'Expected dimensions {expected}, got {image.size}')
    return image


def save_jpeg(image, path, limit):
    image.thumbnail(limit, Image.Resampling.LANCZOS)
    # Recreate pixels so metadata from the original image cannot be retained.
    clean = Image.frombytes('RGB', image.size, image.tobytes())
    clean.save(path, quality=82, optimize=True, progressive=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--video', type=Path, required=True)
    parser.add_argument('--robot', type=Path, required=True)
    parser.add_argument('--mapping', type=Path, required=True)
    args = parser.parse_args()
    output = ROOT / 'docs/media'
    output.mkdir(parents=True, exist_ok=True)
    info = json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
        'stream=width,height', '-of', 'json', str(args.video)
    ]))['streams'][0]
    if (info['width'], info['height']) != (1920, 1080):
        raise ValueError('Review redaction coordinates for this video resolution first')

    robot = load_image(args.robot, (1280, 1706))
    draw = ImageDraw.Draw(robot)
    # Asset label/QR code and small electronics labels.
    for rect in ((711, 1328, 929, 1515), (494, 598, 663, 679),
                 (522, 725, 702, 798), (482, 751, 523, 798)):
        draw.rectangle(rect, fill=(39, 43, 48))
    save_jpeg(robot, output / 'robot.jpg', (960, 1280))

    mapping = load_image(args.mapping, (1920, 1080))
    # Only map viewer and map controls: no address bar, Wi-Fi label or camera scene.
    save_jpeg(mapping.crop((472, 257, 1918, 1022)), output / 'mapping.jpg', (1200, 800))

    with tempfile.TemporaryDirectory(prefix='botbrain-media-') as temp:
        frame = Path(temp) / 'cockpit.png'
        subprocess.run([
            'ffmpeg', '-hide_banner', '-loglevel', 'error', '-ss', '285',
            '-i', str(args.video), '-frames:v', '1', str(frame)
        ], check=True)
        cockpit = load_image(frame, (1920, 1080))
        draw = ImageDraw.Draw(cockpit)
        draw.rectangle((642, 269, 1162, 562), fill=(39, 43, 48))
        draw.text((750, 410), 'Camera view hidden for privacy', fill='white')
        save_jpeg(cockpit.crop((78, 185, 1900, 1058)), output / 'cockpit.jpg', (1280, 800))

        gif = Path(temp) / 'demo.gif'
        filters = (
            f'crop=1052:460:642:582,setpts=PTS-STARTPTS,fps={FPS},'
            'scale=960:-1:flags=lanczos,split[a][b];'
            '[a]palettegen=max_colors=96:stats_mode=diff[p];'
            '[b][p]paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle'
        )
        subprocess.run([
            'ffmpeg', '-hide_banner', '-loglevel', 'error', '-ss', str(START),
            '-t', str(DURATION), '-i', str(args.video), '-an',
            '-filter_complex', filters, '-map_metadata', '-1', '-loop', '0', str(gif)
        ], check=True)
        if gif.stat().st_size >= 10_000_000:
            raise ValueError('GIF exceeds the 10 MB limit; lower FPS or dimensions')
        (output / 'demo.gif').write_bytes(gif.read_bytes())
    for path in sorted(output.iterdir()):
        print(f'{path.name}: {path.stat().st_size:,} bytes')


if __name__ == '__main__':
    main()
