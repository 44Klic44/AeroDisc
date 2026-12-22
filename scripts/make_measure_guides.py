"""Генератор наглядных схем замеров поверх фото диска пользователя.

SVG пишутся в assets/img/measure_svg/, затем рендерятся в PNG скриптом
scripts/render_guides.ps1 (headless Chrome). Запуск:
    .\\.venv\\Scripts\\python.exe scripts\\make_measure_guides.py
"""
from __future__ import annotations

import base64
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
PHOTO = (ROOT / "assets" / "img" / "user_wheel.jpg").read_bytes()
DATA = "data:image/jpeg;base64," + base64.b64encode(PHOTO).decode("ascii")
OUT = ROOT / "assets" / "img" / "measure_svg"
OUT.mkdir(parents=True, exist_ok=True)

_clip_id = 0


def photo(x, y, w, h, crop=(0, 0, 697, 727), rx=26):
    """Фото пользователя, обрезанное crop=(cx, cy, cw, ch) в пикселях оригинала."""
    global _clip_id
    _clip_id += 1
    cid = f"pc{_clip_id}"
    cx, cy, cw, ch = crop
    return (
        f'<defs><clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/></clipPath></defs>'
        f'<g clip-path="url(#{cid})"><svg x="{x}" y="{y}" width="{w}" height="{h}" '
        f'viewBox="{cx} {cy} {cw} {ch}" preserveAspectRatio="xMidYMid slice">'
        f'<image href="{DATA}" x="0" y="0" width="697" height="727"/></svg></g>'
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="none" stroke="#ffffff" stroke-opacity=".16"/>'
    )


class M:
    """Пересчёт координат оригинала фото (697x727) в координаты холста."""

    def __init__(self, x, y, w, h, crop):
        self.x, self.y, self.crop = x, y, crop
        self.sx, self.sy = w / crop[2], h / crop[3]

    def P(self, ox, oy):
        return (self.x + (ox - self.crop[0]) * self.sx, self.y + (oy - self.crop[1]) * self.sy)

    def S(self, d):
        return d * self.sx


def frame(kicker, title, subtitle, body, foot):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="800" viewBox="0 0 1200 800">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#11151d"/><stop offset="1" stop-color="#07090d"/></linearGradient>
  <pattern id="grid" width="48" height="48" patternUnits="userSpaceOnUse"><path d="M48 0H0V48" fill="none" stroke="#fff" stroke-opacity=".045"/></pattern>
  <linearGradient id="steel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f2f5f9"/><stop offset=".45" stop-color="#c4ccd8"/><stop offset=".55" stop-color="#aeb8c6"/><stop offset="1" stop-color="#e3e8ef"/></linearGradient>
  <linearGradient id="steelH" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#f2f5f9"/><stop offset=".45" stop-color="#c4ccd8"/><stop offset=".55" stop-color="#aeb8c6"/><stop offset="1" stop-color="#e3e8ef"/></linearGradient>
  <linearGradient id="tape" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd84a"/><stop offset="1" stop-color="#f0b400"/></linearGradient>
  <linearGradient id="orange" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ff7a3d"/><stop offset="1" stop-color="#ff5a1f"/></linearGradient>
  <filter id="sh" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="0" dy="8" stdDeviation="10" flood-color="#000" flood-opacity=".55"/></filter>
  <marker id="arrO" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#ff7a3d"/></marker>
  <marker id="arrW" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#e9eef5"/></marker>
  <marker id="arrD" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#9aa5b5"/></marker>
