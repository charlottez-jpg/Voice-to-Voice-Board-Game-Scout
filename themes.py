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
.arc-nav-link {
    border: 2px solid var(--cream); border-radius: 999px; color: var(--cream) !important; font: 700 .74rem var(--mono);
    letter-spacing: .08em; padding: .35rem .85rem; text-decoration: none !important; text-transform: uppercase;
    transition: background .15s, color .15s;
}
.arc-nav-link:hover { background: var(--mustard); border-color: var(--mustard); color: var(--ink) !important; }

/* Hero */
.arc-hero { align-items: center; display: grid; gap: 2.4rem; grid-template-columns: 1.15fr .85fr; padding: .6rem 0 1.8rem; }
/* The copy column is as wide as the headline, so the perks row lines up with its edges. */
.arc-hero-copy { max-width: 100%; width: max-content; }
.arc-kicker {
    background: var(--cream); border: 2px solid var(--ink); border-radius: 999px; box-shadow: 3px 3px 0 var(--ink);
    color: var(--ink); display: inline-block; font: 700 .72rem var(--mono); letter-spacing: .12em; padding: .3rem .8rem;
    rotate: -2deg; text-transform: uppercase;
}
.arc-hero h1 {
    animation: arc-up .9s cubic-bezier(.2,.8,.2,1) both; color: var(--ink);
    font: 800 clamp(2.8rem, 7vw, 5.6rem)/1 var(--display); letter-spacing: -.022em; margin: .9rem 0 .1rem;
    padding: 0; white-space: nowrap;
}
.arc-sticker {
    animation: arc-stamp .7s .35s cubic-bezier(.3,1.4,.6,1) both; background: var(--tomato); border: 4px solid var(--ink);
    border-radius: .18em; box-shadow: 6px 6px 0 var(--ink); color: var(--cream); display: table; font-size: .88em;
    letter-spacing: -.03em; line-height: 1.12; margin: .14em 0 .32em -.04em; padding: .02em .22em .12em; rotate: -1.5deg;
}
.arc-hero p { animation: arc-up .9s .25s cubic-bezier(.2,.8,.2,1) both; color: #3a3226; font-size: 1.15rem; line-height: 1.5;
    margin: 0 0 1.2rem; }
.arc-perks { animation: arc-up .9s .35s cubic-bezier(.2,.8,.2,1) both; display: grid; gap: 1.1rem; grid-template-columns: repeat(3, minmax(0, 1fr));
    list-style: none; padding-left: 0 !important; margin-left: 0 !important; min-width: 100%; width: 0;
    margin: 0; padding: 0; }
