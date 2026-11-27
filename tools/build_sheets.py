#!/usr/bin/env python3
"""README에 쓰는 도면(SVG)을 만든다.

    pip install fonttools brotli
    python tools/build_sheets.py

글꼴은 처음 실행할 때 tools/.fonts 에 내려받고(git 제외),
각 SVG에는 그 도면에 쓰인 글자만 잘라 WOFF2로 넣는다.
  - IBM Plex Sans KR (OFL)            : 한글, 본문
  - osifont (LGPL3 + font exception)  : ISO 3098 제도 글씨, 숫자와 주석
"""
import base64
import io
import pathlib
import urllib.request
from xml.sax.saxutils import escape

from fontTools import subset
from fontTools.ttLib import TTFont

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "sheets"
FONT_DIR = HERE / ".fonts"
GF = "https://github.com/google/fonts/raw/main/ofl/ibmplexsanskr/"
FONT_SRC = {
    "P": ("IBMPlexSansKR-Regular.ttf", GF + "IBMPlexSansKR-Regular.ttf"),
    "B": ("IBMPlexSansKR-SemiBold.ttf", GF + "IBMPlexSansKR-SemiBold.ttf"),
    "O": ("osifont-lgpl3fe.ttf", "https://github.com/hikikomori82/osifont/raw/master/osifont-lgpl3fe.ttf"),
}
FAMILY = {"P": "p", "B": "b", "O": "o"}

PAPER = "#1D3F6E"   # 청사진 바탕
CHALK = "#F1F5FA"   # 선과 글씨
FADE = "#A6BDD8"    # 보조선, 주석
RED = "#FF7A66"     # 도장에만

W = 880
M_OUT, M_IN = 12, 26

_fonts = {}


def font(key):
    if key not in _fonts:
        name, url = FONT_SRC[key]
        path = FONT_DIR / name
        if not path.exists():
            FONT_DIR.mkdir(parents=True, exist_ok=True)
            urllib.request.urlretrieve(url, path)
        _fonts[key] = TTFont(path)
    return _fonts[key]


def has_glyph(key, ch):
    return ord(ch) in font(key).getBestCmap()


def measure(s, key, size, ls=0.0):
    total = 0.0
    for ch in s:
        k = key if has_glyph(key, ch) else "P"
        f = font(k)
        g = f.getBestCmap().get(ord(ch))
        total += (f["hmtx"][g][0] / f["head"].unitsPerEm) if g else 0.5
    return total * size + ls * size * max(len(s) - 1, 0)


