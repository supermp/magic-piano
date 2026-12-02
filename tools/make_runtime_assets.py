#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把本机第三方运行资产打成 dist/magicpiano-runtime-assets.zip。

这个包是别的机器恢复开发环境的唯一来源：换渲染器、换模型、改 UI 图之后必须重打，
否则新机器解压出来还是旧资产，而 APK 的构建期校验只查文件存在、查不出内容过期。

用法：
    python tools/make_runtime_assets.py
"""
import os
import sys
import time
import zipfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 与仓库发布范围一致：APK 里用到的运行资产 + native 库。
# app/res 是本地生成的图标，不进这个包。
SRCS = (
    'app/assets/algo_assets',
    'app/assets/fonts',
    'app/assets/sheetShow',
    'app/assets/ui',
    'app/lib/arm64-v8a',
)

OUT = os.path.join(BASE, 'dist', 'magicpiano-runtime-assets.zip')


def main():
    missing = [s for s in SRCS if not os.path.isdir(os.path.join(BASE, s))]
    if missing:
        print('!!! 缺少资产目录，拒绝打包：')
        for s in missing:
            print('  - ' + s)
        return 1

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    t0 = time.time()
    n = 0
    tmp = OUT + '.tmp'
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for src in SRCS:
            for dirpath, dirnames, filenames in os.walk(os.path.join(BASE, src)):
                dirnames.sort()
                for fn in sorted(filenames):
                    if fn.endswith('.DS_Store'):
                        continue
                    full = os.path.join(dirpath, fn)
                    arc = os.path.relpath(full, BASE).replace(os.sep, '/')
                    z.write(full, arc)
                    n += 1

    # 先写临时文件再替换：旧包被预览器 / 杀毒扫描打开时，直写会留下半截包。
    try:
        os.replace(tmp, OUT)
    except OSError as e:
        print('!!! 无法覆盖 %s（多半是旧包正被其他程序打开）：%s' % (OUT, e))
        print('    新包已生成：%s，关掉占用后改名替换即可。' % os.path.relpath(tmp, BASE))
        return 1

    print('完成：%d 个文件，%.1f MB，%.0f 秒 -> %s'
          % (n, os.path.getsize(OUT) / 1048576, time.time() - t0,
             os.path.relpath(OUT, BASE)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
