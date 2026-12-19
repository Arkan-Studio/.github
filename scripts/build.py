"""Genera las imágenes de profile/ con la tipografía y las ilustraciones de la web.

Uso:  pip install uharfbuzz fonttools brotli
      python scripts/build.py RUTA/A/arkan-web

Los textos se convierten en trazos porque GitHub no carga fuentes dentro de un SVG.
"""
import io, sys
from pathlib import Path
import uharfbuzz as hb
from fontTools.ttLib import TTFont

WEB = Path(sys.argv[1])
OUT = Path(__file__).resolve().parent.parent / "profile"
WHITE, SOFT, AMBER, BLUE = "#FAFAFC", "#B0B0BC", "#FB923C", "#54A8FF"


def load(name):
    font = TTFont(WEB / "assets/fonts" / f"{name}.woff2")
    font.flavor = None
    buf = io.BytesIO()
    font.save(buf)
    return hb.Font(hb.Face(buf.getvalue()))


FONTS = {w: load(f"Geist-{w}") for w in ("Regular", "Medium", "SemiBold", "Bold")}


def text(s, x, y, size, weight="Regular", fill=WHITE, anchor="start", track=0.0, extra=""):
    """Texto como trazo. track es el espaciado en em, igual que letter-spacing en la web."""
    font = FONTS[weight]
    buf = hb.Buffer()
    buf.add_str(s)
    buf.guess_segment_properties()
    hb.shape(font, buf)
    k = size / font.face.upem
    d, pen = [], 0.0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        if info.codepoint == 0:
            raise SystemExit(f"Falta un glifo en: {s!r}")
        ox = pen + pos.x_offset
        dx = lambda v: f"{(v + ox) * k:.1f}"
        dy = lambda v: f"{-v * k:.1f}"
        f = hb.DrawFuncs()
        f.set_move_to_func(lambda a, b, _: d.append(f"M{dx(a)} {dy(b)}"))
        f.set_line_to_func(lambda a, b, _: d.append(f"L{dx(a)} {dy(b)}"))
        f.set_quadratic_to_func(lambda a, b, c, e, _: d.append(f"Q{dx(a)} {dy(b)} {dx(c)} {dy(e)}"))
        f.set_cubic_to_func(lambda a, b, c, e, g, h, _: d.append(
            f"C{dx(a)} {dy(b)} {dx(c)} {dy(e)} {dx(g)} {dy(h)}"))
        f.set_close_path_func(lambda _: d.append("Z"))
        font.draw_glyph(info.codepoint, f, None)
        pen += pos.x_advance + track * font.face.upem
    width = (pen - track * font.face.upem) * k
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    return f'<path transform="translate({x:.1f} {y})" fill="{fill}" {extra} d="{"".join(d)}"/>'


