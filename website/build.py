"""Render already published QA documents. Branches supply data only."""
import argparse
import html
import json
import os
import posixpath
import re
import subprocess
import string
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
from urllib.parse import quote, unquote, urlsplit

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parent
REPO = 'iamcheyan/mir2ei-test-reports'
GITHUB = f'https://github.com/{REPO}'
IMAGE = re.compile(r'\.(png|jpe?g|webp|gif|avif)$', re.I)
DOC = re.compile(r'plans/[^/]+/.+\.md$|reports/[^/]+/[^/]+/[^/]+/README\.md$')
LABEL = {'passed':'已完成', 'blocked':'受阻', 'pending':'待测', 'running':'进行中',
         'failed':'失败', 'skipped':'跳过', 'partial':'部分通过', 'record':'记录'}
ESC = html.escape
CSS = (ROOT / 'style.css').read_text()
SCRIPT = (ROOT / 'filter.js').read_text()


def git(*args):
    return subprocess.check_output(['git', *args]).decode()


def collect():
    refs = git('for-each-ref', '--format=%(refname:short)', 'refs/remotes/origin').splitlines()
    refs = [ref for ref in refs if ref.startswith(('origin/qa/', 'origin/zircon-'))]
    refs.append('HEAD')
    entries = {}
    trees = {}
    for ref in refs:
        sha = git('rev-parse', ref).strip()
        paths = set(git('ls-tree', '-rz', '--name-only', sha, '--', 'plans', 'reports').split('\0'))
        trees[sha] = paths
        for path in sorted(paths):
            if not DOC.fullmatch(path):
                continue
            changed, timestamp = git('log', '-1', '--format=%H%n%ct', sha, '--', path).splitlines()
            if path in entries and entries[path]['timestamp'] > int(timestamp):
                continue
            entries[path] = dict(sha=sha, changed=changed, timestamp=int(timestamp),
                                 branch=ref.removeprefix('origin/').replace('HEAD','main'))
    return entries, trees