.arc-perks li {
    background: var(--cream); border: 2px solid var(--ink); border-radius: 14px; box-shadow: 3px 3px 0 var(--ink);
    display: flex; flex-direction: column; gap: .15rem; margin: 0; padding: .5rem .65rem; transition: transform .15s, box-shadow .15s;
}
.arc-perks li:hover { box-shadow: 5px 5px 0 var(--ink); transform: translate(-2px, -2px); }
.arc-perks b { align-items: center; color: var(--ink); display: flex; font: 800 .95rem/1.1 var(--display); gap: .4rem; white-space: nowrap; }
.arc-perks span { font-size: 1.05rem; }
.arc-perks small { color: #6b5f4c; font-size: .74rem; line-height: 1.25; }
.arc-hero-art { padding: 1rem 1.2rem 1.6rem; position: relative; animation: arc-up 1s .2s cubic-bezier(.2,.8,.2,1) both; }
.arc-tilt {
    aspect-ratio: 4 / 3.1; max-height: 360px; margin-left: auto !important; background: var(--teal); border: 4px solid var(--ink); border-radius: 24px;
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
.arc-cat-face { height: 62%; position: relative; width: 62%; }
.arc-cat { animation: arc-peek 5s ease-in-out infinite; left: 2.6rem; position: absolute; rotate: 3deg; top: -3.9rem; width: 8.5rem; }
.arc-cat img { display: block; width: 100%; }
/* Paws are a separate layer so they rest over the frame while the head sits behind it. */
.arc-cat--paws { top: .75rem; z-index: 3; }
.arc-hero-art .arc-tilt { position: relative; z-index: 1; }
.arc-hero-art .arc-badge, .arc-hero-art .arc-die { z-index: 2; }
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
.arc-footer { overflow: hidden; }
.arc-marquee-track { animation: arc-marquee 28s linear infinite; display: flex; width: max-content; }
.arc-marquee-track span, .arc-marquee-track i { white-space: nowrap; }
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

/* How it works */
.arc-how { margin: 3.2rem 0 1rem; scroll-margin-top: 1.5rem; }
.arc-how h2 { color: var(--ink); font: 800 clamp(2rem, 4.4vw, 3.4rem)/1 var(--display); letter-spacing: -.035em; margin: .8rem 0 1.4rem; padding: 0; }
.arc-how ol { display: grid; gap: 1rem; grid-template-columns: repeat(5, minmax(0, 1fr)); list-style: none; margin: 0; padding: 0; }
.arc-how li {
    background: var(--cream); border: 3px solid var(--ink); border-radius: 20px; box-shadow: 5px 5px 0 var(--ink);
    margin: 0; padding: 1rem 1rem 1.1rem; transition: transform .2s, box-shadow .2s;
}
.arc-how li:nth-child(1) { background: var(--pink); } .arc-how li:nth-child(2) { background: var(--sky); }
.arc-how li:nth-child(3) { background: var(--mustard); } .arc-how li:nth-child(4) { background: var(--teal); }
.arc-how li:nth-child(4) h4, .arc-how li:nth-child(4) p { color: var(--cream); }
.arc-how li:hover { box-shadow: 8px 8px 0 var(--ink); transform: translate(-3px, -3px); }
.arc-how h4 { color: var(--ink); font: 800 1.3rem var(--display); letter-spacing: -.02em; margin: .6rem 0 .3rem; padding: 0; }
.arc-how p { color: #3a3226; font-size: .9rem; line-height: 1.4; margin: 0; }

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
@keyframes arc-marquee { to { transform: translateX(-50%); } }
@keyframes arc-spin { to { transform: rotate(360deg); } }
@keyframes arc-bob { 50% { transform: translateY(6px); } }
@keyframes arc-peek { 0%, 70%, 100% { transform: translateY(0); } 80%, 90% { transform: translateY(14px); } }
@keyframes arc-float { 50% { transform: translateY(-10px) rotate(8deg); } }
@keyframes arc-sheen { 0%, 55% { transform: translateX(-130%); } 100% { transform: translateX(130%); } }
@keyframes arc-shake { 0%, 100% { transform: none; } 20%, 60% { transform: translateX(-12px); } 40%, 80% { transform: translateX(12px); } }

@media (max-width: 760px) {
    .arc-hero { gap: 1.2rem; grid-template-columns: 1fr; }
    .arc-hero h1 { white-space: normal; }
    .arc-hero-copy { width: auto; }
    .arc-perks { grid-template-columns: 1fr; }
    .arc-how ol { grid-template-columns: 1fr 1fr; }
    .arc-badge { height: 6.4rem; width: 6.4rem; }
}
@media (prefers-reduced-motion: reduce) {
    .arc-nav, .arc-hero h1, .arc-sticker, .arc-hero p, .arc-perks, .arc-hero-art, .arc-ring, .arc-die, .arc-cat,
    .arc-marquee-track, .st-key-scout_search, .st-key-scout_voice_tile, .arc-results-head, .st-key-scout_feature,
    .st-key-scout_side [class*="st-key-scout_card_"], .scout-guard, .st-key-scout_answer,
    [data-testid="stBaseButton-primary"]::after { animation: none !important; }
    [class*="st-key-scout_card_"], .arc-tilt { rotate: 0deg !important; }
}
'''

THEMES = {"arcade": ARCADE}
DEFAULT_THEME = "arcade"