def card(name, w, h, title, body, defs="", css="", r=40, bg="#060608"):
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{title}">
<title>{title}</title>
<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<defs><clipPath id="card"><rect width="{w}" height="{h}" rx="{r}"/></clipPath>{defs}</defs>
<g clip-path="url(#card)"><rect width="{w}" height="{h}" fill="{bg}"/>
{body}
</g>
<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r-1}" fill="none" stroke="#fff" stroke-opacity=".1" stroke-width="2"/>
</svg>
'''
    (OUT / name).write_text(svg, encoding="utf-8", newline="\n")
    print(name, f"{len(svg) / 1024:.0f} KB")


EQ_CSS = ("@keyframes eq{from{transform:scaleY(.3)}to{transform:scaleY(1)}}"
          ".eq rect{transform-box:fill-box;transform-origin:center;animation:eq .62s ease-in-out infinite alternate}"
          ".eq rect:nth-child(2){animation-duration:.48s;animation-delay:-.3s}"
          ".eq rect:nth-child(3){animation-duration:.7s;animation-delay:-.2s}"
          ".eq rect:nth-child(4){animation-duration:.54s;animation-delay:-.5s}")


def eq(x, cy, fill, bars, w=7, gap=5):
    rects = "".join(f'<rect x="{x + i * (w + gap)}" y="{cy - b / 2}" width="{w}" height="{b}" rx="{w / 2}"/>'
                    for i, b in enumerate(bars))
    return f'<g class="eq" fill="{fill}">{rects}</g>'


def arrow(x, y, color):
    return (f'<path d="M{x} {y}h30m-12-12 12 12-12 12" fill="none" stroke="{color}" '
            'stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')


WORDMARK = '''<polygon points="20,120 32.6,120 63.5,37.89 57.45,20" fill="url(#amber)"/>
<g fill="#FAFAFC"><polygon points="57.95,20 70.55,20 108,120 95.4,120"/><rect x="142" y="20" width="12.6" height="100"/>
<path d="M147.67 20H187.5A26.5 26.5 0 0 1 187.5 73H147.67V60.4H187.5A13.9 13.9 0 0 0 187.5 32.6H147.67Z"/>
<polygon points="174.4,71.11 187.63,71.11 214,120 200.77,120"/><rect x="248" y="20" width="12.6" height="100"/>
<polygon points="307.51,20 322,20 265.64,75.78 258.71,66.33"/><polygon points="260.22,69.73 273.2,65.07 322,120 307.51,120"/>
<polygon points="356,120 368.6,120 399.75,37.89 393.45,20"/><polygon points="393.95,20 406.55,20 444,120 431.4,120"/>
<rect x="375.36" y="86" width="49.28" height="10.58"/><rect x="478" y="20" width="12.6" height="100"/>
<rect x="543.4" y="20" width="12.6" height="100"/><polygon points="483.29,20 495.39,20 550.71,120 538.61,120"/></g>'''


def portada(name, a, b):
    card(name, 1680, 720, f"ARKAN. {a} {b}", f'''<ellipse cx="840" cy="200" rx="720" ry="330" fill="url(#glow)"/>
<g transform="translate(556.8 94.4) scale(.98)">{WORDMARK}</g>
{text(a, 840, 440, 140, "Bold", WHITE, "middle", -.045)}
{text(b, 840, 590, 140, "Bold", AMBER, "middle", -.045)}''',
         defs='''<linearGradient id="amber" x1="20" y1="120" x2="64" y2="20" gradientUnits="userSpaceOnUse"><stop stop-color="#EA580C"/><stop offset="1" stop-color="#FB923C"/></linearGradient>
<radialGradient id="glow"><stop stop-color="#EA580C" stop-opacity=".17"/><stop offset="1" stop-color="#EA580C" stop-opacity="0"/></radialGradient>''')


def isla():
    lyric = "Cada palabra sigue el ritmo"
    rings = "".join(f'<circle cx="840" cy="34" r="{r}"/>' for r in (200, 326, 462, 609, 766))
    card("isla.svg", 1680, 800, "Isla: un centro de control vivo en el borde superior de Windows",
         f'''<rect width="1680" height="800" fill="url(#sky)"/>
<g fill="none" stroke="#7CC0FF" stroke-opacity=".17" stroke-width="2">{rings}</g>
<rect width="1680" height="800" fill="url(#shade)"/>
<g fill="#000" stroke="#fff" stroke-opacity=".14" stroke-width="2"><rect x="330" y="36" width="500" height="92" rx="46"/><rect x="850" y="36" width="500" height="92" rx="46"/></g>
<circle cx="378" cy="82" r="35" fill="url(#art)"/><g fill="none" stroke="#fff" stroke-opacity=".4" stroke-width="1.5"><circle cx="378" cy="82" r="15"/><circle cx="378" cy="82" r="25"/></g><circle cx="378" cy="82" r="5.5" fill="#fff"/>
{text("Midnight Echo", 434, 92, 29, "SemiBold")}
{eq(754, 82, BLUE, (18, 34, 28, 16))}
{text(lyric, 1100, 92, 29, "SemiBold", "#6F7480", "middle")}
<g clip-path="url(#sung)">{text(lyric, 1100, 92, 29, "SemiBold", "#7CC0FF", "middle")}</g>
{text("Disponible · Windows 10 y 11", 82, 444, 30, "SemiBold", BLUE)}
{text("Isla", 72, 624, 200, "Bold", WHITE, track=-.05)}
{text("Tu música con letras palabra a palabra, un estante", 82, 692, 36, "Regular", "#D3D8E2")}
{text("para archivos, audio y reloj.", 82, 740, 36, "Regular", "#D3D8E2")}
<rect x="1310" y="656" width="290" height="88" rx="22" fill="#FAFAFC"/>
{text("Ver Isla", 1356, 711, 32, "SemiBold", "#060608")}{arrow(1520, 700, "#060608")}''',
         defs='''<radialGradient id="sky" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1" gradientTransform="translate(840 0) scale(1243 656)"><stop stop-color="#0D5FC0"/><stop offset=".34" stop-color="#0B3674"/><stop offset=".64" stop-color="#0A1A38"/><stop offset="1" stop-color="#070B16"/></radialGradient>
