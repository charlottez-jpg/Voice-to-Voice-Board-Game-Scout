"""Visual themes for the Streamlit app. Each theme is CSS layered over the base style in streamlit_app.py.

Pick one with the SCOUT_THEME environment variable or a ?theme= query parameter.
"""

TABLETOP = r'''
/* ===== Tabletop theme: felt table, wooden rails, printed game cards ===== */
.stApp {
    background:
        url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='180' height='180'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='3' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .22 0'/></filter><rect width='100%25' height='100%25' filter='url(%23n)'/></svg>"),
        radial-gradient(ellipse at 50% 18%, #2f6d50 0%, #215440 45%, #143526 100%) fixed;
}
[data-testid="stHeader"] { background: transparent; }
[data-testid="stHeader"] * { color: #f3ead3; }
.scout-hand { font-family: Caveat, "Bradley Hand", "Chalkboard SE", "Segoe Print", cursive; }

/* Hero framed in wood */
.scout-hero {
    border: 11px solid transparent; border-radius: 22px;
    background:
        linear-gradient(#172e26, #172e26) padding-box,
        repeating-linear-gradient(94deg, #8b5a31 0 7px, #774a27 7px 10px, #9a6a3c 10px 17px, #6f4423 17px 19px) border-box;
    box-shadow: 0 12px 0 #0d2418, 0 24px 44px #0009;
}

/* Printed game-board panels */
.st-key-scout_search, .st-key-scout_answer, [class*="st-key-scout_card_"],
[data-testid="stExpander"] details, [data-testid="stTabPanel"] {
    background: #fbf3df !important;
    border: 3px solid #2e2418 !important;
    box-shadow: inset 0 0 0 5px #fbf3df, inset 0 0 0 7px #c9a96b, 0 9px 0 #0d2418, 0 18px 30px #0007 !important;
}
.st-key-scout_search { border-radius: 22px !important; }
.st-key-scout_answer { border-radius: 18px !important; }
.st-key-scout_voice { background: #f1e2c2; border: 2px dashed #9b7a46; }

/* Game cards: rounded, gold inner print line, dealt slightly askew */
[class*="st-key-scout_card_"] {
    border-radius: 18px !important;
    transition: transform .3s cubic-bezier(.2,.75,.2,1), rotate .3s ease, box-shadow .3s ease;
}
.st-key-scout_feature [class*="st-key-scout_card_"] { rotate: -1.2deg; }
.st-key-scout_side [class*="st-key-scout_card_"]:nth-child(odd) { rotate: 1.6deg; }
.st-key-scout_side [class*="st-key-scout_card_"]:nth-child(even) { rotate: -.9deg; }
[class*="st-key-scout_card_"]:hover {
    rotate: 0deg; transform: translateY(-10px);
    box-shadow: inset 0 0 0 5px #fbf3df, inset 0 0 0 7px #c9a96b, 0 16px 0 #0d2418, 0 30px 40px #0008 !important;
}
.scout-cover { background: repeating-linear-gradient(45deg, #efe2c4 0 10px, #eadbb9 10px 20px); border: 2px solid #2e2418; }
[class*="st-key-scout_card_"] [data-testid="stText"], [class*="st-key-scout_card_"] [data-testid="stText"] * {
    color: #2e2418; font-family: Georgia, serif !important;
}
/* Price as a score tile */
[class*="st-key-scout_card_"] [data-testid="stMarkdownContainer"] strong {
    background: #19362b; border-radius: 7px; box-shadow: inset 0 -3px 0 #0b1d15, 0 2px 0 #c9a96b;
    color: #f6d994; display: inline-block; font-family: ui-monospace, "SF Mono", Menlo, monospace;
    letter-spacing: .04em; padding: .18rem .6rem;
}
/* Rank badges as tokens */
.scout-cover .scout-rank {
    background: repeating-linear-gradient(94deg, #8b5a31 0 6px, #774a27 6px 9px, #9a6a3c 9px 14px);
    border: 2px solid #3a2210; box-shadow: 0 3px 0 #3a2210; color: #fff3d6; font-size: .8rem;
}
.scout-cover .scout-rank.top {
    background: radial-gradient(circle at 35% 30%, #fff1b3, #e8b647 55%, #b8832a);
    border-color: #6b4512; box-shadow: 0 3px 0 #6b4512; color: #3a2210;
}
.scout-cover .scout-rank.top::before { content: "★ "; }
.scout-pullquote cite { font-family: Caveat, "Bradley Hand", "Chalkboard SE", cursive; font-size: 1.05rem; }

/* ProofAgent rail with poker-chip checks */
.scout-guard {
    background: repeating-linear-gradient(94deg, #7d5030 0 8px, #6c4426 8px 11px, #8a5c37 11px 19px);
    border: 3px solid #3a2210; box-shadow: inset 0 2px 0 #ffffff26, 0 6px 0 #0d2418, 0 12px 22px #0007;
    color: #fff3d6; text-shadow: 0 1px 0 #2b170a; padding: .7rem .9rem;
}
.scout-guard span {
    background: #2f7a55; border: 3px dashed #ffffffb0; box-shadow: 0 0 0 3px #2f7a55, 0 4px 0 3px #1c3a2a;
    font-weight: 700; margin: 0 .3rem; padding: .18rem .75rem; text-shadow: none;
}
.scout-guard span.stop { background: #b5402a; box-shadow: 0 0 0 3px #b5402a, 0 4px 0 3px #6e2516; }
.scout-guard span.skip {
    background: #efe2c4; border-color: #8a7a5c; box-shadow: 0 0 0 3px #efe2c4, 0 4px 0 3px #6c5b3e; color: #5b4a30;
}

/* Text that sits on the felt */
[data-testid="stHeading"] h3 { color: #f6ecd2; font-family: Georgia, serif; text-shadow: 0 3px 0 #0d2418; }
.scout-felt-note { color: #e9dcbc; font-size: 1.15rem; margin: 0 0 .3rem; }
[data-testid="stTabs"] [role="tablist"] { border: none !important; box-shadow: none !important; gap: .35rem; }
[data-testid="stTab"] {
    background: #ffffff1c !important; border: none !important; border-radius: 12px 12px 0 0; padding: .45rem 1rem !important;
}
[data-testid="stTab"] p, [data-testid="stTab"] { color: #f3ead3 !important; font-weight: 700; }
[data-testid="stTab"][aria-selected="true"] { background: #fbf3df !important; }
[data-testid="stTab"][aria-selected="true"] p, [data-testid="stTab"][aria-selected="true"] { color: #2e2418 !important; }
[data-testid="stTab"]::after, [data-testid="stTab"]::before { display: none !important; }
[data-testid="stTabPanel"] { border-radius: 0 14px 14px 14px; padding: 1rem 1.1rem !important; }
[data-testid="stExpander"] details { border-radius: 14px; }

/* Chunky game-piece buttons */
[data-testid="stBaseButton-primary"] {
    border: 3px solid #5e2512 !important; border-radius: 12px !important;
    box-shadow: 0 5px 0 #5e2512, 0 10px 16px #0005 !important; font-size: 1.05rem; padding: .5rem 1.4rem !important;
}
[data-testid="stBaseButton-primary"]:hover { background: #8f3a1c !important; }
[data-testid="stBaseButton-primary"]:active:not(:disabled) { box-shadow: 0 1px 0 #5e2512 !important; transform: translateY(4px); }
[class*="st-key-scout_example_"] button {
    background: #f2e4c9; border: 2px solid #2e2418 !important; border-radius: 999px !important; box-shadow: 0 3px 0 #2e2418;
}
[class*="st-key-scout_example_"] button:active { box-shadow: 0 0 0 #2e2418; transform: translateY(3px); }

/* Results are dealt onto the table */
@keyframes scout-deal {
    0% { opacity: 0; transform: translate(-40px, -200px) rotate(-16deg) rotateY(75deg) scale(.88); }
    55% { opacity: 1; }
    80% { transform: translate(0, 6px) rotate(1deg); }
    100% { transform: none; }
}
.st-key-scout_feature { animation: scout-deal 1s .5s cubic-bezier(.2,.75,.25,1) both; }
.st-key-scout_side [class*="st-key-scout_card_"] { animation: scout-deal 1s cubic-bezier(.2,.75,.25,1) both; }
@media (prefers-reduced-motion: reduce) {
    .st-key-scout_feature, .st-key-scout_side [class*="st-key-scout_card_"] { animation: none !important; }
    [class*="st-key-scout_card_"] { rotate: 0deg !important; }
}
'''