def f1(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


class Sheet:
    def __init__(self, h, title, animate=False):
        self.h = h
        self.title = title
        self.animate = animate
        self.body = []
        self.used = {"P": set(), "B": set(), "O": set()}

    # ── 기본 도형 ────────────────────────────────────────────
    def add(self, s):
        self.body.append(s)

    def text(self, x, y, s, f="P", size=14, color=CHALK, anchor="start", ls=0.0, cls="", extra=""):
        self.used[f].update(s)
        if f != "P":
            self.used["P"].update(ch for ch in s if not has_glyph(f, ch))
        a = [f'x="{f1(x)}"', f'y="{f1(y)}"', f'font-size="{size}"', f'fill="{color}"']
        if anchor != "start":
            a.append(f'text-anchor="{anchor}"')
        if ls:
            a.append(f'letter-spacing="{ls}em"')
        c = (FAMILY[f] + " " + cls).strip()
        self.add(f'<text class="{c}" {" ".join(a)}{extra}>{escape(s)}</text>')

    def path(self, d, color=CHALK, w=1.2, dash=None, fill="none", cls="", ms=None, me=None, extra=""):
        a = [f'd="{d}"', f'stroke="{color}"', f'stroke-width="{w}"', f'fill="{fill}"']
        if dash:
            a.append(f'stroke-dasharray="{dash}"')
        if "plot" in cls:
            a.append('pathLength="1"')
            a.append(f'class="{cls}"')
        if ms:
            a.append(f'marker-start="url(#{ms})"')
        if me:
            a.append(f'marker-end="url(#{me})"')
        self.add(f'<path {" ".join(a)}{extra}/>')

    def line(self, x1, y1, x2, y2, **kw):
        self.path(f"M{f1(x1)} {f1(y1)}L{f1(x2)} {f1(y2)}", **kw)

    def poly(self, pts, **kw):
        self.path("M" + "L".join(f"{f1(x)} {f1(y)}" for x, y in pts), **kw)

    def rect(self, x, y, rw, rh, **kw):
        self.path(f"M{f1(x)} {f1(y)}h{f1(rw)}v{f1(rh)}h{f1(-rw)}z", **kw)

    # ── 도면 요소 ────────────────────────────────────────────
    def frame(self):
        h, plot = self.h, ("plot" if self.animate else "")
        self.add(f'<rect width="{W}" height="{h}" fill="{PAPER}"/>')
        self.add('<rect width="100%" height="100%" fill="url(#g)"/><rect width="100%" height="100%" fill="url(#G)"/>')
        self.rect(M_OUT, M_OUT, W - 2 * M_OUT, h - 2 * M_OUT, color=FADE, w=0.8, cls=plot)
        self.rect(M_IN, M_IN, W - 2 * M_IN, h - 2 * M_IN, w=1.6, cls=plot)
        nx = 8
        zw = (W - 2 * M_IN) / nx
        for i in range(nx):
            cx = M_IN + (i + 0.5) * zw
            self.text(cx, M_OUT + 10.5, str(i + 1), "O", 10, FADE, "middle")
            self.text(cx, h - M_OUT - 3.5, str(i + 1), "O", 10, FADE, "middle")
            if i:
                x = M_IN + i * zw
                self.line(x, M_OUT, x, M_IN, color=FADE, w=0.8)
                self.line(x, h - M_IN, x, h - M_OUT, color=FADE, w=0.8)
        ny = max(2, round((h - 2 * M_IN) / 110))
        zh = (h - 2 * M_IN) / ny
        for j in range(ny):
            cy = M_IN + (j + 0.5) * zh + 3.5
            letter = "ABCDEFGH"[j]
            self.text((M_OUT + M_IN) / 2, cy, letter, "O", 10, FADE, "middle")
            self.text(W - (M_OUT + M_IN) / 2, cy, letter, "O", 10, FADE, "middle")
            if j:
                y = M_IN + j * zh
                self.line(M_OUT, y, M_IN, y, color=FADE, w=0.8)
                self.line(W - M_IN, y, W - M_OUT, y, color=FADE, w=0.8)

    def node(self, x, y, w, h, title, subs=(), kind="solid", size=14):
        if kind == "doc":  # 접힌 모서리: 모델 파일
            k = 12
            self.path(f"M{x} {y}h{w - k}l{k} {k}v{h - k}h{-w}z", fill=PAPER, w=1.3)
            self.path(f"M{x + w - k} {y}v{k}h{k}", w=1.0)
        else:
            self.rect(x, y, w, h, fill=PAPER, w=1.3, dash="5 3" if kind == "ext" else None)
        ty = y + 20 if subs else y + h / 2 + 5
        self.text(x + 10, ty, title, "P", size)
        for i, s in enumerate(subs):
            self.text(x + 10, ty + 17 + i * 15, s, "O", 12.5, FADE)

    def arrow(self, pts, dashed=False, both=False, head=True):
        self.poly(pts, w=1.2, dash="5 3" if dashed else None,
                  me="ah" if head else None, ms="ah" if both else None)

    def label(self, x, y, s, anchor="middle", color=FADE):
        self.text(x, y, s, "P", 11.5, color, anchor)

    def boundary(self, x, y, bw, bh, label, right=False):
        self.rect(x, y, bw, bh, color=FADE, w=1.0, dash="12 3 2 3")
        if right:
            self.text(x + bw - 6, y - 6, label, "P", 11.5, FADE, "end")
        else:
            self.text(x + 6, y - 6, label, "P", 11.5, FADE)

    def balloon(self, cx, cy, n, r=10):
        self.add(f'<circle cx="{f1(cx)}" cy="{f1(cy)}" r="{r}" fill="{PAPER}" stroke="{CHALK}" stroke-width="1.1"/>')
        self.text(cx, cy + 4, str(n), "O", 11.5, CHALK, "middle")

    def triangle(self, cx, cy, n, s=17):
        hh = s * 0.87
        self.path(f"M{f1(cx)} {f1(cy - hh * 0.62)}L{f1(cx + s / 2)} {f1(cy + hh * 0.38)}"
                  f"L{f1(cx - s / 2)} {f1(cy + hh * 0.38)}z", w=1.0)
        self.text(cx, cy + 4.6, str(n), "O", 9.5, CHALK, "middle")

    def stamp(self, cx, cy, label, size=16, angle=-6):
        ls = 0.12
        w = measure(label, "B", size, ls) + 30
        h = size + 20
        self.add(f'<g transform="rotate({angle} {f1(cx)} {f1(cy)})" opacity=".94">')
        self.rect(cx - w / 2, cy - h / 2, w, h, color=RED, w=2.0)
        self.rect(cx - w / 2 + 4, cy - h / 2 + 4, w - 8, h - 8, color=RED, w=0.9)
        self.text(cx + size * ls / 2, cy + size * 0.36, label, "B", size, RED, "middle", ls)
        self.add("</g>")

    def table(self, x, y, w, rows, label_size=10.5, cls=""):
        """rows: [(height, [(label, lines, font, size, width_fraction), ...]), ...]"""
        total = sum(r[0] for r in rows)
        self.rect(x, y, w, total, w=1.4, fill=PAPER, cls=cls)
        cells = {}
        cy = y
        for ri, (rh, row) in enumerate(rows):
            if ri:
                self.line(x, cy, x + w, cy, w=0.9, cls=cls)
            cx = x
            for ci, (lab, lines, fnt, size, frac) in enumerate(row):
                cw = w * frac
                if ci:
                    self.line(cx, cy, cx, cy + rh, w=0.9, cls=cls)
                if lab:
                    self.text(cx + 8, cy + 14, lab, "P", label_size, FADE)
                base = cy + (17 if lab else 6) + size * 1.05
                for li, s in enumerate(lines):
                    self.text(cx + 8, base + li * size * 1.42, s, fnt, size)
                cells[lab] = (cx, cy, cw, rh)
                cx += cw
            cy += rh
        return cells

    # ── 출력 ────────────────────────────────────────────────
    def font_css(self):
        out = []
        for key, chars in self.used.items():
            chars = set(chars) | {" "}
            if len(chars) <= 1 and key != "P":
                continue
            opts = subset.Options()
            opts.flavor = "woff2"
            opts.layout_features = ["*"]
            opts.name_IDs = []
            opts.notdef_outline = True
            sub = subset.Subsetter(opts)
            f = TTFont(FONT_DIR / FONT_SRC[key][0])
            sub.populate(unicodes={ord(c) for c in chars})
            sub.subset(f)
            buf = io.BytesIO()
            f.flavor = "woff2"
            f.save(buf)
            b64 = base64.b64encode(buf.getvalue()).decode()
            out.append(f"@font-face{{font-family:{key}x;src:url(data:font/woff2;base64,{b64}) format('woff2')}}")
        return "".join(out)

    def save(self, name):
        css = (
            self.font_css()
            + ".p{font-family:Px,sans-serif}.b{font-family:Bx,Px,sans-serif}.o{font-family:Ox,Px,sans-serif}"
            "@keyframes plot{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}"
            "@keyframes ink{from{opacity:0}to{opacity:1}}"
            ".plot{stroke-dasharray:1;animation:plot 1.5s cubic-bezier(.55,0,.25,1) both}"
            ".ink{animation:ink .9s ease-out both}"
            ".d1{animation-delay:.5s}.d2{animation-delay:1.1s}.d3{animation-delay:1.6s}"
            "@media (prefers-reduced-motion:reduce){.plot,.ink{animation:none}}"
        )
        defs = (
            f'<pattern id="g" width="10" height="10" patternUnits="userSpaceOnUse">'
            f'<path d="M10 0H0V10" fill="none" stroke="{CHALK}" stroke-opacity=".05"/></pattern>'
            f'<pattern id="G" width="50" height="50" patternUnits="userSpaceOnUse">'
            f'<path d="M50 0H0V50" fill="none" stroke="{CHALK}" stroke-opacity=".09"/></pattern>'
            f'<marker id="ah" viewBox="0 0 12 8" refX="12" refY="4" markerWidth="12" markerHeight="8" '
            f'markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M0 1.2L12 4L0 6.8z" fill="{CHALK}"/></marker>'
        )
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {self.h}" width="{W}" height="{self.h}" '
            f'role="img" aria-labelledby="t"><title id="t">{escape(self.title)}</title>'
            f"<style>{css}</style><defs>{defs}</defs>" + "".join(self.body) + "</svg>"
        )
        OUT.mkdir(exist_ok=True)
        (OUT / name).write_text(svg, encoding="utf-8")
        print(f"{name:28s} {len(svg) / 1024:6.1f} KB")


