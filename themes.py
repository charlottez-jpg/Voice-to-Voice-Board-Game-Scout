"""Visual theme for the Streamlit app: CSS layered over the base style in streamlit_app.py.

Fonts (Bricolage Grotesque, Space Mono; SIL Open Font License) are served from static/fonts.
"""

ARCADE = r'''
/* ===== Arcade poster: neo-brutalist bento layout ===== */
@font-face {
    font-family: "Bricolage Grotesque"; font-display: swap; font-stretch: 75% 100%; font-weight: 200 800;
    src: url("/app/static/fonts/bricolage-grotesque.woff2") format("woff2");
}
@font-face {
    font-family: "Space Mono"; font-display: swap; font-weight: 700;
    src: url("/app/static/fonts/space-mono-bold.woff2") format("woff2");
}
.stApp {
    --ink: #17140f; --paper: #f6ecd4; --cream: #fffaf0; --mustard: #f4b42c; --teal: #1f9e8f;
    --tomato: #ef5a33; --pink: #ffd6e3; --sky: #d4e9ff;
    --display: "Bricolage Grotesque", "Arial Rounded MT Bold", "Helvetica Neue", sans-serif;
    --mono: "Space Mono", "SF Mono", Menlo, monospace;
    background: radial-gradient(#d9c595 1.1px, transparent 1.5px) 0 0 / 16px 16px, var(--paper);
}
[data-testid="stHeader"] { background: transparent; }
[data-testid="stMainBlockContainer"] { max-width: 1180px; padding-top: 1.2rem; }

/* Nav */
.arc-nav {
    align-items: center; background: var(--ink); border-radius: 999px; box-shadow: 5px 5px 0 var(--mustard);
    color: var(--cream); display: flex; justify-content: space-between; margin: 0 0 1.2rem; padding: .5rem .55rem .5rem 1.1rem;
    animation: arc-drop .7s cubic-bezier(.2,.8,.2,1) both;
}
.arc-logo { align-items: center; display: flex; font: 800 1.08rem var(--display); gap: .6rem; letter-spacing: -.01em; }
.arc-logo-dot { background: var(--tomato); border-radius: 50%; box-shadow: 0 0 0 3px var(--cream); height: .85rem; width: .85rem; }
.arc-nav-tags { display: flex; gap: .35rem; }
.arc-nav-tags span {
    border: 2px solid var(--cream); border-radius: 999px; font: 700 .68rem var(--mono); letter-spacing: .08em;
    padding: .25rem .65rem; text-transform: uppercase;
}
.arc-nav-tags span:nth-child(1) { background: var(--tomato); }
.arc-nav-tags span:nth-child(2) { background: var(--teal); }
.arc-nav-tags span:nth-child(3) { background: var(--mustard); color: var(--ink); }
.arc-nav-tags span:nth-child(4) { background: var(--cream); color: var(--ink); }

/* Hero */
.arc-hero { align-items: center; display: grid; gap: 2.6rem; grid-template-columns: 1.15fr .85fr; padding: 1.4rem 0 2.6rem; }
.arc-kicker {
    background: var(--cream); border: 2px solid var(--ink); border-radius: 999px; box-shadow: 3px 3px 0 var(--ink);
    color: var(--ink); display: inline-block; font: 700 .72rem var(--mono); letter-spacing: .12em; padding: .3rem .8rem;
    rotate: -2deg; text-transform: uppercase;
}
.arc-hero h1 {
    color: var(--ink); font: 800 clamp(3.1rem, 7vw, 6.3rem)/.92 var(--display); letter-spacing: -.05em;
    margin: 1.1rem 0 1.2rem; padding: 0;
}
.arc-line { animation: arc-up .9s cubic-bezier(.2,.8,.2,1) both; display: block; }
.arc-line:nth-child(2) { animation-delay: .12s; }
.arc-rotator {
    background: var(--tomato); border: 4px solid var(--ink); border-radius: .16em; box-shadow: 6px 6px 0 var(--ink);
    color: var(--cream); display: inline-block; height: 1.02em; line-height: 1.02em; margin-top: .12em;
    overflow: hidden; padding: 0 .16em; rotate: -1.5deg; vertical-align: top;
}
.arc-rotator-track { animation: arc-rotate 10s cubic-bezier(.7,0,.25,1) infinite; display: flex; flex-direction: column; }
.arc-rotator-track span { height: 1.02em; white-space: nowrap; }
.arc-hero p { color: #3a3226; font-size: 1.16rem; line-height: 1.5; margin: 0 0 1.3rem; max-width: 34ch;
    animation: arc-up .9s .25s cubic-bezier(.2,.8,.2,1) both; }
.arc-cta {
    animation: arc-bob 1.8s ease-in-out infinite; color: var(--ink); display: inline-block; font: 700 .78rem var(--mono);
    letter-spacing: .12em; text-transform: uppercase;
}
.arc-hero-art { padding: 1rem 1.2rem 1.6rem; position: relative; animation: arc-up 1s .2s cubic-bezier(.2,.8,.2,1) both; }
.arc-tilt {
    aspect-ratio: 4 / 3.3; background: var(--teal); border: 4px solid var(--ink); border-radius: 24px;
    box-shadow: 12px 12px 0 var(--ink); margin: 0; overflow: hidden; rotate: 3deg;
    transition: rotate .5s cubic-bezier(.2,.8,.2,1), transform .5s cubic-bezier(.2,.8,.2,1), box-shadow .5s;
}
.arc-tilt img { display: block; height: 100%; object-fit: cover; width: 100%; }
.arc-hero-art:hover .arc-tilt { box-shadow: 16px 16px 0 var(--ink); rotate: 0deg; transform: scale(1.02); }
.arc-badge {
    background: var(--mustard); border: 4px solid var(--ink); border-radius: 50%; bottom: -.4rem; box-shadow: 5px 5px 0 var(--ink);
    display: grid; height: 8.4rem; left: -1.2rem; place-items: center; position: absolute; width: 8.4rem;
}
.arc-ring { animation: arc-spin 16s linear infinite; inset: 0; position: absolute; }
.arc-ring span {
    color: var(--ink); font: 700 .74rem var(--mono); height: 50%; left: 50%; padding-top: .32rem; position: absolute;
    top: 0; transform: translateX(-50%) rotate(var(--a)); transform-origin: 50% 100%;
}
.arc-badge .scout-meeple { transform: scale(1.25); }
.arc-die {
    animation: arc-float 4.2s ease-in-out infinite;
    background:
        radial-gradient(circle at 26% 26%, var(--ink) 0 11%, transparent 12%),
        radial-gradient(circle at 74% 74%, var(--ink) 0 11%, transparent 12%),
        radial-gradient(circle at 74% 26%, var(--ink) 0 11%, transparent 12%),
        radial-gradient(circle at 26% 74%, var(--ink) 0 11%, transparent 12%),
        radial-gradient(circle at 50% 50%, var(--ink) 0 11%, transparent 12%), var(--cream);
    border: 3px solid var(--ink); border-radius: 14px; box-shadow: 4px 4px 0 var(--ink); height: 3.6rem;
    position: absolute; right: -.2rem; rotate: 14deg; top: -.3rem; width: 3.6rem;
}

/* Marquee bands */
.arc-marquee, .arc-footer { overflow: hidden; }
.arc-marquee {
    background: var(--mustard); border-block: 4px solid var(--ink); box-shadow: 0 6px 0 var(--ink);
    margin: 0 -1.5rem 2.6rem; rotate: -1.4deg;
}
.arc-marquee-track { animation: arc-marquee 28s linear infinite; display: flex; width: max-content; }
.arc-marquee-track span, .arc-marquee-track i { white-space: nowrap; }
.arc-marquee span { color: var(--ink); font: 800 1.4rem var(--display); letter-spacing: -.01em; padding: .55rem 1.1rem; text-transform: uppercase; }
.arc-marquee i { align-self: center; color: var(--tomato); font-style: normal; font-size: 1.3rem; }
.arc-footer { background: var(--ink); border-radius: 999px; margin: 2.8rem 0 1rem; }
.arc-footer .arc-marquee-track { animation-duration: 36s; }
.arc-footer span { color: var(--cream); font: 700 .78rem var(--mono); letter-spacing: .12em; padding: .7rem 1.1rem; text-transform: uppercase; }
.arc-footer i { align-self: center; color: var(--mustard); font-style: normal; }

/* Bento tiles */
.st-key-scout_search, .st-key-scout_voice_tile, .st-key-scout_answer, [class*="st-key-scout_card_"],
[data-testid="stExpander"] details, [data-testid="stTabPanel"] {
    border: 3px solid var(--ink) !important; border-radius: 24px !important; box-shadow: 7px 7px 0 var(--ink) !important;
}
.st-key-scout_search, .st-key-scout_voice_tile { padding: 1.3rem 1.4rem !important; transition: transform .2s ease, box-shadow .2s ease; }
.st-key-scout_search { animation: arc-up .8s .35s cubic-bezier(.2,.8,.2,1) both; background: var(--cream) !important; }
.st-key-scout_voice_tile { animation: arc-up .8s .5s cubic-bezier(.2,.8,.2,1) both; background: var(--teal) !important; height: 100%; }
.st-key-scout_search:hover, .st-key-scout_voice_tile:hover { box-shadow: 10px 10px 0 var(--ink) !important; transform: translate(-3px, -3px); }
.st-key-scout_voice { background: transparent; border: none; padding: 0; }
.st-key-scout_voice_tile p, .st-key-scout_voice_tile label, .st-key-scout_voice_tile span,
.st-key-scout_voice_tile [data-testid="stCaptionContainer"] p { color: var(--cream) !important; }
.st-key-scout_voice_tile [data-testid="stAudioInput"] { border: 3px solid var(--ink); border-radius: 16px; box-shadow: 4px 4px 0 var(--ink); }
.st-key-scout_voice_tile button[kind="secondary"], .st-key-scout_voice_tile [data-testid="stBaseButton-secondary"] {
    background: var(--cream) !important; border: 2px solid var(--ink) !important; border-radius: 999px !important;
    box-shadow: 3px 3px 0 var(--ink); color: var(--ink) !important;
}
.st-key-scout_voice_tile [data-testid="stBaseButton-secondary"] p { color: var(--ink) !important; }
.arc-tile-head { align-items: baseline; color: var(--ink); display: flex; flex-wrap: wrap; gap: .2rem .7rem; margin-bottom: .3rem; }
.st-key-scout_voice_tile .arc-tile-head { color: var(--cream); }
.arc-num { background: var(--ink); border-radius: 999px; color: var(--cream); font: 700 .76rem var(--mono); padding: .22rem .6rem; }
.st-key-scout_voice_tile .arc-num { background: var(--cream); color: var(--ink) !important; }
.arc-tile-head h3 { color: inherit; font: 800 1.95rem/1 var(--display); letter-spacing: -.035em; margin: 0; padding: 0; }
.arc-tile-head p { flex-basis: 100%; font-size: .95rem; margin: .25rem 0 0; opacity: .82; }
.st-key-scout_search [data-baseweb="textarea"] {
    background: #fff !important; border: 3px solid var(--ink) !important; border-radius: 16px !important;
}
.st-key-scout_search textarea { background: #fff !important; font-size: 1.12rem !important; }
[class*="st-key-scout_example_"] button {
    background: var(--pink); border: 2px solid var(--ink) !important; border-radius: 999px !important;
    box-shadow: 3px 3px 0 var(--ink); color: var(--ink); font-weight: 700; transition: transform .12s, box-shadow .12s;
}
.st-key-scout_example_1 button { background: var(--sky); }
[class*="st-key-scout_example_"] button:hover { box-shadow: 5px 5px 0 var(--ink); transform: translate(-2px, -2px); }
[class*="st-key-scout_example_"] button:active { box-shadow: none; transform: translate(3px, 3px); }
.st-key-scout_actions { align-items: center; margin-top: .4rem; }
[data-testid="stBaseButton-primary"] {
    background: var(--tomato) !important; border: 3px solid var(--ink) !important; border-radius: 999px !important;
    box-shadow: 5px 5px 0 var(--ink) !important; color: var(--cream) !important; overflow: hidden;
    padding: .55rem 1.7rem !important; position: relative; transition: transform .12s, box-shadow .12s;
}
[data-testid="stBaseButton-primary"] p { color: var(--cream) !important; font: 800 1.15rem var(--display) !important; letter-spacing: -.01em; }
[data-testid="stBaseButton-primary"]::after {
    animation: arc-sheen 3.4s ease-in-out infinite; background: linear-gradient(110deg, transparent 30%, #ffffff90 50%, transparent 70%);
    content: ""; inset: 0; pointer-events: none; position: absolute; transform: translateX(-130%);
}
[data-testid="stBaseButton-primary"]:hover { background: #ff6b42 !important; box-shadow: 7px 7px 0 var(--ink) !important; transform: translate(-2px, -2px); }
[data-testid="stBaseButton-primary"]:active:not(:disabled) { box-shadow: 0 0 0 var(--ink) !important; transform: translate(5px, 5px); }
[data-testid="stBaseButton-primary"]:disabled { background: #d9cfbd !important; box-shadow: 3px 3px 0 #8a7f6c !important; }
[data-testid="stBaseButton-primary"]:disabled::after { display: none; }
[data-testid="stPopover"] button {
    background: var(--cream) !important; border: 2px solid var(--ink) !important; border-radius: 999px !important;
    box-shadow: 3px 3px 0 var(--ink);
}

/* Progress board */
.scout-track { background: var(--ink); border: 3px solid var(--ink); border-radius: 22px; box-shadow: 7px 7px 0 var(--mustard); margin-top: 1rem; }
.scout-tile { background: #2b2620; border: 2px dashed #ffffff40; border-radius: 14px; box-shadow: none; color: #d8cfbc; font-family: var(--mono); }
.scout-tile--visited { background: var(--teal); border: 2px solid var(--cream); color: var(--cream); }
.scout-tile[aria-current="step"] { background: var(--mustard); border: 2px solid var(--cream); color: var(--ink); }
.scout-track-status { color: var(--cream); font: 700 .78rem var(--mono); letter-spacing: .08em; text-transform: uppercase; }

/* Results */
.arc-results-head { animation: arc-up .7s cubic-bezier(.2,.8,.2,1) both; display: flex; flex-wrap: wrap; gap: .5rem 1.2rem; margin: 2.8rem 0 1.4rem; }
.arc-results-head h2 { color: var(--ink); flex-basis: 100%; font: 800 clamp(2.7rem, 6.4vw, 5rem)/.92 var(--display); letter-spacing: -.05em; margin: 0; padding: 0; }
.arc-results-head h2 em {
    background: var(--mustard); border: 4px solid var(--ink); border-radius: .14em; box-shadow: 6px 6px 0 var(--ink);
    display: inline-block; font-style: normal; padding: 0 .14em; rotate: -1.5deg;
}
.arc-results-head--miss h2 em { background: var(--tomato); color: var(--cream); }
.arc-results-head--miss { animation: arc-up .7s cubic-bezier(.2,.8,.2,1) both, arc-shake .6s .7s ease both; }
.arc-results-head p { color: #4a4033; flex-basis: 100%; font: 700 .78rem var(--mono); letter-spacing: .08em; margin: 0; text-transform: uppercase; }
[class*="st-key-scout_card_"] { background: var(--cream) !important; transition: transform .25s cubic-bezier(.2,.8,.2,1), rotate .25s, box-shadow .25s; }
.st-key-scout_feature [class*="st-key-scout_card_"] { background: #fff !important; box-shadow: 9px 9px 0 var(--tomato) !important; rotate: -.8deg; }
.st-key-scout_side [class*="st-key-scout_card_"] { box-shadow: 7px 7px 0 var(--teal) !important; rotate: 1deg; }
[class*="st-key-scout_card_"]:hover { rotate: 0deg; transform: translate(-4px, -4px); }
.scout-cover { background: var(--mustard); border: 3px solid var(--ink); border-radius: 18px; }
.scout-cover span { color: var(--ink); font: 700 .8rem var(--mono); }
[class*="st-key-scout_card_"] [data-testid="stText"], [class*="st-key-scout_card_"] [data-testid="stText"] * {
    color: var(--ink) !important; font: 800 1.4rem/1.05 var(--display) !important; letter-spacing: -.03em;
}
.st-key-scout_feature [class*="st-key-scout_card_"] [data-testid="stText"],
.st-key-scout_feature [class*="st-key-scout_card_"] [data-testid="stText"] * { font-size: 2.3rem !important; }
[class*="st-key-scout_card_"] [data-testid="stMarkdownContainer"] strong {
    background: var(--mustard); border: 2px solid var(--ink); border-radius: 9px; box-shadow: 3px 3px 0 var(--ink);
    color: var(--ink); display: inline-block; font: 700 1rem var(--mono); padding: .12rem .6rem;
}
.scout-cover .scout-rank {
    background: var(--teal); border: 2px solid var(--ink); box-shadow: 3px 3px 0 var(--ink); color: var(--cream); font: 700 .78rem var(--mono);
}
.scout-cover .scout-rank.top {
    background: var(--tomato); font: 800 1rem var(--display); letter-spacing: .02em; padding: .35rem .9rem; rotate: -8deg;
    text-transform: uppercase;
}
.scout-cover .scout-rank.top::after { content: "!"; }
.scout-docid { color: #6b5f4c; font-family: var(--mono); }
.scout-pullquote { padding-left: 2.3rem; }
.scout-pullquote::before { color: var(--tomato); font: 800 4rem/1 var(--display); top: -.5rem; }
.scout-pullquote p { color: var(--ink); font: 700 1.4rem/1.25 var(--display); font-style: normal; letter-spacing: -.02em; }
.scout-pullquote cite { color: #6b5f4c; font: 700 .7rem var(--mono); letter-spacing: .1em; text-transform: uppercase; }
.st-key-scout_feature { animation: arc-stamp .65s .35s cubic-bezier(.3,1.4,.6,1) both; }
.st-key-scout_side [class*="st-key-scout_card_"] { animation: arc-stamp .65s .75s cubic-bezier(.3,1.4,.6,1) both; }

/* ProofAgent tile */
.scout-guard {
    align-items: flex-start; animation: arc-up .7s .5s cubic-bezier(.2,.8,.2,1) both; background: var(--ink);
    border: 3px solid var(--ink); border-radius: 24px; box-shadow: 7px 7px 0 var(--mustard); color: var(--cream);
    flex-direction: column; gap: .6rem; margin: 0 0 1.1rem; padding: 1.1rem 1.25rem 1.3rem;
}
.scout-guard b { font: 800 1.45rem var(--display); letter-spacing: -.02em; }
.scout-guard span {
    background: var(--cream); border: 2px solid var(--cream); border-radius: 999px; box-shadow: 3px 3px 0 var(--teal);
    color: var(--ink); font: 700 .78rem var(--mono); letter-spacing: .04em; padding: .35rem .85rem; text-transform: uppercase;
}
.scout-guard span:nth-of-type(1) { rotate: -2deg; }
.scout-guard span:nth-of-type(2) { margin-left: 1.2rem; rotate: 1.5deg; }
.scout-guard span:nth-of-type(3) { margin-left: .5rem; rotate: -1deg; }
.scout-guard span.ok::before { color: var(--teal); }
.scout-guard span.stop { background: var(--tomato); border-color: var(--tomato); box-shadow: 3px 3px 0 var(--mustard); color: var(--cream); }
.scout-guard span.skip { background: transparent; border: 2px dashed #ffffff70; box-shadow: none; color: #d8cfbc; }
.scout-guard--miss { animation: arc-up .7s cubic-bezier(.2,.8,.2,1) both, arc-shake .6s .75s ease both; }

/* Answer, tabs, expanders */
.st-key-scout_answer { animation: arc-up .8s 1s cubic-bezier(.2,.8,.2,1) both; background: var(--pink) !important; margin-top: 1.2rem; }
.scout-quote { border-left: 4px solid var(--tomato); }
[data-testid="stTabs"] [role="tablist"] { border: none !important; gap: .55rem; padding: .8rem 0 .7rem; }
[data-testid="stTab"] {
    background: var(--cream) !important; border: 2px solid var(--ink) !important; border-radius: 999px;
    box-shadow: 3px 3px 0 var(--ink); padding: .32rem 1.05rem !important;
}
[data-testid="stTab"][aria-selected="true"] { background: var(--mustard) !important; }
[data-testid="stTab"] p { color: var(--ink) !important; font: 800 .95rem var(--display) !important; }
[data-testid="stTab"]::after, [data-testid="stTab"]::before { display: none !important; }
[data-testid="stTabPanel"] { background: var(--cream) !important; padding: 1.1rem 1.2rem !important; }
[data-testid="stExpander"] details { background: var(--cream) !important; margin-top: .6rem; }
[data-testid="stExpander"] summary p { font: 800 1.05rem var(--display) !important; }
[data-testid="stAlert"] { border: 3px solid var(--ink); border-radius: 16px; box-shadow: 4px 4px 0 var(--ink); }

/* Motion */
@keyframes arc-up { from { opacity: 0; transform: translateY(40px); } }
@keyframes arc-drop { from { opacity: 0; transform: translateY(-30px); } }
@keyframes arc-stamp {
    0% { opacity: 0; transform: scale(.6) rotate(-6deg); } 60% { opacity: 1; transform: scale(1.05) rotate(1deg); }
    100% { transform: none; }
}
@keyframes arc-rotate {
    0%, 18% { transform: translateY(0); } 25%, 43% { transform: translateY(-1.02em); }
    50%, 68% { transform: translateY(-2.04em); } 75%, 93% { transform: translateY(-3.06em); } 100% { transform: translateY(-4.08em); }
}
@keyframes arc-marquee { to { transform: translateX(-50%); } }
@keyframes arc-spin { to { transform: rotate(360deg); } }
@keyframes arc-bob { 50% { transform: translateY(6px); } }
@keyframes arc-float { 50% { transform: translateY(-10px) rotate(8deg); } }
@keyframes arc-sheen { 0%, 55% { transform: translateX(-130%); } 100% { transform: translateX(130%); } }
@keyframes arc-shake { 0%, 100% { transform: none; } 20%, 60% { transform: translateX(-12px); } 40%, 80% { transform: translateX(12px); } }

@media (max-width: 760px) {
    .arc-hero { gap: 1.2rem; grid-template-columns: 1fr; }
    .arc-nav-tags { display: none; }
    .arc-badge { height: 6.4rem; width: 6.4rem; }
}
@media (prefers-reduced-motion: reduce) {
    .arc-nav, .arc-line, .arc-hero p, .arc-cta, .arc-hero-art, .arc-rotator-track, .arc-ring, .arc-die,
    .arc-marquee-track, .st-key-scout_search, .st-key-scout_voice_tile, .arc-results-head, .st-key-scout_feature,
    .st-key-scout_side [class*="st-key-scout_card_"], .scout-guard, .st-key-scout_answer,
    [data-testid="stBaseButton-primary"]::after { animation: none !important; }
    [class*="st-key-scout_card_"], .arc-tilt { rotate: 0deg !important; }
}
'''

THEMES = {"arcade": ARCADE}
DEFAULT_THEME = "arcade"