POSTER = r'''
/* ===== Retro game-box poster: halftone paper, ink outlines, offset shadows ===== */
.stApp {
    background: radial-gradient(#d8c59a 1.1px, transparent 1.4px) 0 0 / 14px 14px, #f4e9cf;
}
[data-testid="stHeader"] { background: transparent; }
.scout-hero {
    background: #2a9d8f; border: 4px solid #1c1a17; border-radius: 20px; box-shadow: 10px 10px 0 #1c1a17;
}
.scout-hero-art::after { background: linear-gradient(90deg, #2a9d8f, transparent 30%); }
.scout-hero h1 {
    color: #fff8e7; font: 900 clamp(2.9rem, 6.2vw, 5.3rem)/.9 "Arial Rounded MT Bold", "Arial Black", "Helvetica Neue", sans-serif;
    letter-spacing: -.035em; text-shadow: 5px 5px 0 #1c1a17;
}
.scout-hero p { color: #fff8e7; font-weight: 600; }
.st-key-scout_search, .st-key-scout_answer, [class*="st-key-scout_card_"],
[data-testid="stExpander"] details, [data-testid="stTabPanel"] {
    background: #fff8e7 !important; border: 3px solid #1c1a17 !important; border-radius: 16px !important;
    box-shadow: 8px 8px 0 #1c1a17 !important;
}
.st-key-scout_voice { background: #ffe3a3; border: 3px dashed #1c1a17; border-radius: 14px; }
.st-key-scout_feature [class*="st-key-scout_card_"] { box-shadow: 9px 9px 0 #e4572e !important; }
.st-key-scout_side [class*="st-key-scout_card_"] { box-shadow: 8px 8px 0 #2a9d8f !important; }
[class*="st-key-scout_card_"] { transition: transform .15s ease, box-shadow .15s ease; }
[class*="st-key-scout_card_"]:hover { transform: translate(-4px, -4px); }
.scout-cover { background: #f2b632; border: 3px solid #1c1a17; border-radius: 12px; }
.scout-cover span { color: #1c1a17; font-weight: 700; }
[class*="st-key-scout_card_"] [data-testid="stText"], [class*="st-key-scout_card_"] [data-testid="stText"] * {
    color: #1c1a17; font-family: "Arial Rounded MT Bold", "Arial Black", sans-serif !important; font-weight: 900;
}
[class*="st-key-scout_card_"] [data-testid="stMarkdownContainer"] strong {
    background: #f2b632; border: 2px solid #1c1a17; border-radius: 8px; box-shadow: 3px 3px 0 #1c1a17;
    color: #1c1a17; display: inline-block; font-weight: 900; padding: .1rem .55rem;
}
.scout-cover .scout-rank {
    background: #2a9d8f; border: 2px solid #1c1a17; box-shadow: 3px 3px 0 #1c1a17; color: #fff8e7; font-weight: 900;
}
.scout-cover .scout-rank.top {
    background: #e4572e; font-size: .9rem; letter-spacing: .04em; padding: .3rem .8rem; rotate: -8deg;
    text-transform: uppercase;
}
.scout-cover .scout-rank.top::after { content: "!"; }
.scout-pullquote::before { color: #e4572e; }
.scout-pullquote p { color: #1c1a17; font-family: "Arial Rounded MT Bold", sans-serif; font-style: normal; font-weight: 800; }
.scout-guard {
    background: #1c1a17; border: 3px solid #1c1a17; border-radius: 14px; box-shadow: 8px 8px 0 #f2b632;
}
.scout-guard span {
    background: #fff8e7; border: 2px solid #1c1a17; box-shadow: 3px 3px 0 #2a9d8f; color: #1c1a17; font-weight: 800;
}
.scout-guard span.ok::before { color: #2a9d8f; }
.scout-guard span.stop { background: #e4572e; color: #fff8e7; box-shadow: 3px 3px 0 #f2b632; }
.scout-guard span.skip { background: transparent; border: 2px dashed #fff8e7; box-shadow: none; color: #fff8e7; }
[data-testid="stHeading"] h3 {
    background: linear-gradient(transparent 58%, #f2b632 58% 92%, transparent 92%); color: #1c1a17;
    display: inline-block; font-family: "Arial Rounded MT Bold", "Arial Black", sans-serif; font-weight: 900;
    letter-spacing: -.01em; text-transform: uppercase;
}
.scout-felt-note { color: #1c1a17; font-weight: 700; }
[data-testid="stTabs"] [role="tablist"] { border: none !important; gap: .55rem; padding-bottom: .7rem; }
[data-testid="stTab"] {
    background: #fff8e7 !important; border: 2px solid #1c1a17 !important; border-radius: 999px;
    box-shadow: 3px 3px 0 #1c1a17; padding: .3rem 1rem !important;
}
[data-testid="stTab"][aria-selected="true"] { background: #f2b632 !important; }
[data-testid="stTab"] p { color: #1c1a17 !important; font-weight: 800; }
[data-testid="stTab"]::after, [data-testid="stTab"]::before { display: none !important; }
[data-testid="stTabPanel"] { padding: 1rem 1.1rem !important; }
[data-testid="stBaseButton-primary"] {
    background: #e4572e !important; border: 3px solid #1c1a17 !important; border-radius: 12px !important;
    box-shadow: 5px 5px 0 #1c1a17 !important; color: #fff8e7 !important; font-weight: 900; text-transform: uppercase;
}
[data-testid="stBaseButton-primary"]:hover { background: #cf4520 !important; }
[data-testid="stBaseButton-primary"]:active:not(:disabled) { box-shadow: 0 0 0 #1c1a17 !important; transform: translate(5px, 5px); }
[class*="st-key-scout_example_"] button {
    background: #bfe3dd; border: 2px solid #1c1a17 !important; border-radius: 999px !important; box-shadow: 3px 3px 0 #1c1a17;
    color: #1c1a17; font-weight: 800;
}
[class*="st-key-scout_example_"] button:active { box-shadow: none; transform: translate(3px, 3px); }
.scout-track { background: #1c1a17; border: 3px solid #1c1a17; box-shadow: 6px 6px 0 #2a9d8f; }
.scout-tile { background: #2a9d8f; border: 2px solid #fff8e7; box-shadow: 3px 3px 0 #0006; color: #fff8e7; }
.scout-tile--visited { background: #21786d; }
.scout-tile[aria-current="step"] { background: #f2b632; border-color: #fff8e7; color: #1c1a17; }
.scout-tile--skipped { background: transparent; border-style: dashed; }
@keyframes scout-stamp {
    0% { opacity: 0; transform: scale(.6) rotate(-6deg); } 60% { opacity: 1; transform: scale(1.06) rotate(1deg); }
    100% { transform: none; }
}
.st-key-scout_feature { animation: scout-stamp .6s .5s cubic-bezier(.3,1.4,.6,1) both; }
.st-key-scout_side [class*="st-key-scout_card_"] { animation: scout-stamp .6s cubic-bezier(.3,1.4,.6,1) both; }
@media (prefers-reduced-motion: reduce) {
    .st-key-scout_feature, .st-key-scout_side [class*="st-key-scout_card_"] { animation: none !important; }
}
'''

