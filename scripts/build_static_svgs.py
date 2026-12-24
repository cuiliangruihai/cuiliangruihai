#!/usr/bin/env python3
"""Generate dark & light kinetic static SVG assets for cuiliangruihai's GitHub profile."""

from pathlib import Path
import html

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

THEMES = {
    "dark": {
        "bg": "#141513",
        "bg_card": "#191a18",
        "bg_elev": "#20221e",
        "border": "#2d2f2a",
        "rule": "#383a33",
        "grid": "#1f211d",
        "accent": "#ff6e61",
        "accent_soft": "#ff9b91",
        "accent_deep": "#9e3b33",
        "amber": "#ffb347",
        "text": "#f1efe8",
        "text_sub": "#b4b2a8",
        "text_muted": "#7e7d74",
        "wave1": "rgba(255, 110, 97, 0.20)",
        "wave2": "rgba(255, 179, 71, 0.13)",
        "glow_op": "0.30",
        "term_bar": "#1c1d1a",
        "pill_bg": "#261b1a",
        "pill_border": "#5c2c27",
        "comet": "#fff3ea",
        "swatch": ["#191a18", "#2d2f2a", "#9e3b33", "#ff6e61", "#ffb347", "#f1efe8"],
    },
    "light": {
        "bg": "#f5f2eb",
        "bg_card": "#faf8f3",
        "bg_elev": "#efeae0",
        "border": "#d6d1c4",
        "rule": "#ccc6b8",
        "grid": "#eae5d9",
        "accent": "#c93b2f",
        "accent_soft": "#e56b60",
        "accent_deep": "#8f2219",
        "amber": "#d47a1f",
        "text": "#181816",
        "text_sub": "#52514a",
        "text_muted": "#7d7b72",
        "wave1": "rgba(201, 59, 47, 0.14)",
        "wave2": "rgba(212, 122, 31, 0.10)",
        "glow_op": "0.18",
        "term_bar": "#ece7dc",
        "pill_bg": "#f9e7e4",
        "pill_border": "#e3b3ad",
        "comet": "#ffffff",
        "swatch": ["#faf8f3", "#d6d1c4", "#e56b60", "#c93b2f", "#d47a1f", "#181816"],
    },
}

FONT_SANS = "'Inter', 'SF Pro Display', 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', system-ui, -apple-system, sans-serif"
FONT_MONO = "'JetBrains Mono', 'SF Mono', 'Fira Code', ui-monospace, Menlo, Consolas, monospace"


