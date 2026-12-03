#!/usr/bin/env python3
"""android/ 프로젝트에 CourtPulse 설정을 적용한다 (몇 번 실행해도 같은 결과).

- 마이크 권한, 런처 아이콘(적응형 + 모노크롬), 스플래시, 버전, 릴리스 서명 설정
- `npx cap add android` 로 android/ 를 새로 만든 뒤 `npm run sync` 가 자동으로 호출한다.
"""
import json, os, re, glob
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(ROOT, 'android', 'app')
RES = os.path.join(APP, 'src', 'main', 'res')
GREEN, BALL, LINE = (31, 122, 77, 255), (201, 228, 63, 255), (255, 255, 255, 150)


def edit(path, fn):
    with open(path, encoding='utf-8') as f:
        s = f.read()
    t = fn(s)
    if t != s:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(t)


def court(size, pad_frac, bg=None):
    s = size
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if bg == 'circle':
        d.ellipse([0, 0, s - 1, s - 1], fill=GREEN)
    elif bg == 'round':
        d.rounded_rectangle([0, 0, s - 1, s - 1], radius=int(s * 0.2), fill=GREEN)
    elif bg == 'square':
        d.rectangle([0, 0, s, s], fill=GREEN)
    pad = s * pad_frac
    k = (s - 2 * pad) / 512
    X = lambda v: pad + v * k
    w = max(2, int(16 * k))
    d.rectangle([X(96), X(128), X(416), X(384)], outline=LINE, width=w)
    d.line([X(256), X(128), X(256), X(384)], fill=LINE, width=w)
    d.line([X(96), X(256), X(416), X(256)], fill=LINE, width=w)
    r = 62 * k
    d.ellipse([X(330) - r, X(200) - r, X(330) + r, X(200) + r], fill=BALL)
    return im


def manifest():
    perms = ['android.permission.RECORD_AUDIO', 'android.permission.MODIFY_AUDIO_SETTINGS']

    def fn(s):
        for p in perms:
            if p not in s:
                s = s.replace('<uses-permission android:name="android.permission.INTERNET" />',
                              f'<uses-permission android:name="android.permission.INTERNET" />\n    <uses-permission android:name="{p}" />')
        if 'android.hardware.microphone' not in s:
            s = s.replace('</manifest>', '    <uses-feature android:name="android.hardware.microphone" android:required="false" />\n</manifest>')
        return s
    edit(os.path.join(APP, 'src', 'main', 'AndroidManifest.xml'), fn)


def icons():
    edit(os.path.join(RES, 'values', 'ic_launcher_background.xml'), lambda s: re.sub(r'#[0-9A-Fa-f]{6}', '#1F7A4D', s))
    for n in ('ic_launcher.xml', 'ic_launcher_round.xml'):
        p = os.path.join(RES, 'mipmap-anydpi-v26', n)
        if os.path.exists(p):
            edit(p, lambda s: s if 'monochrome' in s else s.replace('</adaptive-icon>', '    <monochrome android:drawable="@mipmap/ic_launcher_foreground"/>\n</adaptive-icon>'))
    for dn, sz in {'mdpi': 48, 'hdpi': 72, 'xhdpi': 96, 'xxhdpi': 144, 'xxxhdpi': 192}.items():
        base = os.path.join(RES, f'mipmap-{dn}')
        court(sz, 0.06, 'round').save(os.path.join(base, 'ic_launcher.png'))
        court(sz, 0.12, 'circle').save(os.path.join(base, 'ic_launcher_round.png'))
        court(sz * 108 // 48, 0.24).save(os.path.join(base, 'ic_launcher_foreground.png'))


def splash():
    for f in glob.glob(os.path.join(RES, 'drawable*', 'splash.png')):
        w, h = Image.open(f).size
        im = Image.new('RGB', (w, h), GREEN[:3])
        d = ImageDraw.Draw(im)
        s = min(w, h) * 0.28
        cx, cy = w / 2, h / 2
        d.ellipse([cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2], fill=BALL)
        lw = max(2, int(s * 0.06))
        d.arc([cx - s * 0.95, cy - s * 0.5, cx - s * 0.05, cy + s * 0.5], -60, 60, fill=(255, 255, 255), width=lw)
        d.arc([cx + s * 0.05, cy - s * 0.5, cx + s * 0.95, cy + s * 0.5], 120, 240, fill=(255, 255, 255), width=lw)
        im.save(f)


def gradle():
    pkg = json.load(open(os.path.join(ROOT, 'package.json'), encoding='utf-8'))
    name = pkg['version']
    major, minor, patch = (int(x) for x in name.split('.'))
    code = major * 10000 + minor * 100 + patch  # 1.0.0 → 10000, 1.0.1 → 10001

    signing = '''    // 릴리스 서명: android/keystore.properties 가 있을 때만 (키 파일과 비밀번호는 git에 올리지 않음)
    def ksFile = rootProject.file('keystore.properties')
    if (ksFile.exists()) {
        def ks = new Properties()
        ks.load(new FileInputStream(ksFile))
        signingConfigs {
            release {
                storeFile rootProject.file(ks['storeFile'])
                storePassword ks['storePassword']
                keyAlias ks['keyAlias']
                keyPassword ks['keyPassword']
            }
        }
        buildTypes.release.signingConfig signingConfigs.release
    }
'''

    def fn(s):
        s = re.sub(r'versionCode \d+', f'versionCode {code}', s)
        s = re.sub(r'versionName "[^"]*"', f'versionName "{name}"', s)
        if 'keystore.properties' not in s:
            s = s.replace('\nrepositories {', '\n' + '''android {
''' + signing + '''}

repositories {''', 1)
        return s
    edit(os.path.join(APP, 'build.gradle'), fn)


if __name__ == '__main__':
    manifest(); icons(); splash(); gradle()
    print('android customized')