# ═════════════════════════════════════════════════════════════
# 00 표제: 이름, 경력 치수선, 개정 이력, 표제란
# ═════════════════════════════════════════════════════════════
def sheet_title():
    s = Sheet(430, "김찬호 Kim Chanho, Java와 Spring 백엔드 개발자. 프로필 표제 도면", animate=True)
    s.frame()
    x0 = 62
    s.text(x0, 140, "김찬호", "B", 76, cls="ink d1")
    s.text(x0 + 3, 178, "Kim Chanho", "O", 24, FADE, cls="ink d1")
    s.text(x0, 234, "설계를 먼저 그리고, 코드는 그다음에 씁니다.", "P", 22, cls="ink d2")
    s.text(x0, 266, "Java와 Spring으로 백엔드를 만듭니다.", "P", 15, FADE, cls="ink d2")
    s.text(x0, 289, "학원 관리 서비스와 강사 커뮤니티를 직접 만들어 운영하고 있습니다.", "P", 15, FADE, cls="ink d2")

    # 경력 치수선
    xa, xb, yd = x0, 512, 346
    s.line(xa, 318, xa, yd + 12, w=0.9, cls="plot")
    s.line(xb, 318, xb, yd + 12, w=0.9, cls="plot")
    s.add('<g class="ink d3">')
    s.line(xa, yd, xb, yd, w=1.1, ms="ah", me="ah")
    s.text((xa + xb) / 2, yd - 8, "2022 – 2026", "O", 17, CHALK, "middle")
    s.text((xa + xb) / 2, yd + 26, "비전공에서 시작해 백엔드까지", "P", 13, FADE, "middle")
    s.add("</g>")

    # 개정 이력
    rx, rw = 566, W - M_IN - 566
    revs = [
        (6, "2026", "EduEdit, 쌤마당 운영 시작"),
        (5, "2025", "항해 플러스 백엔드 수료"),
        (4, "2024", "인프런 스프링부트 로드맵"),
        (3, "2023", "감상회(Filmo) 개발 시작"),
        (2, "2023", "TDD 스터디"),
        (1, "2022", "첫 팀 프로젝트 '풍선' 배포"),
    ]
    rh, top = 25, M_IN
    s.rect(rx, top, rw, rh * (len(revs) + 1), w=1.4, fill=PAPER, cls="plot")
    c1, c2 = rx + 40, rx + 92
    s.line(c1, top, c1, top + rh * (len(revs) + 1), w=0.9, cls="plot")
    s.line(c2, top, c2, top + rh * (len(revs) + 1), w=0.9, cls="plot")
    s.text(rx + 20, top + 17, "개정", "P", 10.5, FADE, "middle")
    s.text((c1 + c2) / 2, top + 17, "일자", "P", 10.5, FADE, "middle")
    s.text(c2 + 9, top + 17, "내용", "P", 10.5, FADE)
    for i, (n, year, what) in enumerate(revs):
        y = top + rh * (i + 1)
        s.line(rx, y, rx + rw, y, w=0.9 if i == 0 else 0.6, color=CHALK if i == 0 else FADE)
        s.triangle(rx + 20, y + rh / 2, n)
        s.text((c1 + c2) / 2, y + 17, year, "O", 13, CHALK, "middle")
        s.text(c2 + 9, y + 17, what, "P", 12.5)

    # 표제란
    tb_rows = [
        (44, [("도면명", ["프로필"], "B", 16, 1.0)]),
        (42, [("작성", ["K-CHANHO"], "O", 14, 0.55), ("일자", ["2026.11"], "O", 14, 0.45)]),
        (42, [("분야", ["백엔드, Java와 Spring"], "P", 13, 1.0)]),
        (42, [("도면 번호", ["KCH-00"], "O", 14, 0.55), ("척도", ["1:1"], "O", 14, 0.45)]),
    ]
    total = sum(r[0] for r in tb_rows)
    s.table(rx, s.h - M_IN - total, rw, tb_rows, cls="plot")
    s.save("00-title.svg")