def build_hero(mode: str) -> str:
    t = THEMES[mode]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 310" width="1000" height="310" role="img" aria-label="Liangruihai Cui — GitHub Profile Banner">
  <defs>
    <clipPath id="card-clip-{mode}">
      <rect x="0.5" y="0.5" width="999" height="309" rx="18"/>
    </clipPath>
    <linearGradient id="bg-grad-{mode}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['bg_card']}"/>
      <stop offset="100%" stop-color="{t['bg']}"/>
    </linearGradient>
    <radialGradient id="orb-glow-{mode}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="{t['glow_op']}"/>
      <stop offset="55%" stop-color="{t['amber']}" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="{t['accent']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="accent-line-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['accent']}"/>
      <stop offset="55%" stop-color="{t['amber']}"/>
      <stop offset="100%" stop-color="{t['accent']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="infinity-grad-{mode}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['accent']}"/>
      <stop offset="50%" stop-color="{t['accent_soft']}"/>
      <stop offset="100%" stop-color="{t['amber']}"/>
    </linearGradient>
    <pattern id="grid-{mode}" width="28" height="28" patternUnits="userSpaceOnUse">
      <path d="M 28 0 L 0 0 0 28" fill="none" stroke="{t['grid']}" stroke-width="1"/>
    </pattern>
    <filter id="coral-blur-{mode}" x="-35%" y="-35%" width="170%" height="170%">
      <feGaussianBlur stdDeviation="5.5" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>

  <style>
    .pulse-ring {{
      transform-box: fill-box;
      transform-origin: center;
      animation: beacon 2.4s ease-out infinite;
    }}
    .glow-breathe {{
      animation: breathe 5.5s ease-in-out infinite;
    }}
    .comet-loop {{
      stroke-dasharray: 52 348;
      animation: comet 3.2s linear infinite;
    }}
    .wave-a {{
      animation: slideA 12s linear infinite;
    }}
    .wave-b {{
      animation: slideB 18s linear infinite;
    }}
    .scan-bar {{
      animation: scan 6.5s ease-in-out infinite;
    }}
    .spark-1 {{ animation: rise 5.2s ease-in-out infinite; }}
    .spark-2 {{ animation: rise 6.6s ease-in-out 1.4s infinite; }}
    .spark-3 {{ animation: rise 4.8s ease-in-out 2.6s infinite; }}
    .spark-4 {{ animation: rise 7.1s ease-in-out 0.7s infinite; }}
    .bar-pulse {{ animation: barSlide 3.6s ease-in-out infinite; }}
    @keyframes beacon {{
      0% {{ transform: scale(1); opacity: 0.85; }}
      100% {{ transform: scale(2.8); opacity: 0; }}
    }}
    @keyframes breathe {{
      0%, 100% {{ opacity: 0.78; }}
      50% {{ opacity: 1; }}
    }}
    @keyframes comet {{
      0% {{ stroke-dashoffset: 400; }}
      100% {{ stroke-dashoffset: 0; }}
    }}
    @keyframes slideA {{
      0% {{ transform: translateX(0); }}
      100% {{ transform: translateX(-1000px); }}
    }}
    @keyframes slideB {{
      0% {{ transform: translateX(-1000px); }}
      100% {{ transform: translateX(0); }}
    }}
    @keyframes scan {{
      0%, 100% {{ transform: translateX(0); opacity: 0.25; }}
      50% {{ transform: translateX(520px); opacity: 0.85; }}
    }}
    @keyframes rise {{
      0% {{ transform: translateY(18px); opacity: 0; }}
      25% {{ opacity: 0.9; }}
      75% {{ opacity: 0.7; }}
      100% {{ transform: translateY(-28px); opacity: 0; }}
    }}
    @keyframes barSlide {{
      0%, 100% {{ opacity: 0.7; }}
      50% {{ opacity: 1; }}
    }}
  </style>

  <g clip-path="url(#card-clip-{mode})">
    <!-- Base & architectural grid -->
    <rect width="1000" height="310" fill="url(#bg-grad-{mode})"/>
    <rect width="1000" height="310" fill="url(#grid-{mode})" opacity="0.85"/>

    <!-- Ambient coral ember glow on right stage -->
    <circle cx="836" cy="154" r="175" fill="url(#orb-glow-{mode})" class="glow-breathe"/>

    <!-- Subtle flowing coral waves along bottom -->
    <g class="wave-a">
      <path d="M0 272 Q 125 250, 250 272 T 500 272 T 750 272 T 1000 272 T 1250 272 T 1500 272 T 1750 272 T 2000 272 L 2000 315 L 0 315 Z" fill="{t['wave1']}"/>
    </g>
    <g class="wave-b">
      <path d="M0 282 Q 166 262, 333 282 T 666 282 T 1000 282 T 1333 282 T 1666 282 T 2000 282 L 2000 315 L 0 315 Z" fill="{t['wave2']}"/>
    </g>

    <!-- Architectural divider rules honoring original header geometry -->
    <path d="M44 58 H956 M44 252 H956 M706 58 V252" stroke="{t['rule']}" stroke-width="1" fill="none"/>
    <!-- Animated shimmer glider along top rail -->
    <rect x="44" y="57.2" width="140" height="2" rx="1" fill="{t['accent']}" class="scan-bar"/>

    <!-- Top telemetry header -->
    <circle cx="52" cy="34" r="5" fill="{t['accent']}"/>
    <circle cx="52" cy="34" r="5" fill="none" stroke="{t['accent']}" stroke-width="1.8" class="pulse-ring"/>
    <text x="68" y="39" font-family="{FONT_MONO}" font-size="13.5" font-weight="600" letter-spacing="2.2" fill="{t['text_sub']}">PERSONAL INDEX // CUILIANGRUIHAI</text>
    <text x="956" y="39" text-anchor="end" font-family="{FONT_MONO}" font-size="13" letter-spacing="1.8" fill="{t['text_muted']}">GITHUB · EST. 2020 · BUILD LAB</text>

    <!-- Left typography stage -->
    <rect x="44" y="76" width="218" height="24" rx="12" fill="{t['pill_bg']}" stroke="{t['pill_border']}" stroke-width="1"/>
    <text x="153" y="92" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" font-weight="600" letter-spacing="1.4" fill="{t['accent']}">01 // DEVELOPER &amp; BUILDER</text>

    <text x="42" y="156" font-family="{FONT_SANS}" font-size="58" font-weight="800" letter-spacing="-2.2" fill="{t['text']}">Liangruihai Cui</text>

    <!-- Glowing coral accent bar -->
    <rect x="44" y="170" width="380" height="3.5" rx="1.75" fill="url(#accent-line-{mode})" class="bar-pulse"/>

    <text x="44" y="204" font-family="{FONT_SANS}" font-size="18.5" font-weight="500" fill="{t['text_sub']}">Quant Research · Local-First Apps · AI Agents · Creative Web</text>
    <text x="44" y="232" font-family="{FONT_SANS}" font-size="14.5" fill="{t['text_muted']}">把复杂研究与想法，打磨成可复现、有手感、本地优先的软件工具</text>

    <!-- Right kinetic orbital infinity emblem -->
    <g transform="translate(831, 155)">
      <!-- Outer rotating dashed telemetry ring -->
      <circle cx="0" cy="0" r="82" fill="none" stroke="{t['rule']}" stroke-width="1" stroke-dasharray="4 7">
        <animateTransform attributeName="transform" type="rotate" from="0 0 0" to="360 0 0" dur="34s" repeatCount="indefinite"/>
      </circle>
      <!-- Inner counter-rotating precision arc ring -->
      <circle cx="0" cy="0" r="68" fill="none" stroke="{t['accent']}" stroke-opacity="0.32" stroke-width="1.4" stroke-dasharray="28 18 8 18">
        <animateTransform attributeName="transform" type="rotate" from="360 0 0" to="0 0 0" dur="22s" repeatCount="indefinite"/>
      </circle>
      <!-- Subtle crosshair coordinates -->
      <path d="M-92 0 H-76 M76 0 H92 M0 -92 V-76 M0 76 V92" stroke="{t['rule']}" stroke-width="1"/>

      <!-- Glowing infinity loop (evolved from original signature mark) -->
      <path d="M0 0 C-38 -46 -64 -33 -64 0 C-64 33 -38 46 0 0 C38 -46 64 -33 64 0 C64 33 38 46 0 0 Z"
            fill="none" stroke="{t['accent']}" stroke-width="8" stroke-opacity="0.22" filter="url(#coral-blur-{mode})"/>
      <path d="M0 0 C-38 -46 -64 -33 -64 0 C-64 33 -38 46 0 0 C38 -46 64 -33 64 0 C64 33 38 46 0 0 Z"
            fill="none" stroke="url(#infinity-grad-{mode})" stroke-width="5.2" stroke-linecap="round" stroke-linejoin="round"/>
      <!-- Racing luminous comet along the infinity path -->
      <path d="M0 0 C-38 -46 -64 -33 -64 0 C-64 33 -38 46 0 0 C38 -46 64 -33 64 0 C64 33 38 46 0 0 Z"
            fill="none" stroke="{t['comet']}" stroke-width="3.2" stroke-linecap="round" class="comet-loop"/>

      <!-- Floating ember sparks -->
      <circle cx="-54" cy="-42" r="2.6" fill="{t['accent']}" class="spark-1"/>
      <circle cx="58" cy="-34" r="2.1" fill="{t['amber']}" class="spark-2"/>
      <circle cx="48" cy="48" r="2.4" fill="{t['accent_soft']}" class="spark-3"/>
      <circle cx="-46" cy="44" r="1.9" fill="{t['amber']}" class="spark-4"/>
    </g>

    <!-- Subtle bottom HUD micro-label -->
    <text x="44" y="286" font-family="{FONT_MONO}" font-size="11.5" letter-spacing="1.4" fill="{t['text_muted']}">STATUS: SHIPPING  ·  THEME: OBSIDIAN CORAL  ·  MODE: {mode.upper()}</text>
    <text x="956" y="286" text-anchor="end" font-family="{FONT_MONO}" font-size="11.5" letter-spacing="1.4" fill="{t['accent']}">∞  KEEP BUILDING</text>
  </g>

  <!-- Crisp outer border -->
  <rect x="0.5" y="0.5" width="999" height="309" rx="18" fill="none" stroke="{t['border']}" stroke-width="1"/>