<linearGradient id="shade" x1="0" y1="0" x2="0" y2="1"><stop offset=".42" stop-color="#04060C" stop-opacity="0"/><stop offset="1" stop-color="#04060C" stop-opacity=".86"/></linearGradient>
<linearGradient id="art" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#54A8FF"/><stop offset="1" stop-color="#0A6CE0"/></linearGradient>
<clipPath id="sung"><rect class="sung" x="900" y="40" width="400" height="84"/></clipPath>''',
         css=EQ_CSS + "@keyframes sing{0%,8%{transform:translateX(-400px)}72%,92%{transform:none}100%{transform:translateX(-400px)}}"
                      ".sung{animation:sing 6s linear infinite}")


def copy(kicker, color, title, lines):
    out = text(kicker, 52, 522, 28, "SemiBold", color) + text(title, 49, 596, 58, "Bold", WHITE, track=-.035)
    for i, line in enumerate(lines):
        out += text(line, 52, 656 + i * 42, 30, "Regular", SOFT)
    return out


def reproductor():
    card("reproductor.svg", 832, 760, "Reproductor de video para Windows, en desarrollo",
         f'''<svg width="832" height="460" viewBox="372 0 888 491" preserveAspectRatio="xMidYMid slice"><rect x="0" width="1260" height="540" fill="url(#filmSky)"/>
<g class="sun"><circle cx="850" cy="300" r="210" fill="url(#halo)"/><circle cx="850" cy="300" r="54" fill="#FFE7C7"/></g>
<path d="M-60 372C120 322 250 338 420 366C600 396 720 322 900 336C1060 348 1180 384 1320 350V560H-60Z" fill="url(#far)"/>
<path d="M-60 420C140 396 300 452 520 424C700 400 800 398 960 432C1100 460 1220 430 1320 414V560H-60Z" fill="url(#mid)"/>
<path d="M-60 506C200 446 420 458 640 494C860 528 1060 500 1320 470V560H-60Z" fill="#080507"/></svg>
<rect y="340" width="832" height="121" fill="url(#fade)"/>
<g class="ui"><path d="M54 402h7v26h-7zM68 402h7v26h-7z" fill="#FAFAFC"/><rect x="98" y="412" width="590" height="6" rx="3" fill="#fff" fill-opacity=".3"/><rect x="98" y="412" width="220" height="6" rx="3" fill="#FAFAFC"/>
{text("14:28", 780, 424, 26, "SemiBold", WHITE, "end")}</g>
{copy("En desarrollo · Windows", AMBER, "Reproductor de video", ["Imagen sin marcos y controles que", "desaparecen mientras ves."])}''',
         defs='''<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#060608" stop-opacity="0"/><stop offset="1" stop-color="#060608"/></linearGradient>
