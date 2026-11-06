# -*- coding: utf-8 -*-
"""lodestar-market 打包器（维护者工具）：src/<id>/ → packages/<id>-<ver>.zip + index.json 回填。

规则（与宿主 MarketHost 校验对齐，提交审核也按此执行）：
  1. 插件目录必须平铺（manifest.json + index.html + 静态文件，无子目录）——
     宿主 wwwroot 同步只拷顶层文件，子目录包在安装后会缺文件。
  2. desk.js 由本脚本从 sdk/desk.js 统一注入（源码目录不带 SDK：市场插件永远
     发布当前版 SDK，杜绝第三方滞留旧版运行时的兼容泥潭）。
  3. zip 顶层是插件 id 同名文件夹（clock-0.1.0.zip 内 clock/manifest.json…）；
     sha256/size 回填 index.json。
  4. index.json 手工字段（homepage/minApp/official）保留，清单字段（name/version/
     description/permissions）以 manifest.json 为准。

用法：python tools/market-pack.py [插件id…]   # 不带参数=全部重打
"""
import hashlib
import json
import re
import sys
import zipfile
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SRC = REPO / 'src'
PKG = REPO / 'packages'
INDEX = REPO / 'index.json'
SDK = REPO / 'sdk' / 'desk.js'
RAW_BASE = 'https://raw.githubusercontent.com/cooingwu/lodestar-market/main/'

ID_RE = re.compile(r'^[A-Za-z0-9_.-]{1,64}$')
MAX_FILE = 2 * 1024 * 1024        # 单文件 2MB（图片多的插件走外链）
MAX_TOTAL = 8 * 1024 * 1024       # 整包 8MB


def fail(msg):
    print(f'  ✗ {msg}')
    sys.exit(1)


def pack_one(pid: str, index: dict) -> None:
    d = SRC / pid
    mf_path = d / 'manifest.json'
    if not mf_path.exists():
        fail(f'{pid}: 缺 manifest.json')
    mf = json.loads(mf_path.read_text(encoding='utf-8'))
    if mf.get('id') != pid:
        fail(f'{pid}: 目录名与 manifest.id（{mf.get("id")}）不一致')
    if not ID_RE.match(pid):
        fail(f'{pid}: id 只能含字母数字与 _ - .（≤64）')
    files = [p for p in d.iterdir() if p.is_file() and p.name != 'desk.js']
    if any(p.is_dir() for p in d.iterdir()):
        fail(f'{pid}: 含子目录——插件包必须平铺（宿主 wwwroot 同步不递归）')
    total = sum(p.stat().st_size for p in files) + SDK.stat().st_size
    if total > MAX_TOTAL:
        fail(f'{pid}: 包体 {total / 1048576:.1f}MB 超上限 8MB')
    for p in files:
        if p.stat().st_size > MAX_FILE:
            fail(f'{pid}: 单文件 {p.name} 超 2MB')
    if not (d / 'index.html').exists() and not mf.get('themes'):
        fail(f'{pid}: 既无 index.html 也无 themes——不是可安装插件')

    version = str(mf.get('version', '0.0.0'))
    zip_name = f'{pid}-{version}.zip'
    PKG.mkdir(parents=True, exist_ok=True)
    out = PKG / zip_name
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for p in files:
            z.write(p, f'{pid}/{p.name}')
        if (d / 'index.html').exists():
            z.write(SDK, f'{pid}/desk.js')   # SDK 统一注入当前版
    sha = hashlib.sha256(out.read_bytes()).hexdigest()
    size = out.stat().st_size

    plugins: list = index.setdefault('plugins', [])
    entry = next((e for e in plugins if e.get('id') == pid), None)
    if entry is None:
        entry = {'id': pid}
        plugins.append(entry)
    entry.update({
        'id': pid,
        'name': mf.get('name', pid),
        'version': version,
        'author': mf.get('author', ''),
        'description': mf.get('description', ''),
        'permissions': mf.get('permissions', []),
        'tags': mf.get('tags', []),   # 标签（主题/工具/娱乐…）：市场列表徽标与筛选用
        'panelStyle': mf.get('panelStyle', 'default'),
        # homepage 从 manifest 直通（作者主页；发布者链接与详情"主页"行共用）
        'homepage': mf.get('homepage', entry.get('homepage', '')),
        'url': RAW_BASE + 'packages/' + zip_name,
        'sha256': sha,
        'size': size,
    })
    print(f'  ✓ {pid} v{version} → packages/{zip_name}（{size / 1024:.0f} KB, sha {sha[:12]}…）')


def main():
    only = sys.argv[1:]
    index = {'schema': 1, 'updated': date.today().isoformat(), 'plugins': [], 'blocked': {}}
    if INDEX.exists():
        index = json.loads(INDEX.read_text(encoding='utf-8'))
        index['updated'] = date.today().isoformat()
    index.setdefault('plugins', [])
    index.setdefault('blocked', {})
    ids = only or sorted(p.name for p in SRC.iterdir() if p.is_dir())
    if not ids:
        print('src/ 下没有插件')
        return
    for pid in ids:
        pack_one(pid, index)
    # 重排：按名称排序，目录读起来稳定
    index['plugins'].sort(key=lambda e: e.get('name', e['id']))
    INDEX.write_text(json.dumps(index, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'index.json 已更新（{len(index["plugins"])} 个插件, updated {index["updated"]}）')


if __name__ == '__main__':
    main()