</svg>
"""


def build_typing(mode: str) -> str:
    t = THEMES[mode]
    lines = [
        "Quant Research & Multi-Factor Pipelines  ·  量化因子挖掘与多因子回测实验室",
        "Local-First Apps & macOS Craft  ·  本地优先词汇工作台与双语 Rime 输入法",
        "AI Agents, Codex Pets & Creative Web  ·  AI 智能体、动画桌宠与沉浸式非遗展陈",
        "Python · C++ · TypeScript · Swift · Java · LaTeX  //  Always Exploring ∞",
    ]
    # Native SVG clipPath + SMIL <animate> works consistently across Safari, Chrome, Firefox,
    # and keeps line 1 visible in static SVG renderers.
    total = 16.0
    clips = []
    texts = []
    for idx, text in enumerate(lines):
        # Each phrase gets 25% of the 16s loop: fast typewriter reveal, hold, crisp fade.
        p0 = idx * 0.25
        p_in = p0 + 0.01
        p_typed = p0 + 0.11
        p_hold = p0 + 0.225
        p_out = p0 + 0.245
        if idx == 0:
            # Start visible at t=0 so first paint has zero blank frame
            key_times = f"0;0.19;0.225;0.245;0.99;1"
            op_vals = "1;1;1;0;0;1"
            w_key_times = f"0;0.19;0.245;0.99;1"
            w_vals = "845;845;0;0;845"
            init_op = "1"
            init_w = "845"
        else:
            key_times = f"0;{p0:.3f};{p_in:.3f};{p_hold:.3f};{p_out:.3f};1"
            op_vals = "0;0;1;1;0;0"
            w_key_times = f"0;{p0:.3f};{p_typed:.3f};{p_hold:.3f};{p_out:.3f};1"
            w_vals = "0;0;845;845;0;0"
            init_op = "0"
            init_w = "0"
        clips.append(
            f'    <clipPath id="type-clip-{mode}-{idx}">'
            f'<rect x="62" y="0" width="{init_w}" height="58">'
            f'<animate attributeName="width" values="{w_vals}" keyTimes="{w_key_times}" dur="{total}s" repeatCount="indefinite"/>'
            f'</rect></clipPath>'
        )
        texts.append(
            f'  <g clip-path="url(#type-clip-{mode}-{idx})" opacity="{init_op}">'
            f'<animate attributeName="opacity" values="{op_vals}" keyTimes="{key_times}" dur="{total}s" repeatCount="indefinite"/>'
            f'<text x="62" y="34" font-family="{FONT_MONO}" font-size="14.2" font-weight="500" fill="{t["text"]}">{html.escape(text)}</text>'
            f'</g>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 58" width="1000" height="58" role="img" aria-label="Dynamic Typing Tagline">
  <defs>
    <linearGradient id="tbg-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['bg_card']}"/>
      <stop offset="50%" stop-color="{t['bg_elev']}"/>
      <stop offset="100%" stop-color="{t['bg_card']}"/>
    </linearGradient>
{chr(10).join(clips)}
  </defs>
  <style>
    .cursor {{ animation: blink 1s steps(1) infinite; }}
    .eq1 {{ animation: eq 1.4s ease-in-out infinite; transform-origin: bottom; transform-box: fill-box; }}
    .eq2 {{ animation: eq 1.1s ease-in-out 0.2s infinite; transform-origin: bottom; transform-box: fill-box; }}
    .eq3 {{ animation: eq 1.6s ease-in-out 0.4s infinite; transform-origin: bottom; transform-box: fill-box; }}
    .eq4 {{ animation: eq 1.2s ease-in-out 0.6s infinite; transform-origin: bottom; transform-box: fill-box; }}
    @keyframes blink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0; }}
    }}
    @keyframes eq {{
      0%, 100% {{ transform: scaleY(0.35); }}
      50% {{ transform: scaleY(1); }}
    }}
  </style>

  <rect x="0.5" y="0.5" width="999" height="57" rx="12" fill="url(#tbg-{mode})" stroke="{t['border']}" stroke-width="1"/>
  <rect x="14" y="14" width="32" height="30" rx="8" fill="{t['pill_bg']}" stroke="{t['pill_border']}" stroke-width="1"/>
  <text x="30" y="34" text-anchor="middle" font-family="{FONT_MONO}" font-size="16" font-weight="700" fill="{t['accent']}">❯</text>

{chr(10).join(texts)}

  <!-- Right live telemetry cursor + equalizer -->
  <rect x="920" y="21" width="9" height="17" rx="2" fill="{t['accent']}" class="cursor"/>
  <g transform="translate(944, 20)">
    <rect x="0" y="2" width="4" height="16" rx="2" fill="{t['accent']}" class="eq1"/>
    <rect x="8" y="2" width="4" height="16" rx="2" fill="{t['amber']}" class="eq2"/>
    <rect x="16" y="2" width="4" height="16" rx="2" fill="{t['accent_soft']}" class="eq3"/>
    <rect x="24" y="2" width="4" height="16" rx="2" fill="{t['accent']}" class="eq4"/>
  </g>
</svg>
"""