def safe_subject(subject):
    """Display only a short public commit subject with common private values removed."""
    subject = subject.replace("\x00", " ").replace("\n", " ").strip()
    subject = re.sub(r"https?://\S+", "[链接已隐藏]", subject, flags=re.I)
    subject = re.sub(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", "[邮箱已隐藏]", subject)
    token_class = re.escape(string.ascii_letters + string.digits + "_-")
    subject = re.sub(rf"[{token_class}]{{32,}}", "[凭据或标识已隐藏]", subject)
    subject = re.sub(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", "[地址已隐藏]", subject)
    subject = re.sub(r"/(?:home|Users|tmp|var|etc)/\S+", "[本机路径已隐藏]", subject)
    if re.search(r"(?i)\b(password|passwd|token|secret|credential|cookie|private[_ -]?key|api[_ -]?key|authorization)\b", subject):
        return "提交摘要已隐藏（可能含敏感信息）"
    subject = re.sub(r"\s+", " ", subject)
    return subject[:140] or "（无提交说明）"


def recent_commits():
    refs = git("for-each-ref", "--format=%(refname)", "refs/remotes/activity/zircon-pushes").splitlines()
    refs.append("refs/remotes/activity/zircon-client")
    client = {}
    for ref in refs:
        try:
            raw = git("log", "-n", "8", "--format=%H%x1f%ct%x1f%s", ref).splitlines()
        except subprocess.CalledProcessError:
            continue
        for line in raw:
            try:
                sha, timestamp, subject = line.split("\x1f", 2)
                client[sha] = {"sha": sha, "timestamp": int(timestamp), "subject": safe_subject(subject),
                               "repo": "Zircon-Godot"}
            except (ValueError, TypeError):
                continue
    sources = [
        ("Zircon 客户端", "Zircon-Godot", sorted(client.values(), key=lambda row: row["timestamp"], reverse=True)[:8]),
        ("测试报告仓库", "mir2ei-test-reports", []),
    ]
    try:
        raw = git("log", "-n", "8", "--format=%H%x1f%ct%x1f%s", "refs/remotes/origin/main").splitlines()
    except subprocess.CalledProcessError:
        raw = []
    archive = []
    for line in raw:
        try:
            sha, timestamp, subject = line.split("\x1f", 2)
            archive.append({"sha": sha, "timestamp": int(timestamp), "subject": safe_subject(subject),
                            "repo": "mir2ei-test-reports"})
        except (ValueError, TypeError):
            continue
    sources[1] = (sources[1][0], sources[1][1], archive)
    return sources


def status(text):
    explicit = re.search(r'(?im)^\s*(?:状态|status)\s*[:：]\s*(PASS|FAIL|BLOCKED|SKIPPED|IN_PROGRESS|TODO)\s*$', text)
    if explicit:
        return {'PASS':'passed','FAIL':'failed','BLOCKED':'blocked','SKIPPED':'skipped',
                'IN_PROGRESS':'running','TODO':'pending'}[explicit[1].upper()]
    summary = '\n'.join(line for line in text.splitlines() if re.search(r'结论|本次结果', line[:32]))
    if 'BLOCKED' in summary or '仍受阻' in summary:
        return 'blocked'
    outcomes = [column.strip() for line in text.splitlines() if line.startswith('|')
                for column in line.split('|') if re.match(r'\s*(?:\*\*|`)?(?:FAIL|PASS|SKIPPED|EXPECTED_REJECT|BLOCKED)\b', column)]
    all_outcomes = ' '.join(outcomes)
    if 'PASS' in all_outcomes:
        return 'partial' if re.search(r'FAIL|SKIPPED|BLOCKED', all_outcomes) else 'passed'
    if 'BLOCKED' in all_outcomes:
        return 'blocked'
    if 'FAIL' in all_outcomes:
        return 'failed'
    if 'SKIPPED' in all_outcomes:
        return 'skipped'
    return 'passed' if re.search(r'\*\*PASS\*\*', text) else 'record'


def page(title, body, home='./index.html', enhanced=False):
    js = f'<script>{SCRIPT}</script>' if enhanced else ''
    return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer"><title>{ESC(title)} · MIR2EI QA</title>
<style>{CSS}</style></head><body><main>
<header class="bar"><a class="brand" href="{home}"><b>◈</b> MIR2EI <span>测试档案</span></a><a href="{GITHUB}">GitHub ↗</a></header>
{body}<footer>公开测试档案 · 进度和环境以所列记录为准</footer></main>{js}</body></html>'''


def render_doc(path, entry, entries, tree):
    md = MarkdownIt('commonmark', {'html': False}).enable('table')
    prefix = '../' * path.count('/')
    sha = entry['sha']
    images = {}

    def resolve(url, image=False):
        parts = urlsplit(url)
        if parts.scheme or parts.netloc:
            if parts.scheme != 'https':
                return None
            # Only show inline images from the public archive or its public source project.
            gitimg = re.fullmatch(r'/(iamcheyan/(?:mir2ei-test-reports|Zircon-Godot))/blob/([a-f0-9]{40})/(.+)', parts.path)
            if parts.hostname == 'github.com' and gitimg and IMAGE.search(gitimg[3]):
                return 'https://raw.githubusercontent.com/' + '/'.join(gitimg.groups())
            if image and not (parts.hostname == 'raw.githubusercontent.com' and
                              re.match(r'/iamcheyan/(?:mir2ei-test-reports|Zircon-Godot)/', parts.path)):
                return None
            return url
        if not parts.path:
            return url
        target = posixpath.normpath(posixpath.join(posixpath.dirname(path), unquote(parts.path)))
        if target in entries:
            return prefix + quote(target[:-3] + '.html') + (('#'+parts.fragment) if parts.fragment else '')
        if target in tree and IMAGE.search(target):
            return f'https://raw.githubusercontent.com/{REPO}/{sha}/{quote(target)}'
        if target in tree and not image:
            return f'{GITHUB}/blob/{sha}/{quote(target)}'
        return None

    def rewrite(tokens):
        for token in tokens:
            if token.type in ('link_open', 'image'):
                is_image = token.type == 'image'
                key = 'src' if is_image else 'href'
                resolved = resolve(token.attrGet(key) or '', is_image)
                if resolved is None:
                    token.attrs.pop(key, None)
                else:
                    token.attrSet(key, resolved)
                    if IMAGE.search(urlsplit(resolved).path):
                        images[resolved] = token.content or unquote(urlsplit(resolved).path.rsplit('/', 1)[-1])
                if is_image:
                    token.attrSet('loading', 'lazy')
            if token.children:
                rewrite(token.children)

    tokens = md.parse(entry['text'])
    rewrite(tokens)
    if path.startswith('reports/'):
        directory = path.rsplit('/', 1)[0] + '/screenshots/'
        for asset in sorted(tree):
            if asset.startswith(directory) and IMAGE.search(asset):
                url = f'https://raw.githubusercontent.com/{REPO}/{sha}/{quote(asset)}'
                images.setdefault(url, asset.rsplit('/', 1)[-1])
    figures = ''.join(f'<figure><a href="{ESC(url)}"><img loading="lazy" src="{ESC(url)}" alt="{ESC(label)}"></a><figcaption>{ESC(label)}</figcaption></figure>' for url, label in images.items())
    gallery = f'<section class="evidence"><h2>截图证据 · {len(images)} 张</h2><div class="gallery">{figures}</div></section>' if figures else ''
    body = (f'<div class="meta"><a href="{prefix}index.html">← 返回看板</a>'
            f'<a href="{GITHUB}/blob/{sha}/{quote(path)}">原始记录 ↗</a></div>'
            f'<article class="doc">{md.renderer.render(tokens, md.options, {})}</article>{gallery}')
    return page(entry['title'], body, prefix+'index.html'), len(images), next(iter(images), '')


def build(output):
    entries, trees = collect()
    roadmap = json.loads((ROOT / 'roadmap.json').read_text())
    for path, entry in entries.items():
        entry['text'] = git('show', f"{entry['sha']}:{path}")
        title = re.search(r'^# (.+)$', entry['text'], re.M)
        entry['title'] = title[1] if title else path
        entry['status'] = status(entry['text'])
    for path, entry in entries.items():
        out = output / (path[:-3] + '.html')
        out.parent.mkdir(parents=True, exist_ok=True)
        rendered, entry['images'], entry['cover'] = render_doc(path, entry, entries, trees[entry['sha']])
        out.write_text(rendered)

    ordered = sorted(entries, key=lambda p: (entries[p]['timestamp'], p), reverse=True)
    reports = [p for p in ordered if p.startswith('reports/')]
    plans = [p for p in ordered if p.startswith('plans/')]
    totals = Counter(m['status'] for m in roadmap['modules'])
    module_html = ''
    for m in roadmap['modules']:
        key = m['id'].lower() + '-'
        related = [p for p in reports if p.split('/')[2].startswith(key)]
        latest = f' · <a href="{quote(related[0][:-3]+".html")}">最新报告</a>' if related else ''
        module_html += (f'<li><code>{ESC(m["id"])}</code><div><strong>{ESC(m["title"])}</strong>'
                        f'<small>{ESC(m["note"])}{latest}</small></div><span class="badge {m["status"]}">{LABEL[m["status"]]}</span></li>')
    cards = ''
    for path in reports:
        e = entries[path]
        date = datetime.fromtimestamp(e['timestamp'], timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
        cover = f'<img class="cover" loading="lazy" src="{ESC(e["cover"])}" alt="">' if e['cover'] else ''
        label = '本轮通过' if e['status'] == 'passed' else LABEL[e['status']]
        cards += (f'<article data-report data-state="{e["status"]}">{cover}<div>'
                  f'<span class="badge {e["status"]}">{label}</span><h3><a href="{quote(path[:-3]+".html")}">{ESC(e["title"])}</a></h3>'
                  f'<small>{date} · {ESC(path.split("/")[2])} · {e["images"]} 张图</small></div></article>')
    plan_html = ''.join(f'<li><a href="{quote(p[:-3]+".html")}">{ESC(entries[p]["title"])}</a></li>' for p in plans)
    environment = ''.join(f'<p>{ESC(line)}</p>' for line in roadmap['environment'])
    selected = ''.join(f'<option value="{k}">{LABEL[k]}</option>' for k in LABEL if any(entries[p]['status']==k for p in reports))
    now = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
    pushes = recent_commits()
    push_groups = []
    for source, repo, rows in pushes:
        cards = ''.join(
            f'<article class="push"><div><strong>{ESC(row["subject"])}</strong>'
            f'<small>{datetime.fromtimestamp(row["timestamp"], timezone.utc).astimezone(ZoneInfo("Asia/Tokyo")).strftime("%m-%d %H:%M JST")} · <a href="https://github.com/iamcheyan/{repo}/commit/{row["sha"]}">{row["sha"][:8]}</a></small></div></article>'
            for row in rows
        ) or '<p>暂无公开推送。</p>'
        push_groups.append(f'<section class="push-group"><h3><a href="https://github.com/iamcheyan/{repo}">{ESC(source)} ↗</a></h3><div class="push-list">{cards}</div></section>')
    push_rows = ''.join(push_groups)
    body = f'''<div class="hero"><div><p class="eyebrow">ZIRCON / QA ARCHIVE</p><h1>测试进度与证据</h1>
<p>查看测试计划、模块状态、最近代码推送和每轮验收截图。</p></div>
<nav aria-label="页面导航"><a href="#pushes">最近推送</a><a href="#progress">项目进度</a><a href="#reports">报告与截图</a><a href="#plans">测试计划</a></nav></div>
<section id="pushes" class="push-section"><div class="section-heading"><div><p class="eyebrow">PUBLIC ACTIVITY</p><h2>最近推送</h2></div><small>两仓库各列最近 8 次提交。只显示提交摘要、时间和短 SHA；不显示作者或正文。看板每半小时及每天 01:00 JST 自动刷新。</small></div><div class="push-groups">{push_rows}</div></section>
<div class="stats"><div><b>{len(roadmap['modules'])}</b><span>计划模块</span></div><div><b>{totals['passed']}</b><span>完成验收</span></div><div><b>{totals['blocked']}</b><span>受阻模块</span></div><div><b>{len(reports)}</b><span>公开记录</span></div></div>
<section class="notice"><h2>测试环境提醒</h2>{environment}<small>状态记录于 {ESC(roadmap['as_of'])} · 网站生成于 {now}</small></section>
<section id="reports"><h2>最近验收与证据</h2><div class="filters" hidden><label>搜索报告 <input type="search" placeholder="标题、用例或模块" id="search"></label><label>结果 <select id="status"><option value="">全部</option>{selected}</select></label></div><p id="empty" hidden>没有符合筛选的报告。</p><div class="cards">{cards}</div></section>
<div class="columns"><section id="progress"><h2>M00–M16 验收计划</h2><ul class="modules">{module_html}</ul></section>
<section id="plans"><h2>测试计划与复测步骤</h2><ul class="plans">{plan_html}</ul></section></div>'''
    (output / 'index.html').write_text(page('测试进度与证据', body, enhanced=True))
    print(f'{len(reports)} reports, {len(plans)} plans, {sum(entries[p]["images"] for p in reports)} report image references')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    build(parser.parse_args().output)