<linearGradient id="filmSky" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#0B0A12"/><stop offset=".45" stop-color="#3A1712"/><stop offset=".72" stop-color="#B4480F"/><stop offset="1" stop-color="#FB923C"/></linearGradient>
<linearGradient id="far" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#7A2E0E"/><stop offset="1" stop-color="#3A160B"/></linearGradient>
<linearGradient id="mid" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#3B170C"/><stop offset="1" stop-color="#160A08"/></linearGradient>
<radialGradient id="halo"><stop stop-color="#FFD9A8" stop-opacity=".75"/><stop offset="1" stop-color="#FB923C" stop-opacity="0"/></radialGradient>''',
         css="@keyframes hide{0%,45%{opacity:1}55%,90%{opacity:0}100%{opacity:1}}.ui{animation:hide 9s ease-in-out infinite}")


def videollamadas():
    a = '<path fill="#071326" d="M58 128C52 72 78 52 102 52C130 52 150 76 144 132C142 160 150 176 144 190H60C50 174 60 156 58 128Z"/><path fill="#3f7fc4" d="M86 146H114V196H86Z"/><path fill="#7db6f2" d="M72 112C72 84 84 74 101 74C119 74 130 86 130 112C130 140 118 158 101 158C84 158 72 140 72 112Z"/><path fill="#071326" d="M70 116C70 84 88 66 108 70C126 72 134 92 132 114C124 96 112 88 104 86C94 98 82 106 70 116Z"/><path fill="#0f3765" d="M22 260C24 206 56 186 86 182C92 194 108 194 114 182C146 186 176 206 178 260Z"/>'
    b = '<path fill="#b85a22" d="M84 146H116V200H84Z"/><path fill="#f2a56b" d="M68 110C68 82 82 70 100 70C118 70 132 82 132 110C132 142 118 162 100 162C82 162 68 142 68 110Z"/><path fill="#1c0a05" d="M66 112C58 74 80 54 102 56C128 54 144 78 134 112C130 98 126 92 120 88C106 94 88 92 78 88C72 94 69 102 66 112Z"/><path fill="#5c240e" d="M18 260C20 208 52 190 84 186C92 200 108 200 116 186C148 190 180 208 182 260Z"/>'

    def tile(x, art, grad):
        return (f'<svg x="{x}" y="44" width="216" height="400" viewBox="0 0 216 400"><rect width="216" height="400" rx="26" fill="url(#{grad})"/>'
                f'<g clip-path="url(#tile)"><svg width="216" height="400" viewBox="0 0 200 260" preserveAspectRatio="xMidYMax slice">{art}</svg></g></svg>')

    marks = [("x", "M104 104L136 136M136 104L104 136"), ("o", (48, 48)), ("x", "M176 32L208 64M208 32L176 64"),
             ("o", (192, 192)), ("x", "M32 176L64 208M64 176L32 208")]
    game, css = "", ""
    for i, (kind, d) in enumerate(marks):
        game += (f'<path class="m{i}" stroke="{AMBER}" d="{d}"/>' if kind == "x"
                 else f'<circle class="m{i}" stroke="{BLUE}" cx="{d[0]}" cy="{d[1]}" r="18"/>')
        t = 8 + i * 10
        css += f"@keyframes m{i}{{0%,{t}%{{opacity:0}}{t + 2}%,94%{{opacity:1}}100%{{opacity:0}}}}.m{i}{{animation:m{i} 9s linear infinite}}"
    css += "@keyframes win{0%,58%{opacity:0}61%,94%{opacity:1}100%{opacity:0}}.win{animation:win 9s linear infinite}"
    card("videollamadas.svg", 832, 760, "Videollamadas con minijuegos, prototipo web",
         f'''{tile(44, a, "ta")}<rect x="272" y="44" width="288" height="400" rx="26" fill="#17171D"/>{tile(572, b, "tb")}
<svg x="292" y="120" width="248" height="248" viewBox="0 0 240 240" fill="none" stroke-linecap="round" stroke-width="7"><path stroke="#3A3A44" stroke-width="3" d="M84 14V226M156 14V226M14 84H226M14 156H226"/>{game}<path class="win" stroke="#FAFAFC" stroke-width="4" d="M218 22L22 218"/></svg>
<rect x="58" y="390" width="54" height="40" rx="10" fill="#060608" fill-opacity=".72"/>{text("Tú", 85, 418, 22, "Medium", WHITE, "middle")}
<rect x="586" y="390" width="64" height="40" rx="10" fill="#060608" fill-opacity=".72"/>{text("Leo", 618, 418, 22, "Medium", WHITE, "middle")}
{eq(738, 78, WHITE, (12, 24, 18), 5, 4)}
{copy("Prototipo · Web", BLUE, "Videollamadas", ["Salas instantáneas con minijuegos", "dentro, en pareja o con amigos."])}''',
         defs='''<radialGradient id="ta" cx=".7" cy=".2" r=".85"><stop stop-color="#1D5291"/><stop offset=".85" stop-color="#0A1C38"/></radialGradient>
<radialGradient id="tb" cx=".25" cy=".2" r=".85"><stop stop-color="#8A3A16"/><stop offset=".85" stop-color="#2C120A"/></radialGradient>
<clipPath id="tile"><rect width="216" height="400" rx="26"/></clipPath>''', css=EQ_CSS + css)


portada("portada.svg", "El software debería", "sentirse silencioso.")
isla()
reproductor()
videollamadas()