def build_terminal(mode: str) -> str:
    t = THEMES[mode]
    rows = [
        ("User", "Liangruihai Cui (Reha)  ·  @cuiliangruihai"),
        ("Focus", "Quant Research · Local-First Apps · AI Agents · Creative Web"),
        ("Building", "factor-zoo (量化因子实验室) &amp; vocab-internalization (词汇内化)"),
        ("Side Quests", "macOS Rime 双语输入法 · Codex 动画桌宠 · 闽都非遗数字展陈"),
        ("Languages", "Python · C++ · TypeScript · JavaScript · Swift · Java · C · LaTeX"),
        ("Philosophy", "Make complex workflows reproducible, tactile &amp; joyful to use."),
    ]
    rows_svg = []
    y = 116
    for idx, (k, v) in enumerate(rows):
        rows_svg.append(
            f'<g class="row r{idx+1}">'
            f'<text x="332" y="{y}" font-family="{FONT_MONO}" font-size="13.5" font-weight="700" fill="{t["accent"]}">{k:<12}</text>'
            f'<text x="444" y="{y}" font-family="{FONT_MONO}" font-size="13.5" fill="{t["text_muted"]}">:</text>'
            f'<text x="462" y="{y}" font-family="{FONT_SANS}" font-size="13.8" fill="{t["text"]}">{v}</text>'
            f"</g>"
        )
        y += 28

    swatches = []
    sx = 71.5
    for c in t["swatch"]:
        swatches.append(f'<rect x="{sx}" y="254" width="26" height="14" rx="4" fill="{c}" stroke="{t["border"]}" stroke-width="0.8"/>')
        sx += 31

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 322" width="1000" height="322" role="img" aria-label="Cyber Terminal Profile Card">
  <defs>
    <clipPath id="term-clip-{mode}">
      <rect x="0.5" y="0.5" width="999" height="321" rx="16"/>
    </clipPath>
    <linearGradient id="sigil-grad-{mode}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['accent']}"/>
      <stop offset="100%" stop-color="{t['amber']}"/>
    </linearGradient>
  </defs>
  <style>
    .blink-cur {{ animation: curBlink 1.05s steps(1) infinite; }}
    .sigil-pulse {{ animation: sPulse 4s ease-in-out infinite; }}
    @keyframes curBlink {{
      0%, 50% {{ opacity: 1; }}
      51%, 100% {{ opacity: 0; }}
    }}
    @keyframes sPulse {{
      0%, 100% {{ opacity: 0.72; }}
      50% {{ opacity: 1; }}
    }}
  </style>

  <g clip-path="url(#term-clip-{mode})">
    <rect width="1000" height="322" fill="{t['bg_card']}"/>
    <!-- Title bar -->
    <rect width="1000" height="38" fill="{t['term_bar']}"/>
    <line x1="0" y1="38" x2="1000" y2="38" stroke="{t['border']}" stroke-width="1"/>
    <circle cx="24" cy="19" r="5.8" fill="{t['accent']}"/>
    <circle cx="44" cy="19" r="5.8" fill="{t['amber']}"/>
    <circle cx="64" cy="19" r="5.8" fill="{t['text_muted']}"/>
    <text x="500" y="23.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="12.5" fill="{t['text_muted']}">reha@cuiliangruihai  —  zsh  —  neofetch --profile</text>
    <text x="974" y="23.5" text-anchor="end" font-family="{FONT_MONO}" font-size="11.5" fill="{t['accent']}">● ONLINE</text>

    <!-- Left decorative sigil card -->
    <rect x="28" y="58" width="268" height="236" rx="12" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>
    <g transform="translate(162, 134)">
      <polygon points="0,-54 47,-27 47,27 0,54 -47,27 -47,-27" fill="none" stroke="{t['rule']}" stroke-width="1.2"/>
      <polygon points="0,-42 36,-21 36,21 0,42 -36,21 -36,-21" fill="none" stroke="url(#sigil-grad-{mode})" stroke-width="1.5" stroke-dasharray="6 4" class="sigil-pulse">
        <animateTransform attributeName="transform" type="rotate" from="0 0 0" to="360 0 0" dur="42s" repeatCount="indefinite"/>
      </polygon>
      <path d="M0 0 C-18 -22 -31 -15 -31 0 C-31 15 -18 22 0 0 C18 -22 31 -15 31 0 C31 15 18 22 0 0 Z"
            fill="none" stroke="url(#sigil-grad-{mode})" stroke-width="4" stroke-linecap="round"/>
    </g>
    <text x="162" y="214" text-anchor="middle" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="2" fill="{t['text']}">CUILIANGRUIHAI</text>
    <text x="162" y="234" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.8" letter-spacing="1.2" fill="{t['text_muted']}">SYS: NOMINAL · EST. 2020</text>
    {"".join(swatches)}

    <!-- Right terminal output -->
    <text x="332" y="82" font-family="{FONT_MONO}" font-size="14" font-weight="700" fill="{t['accent']}">➜</text>
    <text x="352" y="82" font-family="{FONT_MONO}" font-size="14" font-weight="600" fill="{t['amber']}">~</text>
    <text x="374" y="82" font-family="{FONT_MONO}" font-size="14" fill="{t['text']}">neofetch --profile cuiliangruihai</text>
    <line x1="332" y1="94" x2="964" y2="94" stroke="{t['rule']}" stroke-width="1" stroke-dasharray="3 4"/>

    {"".join(rows_svg)}

    <!-- Active prompt at bottom -->
    <line x1="332" y1="274" x2="964" y2="274" stroke="{t['rule']}" stroke-width="1"/>
    <text x="332" y="298" font-family="{FONT_MONO}" font-size="13.5" font-weight="700" fill="{t['accent']}">➜</text>
    <text x="352" y="298" font-family="{FONT_MONO}" font-size="13.5" font-weight="600" fill="{t['amber']}">~/projects</text>
    <text x="444" y="298" font-family="{FONT_MONO}" font-size="13.5" fill="{t['text_sub']}">git commit -m "build something tactile &amp; useful"</text>
    <rect x="844" y="285" width="9" height="16" rx="1.5" fill="{t['accent']}" class="blink-cur"/>
  </g>
  <rect x="0.5" y="0.5" width="999" height="321" rx="16" fill="none" stroke="{t['border']}" stroke-width="1"/>