# ═════════════════════════════════════════════════════════════
# 01 표준 구성도 + 부품표
# ═════════════════════════════════════════════════════════════
BOM = [
    ("언어", "Java 17, 21, 25"),
    ("프레임워크", "Spring Boot 3, 4"),
    ("보안, 인증", "Spring Security, Keycloak, OAuth2"),
    ("영속성", "JPA, QueryDSL, Flyway"),
    ("구조", "Spring Modulith, ElastiCORE DSL"),
    ("배치", "Spring Batch, Quartz"),
    ("데이터베이스", "PostgreSQL, MySQL"),
    ("캐시, 락", "Redis, Redisson"),
    ("메시징", "Kafka"),
    ("테스트", "JUnit 5, Testcontainers, Playwright"),
    ("배포, 관측", "Docker, Caddy, AWS, Prometheus"),
    ("화면", "React, Vue 3, TypeScript"),
]


def sheet_stack():
    s = Sheet(476, "표준 구성도와 부품표: 화면, 관문, 애플리케이션, 데이터 계층과 사용하는 기술 12가지")
    s.frame()

    # 부품표
    bx = 522
    bw = W - M_IN - bx
    rh = 28
    top = M_IN
    cols = [bx, bx + 40, bx + 128, bx + bw]
    s.rect(bx, top, bw, rh * (len(BOM) + 1), w=1.4, fill=PAPER)
    for c in cols[1:-1]:
        s.line(c, top, c, top + rh * (len(BOM) + 1), w=0.9)
    s.text(bx + 20, top + 18, "번호", "P", 10.5, FADE, "middle")
    s.text(cols[1] + 9, top + 18, "품명", "P", 10.5, FADE)
    s.text(cols[2] + 9, top + 18, "규격", "P", 10.5, FADE)
    spec_w = cols[3] - cols[2] - 16
    for i, (name, spec) in enumerate(BOM):
        y = top + rh * (i + 1)
        s.line(bx, y, bx + bw, y, w=0.9 if i == 0 else 0.6, color=CHALK if i == 0 else FADE)
        s.balloon(bx + 20, y + rh / 2, i + 1, r=9)
        s.text(cols[1] + 9, y + 18.5, name, "P", 12.5)
        size = 13
        while measure(spec, "O", size) > spec_w and size > 10.5:
            size -= 0.25
        s.text(cols[2] + 9, y + 18.5, spec, "O", size)
    ty = top + rh * (len(BOM) + 1)
    rest = s.h - M_IN - ty
    s.table(bx, ty, bw, [(rest, [("도면명", ["표준 구성도"], "B", 15, 0.6),
                                 ("도면 번호", ["KCH-01"], "O", 14, 0.4)])])

    # 구성도: 위에서 아래로 요청이 내려가는 단면
    L, R, CX = 76, 440, 168     # 층 좌우, 부품 시작 x
    floors = [
        ("화면", 46, 60, [("웹 화면", 12, 112)]),
        ("관문", 120, 60, [("리버스 프록시, 컨테이너", 11, 196)]),
        ("애플리케이션", 194, 150, None),
        ("데이터", 358, 76, [("데이터베이스", 7, 100), ("캐시, 락", 8, 72), ("메시징", 9, 64)]),
    ]
    for name, y, h, comps in floors:
        s.rect(L, y, R - L, h, w=1.0, color=FADE)
        s.text(L + 10, y + 18, name, "P", 11.5, FADE)
        if comps:
            cx = CX
            for title, n, w in comps:
                bh = 34
                by = y + (h - bh) / 2 + 5
                s.node(cx, by, w, bh, title, size=13)
                s.balloon(cx + w, by, n, r=9)
                cx += w + 14

    # 애플리케이션 층 내부
    ay = 194
    s.node(CX, ay + 16, 258, 120, "", size=13)
    s.balloon(CX + 258, ay + 16, 2, r=9)
    s.text(CX + 12, ay + 38, "Spring Boot", "O", 15)
    jx = CX + 14 + measure("Spring Boot", "O", 15)
    s.text(jx, ay + 38, "on Java", "O", 13, FADE)
    s.balloon(jx + measure("on Java", "O", 13) + 14, ay + 33, 1, r=9)
    inner = [("보안, 인증", 3), ("영속성", 4), ("모듈 구조", 5), ("배치", 6)]
    for i, (title, n) in enumerate(inner):
        ix = CX + 12 + (i % 2) * 122
        iy = ay + 54 + (i // 2) * 40
        s.node(ix, iy, 106, 28, title, size=12.5)
        s.balloon(ix + 106, iy, n, r=9)

    # 테스트: 관문부터 데이터까지 걸치는 세로 띠
    tx, tw, t0, t1 = R + 14, 24, 128, 428
    s.rect(tx, t0, tw, t1 - t0, w=1.2, fill=PAPER, dash="5 3")
    mid = (t0 + t1) / 2
    s.add(f'<g transform="rotate(-90 {tx + tw / 2} {mid})">')
    s.text(tx + tw / 2, mid + 4.5, "테스트", "P", 12, CHALK, "middle")
    s.add("</g>")
    s.balloon(tx + tw, t0, 10, r=9)

    # 요청 흐름 화살표
    s.arrow([(54, 50), (54, 430)])
    s.add('<g transform="rotate(-90 41 240)">')
    s.text(41, 244, "요청", "P", 11.5, FADE, "middle")
    s.add("</g>")
    s.save("01-stack.svg")


# ═════════════════════════════════════════════════════════════
# 02~07 프로젝트 도면
# ═════════════════════════════════════════════════════════════
H = 340
TBX = W - M_IN - 254
TBW = W - M_IN - TBX


def project(fname, title, num, name, summary, status, period, address, repo, draw):
    s = Sheet(H, title)
    s.frame()
    name_size = 21
    while measure(name, "B", name_size) > TBW - 18:
        name_size -= 1
    rows = [
        (56, [("프로젝트", [name], "B", name_size, 1.0)]),
        (62, [("개요", summary, "P", 12.5, 1.0)]),
        (48, [("상태", [], "P", 13, 0.5), ("기간", [period], "O", 13, 0.5)]),
        (38, [("주소", [address], "O" if "." in address else "P", 13, 1.0)]),
        (38, [("저장소", [repo], "P", 12.5, 1.0)]),
    ]
    used = sum(r[0] for r in rows)
    rows.append((H - 2 * M_IN - used, [("도면 번호", [num], "O", 13, 0.5), ("작성", ["K-CHANHO"], "O", 13, 0.5)]))
    cells = s.table(TBX, M_IN, TBW, rows)
    draw(s)
    cx, cy, cw, ch = cells["상태"]
    s.stamp(cx + cw / 2 + 8, cy + ch / 2 + 7, status, size=14, angle=-5)
    s.save(fname)


def d_eduedit(s):
    s.boundary(190, 74, 388, 210, "AWS EC2, Docker Compose")
    s.node(46, 90, 116, 50, "직원용 PC 웹", ["React 19"])
    s.node(46, 156, 116, 50, "모바일 웹", ["PWA"])
    s.node(46, 222, 116, 50, "운영자 웹", ["Ant Design"])
    s.node(206, 156, 74, 50, "관문", ["Caddy"])
    s.node(304, 134, 126, 94, "API 서버", ["Spring Boot 4.1", "Spring Modulith", "Java 25"])
    s.node(454, 96, 116, 50, "데이터베이스", ["PostgreSQL RLS"])
    s.node(454, 216, 116, 50, "인증", ["Keycloak"])
    s.arrow([(162, 115), (178, 115), (178, 181)], head=False)
    s.arrow([(162, 247), (178, 247), (178, 181)], head=False)
    s.arrow([(162, 181), (206, 181)])
    s.arrow([(280, 181), (304, 181)])
    s.arrow([(430, 158), (442, 158), (442, 121), (454, 121)])
    s.arrow([(430, 204), (442, 204), (442, 241), (454, 241)])


def d_ssaemmadang(s):
    s.node(46, 56, 140, 50, "모델 YAML", ["ElastiCORE 3.0"], kind="doc")
    s.node(46, 178, 120, 66, "웹", ["React Router 7", "SSR, PWA"])
    s.boundary(186, 154, 392, 120, "서버 한 대, Docker Compose", right=True)
    s.node(202, 186, 74, 50, "관문", ["Caddy"])
    s.node(300, 174, 122, 74, "API 서버", ["Spring Boot 4", "생성된 코드"])
    s.node(450, 186, 120, 50, "데이터베이스", ["PostgreSQL"])
    s.node(450, 56, 120, 50, "소셜 로그인", ["Kakao, Naver"], kind="ext")
    s.arrow([(186, 72), (340, 72), (340, 174)], dashed=True)
    s.label(262, 66, "Java 코드 생성")
    s.arrow([(96, 106), (96, 178)], dashed=True)
    s.label(104, 146, "TS 클라이언트 생성", anchor="start")
    s.arrow([(166, 211), (202, 211)])
    s.arrow([(276, 211), (300, 211)])
    s.arrow([(422, 211), (450, 211)])
    s.arrow([(392, 174), (392, 81), (450, 81)])


def d_realestate(s):
    s.node(46, 62, 104, 50, "스케줄", ["Quartz"])
    s.node(178, 62, 132, 50, "실거래 수집", ["Spring Batch"])
    s.node(446, 54, 124, 66, "데이터베이스", ["PostgreSQL", "Flyway"])
    s.node(46, 196, 104, 50, "웹", ["Vue 3, Pinia"])
    s.node(178, 188, 132, 66, "API 서버", ["Spring Boot", "OAuth2 로그인"])
    s.node(446, 196, 124, 66, "알림", ["신규 실거래", "가격 변동"])
    s.arrow([(150, 87), (178, 87)])
    s.arrow([(310, 87), (446, 87)])
    s.label(378, 80, "저장")
    s.arrow([(150, 221), (178, 221)], both=True)
    s.arrow([(310, 206), (414, 206), (414, 108), (446, 108)])
    s.arrow([(508, 120), (508, 196)])
    s.label(516, 162, "변동 감지", anchor="start")


def d_trading(s):
    s.boundary(46, 82, 344, 186, "데스크톱 앱")
    s.node(62, 112, 106, 66, "콘솔 화면", ["React, Vite"])
    s.node(244, 104, 130, 82, "API 서버", ["Spring Boot 4.1", "Java 21"])
    s.node(244, 202, 130, 50, "로컬 저장", ["PBKDF2 해시"])
    s.node(450, 112, 120, 66, "토스증권", ["Open API"], kind="ext")
    s.arrow([(168, 145), (244, 145)], both=True)
    s.label(206, 138, "같은 출처")
    s.arrow([(309, 186), (309, 202)])
    s.arrow([(374, 145), (450, 145)])
    s.label(412, 138, "토큰 캐시")


def d_ecommerce(s):
    s.node(46, 128, 112, 66, "요청", ["쿠폰 발급", "주문, 잔액 충전"])
    s.node(188, 110, 132, 102, "API 서버", ["Spring Boot", "JPA", "Java 17"])
    s.boundary(352, 56, 226, 236, "Testcontainers로 통합 테스트")
    s.node(368, 70, 196, 50, "데이터베이스", ["MySQL, 낙관적·비관적 락"])
    s.node(368, 136, 196, 50, "Redis", ["Redisson 분산 락, 캐시"])
    s.node(368, 202, 196, 66, "Kafka", ["쿠폰 발급 큐", "coupon-issue"])
    s.arrow([(158, 161), (188, 161)])
    s.arrow([(320, 140), (340, 140), (340, 95), (368, 95)])
    s.arrow([(320, 161), (368, 161)])
    s.arrow([(320, 182), (340, 182), (340, 235), (368, 235)])


def d_filmo(s):
    s.node(46, 140, 104, 50, "화면", ["JWT 인증"])
    s.node(178, 102, 138, 126, "API 서버", ["Spring Boot 3", "Spring Security", "WebSocket 알림", "Java 17"])
    s.node(380, 52, 190, 46, "데이터베이스", ["MySQL, QueryDSL"])
    s.node(380, 112, 190, 46, "Redis", ["조회수 집계, 스케줄러 반영"])
    s.node(380, 172, 190, 46, "AWS S3", ["이미지 저장"])
    s.node(380, 232, 190, 46, "TMDB API", ["영화 검색"], kind="ext")
    s.arrow([(150, 165), (178, 165)])
    s.arrow([(316, 165), (348, 165)], head=False)
    s.line(348, 75, 348, 255, w=1.2)
    for y in (75, 135, 195, 255):
        s.arrow([(348, y), (380, y)])


def main():
    sheet_title()
    sheet_stack()
    project("02-eduedit.svg", "EduEdit 구성도: 직원용, 모바일, 운영자 웹이 Caddy를 거쳐 Spring Boot API와 PostgreSQL, Keycloak에 연결",
            "KCH-02", "EduEdit", ["학원과 교습소를 위한", "수업 기록, 학부모 리포트, 수납"],
            "운영 중", "2026.09 –", "eduedit.kr", "비공개 (private)", d_eduedit)
    project("03-ssaemmadang.svg", "쌤마당 구성도: YAML 모델에서 Java API와 TypeScript 클라이언트를 생성, 서버 한 대에서 운영",
            "KCH-03", "쌤마당", ["강사, 교습소, 공부방 원장님이", "운영 이야기를 나누는 커뮤니티"],
            "운영 중", "2026.11 –", "ssaemmadang.com", "비공개 (private)", d_ssaemmadang)
    project("04-realestate.svg", "부동산 실거래가 추적 구성도: Quartz와 Spring Batch로 수집, 변동을 감지해 알림",
            "KCH-04", "부동산 실거래가 추적", ["관심 지역과 단지의 신규 실거래,", "가격 변동을 알려 주는 서비스"],
            "개발 중", "2026.06 –", "배포 전", "비공개 (private)", d_realestate)
    project("05-auto-trading.svg", "오토 트레이딩 구성도: 데스크톱 앱 안의 React 콘솔과 Spring Boot API가 토스증권 Open API와 통신",
            "KCH-05", "오토 트레이딩", ["토스증권 Open API로 계좌와", "보유 종목을 다루는 개인용 콘솔"],
            "개발 중", "2026.09 –", "로컬 실행", "비공개 (private)", d_trading)
    project("06-ecommerce.svg", "항해 플러스 이커머스 구성도: Spring Boot API와 MySQL, Redis, Kafka, Testcontainers 통합 테스트",
            "KCH-06", "항해 플러스 이커머스", ["동시성, 캐시, 메시징을 다룬", "이커머스 백엔드 과제"],
            "보관", "2025.07 – 09", "없음", "공개, K-CHANHO/hanghae99_2", d_ecommerce)
    project("07-filmo.svg", "감상회(Filmo) 구성도: Spring Boot API와 MySQL, Redis, S3, TMDB API",
            "KCH-07", "감상회 (Filmo)", ["영화 감상문을 쓰고 나누는", "SNS 서비스의 백엔드"],
            "보관", "2023.10 – 2025.02", "없음", "공개, K-CHANHO/Filmo", d_filmo)


if __name__ == "__main__":
    main()