EDITORIAL = r'''
/* ===== Editorial magazine: paper, hairlines, display serif, one accent ===== */
.stApp { background: #f4f0e6; }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stMainBlockContainer"] { max-width: 1120px; }
.scout-hero {
    background: transparent; border-bottom: 1px solid #111; border-radius: 0; border-top: 4px solid #111;
    box-shadow: none; color: #111; min-height: 21rem;
}
.scout-hero-copy { padding: 2rem 2rem 2rem 0; }
.scout-hero-copy::before {
    color: #c2410c; content: "ISSUE 01 · VOICE SHOPPING"; display: block; font: 700 .72rem/1 Helvetica, Arial, sans-serif;
    letter-spacing: .22em; margin-bottom: 1.1rem;
}
.scout-hero h1 {
    color: #111; font: 400 clamp(3.6rem, 8.4vw, 7.2rem)/.86 Didot, "Bodoni 72", "Bodoni MT", Georgia, serif;
    letter-spacing: -.045em;
}
.scout-hero p { color: #333; font-family: Georgia, serif; font-size: 1.15rem; font-style: italic; }
.scout-hero-art { margin: 1.2rem 0; }
.scout-hero-art img { filter: grayscale(1) contrast(1.15); }
.scout-hero-art::after { background: linear-gradient(90deg, #f4f0e6, transparent 18%); }
.st-key-scout_search, .st-key-scout_answer, [data-testid="stExpander"] details, [data-testid="stTabPanel"] {
    background: transparent !important; border: none !important; border-radius: 0 !important;
    border-top: 1px solid #111 !important; box-shadow: none !important;
}
.st-key-scout_voice { background: #ebe5d6; border: none; border-left: 3px solid #c2410c; border-radius: 0; }
[class*="st-key-scout_card_"] {
    background: transparent !important; border: none !important; border-radius: 0 !important; box-shadow: none !important;
}
.st-key-scout_feature [class*="st-key-scout_card_"] { border-right: 1px solid #111 !important; padding-right: 1.4rem; }
.st-key-scout_side [class*="st-key-scout_card_"] { border-bottom: 1px solid #bbb !important; }
[class*="st-key-scout_card_"]:hover { transform: none; }
[class*="st-key-scout_card_"]:hover [data-testid="stText"] { text-decoration: underline; text-decoration-thickness: 1px; }
.scout-cover { background: #e6dfcf; border-radius: 0; }
.scout-cover img { filter: saturate(.85); }
[class*="st-key-scout_card_"] [data-testid="stText"], [class*="st-key-scout_card_"] [data-testid="stText"] * {
    color: #111; font: 400 1.45rem/1.1 Didot, "Bodoni 72", Georgia, serif !important; letter-spacing: -.01em;
}
.st-key-scout_feature [class*="st-key-scout_card_"] [data-testid="stText"],
.st-key-scout_feature [class*="st-key-scout_card_"] [data-testid="stText"] * { font-size: 2.3rem !important; }
[class*="st-key-scout_card_"] [data-testid="stMarkdownContainer"] strong {
    color: #c2410c; font: 700 .95rem Helvetica, Arial, sans-serif; letter-spacing: .08em;
}
.scout-cover .scout-rank {
    background: #111; border-radius: 0; color: #f4f0e6; font: 700 .68rem Helvetica, Arial, sans-serif;
    letter-spacing: .2em; padding: .35rem .7rem; text-transform: uppercase;
}
.scout-cover .scout-rank.top { background: #c2410c; }
.scout-docid { color: #777; letter-spacing: .04em; }
.scout-pullquote { border-top: 1px solid #111; border-bottom: 1px solid #111; padding: .9rem 0 .9rem 2.6rem; }
.scout-pullquote::before { color: #c2410c; font-size: 4.6rem; top: .2rem; }
.scout-pullquote p { color: #111; font: italic 400 1.75rem/1.25 Didot, "Bodoni 72", Georgia, serif; }
.scout-pullquote cite { color: #c2410c; font: 700 .68rem Helvetica, Arial, sans-serif; letter-spacing: .2em; text-transform: uppercase; }
.scout-guard {
    background: transparent; border-bottom: 1px solid #111; border-radius: 0; border-top: 1px solid #111;
    color: #111; font: 700 .72rem Helvetica, Arial, sans-serif; letter-spacing: .14em; text-transform: uppercase;
}
.scout-guard::after { display: none; }
.scout-guard span { background: transparent; border-radius: 0; color: #111; padding: .1rem .5rem; }
.scout-guard span.ok::before { color: #2f6b4f; }
.scout-guard span.stop { background: #c2410c; color: #fff; }
.scout-guard span.skip { border: none; color: #888; }
[data-testid="stHeading"] h3 {
    border-bottom: 1px solid #111; color: #111; font: 400 3rem/1 Didot, "Bodoni 72", Georgia, serif;
    letter-spacing: -.03em; padding-bottom: .4rem;
}
[data-testid="stHeading"] h3::before {
    color: #c2410c; content: "01 — "; font: 700 .8rem Helvetica, Arial, sans-serif; letter-spacing: .2em;
    vertical-align: middle;
}
.scout-felt-note { color: #555; font-family: Georgia, serif; font-style: italic; }
[data-testid="stTabs"] [role="tablist"] { border-bottom: 1px solid #111 !important; gap: 1.6rem; }
[data-testid="stTab"] { background: transparent !important; border-radius: 0; padding: .4rem 0 !important; }
[data-testid="stTab"] p { color: #777 !important; font: 700 .75rem Helvetica, Arial, sans-serif !important; letter-spacing: .2em; text-transform: uppercase; }
[data-testid="stTab"][aria-selected="true"] { box-shadow: inset 0 -3px 0 #c2410c; }
[data-testid="stTab"][aria-selected="true"] p { color: #111 !important; }
[data-testid="stTab"]::after, [data-testid="stTab"]::before { display: none !important; }
[data-testid="stBaseButton-primary"] {
    background: #111 !important; border: none !important; border-radius: 0 !important; box-shadow: none !important;
    color: #f4f0e6 !important; font: 700 .8rem Helvetica, Arial, sans-serif !important; letter-spacing: .2em;
    padding: .7rem 1.6rem !important; text-transform: uppercase;
}
[data-testid="stBaseButton-primary"]:hover { background: #c2410c !important; }
[class*="st-key-scout_example_"] button {
    background: transparent; border: 1px solid #111 !important; border-radius: 0 !important; color: #111;
    font-family: Georgia, serif; font-style: italic;
}
[class*="st-key-scout_example_"] button:hover { background: #111; color: #f4f0e6; }
.scout-track { background: #111; border: none; border-radius: 0; }
.scout-tile { background: #1f1f1f; border: 1px solid #444; border-radius: 0; box-shadow: none; color: #ddd; }
.scout-tile--visited { background: #2c2c2c; }
.scout-tile[aria-current="step"] { background: #c2410c; border-color: #c2410c; color: #fff; }
@keyframes scout-reveal { from { clip-path: inset(0 0 100% 0); opacity: 0; transform: translateY(18px); } }
.st-key-scout_feature { animation: scout-reveal .9s .4s cubic-bezier(.2,.75,.2,1) both; }
.st-key-scout_side [class*="st-key-scout_card_"] { animation: scout-reveal .9s cubic-bezier(.2,.75,.2,1) both; }
@media (prefers-reduced-motion: reduce) {
    .st-key-scout_feature, .st-key-scout_side [class*="st-key-scout_card_"] { animation: none !important; }
}
'''