</defs>
<style>
  text{{font-family:'Segoe UI',Arial,sans-serif}}
  .kick{{font-weight:800;font-size:13px;letter-spacing:2.6px;fill:#1b0b02}}
  .title{{font-weight:800;font-size:42px;fill:#f4f6fa;letter-spacing:-1.2px}}
  .sub{{font-weight:600;font-size:17px;fill:#98a2b3}}
  .h{{font-weight:700;font-size:17px;fill:#fff}}
  .n{{font-weight:500;font-size:14px;fill:#b7c0ce}}
  .tag{{font-weight:800;font-size:12px;letter-spacing:1.4px;fill:#ffb37e}}
  .num{{font-weight:800;font-size:15px;fill:#1b0b02}}
  .cap{{font-weight:700;font-size:14px;fill:#ffb37e}}
</style>
<rect width="1200" height="800" fill="url(#bg)"/>
<rect width="1200" height="800" fill="url(#grid)"/>
<rect x="48" y="38" width="{max(188, len(kicker) * 10 + 42)}" height="32" rx="16" fill="#ff6a2a"/>
<text x="{48 + max(188, len(kicker) * 10 + 42) / 2}" y="59" text-anchor="middle" class="kick">{kicker}</text>
<text x="48" y="116" class="title">{title}</text>
<text x="48" y="148" class="sub">{subtitle}</text>
{body}
<rect x="0" y="746" width="1200" height="54" fill="#07090c"/>
<line x1="0" y1="746" x2="1200" y2="746" stroke="#fff" stroke-opacity=".1"/>
<circle cx="58" cy="773" r="6" fill="#ff6a2a"/>
<text x="76" y="779" class="n" style="fill:#d5dbe5;font-weight:600">{foot}</text>
</svg>'''


def panel(x, y, w, h, title=None):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="24" fill="#ffffff" fill-opacity=".035" stroke="#ffffff" stroke-opacity=".09"/>'
    if title:
        s += f'<text x="{x + 26}" y="{y + 38}" class="tag">{title}</text>'
    return s


def chip(cx, cy, text, w=None, fill="#ff6a2a", fg="#1b0b02", r=15):
    w = w or (len(text) * 9 + 26)
    return (f'<rect x="{cx - w / 2}" y="{cy - r}" width="{w}" height="{2 * r}" rx="{r}" fill="{fill}"/>'
            f'<text x="{cx}" y="{cy + 5}" text-anchor="middle" class="num" style="fill:{fg}">{text}</text>')


def leader(px, py, tx, ty, color="#ff7a3d", elbow=None):
    pts = f"{tx} {ty}"
    if elbow:
        pts = f"{elbow[0]} {elbow[1]} {tx} {ty}"
    return (f'<circle cx="{px}" cy="{py}" r="7" fill="{color}" stroke="#0b0e13" stroke-width="2.5"/>'
            f'<polyline points="{px} {py} {pts}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linejoin="round" opacity=".95"/>')


def write(name, content):
    (OUT / f"{name}.svg").write_text(content, encoding="utf-8")


# --------------------------------------------------------------------------
# 02. Наружный диаметр кромки — два примера на фото пользователя
# --------------------------------------------------------------------------
def g02a():
    px, py, pw, ph = 56, 162, 560, 584
    m = M(px, py, pw, ph, (0, 0, 697, 727))
    ax, ay = m.P(14, 366)
    bx, by = m.P(690, 366)
    tape_top = ay - 15
    ticks = ""
    for i in range(0, 90):
        tx = ax + 18 + i * 6.0
        if tx > bx - 4:
            break
        long = i % 5 == 0
        ticks += f'<line x1="{tx:.1f}" y1="{tape_top}" x2="{tx:.1f}" y2="{tape_top + (16 if long else 9)}" stroke="#2a1d00" stroke-width="{2 if long else 1.4}" opacity=".8"/>'
        if i % 10 == 0 and i:
            ticks += f'<text x="{tx:.1f}" y="{tape_top + 30}" text-anchor="middle" style="font:700 11px Segoe UI;fill:#3a2900">{i}</text>'
    body = photo(px, py, pw, ph)
    body += (
        f'<rect x="{ax:.1f}" y="{tape_top}" width="{bx - ax:.1f}" height="34" rx="6" fill="url(#tape)" filter="url(#sh)"/>'
        f'<rect x="{ax - 14:.1f}" y="{tape_top - 4}" width="18" height="42" rx="3" fill="#d7dee8"/>'
        f'{ticks}'
        f'<line x1="{ax:.1f}" y1="{tape_top - 10}" x2="{bx:.1f}" y2="{tape_top - 10}" stroke="#ff7a3d" stroke-width="3" stroke-dasharray="10 7" marker-start="url(#arrO)" marker-end="url(#arrO)"/>'
        f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="11" fill="none" stroke="#ff7a3d" stroke-width="4"/>'
        f'<circle cx="{bx:.1f}" cy="{ay:.1f}" r="11" fill="none" stroke="#ff7a3d" stroke-width="4"/>'
        f'{chip(ax, ay - 70, "A")}{chip(bx, ay - 70, "B")}'
        # правая панель
        + panel(654, 166, 498, 360, "ПРИМЕР 1 · РУЛЕТКА")
        + '<text x="682" y="252" class="title" style="font-size:46px">D = ? мм</text>'
        + '<text x="682" y="286" class="n">Диаметр по наружной кромке обода</text>'
        + '<line x1="682" y1="306" x2="1124" y2="306" stroke="#fff" stroke-opacity=".1"/>'
        + '<text x="682" y="338" class="h" style="font-size:15px">Как мерить</text>'
        + '<text x="682" y="364" class="n">1. Рулетка проходит через центр диска.</text>'
        + '<text x="682" y="388" class="n">2. Ноль — на наружном крае кромки (A).</text>'
        + '<text x="682" y="412" class="n">3. Смотрите цифру на противоположной кромке (B).</text>'
        + '<text x="682" y="436" class="n">4. Повторите под другим углом и сверьте.</text>'
        + '<text x="682" y="480" class="cap">18″ → ориентир ≈ 490–500 мм по кромке</text>'
        + panel(654, 546, 498, 200, "ЧТО ЗАПИСАТЬ")
        + '<text x="682" y="622" class="n">• D кромки, мм (два замера)</text>'
        + '<text x="682" y="650" class="n">• Совпадает ли с маркировкой 8J×18 / 7.5J×18</text>'
        + '<text x="682" y="678" class="n">• Фото рулетки на фоне диска — видно цифры</text>'
        + '<text x="682" y="716" class="n" style="fill:#98a2b3">Точность ±1 мм достаточна.</text>'
    )
    write("g02a_diameter_tape", frame("ЗАМЕР 02 · ПРИМЕР 1", "Наружный диаметр кромки", "Рулетка через центр: от кромки до кромки", body,
                                       "Рулетка должна лежать ровно и проходить через центр. Замерьте дважды под разными углами."))


def g02b():
    px, py, pw, ph = 56, 162, 560, 584
    m = M(px, py, pw, ph, (0, 0, 697, 727))
    tx, ty = m.P(352, 30)
    bx, by = m.P(352, 701)
    cx = tx
    # вертикальный штангенциркуль: балка, губки, экран
    body = photo(px, py, pw, ph)
    body += (
        f'<rect x="{cx - 13:.1f}" y="{ty - 26:.1f}" width="26" height="{by - ty + 52:.1f}" rx="6" fill="url(#steelH)" filter="url(#sh)" stroke="#7b8798" stroke-width="1.5"/>'
        # верхняя неподвижная губка
        + f'<path d="M{cx - 13:.1f} {ty - 20:.1f} h-78 v26 h78 z" fill="url(#steel)" stroke="#7b8798" stroke-width="1.5"/>'
        + f'<path d="M{cx - 13:.1f} {ty - 20:.1f} h-30 v-34 h30 z" fill="url(#steel)" stroke="#7b8798" stroke-width="1.5"/>'
        # нижняя подвижная губка
        + f'<path d="M{cx - 13:.1f} {by + 12:.1f} h78 v-26 h-78 z" fill="url(#steel)" stroke="#7b8798" stroke-width="1.5" transform="rotate(180 {cx:.1f} {by:.1f})"/>'
        # экран
        + f'<rect x="{cx + 20:.1f}" y="{(ty + by) / 2 - 44:.1f}" width="138" height="62" rx="12" fill="#202631" stroke="#6d7788" stroke-width="1.5"/>'
        + f'<rect x="{cx + 34:.1f}" y="{(ty + by) / 2 - 30:.1f}" width="110" height="34" rx="5" fill="#9fb89a"/>'
        + f'<text x="{cx + 89:.1f}" y="{(ty + by) / 2 - 6:.1f}" text-anchor="middle" style="font:700 17px Consolas,monospace;fill:#16200f">D = ? мм</text>'
        + f'{chip(cx - 62, ty + 4, "1")}{chip(cx + 62, by - 2, "2")}'
        + panel(654, 166, 498, 580, "ПРИМЕР 2 · ШТАНГЕНЦИРКУЛЬ")
        + '<text x="682" y="246" class="h" style="font-size:21px">Губки — по наружной кромке</text>'
        + '<text x="682" y="276" class="n">Подойдёт большой штангенциркуль (до 500–600 мм)</text>'
        + '<text x="682" y="300" class="n">или рулетка из примера 1.</text>'
        + '<line x1="682" y1="322" x2="1124" y2="322" stroke="#fff" stroke-opacity=".1"/>'
        + '<text x="682" y="356" class="n"><tspan fill="#ffb37e" font-weight="800">1</tspan>  Верхняя губка — на верхнюю кромку обода.</text>'
        + '<text x="682" y="386" class="n"><tspan fill="#ffb37e" font-weight="800">2</tspan>  Подвижная губка — на нижнюю кромку.</text>'
        + '<text x="682" y="416" class="n"><tspan fill="#ffb37e" font-weight="800">3</tspan>  Диск держите ровно, губки не перекашивайте.</text>'
        + '<text x="682" y="446" class="n"><tspan fill="#ffb37e" font-weight="800">4</tspan>  Запишите показание с экрана/шкалы.</text>'
        + '<rect x="682" y="482" width="442" height="118" rx="16" fill="#ff6a2a" fill-opacity=".09" stroke="#ff6a2a" stroke-opacity=".32"/>'
        + '<text x="704" y="514" class="cap">ВАЖНО</text>'
        + '<text x="704" y="542" class="n" style="fill:#e7ecf3">Мерить именно по кромке обода, а не по шине</text>'
        + '<text x="704" y="566" class="n" style="fill:#e7ecf3">и не по лицевой плоскости спиц. Шина шире обода.</text>'
        + '<text x="682" y="646" class="n">Полученный D подставляем в модель:</text>'
        + '<text x="682" y="676" class="n" style="fill:#fff;font-weight:700;font-family:Consolas,monospace">LIP_R = D / 2</text>'
        + '<text x="682" y="706" class="n">Сейчас в черновике LIP_R = 245 мм (D ≈ 490).</text>'
    )
    write("g02b_diameter_caliper", frame("ЗАМЕР 02 · ПРИМЕР 2", "Наружный диаметр кромки", "Штангенциркуль: губки по наружному краю обода", body,
                                         "Если губок не хватает — используйте рулетку (пример 1). Точность ±1 мм."))


# --------------------------------------------------------------------------
# 04. Высота спиц — мостик из линейки + второй замер
# --------------------------------------------------------------------------
def g04a():
    px, py, pw, ph = 56, 162, 560, 584
    m = M(px, py, pw, ph, (0, 0, 697, 727))
    lx, ly = m.P(96, 250)
    rx_, _ = m.P(606, 250)
    # вертикальная линейка от мостика до спицы в точке (290, 335)
    vx, vy = m.P(290, 250)
    _, vy2 = m.P(290, 335)
    body = photo(px, py, pw, ph)
    # мостик-линейка
    body += f'<rect x="{lx:.1f}" y="{ly - 15:.1f}" width="{rx_ - lx:.1f}" height="30" rx="4" fill="url(#steel)" filter="url(#sh)" stroke="#7b8798" stroke-width="1.5"/>'
    for i in range(0, 84):
        tx = lx + 22 + i * 6.0
        if tx > rx_ - 14:
            break
        long = i % 5 == 0
        body += f'<line x1="{tx:.1f}" y1="{ly - 15:.1f}" x2="{tx:.1f}" y2="{ly - 15 + (14 if long else 8):.1f}" stroke="#37424f" stroke-width="1.5"/>'
    # вертикальная линейка
    body += f'<rect x="{vx - 12:.1f}" y="{vy:.1f}" width="24" height="{vy2 - vy + 8:.1f}" rx="3" fill="url(#steelH)" filter="url(#sh)" stroke="#7b8798" stroke-width="1.5"/>'
    for i in range(0, 16):
        ty = vy + 10 + i * 6.0
        if ty > vy2 - 2:
            break
        long = i % 5 == 0
        body += f'<line x1="{vx - 12:.1f}" y1="{ty:.1f}" x2="{vx - 12 + (13 if long else 8):.1f}" y2="{ty:.1f}" stroke="#37424f" stroke-width="1.5"/>'
    body += (
        f'<line x1="{vx + 20:.1f}" y1="{vy + 15:.1f}" x2="{vx + 20:.1f}" y2="{vy2:.1f}" stroke="#ff7a3d" stroke-width="3" marker-start="url(#arrO)" marker-end="url(#arrO)"/>'
        + f'<circle cx="{vx:.1f}" cy="{vy2:.1f}" r="7" fill="none" stroke="#ff7a3d" stroke-width="3"/>'
        + f'<text x="{vx + 32:.1f}" y="{(vy + vy2) / 2 + 5:.1f}" class="h" style="fill:#ffb37e;font-size:18px">h</text>'
        + chip(lx + 26, ly - 42, "1", 38)
        + chip(vx - 38, vy2 + 4, "2", 38)
        + panel(654, 166, 498, 580, "ПРИМЕР 1 · ЛИНЕЙКА-МОСТИК")
        + '<text x="682" y="246" class="h" style="font-size:21px">Два инструмента</text>'
        + '<text x="682" y="278" class="n"><tspan fill="#ffb37e" font-weight="800">1</tspan>  Ровная линейка или правило кладётся</text>'
        + '<text x="682" y="300" class="n">    на кромки обода поперёк центра (мостик).</text>'
        + '<text x="682" y="330" class="n"><tspan fill="#ffb37e" font-weight="800">2</tspan>  Второй линейкой или глубиномером</text>'
        + '<text x="682" y="352" class="n">    штангенциркуля меряем от мостика до поверхности спицы.</text>'
        + '<line x1="682" y1="374" x2="1124" y2="374" stroke="#fff" stroke-opacity=".1"/>'
        + '<text x="682" y="406" class="h" style="font-size:16px">Где мерить</text>'
        + '<text x="682" y="434" class="n">• У ступицы (рядом с болтами)</text>'
        + '<text x="682" y="460" class="n">• В середине каждой спицы</text>'
        + '<text x="682" y="486" class="n">• На кольце у кромки обода</text>'
        + '<text x="682" y="512" class="n">• Вдоль кромок спиц, где будут перемычки окон</text>'
        + '<rect x="682" y="540" width="442" height="102" rx="16" fill="#ff6a2a" fill-opacity=".09" stroke="#ff6a2a" stroke-opacity=".32"/>'
        + '<text x="704" y="572" class="cap">ЧТО ЗАПИСАТЬ</text>'
        + '<text x="704" y="598" class="n" style="fill:#e7ecf3">Максимальную высоту h спицы над кромкой обода,</text>'
        + '<text x="704" y="622" class="n" style="fill:#e7ecf3">мм. Это главный размер для зазора колпака.</text>'
        + '<text x="682" y="690" class="n" style="fill:#98a2b3">Мостик не должен опираться на спицу: только на кромки обода.</text>'
    )
    write("g04a_spoke_rulers", frame("ЗАМЕР 04 · ПРИМЕР 1", "Высота спиц над кромкой", "Линейка-мостик + вторая линейка или глубиномер", body,
                                     "Самая высокая точка может быть у ступицы или на кольце — замеряйте по всей длине спицы."))


def g04b():
    # профиль-разрез: мостик сверху, стрелки до поверхности спиц в 4 точках
    pts = [(200, 590), (265, 500), (360, 440), (470, 405), (545, 392), (600, 372), (655, 392), (730, 405), (840, 440), (935, 500), (1000, 590)]
    # гладкая кривая Катмулла-Рома по точкам
    def smooth(p):
        out = [f"M{p[0][0]} {p[0][1]}"]
        for i in range(len(p) - 1):
            p0 = p[i - 1] if i > 0 else p[i]
            p1, p2 = p[i], p[i + 1]
            p3 = p[i + 2] if i + 2 < len(p) else p2
            c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
            c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
            out.append(f"C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]} {p2[1]}")
        return " ".join(out)
    curve = smooth(pts)
    bridge_y = 300
    body = panel(48, 166, 1104, 560)
    # кромки обода
    body += (
        f'<rect x="150" y="{bridge_y}" width="54" height="330" rx="14" fill="#2a3442" stroke="#8fa0b5" stroke-opacity=".5"/>'
        + f'<rect x="996" y="{bridge_y}" width="54" height="330" rx="14" fill="#2a3442" stroke="#8fa0b5" stroke-opacity=".5"/>'
        + f'<text x="177" y="664" text-anchor="middle" class="n">кромка</text>'
        + f'<text x="1023" y="664" text-anchor="middle" class="n">кромка</text>'
        # тело спиц/диска
        + f'<path d="{curve} L1000 700 L200 700 Z" fill="#ff6a2a" fill-opacity=".12" stroke="#ff8f5a" stroke-width="5" stroke-linejoin="round"/>'
        # мостик
        + f'<rect x="128" y="{bridge_y - 14}" width="944" height="28" rx="6" fill="url(#steel)" stroke="#7b8798" stroke-width="1.5"/>'
    )
    for i in range(0, 110):
        tx = 150 + i * 8.4
        if tx > 1052:
            break
        long = i % 5 == 0
        body += f'<line x1="{tx:.1f}" y1="{bridge_y - 14}" x2="{tx:.1f}" y2="{bridge_y - 14 + (14 if long else 8)}" stroke="#37424f" stroke-width="1.5"/>'
    # стрелки замера
    ys = {300: 466, 455: 409, 600: 372, 745: 409, 900: 466}
    labels = {300: ("у кольца", "h1"), 455: ("середина", "h2"), 600: ("ступица", "h3"), 745: ("середина", "h2"), 900: ("у кольца", "h1")}
    for x, yend in ys.items():
        body += (f'<line x1="{x}" y1="{bridge_y + 16}" x2="{x}" y2="{yend - 4}" stroke="#ffb37e" stroke-width="2.5" stroke-dasharray="7 5" marker-end="url(#arrO)"/>'
                 f'<text x="{x}" y="{bridge_y - 30}" text-anchor="middle" class="cap">{labels[x][1]}</text>')
    body += (
        f'<text x="600" y="{bridge_y - 64}" text-anchor="middle" class="n">мостик = плоскость кромок обода (0 мм)</text>'
        + '<line x1="600" y1="300" x2="600" y2="356" stroke="#e9eef5" stroke-width="3" marker-end="url(#arrW)"/>'
        + '<text x="600" y="726" text-anchor="middle" class="n" style="fill:#e7ecf3">Стрелки h1…h3 — высота спицы от плоскости кромки до её поверхности. Нужен максимум.</text>'
    )
    write("g04b_spoke_profile", frame("ЗАМЕР 04 · ПРИМЕР 2", "Высота спиц над кромкой", "Разрез: где именно мерить и что такое максимум", body,
                                      "Максимальная высота спицы относительно кромки обода — главный размер для зазора колпака (нужно 2–3 мм запаса)."))


# --------------------------------------------------------------------------
# 05. Центральная часть — фото-крупняк + схема толщины
# --------------------------------------------------------------------------
def g05a():
    cx0, cy0, cw, ch = 225, 240, 260, 260
    px, py, pw, ph = 60, 160, 580, 580
    m = M(px, py, pw, ph, (cx0, cy0, cw, ch))
    p_bolt = m.P(355, 293)
    p_pad = m.P(315, 300)
    p_hole = m.P(418, 341)
    body = photo(px, py, pw, ph, (cx0, cy0, cw, ch))
    body += (
        leader(p_bolt[0], p_bolt[1], 648, 250, elbow=(620, 250))
        + leader(p_pad[0], p_pad[1], 648, 520, elbow=(620, 520))
        + leader(p_hole[0], p_hole[1], 648, 640, elbow=(620, 640))
        + f'<circle cx="{p_bolt[0]:.1f}" cy="{p_bolt[1]:.1f}" r="20" fill="none" stroke="#ff7a3d" stroke-width="3.5"/>'
        + f'<circle cx="{p_hole[0]:.1f}" cy="{p_hole[1]:.1f}" r="36" fill="none" stroke="#ff7a3d" stroke-width="3" stroke-dasharray="8 6"/>'
        + panel(672, 166, 480, 580, "ЧТО СНЯТЬ В ЦЕНТРЕ")
        + '<text x="700" y="250" class="h" style="font-size:21px">Четыре размера</text>'
        + '<text x="700" y="286" class="n"><tspan fill="#ffb37e" font-weight="800">A</tspan>  Ø болтового отверстия в диске</text>'
        + '<text x="700" y="316" class="n"><tspan fill="#ffb37e" font-weight="800">B</tspan>  Глубина отверстия / посадка головки</text>'
        + '<text x="700" y="346" class="n"><tspan fill="#ffb37e" font-weight="800">C</tspan>  Толщина центральной части — от площадки</text>'
        + '<text x="700" y="368" class="n">    под головку болта до плоскости ступицы (сзади)</text>'
        + '<text x="700" y="398" class="n"><tspan fill="#ffb37e" font-weight="800">D</tspan>  Высота центра над плоскостью кромки</text>'
        + '<line x1="700" y1="422" x2="1124" y2="422" stroke="#fff" stroke-opacity=".1"/>'
        + '<text x="700" y="454" class="h" style="font-size:16px">Где смотреть на фото</text>'
        + '<text x="700" y="484" class="n">— Сплошное оранжевое кольцо: отверстие под болт,</text>'
        + '<text x="700" y="506" class="n">   рядом с ним — площадка под головку.</text>'
        + '<text x="700" y="536" class="n">— Пунктир: соседнее отверстие, для сравнения.</text>'
        + '<text x="700" y="570" class="n">— Плоскость ступицы видна только с обратной</text>'
        + '<text x="700" y="592" class="n">   стороны: это плоское кольцо прилегания к диску.</text>'
        + '<rect x="700" y="618" width="424" height="102" rx="16" fill="#ff6a2a" fill-opacity=".09" stroke="#ff6a2a" stroke-opacity=".32"/>'
        + '<text x="722" y="648" class="cap">В МОДЕЛИ СЕЙЧАС</text>'
        + '<text x="722" y="674" class="n" style="fill:#e7ecf3">Толщина центра принята 18 мм, отверстие Ø26 мм —</text>'
        + '<text x="722" y="698" class="n" style="fill:#e7ecf3">это предположение. Заменим на ваши размеры.</text>'
    )
    write("g05a_center_photo", frame("ЗАМЕР 05 · ПРИМЕР 1", "Центральная часть и болтовые площадки", "Крупный план вашего диска: что снимать и мерить", body,
                                     "Сфотографируйте центр спереди и сзади. Болт выкрутите и сфотографируйте отдельно (замер 06)."))


def g05b():
    body = panel(48, 166, 1104, 560)
    # две плоскости
    x_hub, x_pad = 420, 640
    body += (
        f'<rect x="{x_hub}" y="340" width="{x_pad - x_hub}" height="250" rx="10" fill="#232c39" stroke="#8fa0b5" stroke-opacity=".55" stroke-width="2"/>'
        # отверстие под болт
        + f'<rect x="{x_pad - 140}" y="430" width="150" height="72" fill="#0c1016" stroke="#8fa0b5" stroke-opacity=".45" stroke-width="2"/>'
        + f'<path d="M{x_pad - 140} 430 h150 M{x_pad - 140} 502 h150" stroke="#0c1016" stroke-width="8"/>'
        + f'<line x1="{x_hub}" y1="300" x2="{x_hub}" y2="660" stroke="#e9eef5" stroke-width="3" stroke-dasharray="10 7"/>'
        + f'<line x1="{x_pad}" y1="300" x2="{x_pad}" y2="660" stroke="#ff7a3d" stroke-width="3" stroke-dasharray="10 7"/>'
        + f'<text x="{x_hub - 16}" y="690" text-anchor="end" class="n">плоскость ступицы</text>'
        + f'<text x="{x_pad + 16}" y="690" class="n">площадка под головку болта</text>'
    )
    # штангенциркуль над деталью
    beam_y = 268
    body += (
        f'<rect x="{x_hub - 40}" y="{beam_y - 12}" width="{x_pad - x_hub + 150}" height="24" rx="5" fill="url(#steel)" filter="url(#sh)" stroke="#7b8798" stroke-width="1.5"/>'
        + f'<path d="M{x_hub - 12} {beam_y + 12} h24 v40 h-24 z" fill="url(#steel)" stroke="#7b8798" stroke-width="1.5"/>'
        + f'<path d="M{x_pad - 12} {beam_y + 12} h24 v40 h-24 z" fill="url(#steel)" stroke="#7b8798" stroke-width="1.5"/>'
        + f'<rect x="{x_pad + 14}" y="{beam_y - 32}" width="110" height="48" rx="9" fill="#202631" stroke="#6d7788" stroke-width="1.5"/>'
        + f'<rect x="{x_pad + 24}" y="{beam_y - 22}" width="90" height="28" rx="4" fill="#9fb89a"/>'
        + f'<text x="{x_pad + 69}" y="{beam_y - 2}" text-anchor="middle" style="font:700 15px Consolas,monospace;fill:#16200f">T = ? мм</text>'
        + f'<line x1="{x_hub}" y1="312" x2="{x_pad}" y2="312" stroke="#ff7a3d" stroke-width="3" marker-start="url(#arrO)" marker-end="url(#arrO)"/>'
        + f'<text x="{(x_hub + x_pad) / 2}" y="330" text-anchor="middle" class="cap">T — толщина центральной части</text>'
    )
    # пояснения справа и снизу
    body += (
        panel(700, 430, 430, 272, "КАК МЕРИТЬ")
        + '<text x="728" y="502" class="n"><tspan fill="#ffb37e" font-weight="800">1</tspan>  Найдите с обратной стороны плоскую</text>'
        + '<text x="728" y="524" class="n">    площадку прилегания диска к ступице.</text>'
        + '<text x="728" y="552" class="n"><tspan fill="#ffb37e" font-weight="800">2</tspan>  Приложите штангенциркуль с лицевой</text>'
        + '<text x="728" y="574" class="n">    стороны к площадке вокруг болтового отверстия.</text>'
        + '<text x="728" y="602" class="n"><tspan fill="#ffb37e" font-weight="800">3</tspan>  Измерьте расстояние до ступичной</text>'
        + '<text x="728" y="624" class="n">    плоскости с обратной стороны (глубиномером</text>'
        + '<text x="728" y="646" class="n">    или через отверстие).</text>'
        + '<text x="728" y="680" class="n" style="fill:#98a2b3">Если не удобно — зажмите диск в тисках через дерево.</text>'
    )
    write("g05b_center_thickness", frame("ЗАМЕР 05 · ПРИМЕР 2", "Толщина центральной части", "От площадки под головку болта до плоскости ступицы", body,
                                         "Сейчас в модели T = 18 мм — предположение. После замера меняем PAD_THICK и длину стоек."))


# --------------------------------------------------------------------------
# 01. Маркировка на обратной стороне — две инфографики
# --------------------------------------------------------------------------
def spokes_back(cx, cy, r_out, r_hub, r_hole_pcd, color="#8fa0b5", op=".55"):
    s = f'<circle cx="{cx}" cy="{cy}" r="{r_out}" fill="#141a23" stroke="{color}" stroke-opacity="{op}" stroke-width="3"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{r_out - 22}" fill="none" stroke="{color}" stroke-opacity=".22" stroke-width="2"/>'
    for i in range(5):
        a = -90 + i * 72
        ax, ay = cx + (r_hub - 8) * __import__("math").cos(__import__("math").radians(a)), cy + (r_hub - 8) * __import__("math").sin(__import__("math").radians(a))
        bx, by = cx + (r_out - 26) * __import__("math").cos(__import__("math").radians(a)), cy + (r_out - 26) * __import__("math").sin(__import__("math").radians(a))
        s += f'<line x1="{ax:.1f}" y1="{ay:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="#2e3948" stroke-width="44" stroke-linecap="round"/>'
        s += f'<line x1="{ax:.1f}" y1="{ay:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{color}" stroke-opacity=".25" stroke-width="2"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{r_hub}" fill="#1c2430" stroke="{color}" stroke-opacity="{op}" stroke-width="2.5"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{r_hub * 0.42}" fill="#0c1016" stroke="{color}" stroke-opacity=".45" stroke-width="2"/>'
    for i in range(5):
        a = -90 + i * 72 + 36
        hx, hy = cx + r_hole_pcd * __import__("math").cos(__import__("math").radians(a)), cy + r_hole_pcd * __import__("math").sin(__import__("math").radians(a))
        s += f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="10" fill="#0b0e13" stroke="{color}" stroke-opacity=".7" stroke-width="2.5"/>'
    return s


def g01a():
    cx, cy = 320, 446
    body = panel(48, 166, 552, 560, "ВИД С ОБРАТНОЙ СТОРОНЫ · СХЕМА")
    body += spokes_back(cx, cy, 208, 66, 48)
    marks = [
        ("1", cx - 148, cy - 96, "на внутренней стороне спицы", 3004),
        ("2", cx + 172, cy - 44, "на внутренней полке обода", 3004),
        ("3", cx - 36, cy + 40, "на площадке у болтового отверстия", 3004),
    ]
    for num, mx, my, _, _ in marks:
        body += f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="19" fill="#ff6a2a" stroke="#0b0e13" stroke-width="3"/>'
        body += f'<text x="{mx:.1f}" y="{my + 6:.1f}" text-anchor="middle" style="font:800 17px Segoe UI;fill:#1b0b02">{num}</text>'
    body += '<text x="324" y="700" text-anchor="middle" class="n">Переверните диск: подписи отлиты в металле</text>'
    # правая колонка
    body += panel(624, 166, 528, 560, "ЧТО ИСКАТЬ")
    rows = [
        ("1", "Спица у ступицы", "Литьё или гравировка: 8Jx18 ET35, номер детали A177…"),
        ("2", "Внутренняя полка обода", "Дублируется ширина и вылет: 8J / 7.5J, ET35 / ET49"),
        ("3", "Площадка у болта", "Клеймо производителя, дата, знак соответствия"),
    ]
    for i, (num, head, txt) in enumerate(rows):
        y = 236 + i * 112
        body += f'<circle cx="686" cy="{y}" r="20" fill="#ff6a2a"/><text x="686" y="{y + 6}" text-anchor="middle" style="font:800 18px Segoe UI;fill:#1b0b02">{num}</text>'
        body += f'<text x="722" y="{y + 2}" class="h" style="font-size:19px">{head}</text>'
        body += f'<text x="722" y="{y + 28}" class="n" style="font-size:14.5px">{txt}</text>'
        if i < 2:
            body += f'<line x1="664" y1="{y + 56}" x2="1116" y2="{y + 56}" stroke="#fff" stroke-opacity=".08"/>'
    body += ('<rect x="664" y="580" width="452" height="112" rx="16" fill="#ff6a2a" fill-opacity=".09" stroke="#ff6a2a" stroke-opacity=".32"/>'
             '<text x="686" y="612" class="cap">ЗАЧЕМ ЭТО НУЖНО</text>'
             '<text x="686" y="640" class="n" style="fill:#e7ecf3">Маркировка скажет, штатный это диск или реплика.</text>'
             '<text x="686" y="664" class="n" style="fill:#e7ecf3">От неё зависит вылет ET и расчёт зазоров в модели.</text>')
    write("g01a_marking_where", frame("ЗАМЕР 01 · ПРИМЕР 1", "Маркировка на обратной стороне", "Где искать клеймо: три места на диске", body,
                                      "Ничего мерить не нужно — только найти надписи и сфотографировать. Диск удобнее положить на картон."))


def g01b():
    body = panel(48, 166, 552, 560, "КАЧЕСТВО ФОТО")
    # лупа с образцом клейма
    body += (
        '<circle cx="324" cy="410" r="168" fill="#10151d" stroke="#ff6a2a" stroke-width="5"/>'
        '<circle cx="324" cy="410" r="150" fill="none" stroke="#fff" stroke-opacity=".08" stroke-width="2"/>'
        '<text x="324" y="360" text-anchor="middle" style="font:700 34px Consolas,monospace;fill:#e9eef5;letter-spacing:2px">8Jx18 ET35</text>'
        '<text x="324" y="412" text-anchor="middle" style="font:700 25px Consolas,monospace;fill:#ffb37e;letter-spacing:1.5px">A1774011500</text>'
        '<text x="324" y="458" text-anchor="middle" style="font:600 16px Segoe UI;fill:#8f9aab">MERCEDES-BENZ · GERMANY</text>'
        '<line x1="452" y1="528" x2="524" y2="600" stroke="#ff6a2a" stroke-width="14" stroke-linecap="round"/>'
        '<text x="324" y="686" text-anchor="middle" class="n">Так должна выглядеть читаемая маркировка на фото</text>'
    )
    body += panel(624, 166, 528, 560, "ЧЕК-ЛИСТ ФОТО")
    good = [
        ("✔", "Клеймо целиком и крупно", "Все цифры в фокусе, без обрезки по краям"),
        ("✔", "Свет сбоку / фонарик", "Чтобы цифры не бликовали на чёрном лаке"),
        ("✔", "Два кадра", "Общий вид диска сзади + макро с маркировкой"),
    ]
    bad = [
        ("✘", "Блик или размыто", "Цифры не читаются — придётся переснимать"),
        ("✘", "Только часть надписи", "Нужны и ширина/ET, и номер детали"),
    ]
    y = 232
    for sign, head, txt in good:
        body += f'<text x="664" y="{y + 2}" style="font:800 22px Segoe UI;fill:#4bd39a">{sign}</text>'
        body += f'<text x="700" y="{y}" class="h" style="font-size:18px">{head}</text>'
        body += f'<text x="700" y="{y + 24}" class="n">{txt}</text>'
        y += 80
    body += f'<line x1="664" y1="{y - 6}" x2="1116" y2="{y - 6}" stroke="#fff" stroke-opacity=".1"/>'
    y += 28
    for sign, head, txt in bad:
        body += f'<text x="664" y="{y + 2}" style="font:800 22px Segoe UI;fill:#ff7373">{sign}</text>'
        body += f'<text x="700" y="{y}" class="h" style="font-size:18px">{head}</text>'
        body += f'<text x="700" y="{y + 24}" class="n">{txt}</text>'
        y += 80
    body += ('<rect x="664" y="604" width="452" height="88" rx="16" fill="#ff6a2a" fill-opacity=".09" stroke="#ff6a2a" stroke-opacity=".32"/>'
             '<text x="686" y="636" class="cap">ПРИШЛИТЕ ФОТО В ЧАТ</text>'
             '<text x="686" y="662" class="n" style="fill:#e7ecf3">По маркировке сверим диск и обновим параметры модели.</text>')
    write("g01b_marking_photo", frame("ЗАМЕР 01 · ПРИМЕР 2", "Маркировка на обратной стороне", "Как сфотографировать клеймо, чтобы его прочитали", body,
                                      "VIN и личные данные в кадр не попадают. Достаточно клейма и общего вида обратной стороны."))


# --------------------------------------------------------------------------
# 03. Ширина обода и вылет ET — две векторные схемы
# --------------------------------------------------------------------------
def g03a():
    body = panel(48, 166, 720, 560, "РАЗРЕЗ ОБОДА · ШИРИНА W")
    x1, x2 = 208, 612
    body += (
        # полки
        f'<rect x="{x1 - 26}" y="318" width="26" height="300" rx="10" fill="#cdd6e2" stroke="#7b8798" stroke-width="1.5"/>'
        f'<rect x="{x2}" y="318" width="26" height="300" rx="10" fill="#cdd6e2" stroke="#7b8798" stroke-width="1.5"/>'
        # барабан
        f'<line x1="{x1}" y1="366" x2="{x2}" y2="366" stroke="#8fa0b5" stroke-width="10" stroke-linecap="round"/>'
        f'<line x1="{x1}" y1="572" x2="{x2}" y2="572" stroke="#8fa0b5" stroke-width="10" stroke-linecap="round"/>'
        # ступица и спицы
        f'<line x1="{x1}" y1="462" x2="372" y2="462" stroke="#6f7c8e" stroke-width="18" stroke-linecap="round"/>'
        f'<line x1="448" y1="462" x2="{x2}" y2="462" stroke="#6f7c8e" stroke-width="18" stroke-linecap="round"/>'
        f'<rect x="362" y="336" width="96" height="270" rx="16" fill="#1d2531" stroke="#8fa0b5" stroke-opacity=".55" stroke-width="2"/>'
        f'<text x="{x1 - 82}" y="328" text-anchor="middle" class="n">внутренняя</text><text x="{x1 - 82}" y="348" text-anchor="middle" class="n">полка</text>'
        f'<text x="{x2 + 82}" y="328" text-anchor="middle" class="n">наружная</text><text x="{x2 + 82}" y="348" text-anchor="middle" class="n">полка (лицо)</text>'
        # штангенциркуль
        f'<rect x="{x1 - 46}" y="226" width="{x2 - x1 + 150}" height="24" rx="6" fill="url(#steel)" stroke="#7b8798" stroke-width="1.5" filter="url(#sh)"/>'
        f'<path d="M{x1 - 24} 250 h28 v68 h-28 z" fill="url(#steel)" stroke="#7b8798" stroke-width="1.5"/>'
        f'<path d="M{x2 - 4} 250 h28 v68 h-28 z" fill="url(#steel)" stroke="#7b8798" stroke-width="1.5"/>'
        f'<rect x="{x2 + 46}" y="188" width="150" height="66" rx="12" fill="#202631" stroke="#6d7788" stroke-width="1.5"/>'
        f'<rect x="{x2 + 58}" y="200" width="126" height="38" rx="5" fill="#9fb89a"/>'
        f'<text x="{x2 + 121}" y="226" text-anchor="middle" style="font:700 17px Consolas,monospace;fill:#16200f">W = ? мм</text>'
        # размерная линия
        f'<line x1="{x1}" y1="652" x2="{x2}" y2="652" stroke="#ff7a3d" stroke-width="3" marker-start="url(#arrO)" marker-end="url(#arrO)"/>'
        f'<text x="{(x1 + x2) / 2}" y="686" text-anchor="middle" class="cap">W — ширина обода между полками</text>'
    )
    body += panel(792, 166, 360, 560, "КАК СЧИТАТЬ")
    body += ('<text x="820" y="256" class="title" style="font-size:40px">8J = 203,2 мм</text>'
             '<text x="820" y="286" class="n">8 дюймов × 25,4 мм. Это ширина обода W.</text>'
             '<line x1="820" y1="310" x2="1124" y2="310" stroke="#fff" stroke-opacity=".1"/>'
             '<text x="820" y="344" class="h" style="font-size:16px">Как мерить</text>'
             '<text x="820" y="372" class="n">1. Снимите колесо с машины.</text>'
             '<text x="820" y="398" class="n">2. Положите диск на ровную поверхность.</text>'
             '<text x="820" y="424" class="n">3. Губки штангенциркуля — по наружным</text>'
             '<text x="820" y="446" class="n">   плоскостям полок (не по шине!).</text>'
             '<text x="820" y="472" class="n">4. Запишите W, мм.</text>'
             '<rect x="820" y="506" width="304" height="104" rx="16" fill="#ff6a2a" fill-opacity=".09" stroke="#ff6a2a" stroke-opacity=".32"/>'
             '<text x="842" y="538" class="cap">ЗАЧЕМ</text>'
             '<text x="842" y="564" class="n" style="fill:#e7ecf3">Ширина W нужна для расчёта вылета ET</text>'
             '<text x="842" y="588" class="n" style="fill:#e7ecf3">и проверки, какой диск у вас реально стоит.</text>'
             '<text x="820" y="656" class="n" style="fill:#98a2b3">У штатного 7.5J: W = 190,5 мм.</text>'
             '<text x="820" y="682" class="n" style="fill:#98a2b3">У диска из объявления 8J: W = 203,2 мм.</text>')
    write("g03a_width", frame("ЗАМЕР 03 · ПРИМЕР 1", "Ширина обода W", "Штангенциркуль: от наружной полки до внутренней", body,
                              "Ширина обода маркируется в дюймах (8J). Замер нужен, чтобы убедиться в маркировке и посчитать ET."))


def g03b():
    body = panel(48, 166, 720, 560, "ВЫЛЕТ ET · СХЕМА РАЗРЕЗА")
    xin, xout = 196, 606          # внутренняя и наружная полки
    xmid = (xin + xout) / 2        # централь диска
    xhub = xmid + 78               # ET35 → 35 мм вправо от централи
    body += (
        f'<rect x="{xin - 26}" y="318" width="26" height="300" rx="10" fill="#cdd6e2" stroke="#7b8798" stroke-width="1.5"/>'
        f'<rect x="{xout}" y="318" width="26" height="300" rx="10" fill="#cdd6e2" stroke="#7b8798" stroke-width="1.5"/>'
        f'<line x1="{xin}" y1="366" x2="{xout}" y2="366" stroke="#8fa0b5" stroke-width="10" stroke-linecap="round"/>'
        f'<line x1="{xin}" y1="572" x2="{xout}" y2="572" stroke="#8fa0b5" stroke-width="10" stroke-linecap="round"/>'
        f'<line x1="{xmid}" y1="270" x2="{xmid}" y2="690" stroke="#9aa5b5" stroke-width="2" stroke-dasharray="8 7"/>'
        f'<line x1="{xhub}" y1="270" x2="{xhub}" y2="700" stroke="#ff7a3d" stroke-width="3.5" stroke-dasharray="12 7"/>'
        f'<rect x="{xhub}" y="360" width="70" height="250" rx="14" fill="#1d2531" stroke="#ff7a3d" stroke-opacity=".7" stroke-width="2.5"/>'
        f'<line x1="{xhub + 70}" y1="462" x2="{xout}" y2="462" stroke="#6f7c8e" stroke-width="18" stroke-linecap="round"/>'
        f'<line x1="{xin}" y1="462" x2="{xhub}" y2="462" stroke="#6f7c8e" stroke-width="16" stroke-linecap="round" opacity=".55"/>'
        f'<text x="{xmid}" y="262" text-anchor="middle" class="n" style="fill:#c7cfdb">централь диска</text>'
        f'<text x="{xhub}" y="654" text-anchor="middle" class="cap">плоскость ступицы</text>'
        # ET: от централи до ступицы
        f'<line x1="{xmid}" y1="302" x2="{xhub}" y2="302" stroke="#ff7a3d" stroke-width="3" marker-start="url(#arrO)" marker-end="url(#arrO)"/>'
        f'<text x="{(xmid + xhub) / 2}" y="290" text-anchor="middle" class="cap">ET</text>'
        # B: backspacing
        f'<line x1="{xin}" y1="676" x2="{xhub}" y2="676" stroke="#e9eef5" stroke-width="3" marker-start="url(#arrW)" marker-end="url(#arrW)"/>'
        f'<text x="{(xin + xhub) / 2}" y="706" text-anchor="middle" class="h" style="font-size:14.5px;fill:#e9eef5">B — backspacing: от внутренней полки до ступицы</text>'
    )
    body += panel(792, 166, 360, 560, "ФОРМУЛЫ")
    body += ('<text x="820" y="250" class="h" style="font-size:19px">ET = B − W / 2</text>'
             '<text x="820" y="280" class="n">B — измеряется линейкой с обратной стороны</text>'
             '<text x="820" y="302" class="n">диска. W — ширина обода (замер 03).</text>'
             '<rect x="820" y="330" width="304" height="150" rx="16" fill="#ff6a2a" fill-opacity=".09" stroke="#ff6a2a" stroke-opacity=".32"/>'
             '<text x="842" y="362" class="cap">ПРИМЕР: 8J ET35</text>'
             '<text x="842" y="390" class="n" style="fill:#e7ecf3">W = 203,2 мм → W/2 = 101,6 мм</text>'
             '<text x="842" y="416" class="n" style="fill:#e7ecf3">B = 101,6 + 35 = 136,6 мм</text>'
             '<text x="842" y="442" class="n" style="fill:#e7ecf3">ET = 136,6 − 101,6 = 35 мм</text>'
             '<text x="842" y="466" class="n" style="fill:#98a2b3">Если B не совпадёт — ET другой!</text>'
             '<text x="820" y="522" class="h" style="font-size:16px">Положительный ET</text>'
             '<text x="820" y="548" class="n">Плоскость ступицы смещена наружу от централи.</text>'
             '<text x="820" y="572" class="n">Чем больше ET, тем глубже диск сидит в арке.</text>'
             '<text x="820" y="608" class="n" style="fill:#ffb37e;font-weight:700">Штатный W177: 7.5J ET49</text>'
             '<text x="820" y="634" class="n" style="fill:#ffb37e;font-weight:700">В объявлении: 8J ET35</text>'
             '<text x="820" y="670" class="n" style="fill:#98a2b3">B для штатного: 95,25 + 49 = 144,25 мм</text>')
    write("g03b_et_backspacing", frame("ЗАМЕР 03 · ПРИМЕР 2", "Вылет ET и backspacing B", "Как линейкой получить B и посчитать ET", body,
                                      "ET = B − W/2. Замер B делают с обратной стороны: от внутренней полки до плоскости ступицы."))


# --------------------------------------------------------------------------
# 06. Болт: головка, резьба/длина, седло и отверстие
# --------------------------------------------------------------------------
def draw_bolt(cx, top=286, head_w=154, head_h=82, flange_w=196, shank_w=80, bottom=640):
    x0h, x1h = cx - head_w / 2, cx + head_w / 2
    x0f, x1f = cx - flange_w / 2, cx + flange_w / 2
    x0s, x1s = cx - shank_w / 2, cx + shank_w / 2
    s = f'<rect x="{x0h}" y="{top}" width="{head_w}" height="{head_h}" rx="14" fill="url(#steel)" stroke="#7b8798" stroke-width="2"/>'
    s += f'<rect x="{x0h + 26}" y="{top + 12}" width="{head_w - 52}" height="{head_h - 24}" rx="8" fill="#aeb8c6" stroke="#7b8798" stroke-opacity=".6" stroke-width="1.5"/>'
    s += f'<rect x="{x0f}" y="{top + head_h}" width="{flange_w}" height="20" rx="9" fill="url(#steel)" stroke="#7b8798" stroke-width="2"/>'
    s += f'<rect x="{x0s}" y="{top + head_h + 20}" width="{shank_w}" height="{bottom - top - head_h - 20}" fill="#b9c2cf" stroke="#7b8798" stroke-width="2"/>'
    y = top + head_h + 36
    while y < bottom - 6:
        s += f'<line x1="{x0s}" y1="{y}" x2="{x1s}" y2="{y}" stroke="#7b8798" stroke-width="2" opacity=".7"/>'
        s += f'<line x1="{x0s}" y1="{y + 6}" x2="{x1s}" y2="{y + 6}" stroke="#eef2f7" stroke-width="2" opacity=".7"/>'
        y += 14
    s += f'<path d="M{x0s} {bottom} h{shank_w} v-4 h-{shank_w} z" fill="#8f9aab"/>'
    return s, (x0h, x1h, top, top + head_h, x0s, x1s, x0f, x1f, bottom)


def g06a():
    body = panel(48, 166, 720, 560, "БОЛТ · ДИАМЕТР И ВЫСОТА ГОЛОВКИ")
    cx = 372
    bolt, (x0h, x1h, yt, yb, x0s, x1s, x0f, x1f, bottom) = draw_bolt(cx)
    body += bolt
    # штангенциркуль по головке
    beam_y = 226
    body += (
        f'<rect x="{x0h - 50}" y="{beam_y - 12}" width="{x1h - x0h + 120}" height="24" rx="6" fill="url(#steel)" stroke="#7b8798" stroke-width="1.5" filter="url(#sh)"/>'
        f'<path d="M{x0h - 22} {beam_y + 12} h24 v120 h-24 z" fill="url(#steel)" stroke="#7b8798" stroke-width="1.5"/>'
        f'<path d="M{x1h - 2} {beam_y + 12} h24 v120 h-24 z" fill="url(#steel)" stroke="#7b8798" stroke-width="1.5"/>'
        f'<rect x="{x1h + 30}" y="{beam_y - 36}" width="148" height="62" rx="12" fill="#202631" stroke="#6d7788" stroke-width="1.5"/>'
        f'<rect x="{x1h + 42}" y="{beam_y - 24}" width="124" height="36" rx="5" fill="#9fb89a"/>'
        f'<text x="{x1h + 104}" y="{beam_y}" text-anchor="middle" style="font:700 15px Consolas,monospace;fill:#16200f">Ø = ? мм</text>'
        # высота головки
        f'<line x1="{x1h + 42}" y1="{yt}" x2="{x1h + 78}" y2="{yt}" stroke="#ff7a3d" stroke-width="2.5"/>'
        f'<line x1="{x1h + 42}" y1="{yb}" x2="{x1h + 78}" y2="{yb}" stroke="#ff7a3d" stroke-width="2.5"/>'
        f'<line x1="{x1h + 62}" y1="{yt}" x2="{x1h + 62}" y2="{yb}" stroke="#ff7a3d" stroke-width="3" marker-start="url(#arrO)" marker-end="url(#arrO)"/>'
        f'<text x="{x1h + 84}" y="{(yt + yb) / 2 + 5}" class="cap">высота</text>'
        f'<text x="{(x0h + x1h) / 2}" y="676" text-anchor="middle" class="cap">головка болта (вид сбоку)</text>'
    )
    body += panel(792, 166, 360, 560, "ЧТО ЗАПИСАТЬ")
    txt = [
        ("Ø головки", "Штангенциркулем по наружным граням головки, мм"),
        ("Высота головки", "От опорной поверхности до верха, мм"),
        ("Форма", "Шестигранник? С юбкой/шайбой? Фото сбоку"),
        ("Маркировка", "Буквы/цифры на головке — сфотографировать"),
    ]
    y = 246
    for head, sub in txt:
        body += f'<text x="820" y="{y}" class="h" style="font-size:17px">{head}</text>'
        body += f'<text x="820" y="{y + 24}" class="n">{sub}</text>'
        y += 80
    body += ('<rect x="820" y="574" width="304" height="118" rx="16" fill="#ff6a2a" fill-opacity=".09" stroke="#ff6a2a" stroke-opacity=".32"/>'
             '<text x="842" y="606" class="cap">ЗАЧЕМ</text>'
             '<text x="842" y="632" class="n" style="fill:#e7ecf3">По размеру головки проектируем стойку</text>'
             '<text x="842" y="656" class="n" style="fill:#e7ecf3">и винт M8, который в неё вкручивается.</text>')
    write("g06a_bolt_head", frame("ЗАМЕР 06 · ПРИМЕР 1", "Болт: головка", "Штангенциркуль: диаметр и высота головки", body,
                                  "Выкрутите один болт и положите на тряпку. Не путайте колёсный болт с болтами от других узлов."))


def g06b():
    body = panel(48, 166, 720, 560, "БОЛТ · РЕЗЬБА И ДЛИНА")
    cx = 340
    bolt, (x0h, x1h, yt, yb, x0s, x1s, x0f, x1f, bottom) = draw_bolt(cx)
    body += bolt
    # штангенциркуль по резьбе
    by = 508
    body += (
        f'<rect x="{x0s - 70}" y="{by - 12}" width="{x1s - x0s + 140}" height="24" rx="6" fill="url(#steel)" stroke="#7b8798" stroke-width="1.5" filter="url(#sh)"/>'
        f'<path d="M{x0s - 20} {by + 12} h24 v66 h-24 z" fill="url(#steel)" stroke="#7b8798" stroke-width="1.5"/>'
        f'<path d="M{x1s - 4} {by + 12} h24 v66 h-24 z" fill="url(#steel)" stroke="#7b8798" stroke-width="1.5"/>'
        f'<rect x="{x1s + 36}" y="{by - 36}" width="150" height="60" rx="12" fill="#202631" stroke="#6d7788" stroke-width="1.5"/>'
        f'<rect x="{x1s + 48}" y="{by - 24}" width="126" height="36" rx="5" fill="#9fb89a"/>'
        f'<text x="{x1s + 111}" y="{by}" text-anchor="middle" style="font:700 15px Consolas,monospace;fill:#16200f">Ø резьбы</text>'
    )
    # линейка справа от болта
    rx = 540
    body += f'<rect x="{rx}" y="{yt}" width="30" height="{bottom - yt + 10}" rx="4" fill="url(#steelH)" stroke="#7b8798" stroke-width="1.5" filter="url(#sh)"/>'
    for i in range(0, 30):
        ty = yt + 10 + i * 12
        if ty > bottom:
            break
        lng = 15 if i % 5 == 0 else 9
        body += f'<line x1="{rx}" y1="{ty:.1f}" x2="{rx + lng}" y2="{ty:.1f}" stroke="#37424f" stroke-width="1.7"/>'
        if i % 5 == 0 and i:
            body += f'<text x="{rx + 32}" y="{ty + 4:.1f}" style="font:600 10px Segoe UI;fill:#37424f">{i * 5}</text>'
    body += (
        f'<line x1="{rx - 12}" y1="{yt + 8}" x2="{rx - 12}" y2="{yt + 8}" stroke="#ff7a3d"/>'
        f'<line x1="{x1h + 16}" y1="{yt}" x2="{rx - 16}" y2="{yt}" stroke="#ff7a3d" stroke-width="2" stroke-dasharray="6 5"/>'
        f'<line x1="{x1h + 16}" y1="{bottom}" x2="{rx - 16}" y2="{bottom}" stroke="#ff7a3d" stroke-width="2" stroke-dasharray="6 5"/>'
        f'<text x="{(x0h + x1h) / 2}" y="692" text-anchor="middle" class="cap">линейка: длина резьбы и полная длина</text>'
    )
    body += panel(792, 166, 360, 560, "ЧТО ЗАПИСАТЬ")
    txt = [
        ("Резьба", "Ожидаемо M14×1.5 — проверьте диаметр и шаг по резьбе"),
        ("Длина резьбы", "От опорной поверхности до конца витков"),
        ("Полная длина", "От верха головки до конца болта"),
        ("Седло", "Сферическое R14 или конус — см. пример 3"),
    ]
    y = 246
    for head, sub in txt:
        body += f'<text x="820" y="{y}" class="h" style="font-size:17px">{head}</text>'
        body += f'<text x="820" y="{y + 24}" class="n">{sub}</text>'
        y += 80
    body += ('<rect x="820" y="566" width="304" height="126" rx="16" fill="#ff6a2a" fill-opacity=".09" stroke="#ff6a2a" stroke-opacity=".32"/>'
             '<text x="842" y="598" class="cap">СОВЕТ</text>'
             '<text x="842" y="624" class="n" style="fill:#e7ecf3">Сфотографируйте болт рядом с линейкой —</text>'
             '<text x="842" y="648" class="n" style="fill:#e7ecf3">по фото сразу видно длину и тип резьбы.</text>'
             '<text x="842" y="674" class="n" style="fill:#98a2b3">Не покупайте новые болты до замера!</text>')
    write("g06b_bolt_thread", frame("ЗАМЕР 06 · ПРИМЕР 2", "Болт: резьба и длина", "Штангенциркуль по резьбе + линейка для длины", body,
                                    "Резьбу не угадывают: M14×1.5 — только предварительно. Шаг резьбы проверяют резьбомером или по известному болту."))


def g06c():
    # слева — два типа седла
    body = panel(48, 166, 720, 560, "ТИП СЕДЛА · СРАВНЕНИЕ")
    # сферическое
    body += (
        '<text x="228" y="228" text-anchor="middle" class="h" style="font-size:19px">Сфера R14</text>'
        '<text x="228" y="252" text-anchor="middle" class="n">обычно у Mercedes</text>'
        '<rect x="80" y="380" width="300" height="120" rx="18" fill="#232c39" stroke="#8fa0b5" stroke-opacity=".5" stroke-width="2"/>'
        '<path d="M150 380 Q230 470 310 380 Z" fill="#0c1016"/>'
        '<path d="M168 280 Q230 392 292 280 Z" fill="url(#steel)" stroke="#7b8798" stroke-width="2"/>'
        '<rect x="196" y="272" width="68" height="92" rx="8" fill="url(#steel)" stroke="#7b8798" stroke-width="2"/>'
        '<text x="230" y="540" text-anchor="middle" class="n">Сферическая головка +</text>'
        '<text x="230" y="562" text-anchor="middle" class="n">сферическая шайба</text>'
        '<text x="230" y="600" text-anchor="middle" class="cap">R14</text>'
    )
    # конус
    body += (
        '<text x="520" y="228" text-anchor="middle" class="h" style="font-size:19px">Конус 60°</text>'
        '<text x="520" y="252" text-anchor="middle" class="n">у многих реплик</text>'
        '<rect x="380" y="380" width="300" height="120" rx="18" fill="#232c39" stroke="#8fa0b5" stroke-opacity=".5" stroke-width="2"/>'
        '<path d="M450 380 L490 430 L570 430 L610 380 Z" fill="#0c1016"/>'
        '<path d="M486 262 L470 430 L572 430 L556 262 Z" fill="url(#steel)" stroke="#7b8798" stroke-width="2"/>'
        '<text x="530" y="540" text-anchor="middle" class="n">Коническая головка</text>'
        '<text x="530" y="562" text-anchor="middle" class="n">(угол ~60°)</text>'
        '<text x="530" y="600" text-anchor="middle" class="cap">КОНУС</text>'
        '<line x1="360" y1="220" x2="360" y2="610" stroke="#fff" stroke-opacity=".1"/>'
        '<rect x="80" y="622" width="564" height="92" rx="14" fill="#ff6a2a" fill-opacity=".09" stroke="#ff6a2a" stroke-opacity=".32"/>'
        '<text x="102" y="654" class="n" style="fill:#e7ecf3"><tspan fill="#ffb37e" font-weight="800">Важно:</tspan> сверьте болт и отверстие в диске. Нельзя ставить</text>'
        '<text x="102" y="678" class="n" style="fill:#e7ecf3">сферический болт в конус и наоборот — от этого зависит</text>'
        '<text x="102" y="702" class="n" style="fill:#e7ecf3">надёжность крепления колеса на скорости.</text>'
    )
    # справа — фото отверстия с губками
    crop = (250, 262, 210, 125)
    px, py, pw, ph = 676, 432, 430, 248
    m = M(px, py, pw, ph, crop)
    hx, hy = m.P(355, 293)
    body += panel(792, 166, 360, 226, "ОТВЕРСТИЕ В ДИСКЕ")
    body += ('<text x="820" y="234" class="n" style="fill:#e7ecf3">Штангенциркуль: диаметр отверстия</text>'
             '<text x="820" y="258" class="n">под болт и глубину посадки головки.</text>'
             '<text x="820" y="292" class="h" style="font-size:22px">Ø = ? мм</text>'
             '<text x="820" y="322" class="n">Сравните с диаметром головки болта</text>'
             '<text x="820" y="344" class="n">(замер 06, пример 1).</text>'
             '<text x="820" y="374" class="n" style="fill:#98a2b3">В черновике принято Ø26 мм — предположение.</text>')
    body += photo(px, py, pw, ph, crop, rx=20)
    jaw = 24
    body += (
        f'<line x1="{hx - jaw:.1f}" y1="{py + 12}" x2="{hx - jaw:.1f}" y2="{hy + 34:.1f}" stroke="#d6dee9" stroke-width="6" stroke-linecap="round"/>'
        f'<line x1="{hx + jaw:.1f}" y1="{py + 12}" x2="{hx + jaw:.1f}" y2="{hy + 34:.1f}" stroke="#d6dee9" stroke-width="6" stroke-linecap="round"/>'
        f'<rect x="{hx - 70:.1f}" y="{py - 2}" width="140" height="20" rx="6" fill="url(#steel)" stroke="#7b8798" stroke-width="1.5"/>'
        f'<line x1="{hx - jaw:.1f}" y1="{hy + 4:.1f}" x2="{hx + jaw:.1f}" y2="{hy + 4:.1f}" stroke="#ff7a3d" stroke-width="3" marker-start="url(#arrO)" marker-end="url(#arrO)"/>'
        f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="30" fill="none" stroke="#ff7a3d" stroke-width="3" stroke-dasharray="7 5"/>'
        f'<text x="{px + pw / 2}" y="{py + ph + 26}" text-anchor="middle" class="cap">Замер Ø отверстия на вашем фото</text>'
    )
    write("g06c_bolt_seat", frame("ЗАМЕР 06 · ПРИМЕР 3", "Болт: седло и отверстие", "Сферическое R14 или конус — и диаметр отверстия в диске", body,
                                  "Сфотографируйте болт сбоку (видно форму седла) и отверстие в диске. Это определяет тип крепежа."))


# --------------------------------------------------------------------------
# 07. Зазоры на машине и вентиль/грузики — две инфографики
# --------------------------------------------------------------------------
def g07a():
    import math
    cx, cy = 380, 488
    body = panel(48, 166, 720, 560, "СХЕМА: КОЛЕСО В АРКЕ · ВИД СБОКУ")
    # арка
    body += '<path d="M70 640 L70 370 Q90 210 380 196 Q670 210 690 370 L690 640" fill="none" stroke="#3a4657" stroke-width="26" stroke-linecap="round"/>'
    body += '<path d="M70 640 L70 370 Q90 210 380 196 Q670 210 690 370 L690 640" fill="none" stroke="#8fa0b5" stroke-opacity=".35" stroke-width="2" stroke-dasharray="8 8"/>'
    # тормозной диск
    body += f'<circle cx="{cx}" cy="{cy}" r="118" fill="#1b222d" stroke="#8fa0b5" stroke-opacity=".45" stroke-width="3" stroke-dasharray="10 7"/>'
    # суппорт
    body += f'<path d="M{cx + 72} {cy - 102} q52 22 44 82 l-34 -6 q8 -40 -30 -56 z" fill="#ff6a2a" fill-opacity=".75" stroke="#ffb37e" stroke-width="2"/>'
    # колесо
    body += f'<circle cx="{cx}" cy="{cy}" r="186" fill="none" stroke="#1b2330" stroke-width="42"/>'
    body += f'<circle cx="{cx}" cy="{cy}" r="165" fill="none" stroke="#c8d1dd" stroke-width="12"/>'
    for i in range(5):
        a = math.radians(-90 + i * 72 + 18)
        body += f'<line x1="{cx + 30 * math.cos(a):.1f}" y1="{cy + 30 * math.sin(a):.1f}" x2="{cx + 160 * math.cos(a):.1f}" y2="{cy + 160 * math.sin(a):.1f}" stroke="#c8d1dd" stroke-opacity=".55" stroke-width="22" stroke-linecap="round"/>'
    body += f'<circle cx="{cx}" cy="{cy}" r="38" fill="#202936" stroke="#c8d1dd" stroke-width="3"/>'
    # зазор до суппорта (внутри, между ободом и суппортом)
    body += (f'<line x1="{cx + 128}" y1="{cy - 92}" x2="{cx + 150}" y2="{cy - 58}" stroke="#ffb37e" stroke-width="3" marker-start="url(#arrO)" marker-end="url(#arrO)"/>'
             f'<text x="{cx + 170}" y="{cy - 92}" class="cap">1 · до суппорта</text>')
    # зазор до крыла
    body += (f'<line x1="{cx}" y1="236" x2="{cx}" y2="198" stroke="#ffb37e" stroke-width="3" marker-start="url(#arrO)" marker-end="url(#arrO)"/>'
             f'<text x="{cx + 16}" y="222" class="cap">2 · до крыла</text>')
    # зазор до стойки
    body += (f'<line x1="{cx - 188}" y1="{cy + 20}" x2="{cx - 280}" y2="{cy + 20}" stroke="#ffb37e" stroke-width="3" marker-start="url(#arrO)" marker-end="url(#arrO)"/>'
             f'<text x="78" y="{cy + 54}" class="cap">3 · до стойки</text>')
    # выворот руля
    body += f'<path d="M{cx - 128} {cy + 150} q-34 28 -66 14" fill="none" stroke="#e9eef5" stroke-width="3" marker-end="url(#arrW)"/><text x="60" y="{cy + 206}" class="n">на вывороте руля</text>'
    body += '<text x="408" y="704" text-anchor="middle" class="n">Чем меньше зазор — тем тоньше и ниже должна быть накладка</text>'
    body += panel(792, 166, 360, 560, "ЧТО ПРОВЕРИТЬ НА МАШИНЕ")
    txt = [
        ("До суппорта и скобы", "Линейкой через спицы; на вывороте руля"),
        ("До крыла и подкрылка", "С вывернутыми колёсами и парой пассажиров"),
        ("До амортизатора", "Расстояние от внутренней кромки диска"),
        ("До грузиков и вентиля", "Отметить, где стоят, и предусмотреть вырезы"),
    ]
    y = 242
    for head, sub in txt:
        body += f'<text x="820" y="{y}" class="h" style="font-size:17px">{head}</text>'
        body += f'<text x="820" y="{y + 24}" class="n">{sub}</text>'
        y += 82
    body += ('<rect x="820" y="572" width="304" height="126" rx="16" fill="#ff6a2a" fill-opacity=".09" stroke="#ff6a2a" stroke-opacity=".32"/>'
             '<text x="842" y="604" class="cap">ПОЧЕМУ ЭТО ВАЖНО</text>'
             '<text x="842" y="630" class="n" style="fill:#e7ecf3">Колпак выступает за кромку на 26 мм,</text>'
             '<text x="842" y="654" class="n" style="fill:#e7ecf3">а диск в объявлении — ET35 вместо ET49.</text>'
             '<text x="842" y="678" class="n" style="fill:#e7ecf3">Зазор меньше 10 мм — риск задевания.</text>')
    write("g07a_clearance", frame("ЗАМЕР 07 · ПРИМЕР 1", "Зазоры на автомобиле", "Линейка между колесом и суппортом / аркой / стойкой", body,
                                  "Мерить на подъёмнике или на ровной площадке. Колёса вывешены и под нагрузкой — зазоры разные."))


def g07b():
    body = panel(48, 166, 720, 560, "ОБОД · ВЕНТИЛЬ И ГРУЗИКИ")
    cx, cy, r = 408, 900, 560
    body += '<defs><clipPath id="lp07"><rect x="48" y="166" width="720" height="560" rx="24"/></clipPath></defs><g clip-path="url(#lp07)">'
    body += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#1b2330" stroke-width="86"/>'
    body += f'<circle cx="{cx}" cy="{cy}" r="{r + 38}" fill="none" stroke="#c8d1dd" stroke-width="8"/>'
    body += f'<circle cx="{cx}" cy="{cy}" r="{r - 40}" fill="none" stroke="#c8d1dd" stroke-opacity=".6" stroke-width="8"/>'
    # вентиль: основание на внутреннем крае обода, стержень внутрь (к центру)
    import math
    a = math.radians(-70)
    ax_, ay_ = cx + 519 * math.cos(a), cy + 519 * math.sin(a)
    bx_, by_ = ax_ - 62 * 0.342, ay_ + 62 * 0.94
    body += f'<line x1="{ax_:.1f}" y1="{ay_:.1f}" x2="{bx_:.1f}" y2="{by_:.1f}" stroke="#d6dee9" stroke-width="18" stroke-linecap="round"/>'
    body += f'<circle cx="{bx_:.1f}" cy="{by_:.1f}" r="10" fill="#ff6a2a" stroke="#1b0b02" stroke-width="2"/>'
    body += f'<circle cx="{(ax_ + bx_) / 2:.1f}" cy="{(ay_ + by_) / 2:.1f}" r="54" fill="none" stroke="#ff7a3d" stroke-width="3.5" stroke-dasharray="8 6"/>'
    # линейка рядом с вентилем
    mx, my = (ax_ + bx_) / 2 + 30, (ay_ + by_) / 2 + 12
    ticks = ""
    for i in range(0, 10):
        ty = -54 + i * 12
        ticks += f'<line x1="-12" y1="{ty}" x2="{-12 + (14 if i % 5 == 0 else 8)}" y2="{ty}" stroke="#37424f" stroke-width="1.7"/>'
    body += f'<g transform="translate({mx:.1f} {my:.1f}) rotate(20)"><rect x="-12" y="-66" width="24" height="132" rx="4" fill="url(#steel)" stroke="#7b8798" stroke-width="1.5"/>{ticks}</g>'
    # грузик на наружном крае обода
    a2 = math.radians(-112)
    wx, wy = cx + (r + 20) * math.cos(a2), cy + (r + 20) * math.sin(a2)
    body += f'<g transform="rotate(22 {wx:.1f} {wy:.1f})"><rect x="{wx - 34:.1f}" y="{wy - 12:.1f}" width="68" height="24" rx="7" fill="#9fb0c4" stroke="#e9eef5" stroke-width="2"/></g>'
    body += f'<circle cx="{wx:.1f}" cy="{wy:.1f}" r="54" fill="none" stroke="#ff7a3d" stroke-width="3.5" stroke-dasharray="8 6"/>'
    # подписи внутри левой панели
    body += ('<rect x="108" y="268" width="196" height="54" rx="14" fill="#0b0f15" fill-opacity=".86" stroke="#ff7a3d" stroke-opacity=".5"/>'
             '<text x="126" y="292" class="cap">ГРУЗИК</text><text x="126" y="312" class="n" style="font-size:12.5px">на ободе, снаружи</text>')
    body += f'<polyline points="304 300 {wx:.1f} {wy - 46:.1f} {wx:.1f} {wy - 14:.1f}" fill="none" stroke="#ff7a3d" stroke-width="2.5"/>'
    body += ('<rect x="486" y="246" width="240" height="58" rx="14" fill="#0b0f15" fill-opacity=".86" stroke="#ff7a3d" stroke-opacity=".5"/>'
             '<text x="504" y="270" class="cap">ВЕНТИЛЬ + ЛИНЕЙКА</text><text x="504" y="292" class="n" style="font-size:12.5px">высота и положение</text>')
    body += f'<polyline points="590 304 600 330 {ax_:.1f} {ay_ + 6:.1f}" fill="none" stroke="#ff7a3d" stroke-width="2.5"/>'
    body += '<text x="408" y="704" text-anchor="middle" class="n">Покажите на фото, где вентиль и грузики относительно спиц</text>'
    body += '</g>'
    body += panel(792, 166, 360, 560, "ЗАЧЕМ ЭТО НУЖНО")
    txt = [
        ("Отметить вентиль", "Сфотографируйте и запишите, у какой спицы он стоит"),
        ("Отметить грузики", "Где наклеены/забиты и сколько выступают"),
        ("Вырезы в накладке", "Вентиль должен остаться доступен для подкачки"),
        ("Балансировка", "После сборки колесо балансируют в сборе"),
        ("Не перекрывать", "Сплошное поле не должно закрыть вентиль и грузики"),
    ]
    y = 238
    for head, sub in txt:
        body += f'<text x="820" y="{y}" class="h" style="font-size:16.5px">{head}</text>'
        body += f'<text x="820" y="{y + 22}" class="n" style="font-size:13.5px">{sub}</text>'
        y += 76
    body += ('<rect x="820" y="602" width="304" height="98" rx="16" fill="#ff6a2a" fill-opacity=".09" stroke="#ff6a2a" stroke-opacity=".32"/>'
             '<text x="842" y="634" class="cap">СОВЕТ</text>'
             '<text x="842" y="660" class="n" style="fill:#e7ecf3">Снимите колесо и сфотографируйте обод</text>'
             '<text x="842" y="682" class="n" style="fill:#e7ecf3">целиком — вентиль и грузики будут видны.</text>')
    write("g07b_valve_weights", frame("ЗАМЕР 07 · ПРИМЕР 2", "Вентиль и балансировочные грузики", "Где они находятся и что учесть в накладке", body,
                                      "Если вентиль или грузик окажутся под сплошным полем накладки — их нужно будет вынести в вырез."))


if __name__ == "__main__":
    g01a(); g01b(); g02a(); g02b(); g03a(); g03b()
    g04a(); g04b(); g05a(); g05b(); g06a(); g06b(); g06c()
    g07a(); g07b()
    print("SVG written:", len(list(OUT.glob("*.svg"))))