</svg>
"""


def build_footer(mode: str) -> str:
    t = THEMES[mode]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 128" width="1000" height="128" role="img" aria-label="Footer Wave">
  <defs>
    <clipPath id="foot-clip-{mode}">
      <rect x="0.5" y="0.5" width="999" height="127" rx="16"/>
    </clipPath>
    <linearGradient id="fbg-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['bg']}"/>
      <stop offset="50%" stop-color="{t['bg_card']}"/>
      <stop offset="100%" stop-color="{t['bg']}"/>
    </linearGradient>
    <linearGradient id="finf-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['accent']}"/>
      <stop offset="100%" stop-color="{t['amber']}"/>
    </linearGradient>
  </defs>
  <style>
    .fw1 {{ animation: fSlideA 11s linear infinite; }}
    .fw2 {{ animation: fSlideB 16s linear infinite; }}
    @keyframes fSlideA {{
      0% {{ transform: translateX(0); }}
      100% {{ transform: translateX(-1000px); }}
    }}
    @keyframes fSlideB {{
      0% {{ transform: translateX(-1000px); }}
      100% {{ transform: translateX(0); }}
    }}
  </style>

  <g clip-path="url(#foot-clip-{mode})">
    <rect width="1000" height="128" fill="url(#fbg-{mode})"/>
    <!-- Animated top waves -->
    <g class="fw1">
      <path d="M0 32 Q 125 56, 250 32 T 500 32 T 750 32 T 1000 32 T 1250 32 T 1500 32 T 1750 32 T 2000 32 L 2000 0 L 0 0 Z" fill="{t['wave1']}"/>
    </g>
    <g class="fw2">
      <path d="M0 24 Q 166 44, 333 24 T 666 24 T 1000 24 T 1333 24 T 1666 24 T 2000 24 L 2000 0 L 0 0 Z" fill="{t['wave2']}"/>
    </g>

    <!-- Center infinity icon + signoff -->
    <g transform="translate(500, 62)">
      <path d="M0 0 C-11 -13 -19 -9 -19 0 C-19 9 -11 13 0 0 C11 -13 19 -9 19 0 C19 9 11 13 0 0 Z"
            fill="none" stroke="url(#finf-{mode})" stroke-width="2.6" stroke-linecap="round"/>
    </g>
    <text x="500" y="92" text-anchor="middle" font-family="{FONT_MONO}" font-size="13" font-weight="600" letter-spacing="2.4" fill="{t['text']}">THANKS FOR STOPPING BY  ·  CUILIANGRUIHAI</text>
    <text x="500" y="112" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" letter-spacing="1.4" fill="{t['text_muted']}">OBSIDIAN CORAL EDITION  ·  AUTO-SYNCED DAILY VIA GITHUB ACTIONS</text>
  </g>
  <rect x="0.5" y="0.5" width="999" height="127" rx="16" fill="none" stroke="{t['border']}" stroke-width="1"/>
</svg>
"""


def main() -> None:
    for mode in ("dark", "light"):
        (ASSETS / f"hero-{mode}.svg").write_text(build_hero(mode), encoding="utf-8")
        (ASSETS / f"typing-{mode}.svg").write_text(build_typing(mode), encoding="utf-8")
        (ASSETS / f"terminal-{mode}.svg").write_text(build_terminal(mode), encoding="utf-8")
        (ASSETS / f"footer-{mode}.svg").write_text(build_footer(mode), encoding="utf-8")
    print("Generated 8 static kinetic SVG assets in", ASSETS)


if __name__ == "__main__":
    main()