CINEMATIC = r'''
/* ===== Cinematic dark: night glow, glass panels, gold light ===== */
.stApp {
    background:
        radial-gradient(55% 45% at 12% 0%, #1f5a43aa, transparent 70%),
        radial-gradient(45% 40% at 95% 12%, #a9472366, transparent 70%),
        radial-gradient(60% 50% at 50% 110%, #2b4d6b55, transparent 70%),
        #07090b fixed;
}
[data-testid="stHeader"] { background: transparent; }
[data-testid="stHeader"] * { color: #d9d4c7; }
.stApp p, .stApp label, .stApp li, .stApp [data-testid="stCaptionContainer"],
.stApp [data-testid="stMarkdownContainer"], .stApp [data-testid="stText"], .stApp summary, .stApp span {
    color: #e9e4d6;
}
.stApp [data-testid="stCaptionContainer"] p { color: #a8a294 !important; }
.stApp textarea, .stApp input { background: #0e1316 !important; color: #f1ead8 !important; }
.scout-hero {
    background: #0b1110; border: 1px solid #ffffff1f; border-radius: 26px;
    box-shadow: 0 30px 80px #000c, 0 0 0 1px #f6d99410, inset 0 1px 0 #ffffff14; min-height: 20rem;
}
.scout-hero-art::after { background: linear-gradient(90deg, #0b1110, transparent 45%), linear-gradient(0deg, #0b1110aa, transparent 50%); }
.scout-hero-art img { filter: saturate(1.15) contrast(1.05); }
.scout-hero h1 {
    background: linear-gradient(180deg, #fff6df 20%, #e8b45e 100%); -webkit-background-clip: text; background-clip: text;
    color: transparent; font: 300 clamp(3rem, 6.4vw, 5.6rem)/.95 "Helvetica Neue", Helvetica, Arial, sans-serif;
    letter-spacing: -.04em; text-shadow: none;
}
.scout-hero h1 .scout-letter {
    background: linear-gradient(180deg, #fff6df 25%, #e8b45e 100%); -webkit-background-clip: text; background-clip: text;
    color: transparent; filter: drop-shadow(0 0 18px #e8b45e44);
}
.scout-hero p { color: #b9b2a2; }
.st-key-scout_search, .st-key-scout_answer, [class*="st-key-scout_card_"],
[data-testid="stExpander"] details, [data-testid="stTabPanel"] {
    -webkit-backdrop-filter: blur(16px); backdrop-filter: blur(16px);
    background: #ffffff0b !important; border: 1px solid #ffffff1c !important; border-radius: 20px !important;
    box-shadow: 0 24px 60px #0009, inset 0 1px 0 #ffffff17 !important;
}
.st-key-scout_voice { background: #ffffff08; border: 1px dashed #f6d99455; border-radius: 16px; }
[class*="st-key-scout_card_"] { transition: transform .35s cubic-bezier(.2,.75,.2,1), box-shadow .35s ease, border-color .35s; }
[class*="st-key-scout_card_"]:hover {
    border-color: #f6d99466 !important; box-shadow: 0 30px 70px #000a, 0 0 40px #e8b45e22, inset 0 1px 0 #ffffff1f !important;
    transform: translateY(-6px);
}
.scout-cover { background: radial-gradient(circle at 50% 40%, #ffffff12, #ffffff04); border-radius: 14px; }
.scout-cover span { color: #8f897b; }
[class*="st-key-scout_card_"] [data-testid="stText"] { color: #f6efdc !important; font-weight: 600; }
.st-key-scout_feature [class*="st-key-scout_card_"] [data-testid="stText"] { font-size: 1.6rem !important; font-weight: 300; }
[class*="st-key-scout_card_"] [data-testid="stMarkdownContainer"] strong {
    color: #f6d994; font-size: 1.15rem; text-shadow: 0 0 18px #e8b45e88;
}
.scout-cover .scout-rank { background: #ffffff1a; border: 1px solid #ffffff33; color: #f1ead8; }
.scout-cover .scout-rank.top {
    background: linear-gradient(135deg, #f6d994, #e08a3c); border: none; box-shadow: 0 0 24px #e8a54b88; color: #1a1206;
}
.scout-docid { color: #7f796c; }
.scout-pullquote::before { color: #e8b45e; text-shadow: 0 0 20px #e8b45e88; }
.scout-pullquote p { color: #f6efdc; font-weight: 300; }
.scout-pullquote cite { color: #a8a294; }
.scout-guard {
    -webkit-backdrop-filter: blur(16px); backdrop-filter: blur(16px); background: #ffffff0b;
    border: 1px solid #ffffff1c; border-radius: 16px; box-shadow: 0 16px 40px #0008;
}
.scout-guard b { color: #f1ead8; }
.scout-guard span { background: #2f7a5533; border: 1px solid #6fd3a066; box-shadow: 0 0 16px #2f7a5566; color: #c9f2dc; }
.scout-guard span.stop { background: #b5402a44; border-color: #ff8a6a88; box-shadow: 0 0 18px #ff6a4a66; color: #ffd5c9; }
.scout-guard span.skip { background: transparent; border: 1px dashed #ffffff33; box-shadow: none; color: #8f897b; }
[data-testid="stHeading"] h3 { color: #f6efdc; font-weight: 300; letter-spacing: -.02em; }
.scout-felt-note { color: #a8a294; }
[data-testid="stTabs"] [role="tablist"] { border: none !important; gap: .45rem; }
[data-testid="stTab"] {
    background: #ffffff0d !important; border: 1px solid #ffffff1c !important; border-radius: 999px; padding: .3rem 1rem !important;
}
[data-testid="stTab"] p { color: #b9b2a2 !important; }
[data-testid="stTab"][aria-selected="true"] { border-color: #f6d99488 !important; box-shadow: 0 0 20px #e8b45e33; }
[data-testid="stTab"][aria-selected="true"] p { color: #f6d994 !important; }
[data-testid="stTab"]::after, [data-testid="stTab"]::before { display: none !important; }
[data-testid="stTabPanel"] { padding: 1rem 1.1rem !important; }
[data-testid="stBaseButton-primary"] {
    background: linear-gradient(135deg, #f6d994, #e08a3c) !important; border: none !important; border-radius: 999px !important;
    box-shadow: 0 0 28px #e8a54b66, 0 8px 20px #0008 !important; color: #1a1206 !important; font-weight: 700;
    padding: .55rem 1.5rem !important;
}
[data-testid="stBaseButton-primary"] p { color: #1a1206 !important; }
[data-testid="stBaseButton-primary"]:hover { background: linear-gradient(135deg, #ffe7ad, #ef9a4a) !important; }
[data-testid="stBaseButton-secondary"], [data-testid="stPopover"] button, a[data-testid="stBaseLinkButton-secondary"] {
    background: #ffffff0f !important; border: 1px solid #ffffff2e !important; color: #e9e4d6 !important;
}
[data-testid="stBaseButton-secondary"] p, [data-testid="stPopover"] button p,
a[data-testid="stBaseLinkButton-secondary"] p { color: #e9e4d6 !important; }
[data-testid="stBaseButton-secondary"]:disabled, [data-testid="stBaseButton-secondary"]:disabled p { color: #6f6a5f !important; }
[class*="st-key-scout_example_"] button {
    background: #ffffff0d; border: 1px solid #ffffff26 !important; border-radius: 999px !important; color: #e9e4d6;
}
[class*="st-key-scout_example_"] button:hover { background: #ffffff1a; border-color: #f6d99488 !important; color: #f6d994; }
.scout-track { background: #ffffff08; border: 1px solid #ffffff1c; border-radius: 16px; box-shadow: none; }
.scout-tile { background: #ffffff0d; border: 1px solid #ffffff1f; box-shadow: none; color: #b9b2a2; }
.scout-tile--visited { background: #2f7a5533; border-color: #6fd3a055; color: #c9f2dc; }
.scout-tile[aria-current="step"] {
    background: linear-gradient(135deg, #f6d994, #e08a3c); border: none; box-shadow: 0 0 26px #e8a54b88; color: #1a1206;
}
.scout-track-status { color: #b9b2a2; }
@keyframes scout-glow-in { from { filter: blur(10px); opacity: 0; transform: translateY(30px) scale(.97); } }
.st-key-scout_feature { animation: scout-glow-in 1s .45s cubic-bezier(.2,.75,.2,1) both; }
.st-key-scout_side [class*="st-key-scout_card_"] { animation: scout-glow-in 1s cubic-bezier(.2,.75,.2,1) both; }
@media (prefers-reduced-motion: reduce) {
    .st-key-scout_feature, .st-key-scout_side [class*="st-key-scout_card_"] { animation: none !important; }
}
'''

THEMES = {"tabletop": TABLETOP, "poster": POSTER, "editorial": EDITORIAL, "cinematic": CINEMATIC}
DEFAULT_THEME = "tabletop"
