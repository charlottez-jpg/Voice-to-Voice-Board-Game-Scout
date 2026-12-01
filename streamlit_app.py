"""Streamlit storefront for the Board Game Scout catalog and voice assistant."""

import asyncio
import json
import os
import re
from base64 import b64encode
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

import httpx
import pandas as pd
import streamlit as st

from graph_workflow import catalog_game_title, run_assistant
from voice_helpers import comparison_rows, retailer_link, safe_url, synthesize, transcribe

ROOT = Path(os.getenv("BOARD_GAMES_ROOT", Path(__file__).resolve().parent))
RESULT_KEYS = ("result", "speech", "speech_error", "submitted_request", "search_progress", "sfx")
PHOTO_HOSTS = {"images-na.ssl-images-amazon.com", "m.media-amazon.com"}
REPORTS = {
    "Fixed scenario results": "fixed_shopping_checks.json",
    "Fresh live comparison": "fresh_live_comparison.json",
    "Demo fixture checks": "demo_fixture_checks.json",
    "Live demo checks": "live_demo_checks.json",
    "MCP integration": "clean_runtime_recheck.json",
    "LangGraph regression": "langgraph_regression.json",
    "Voice UI checks": "voice_ui_checks.json",
}

PRICE_COLUMN = "Catalog price (Jan 2020, USD)"
GUARD_ALLOWED = {"ALLOW", "ALLOW_MASKED"}
GUARD_GROUPS = {
    "Input": ("check_user_message",),
    "Tools": ("check_tool_call", "check_tool_result"),
    "Reply": ("check_reply",),
}
ANSWER_LINE = re.compile(r'^(?P<title>.+?) — January 2020 catalog price: (?P<price>.+?)\. '
                         r'Evidence: "(?P<quote>.*)" \[(?P<doc_id>[^\]]+)\]$', re.S)
SFX = {"success": "sfx-success.wav", "failure": "sfx-failure.wav"}

QUICK_QUERIES = {
    "Two-player co-op": "Find a cooperative game for two players with a catalog price under $30.",
    "Check a live offer": "Can I buy Elder Sign now, and what is the current price?",
}
SEARCH_TILES = {
    "catalog": "Catalog",
    "retailers": "Retailers",
    "evidence": "Evidence",
    "ready": "Ready",
}
SEARCH_STATUS = {
    "request": "Reading your request",
    "catalog": "Looking for matching games",
    "retailers": "Checking retailer listings",
    "evidence": "Reviewing evidence and checking the reply",
    "audio": "Preparing the spoken reply",
    "confirm": "Waiting for you to confirm the title",
    "ready": "Reply ready",
}

STYLE = """
<style>
.stApp { background: #eee8da; }
[data-testid="stHeader"] { background: #eee8da; }
[data-testid="stMainBlockContainer"] { max-width: 1080px; padding-top: 2.75rem; }
.scout-hero {
    display: grid; grid-template-columns: .94fr 1.06fr; min-height: 17rem;
    overflow: hidden; border-radius: 19px; background: #172e26; color: #fff6e6;
    box-shadow: 0 7px 0 #bcac945c; isolation: isolate;
}
.scout-hero-copy {
    position: relative; z-index: 1; align-content: center; padding: clamp(1.5rem, 4vw, 3rem);
}
.scout-hero h1 {
    font: 700 clamp(2.8rem, 5.9vw, 5rem)/.92 Georgia, serif;
    letter-spacing: -.065em; color: #fff2da; padding: 0; margin: 0 0 .9rem; text-wrap: balance;
}
.scout-hero p {
    max-width: 27ch; margin: 0; color: #e7dbc3;
    font-size: clamp(.99rem, 1.7vw, 1.12rem); line-height: 1.5;
}
.scout-hero-art {
    position: relative; min-height: 100%; margin: 0;
    background:
        radial-gradient(circle at 62% 51%, #ec8f49 0 9%, transparent 9.5%),
        radial-gradient(circle at 43% 68%, #96aa85 0 5%, transparent 5.5%),
        repeating-linear-gradient(-28deg, #344a3d 0 22px, #57674e 22px 23px, #253b32 23px 47px);
}
.scout-hero-art img { width: 100%; height: 100%; position: absolute; inset: 0; object-fit: cover; }
.scout-hero-art::after {
    content: ""; position: absolute; inset: 0; background: linear-gradient(90deg, #172e26, transparent 31%);
}
.st-key-scout_search, .st-key-scout_answer, [class*="st-key-scout_card_"] {
    background: #fffaf0; border-radius: 14px; border: 1px solid #d6c9b4;
}
.st-key-scout_search { box-shadow: 0 4px 0 #cabaa26b; }
.st-key-scout_search textarea { background: #fffdf6; }
[class*="st-key-scout_example_"] button {
    background: #f2e4c9; border-color: #d5bd96; color: #352b1f;
    border-radius: 8px; font-weight: 600;
}
[class*="st-key-scout_example_"] button:hover { background: #f7d69f; border-color: #9a572d; color: #432a19; }
[class*="st-key-scout_card_"] [data-testid="stText"] {
    color: #153530;
    font-size: 1.1rem;
    font-weight: 700;
    white-space: normal;
    overflow-wrap: anywhere;
}
[class*="st-key-scout_card_"] [data-testid="stMarkdownContainer"] strong { color: #176a50; }
.scout-cover {
    align-items: center;
    background: #f5f6f0;
    border-radius: 10px;
    display: flex;
    height: 174px;
    justify-content: center;
    margin: 0;
    padding: .7rem;
}
.scout-cover img { height: 100%; max-width: 100%; object-fit: contain; }
.scout-cover span { color: #405650; font-size: .85rem; }
[data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"] {
    background: #a94723 !important;
    border-color: #88381c !important;
    color: #fff9ec !important;
    box-shadow: 0 3px 0 #77341c;
    font-weight: 700;
}
[data-testid="stBaseButton-primary"]:hover,
[data-testid="stBaseButton-primaryFormSubmit"]:hover { background: #86391e !important; }
[role="tab"][aria-selected="true"] { color: #26533e; }
.scout-track {
    border: 1px solid #254539; background: #19362b;
    border-radius: 12px; padding: .85rem .95rem .75rem; box-shadow: inset 0 0 0 3px #ffffff08;
}
.scout-tiles {
    position: relative; display: grid; grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: .55rem;
}
.scout-tile {
    display: grid; align-items: end; text-align: center; min-height: 4rem;
    border: 1px solid #809675; background: #3b5745; border-radius: 8px;
    color: #fff4d9; box-shadow: 0 3px 0 #12281e;
    font-size: clamp(.68rem, 2.6vw, .83rem); font-weight: 700; padding: .3rem .12rem; line-height: 1.15;
}
.scout-tile--visited { background: #577651; }
.scout-tile[aria-current="step"] { background: #f6d994; border-color: #fff1c1; color: #382719; }
.scout-tile--skipped { background: transparent; border-style: dashed; box-shadow: none; color: #cfdbca; }
.scout-token {
    position: absolute; top: .34rem; left: calc(12.5% + var(--tile) * 25%);
    transform: translateX(-50%); z-index: 1; pointer-events: none;
}
.scout-track--moving .scout-token, .scout-track--arrived .scout-token {
    animation: scout-travel .48s cubic-bezier(.2,.8,.25,1) both;
}
.scout-meeple {
    display: block; position: relative; width: 2.35rem; height: 2.4rem;
    filter: drop-shadow(0 3px 0 #743612ad);
}
.scout-meeple::before, .scout-meeple::after {
    content: ""; position: absolute; background: linear-gradient(135deg, #e57738, #a54120);
}
.scout-meeple::before {
    top: 0; left: .79rem; width: .77rem; height: .8rem; border-radius: 50%;
}
.scout-meeple::after {
    inset: .64rem 0 0;
    clip-path: polygon(36% 0, 64% 0, 100% 36%, 92% 57%, 69% 48%,
        80% 100%, 59% 100%, 50% 68%, 41% 100%, 20% 100%, 31% 48%, 8% 57%, 0 36%);
}
.scout-track--moving .scout-meeple { animation: scout-hop 1.35s ease-in-out infinite; }
@keyframes scout-hop {
    0%, 100% { transform: translateY(0) rotate(-3deg); }
    50% { transform: translateY(-4px) rotate(3deg); }
}
@keyframes scout-travel { from { left: calc(12.5% + var(--previous) * 25%); } }
@media (prefers-reduced-motion: reduce) {
    .scout-track .scout-token, .scout-track .scout-meeple { animation: none; }
}
.scout-track-status { color: #f9eacb; margin: .68rem 0 0; font-size: .9rem; }

/* Motion: title reveal, staggered results, hover lift, springy chips. */
@keyframes scout-rise { from { opacity: 0; transform: translateY(42px) scale(.96); } }
@keyframes scout-slide { from { opacity: 0; transform: translateX(-60px); } }
@keyframes scout-sheen { from { transform: translateX(-120%); } to { transform: translateX(320%); } }
@keyframes scout-shake {
    0%, 100% { transform: none; } 15%, 55% { transform: translateX(-10px); } 35%, 75% { transform: translateX(10px); }
}
@keyframes scout-fall {
    0% { opacity: 0; transform: translate(0, -30px) rotate(0); }
    10% { opacity: 1; }
    100% { opacity: 0; transform: translate(var(--drift), 520px) rotate(var(--spin)); }
}
@keyframes scout-fade { from { opacity: 0; } }
@keyframes scout-pop { 0% { opacity: 0; transform: scale(.6); } 100% { opacity: 1; transform: scale(1); } }
@keyframes scout-letter {
    from { opacity: 0; transform: translateY(.45em) rotate(4deg); filter: blur(6px); }
}
@keyframes scout-land {
    0% { transform: translateY(-6px) scaleY(1.05); } 55% { transform: translateY(0) scale(1.12, .86); }
    100% { transform: none; }
}
.scout-word { display: inline-block; white-space: nowrap; }
.scout-letter {
    display: inline-block;
    animation: scout-letter .85s cubic-bezier(.2,.75,.2,1) both;
    animation-delay: calc(var(--i) * 70ms);
}
.scout-hero-copy p { animation: scout-rise .9s 1.1s cubic-bezier(.2,.75,.2,1) both; }
.scout-hero-art img { animation: scout-fade 1.1s ease both; }
.scout-guard { animation: scout-slide .7s cubic-bezier(.2,.75,.2,1) both; overflow: hidden; position: relative; }
.scout-guard::after {
    animation: scout-sheen 1.1s .55s ease-in-out both; background: linear-gradient(100deg, transparent,
    #fff4d955, transparent); content: ""; inset: 0; pointer-events: none; position: absolute; width: 35%;
}
.scout-guard--miss { animation: scout-slide .7s cubic-bezier(.2,.75,.2,1) both, scout-shake .55s .75s ease both; }
.scout-guard span { animation: scout-pop .5s cubic-bezier(.34,1.56,.64,1) both; }
.scout-guard span:nth-of-type(1) { animation-delay: .45s; }
.scout-guard span:nth-of-type(2) { animation-delay: .7s; }
.scout-guard span:nth-of-type(3) { animation-delay: .95s; }
.st-key-scout_feature { animation: scout-rise .9s .5s cubic-bezier(.2,.75,.2,1) both; }
.st-key-scout_side [class*="st-key-scout_card_"] { animation: scout-rise .9s cubic-bezier(.2,.75,.2,1) both; }
.st-key-scout_side [class*="st-key-scout_card_"]:nth-child(1) { animation-delay: .75s; }
.st-key-scout_side [class*="st-key-scout_card_"]:nth-child(2) { animation-delay: .95s; }
.st-key-scout_side [class*="st-key-scout_card_"]:nth-child(3) { animation-delay: 1.15s; }
.st-key-scout_answer { animation: scout-rise .9s 1.1s cubic-bezier(.2,.75,.2,1) both; }
.scout-confetti { height: 0; overflow: visible; pointer-events: none; position: relative; z-index: 20; }
.scout-confetti i {
    animation: scout-fall 2.6s var(--delay) cubic-bezier(.25,.6,.45,1) both; background: var(--color);
    border-radius: var(--round); height: var(--size); left: var(--left); position: absolute; top: 0;
    width: calc(var(--size) * .7);
}
[data-testid="stTabPanel"] { animation: scout-fade .32s ease both; }
[class*="st-key-scout_card_"] {
    transition: transform .28s cubic-bezier(.2,.75,.2,1), box-shadow .28s ease;
}
[class*="st-key-scout_card_"]:hover { transform: translateY(-8px); box-shadow: 0 18px 36px #3d2a1433; }
.scout-cover img { transition: transform .45s cubic-bezier(.2,.75,.2,1); }
[class*="st-key-scout_card_"]:hover .scout-cover img { transform: scale(1.07); }
button, a[data-testid="stBaseLinkButton-secondary"] { transition: transform .12s ease, box-shadow .2s ease; }
button:active:not(:disabled), a[data-testid="stBaseLinkButton-secondary"]:active { transform: scale(.97); }
.scout-track--moving .scout-token, .scout-track--arrived .scout-token {
    animation-timing-function: cubic-bezier(.34,1.45,.64,1);
}
.scout-track--arrived .scout-meeple { animation: scout-land .5s .42s cubic-bezier(.34,1.56,.64,1) both; }

/* Editorial top pick. */
.st-key-scout_feature .scout-cover { height: 270px; }
.st-key-scout_feature [data-testid="stText"] { font-size: 1.55rem !important; line-height: 1.15; }
.st-key-scout_side .scout-cover { height: 120px; }
.scout-pullquote { margin: .5rem 0 .5rem; padding: 0 0 0 1.7rem; position: relative; }
.scout-pullquote::before {
    color: #a94723; content: "“"; font-family: Georgia, serif; font-size: 3.4rem; left: -.15rem;
    line-height: 1; position: absolute; top: -.35rem;
}
.scout-pullquote p {
    color: #2c2419; font-family: Georgia, "Times New Roman", serif; font-size: 1.28rem; font-style: italic;
    line-height: 1.35; margin: 0;
}
.scout-pullquote cite { color: #7a6a52; display: block; font-size: .78rem; font-style: normal; margin-top: .3rem; }

@media (prefers-reduced-motion: reduce) {
    .scout-confetti { display: none; }
    .scout-letter, .scout-hero-copy p, .scout-hero-art img, .scout-guard, .scout-guard span,
    .scout-guard::after, .scout-guard--miss, .scout-confetti i,
    .st-key-scout_feature, .st-key-scout_side [class*="st-key-scout_card_"], .st-key-scout_answer,
    [data-testid="stTabPanel"], .scout-track--arrived .scout-meeple { animation: none !important; }
    [class*="st-key-scout_card_"], [class*="st-key-scout_card_"]:hover,
    .scout-cover img, button { transition: none !important; transform: none !important; }
}
.st-key-scout_voice {
    background: #f4ead6; border: 1px dashed #c9b18a; border-radius: 12px; padding: .7rem .85rem .35rem;
}
.st-key-scout_sfx { display: none; }
.scout-cover { position: relative; }
.scout-cover .scout-rank {
    background: #19362b; border-radius: 999px; color: #fff4d9; font-size: .74rem; font-weight: 700;
    left: .6rem; padding: .15rem .6rem; position: absolute; top: .6rem;
}
.scout-cover .scout-rank.top { background: #a94723; }
.scout-docid { color: #6b5d48; font-family: ui-monospace, monospace; font-size: .74rem; overflow-wrap: anywhere; }
.scout-quote {
    border-left: 3px solid #a94723; color: #3a3125; font-size: .93rem; margin: .2rem 0 .35rem;
    padding: .1rem 0 .1rem .7rem;
}
.scout-guard {
    align-items: center; background: #19362b; border-radius: 10px; color: #f9eacb; display: flex;
    flex-wrap: wrap; font-size: .85rem; gap: .45rem; margin: .2rem 0 .9rem; padding: .55rem .8rem;
}
.scout-guard b { margin-right: .2rem; }
.scout-guard span { background: #3b5745; border-radius: 999px; padding: .15rem .65rem; }
.scout-guard span.ok::before { content: "✓ "; color: #b9dfa8; }
.scout-guard span.stop { background: #a94723; }
.scout-guard span.stop::before { content: "✕ "; }
.scout-guard span.skip { background: transparent; border: 1px dashed #809675; color: #cfdbca; }
@media (max-width: 630px) {
    [data-testid="stMainBlockContainer"] { padding: 1.65rem .85rem 3rem; }
    .scout-hero { grid-template-columns: 1fr; min-height: 0; }
    .scout-hero-copy { padding: 1.45rem 1.35rem 1rem; }
    .scout-hero-art { min-height: 9rem; }
    .scout-hero-art::after { background: linear-gradient(180deg, #172e26, transparent 42%); }
    .scout-track { padding: .65rem; }
    .scout-tiles { gap: .3rem; }
    .st-key-scout_results [data-testid="stHorizontalBlock"],
    .st-key-scout_search [data-testid="stHorizontalBlock"] { flex-direction: column; gap: .5rem; }
    .st-key-scout_results [data-testid="stColumn"],
    .st-key-scout_search [data-testid="stColumn"] { width: 100% !important; flex: 1 1 auto !important; }
}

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
[class*="st-key-scout_card_"] [data-testid="stText"] { color: #2e2418; font-family: Georgia, serif; }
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
</style>
"""


def clear_results():
    for key in RESULT_KEYS:
        st.session_state.pop(key, None)


def reset_search():
    clear_results()
    for key in ("query", "asr", "recording", "upload", "audio_source"):
        st.session_state.pop(key, None)


def catalog_photo(doc_id, photos):
    url = safe_url(photos.get(doc_id))
    if url:
        parsed = urlsplit(url)
        if parsed.hostname in PHOTO_HOSTS and parsed.path.startswith("/images/I/"):
            return url
    return None


@st.cache_data(ttl=300, max_entries=128, show_spinner=False)
def fetch_catalog_photo(url):
    if not url:
        return None
    content = bytearray()
    try:
        with httpx.stream("GET", url, timeout=3, follow_redirects=False) as response:
            response.raise_for_status()
            if not response.headers.get("content-type", "").lower().startswith("image/jpeg"):
                return None
            for chunk in response.iter_bytes():
                if len(content) + len(chunk) > 1_000_000:
                    return None
                content.extend(chunk)
    except (httpx.HTTPError, ImportError):
        return None
    return bytes(content) if content.startswith(b"\xff\xd8") else None


def render_card(row, index, *, sources, photos, ranked=False, quote=None, key=None):
    with st.container(border=True, key=key or f"scout_card_{index}"):
        photo = fetch_catalog_photo(catalog_photo(row["Document ID"], photos))
        cover = (
            f'<img src="data:image/jpeg;base64,{b64encode(photo).decode("ascii")}" '
            f'alt="{escape(row["Game"], quote=True)} product photo">'
            if photo else "<span>Photo unavailable</span>"
        )
        badge = ""
        if ranked:
            badge = ('<span class="scout-rank top">Top pick</span>' if index == 0
                     else f'<span class="scout-rank">#{index + 1}</span>')
        st.html(f'<figure class="scout-cover">{badge}{cover}</figure>')
        st.text(row["Game"])
        price = row[PRICE_COLUMN]
        st.markdown(f"**${price:,.2f}**" if price is not None else "**Price unavailable**")
        players = row["Players"]
        facts = [f"{players} players" if players != "Unknown" else "Player count unverified"]
        if row["Cooperative"] == "Supported":
            facts.append("Cooperative play")
        st.caption(" · ".join(facts))
        if quote and quote.strip().casefold() != row["Game"].strip().casefold():
            st.html(f'<blockquote class="scout-pullquote"><p>{escape(quote)}</p>'
                    '<cite>From the catalog listing</cite></blockquote>')
        st.html(f'<span class="scout-docid">{escape(row["Document ID"])}</span>')
        url = safe_url(sources.get(row["Document ID"]))
        if url:
            st.link_button("View listing", url)
        else:
            st.button("No listing link", disabled=True, key=f"no_link_{index}_{row['Document ID']}")


def render_product_cards(rows, products, ranked=False, quotes=None):
    sources = {row["doc_id"]: row.get("source_url") for row in products}
    photo_path = ROOT / "catalog_photos.json"
    photos = json.loads(photo_path.read_text()) if photo_path.is_file() else {}
    card = dict(sources=sources, photos=photos, ranked=ranked)
    with st.container(key="scout_results"):
        st.html('<p class="scout-felt-note scout-hand">Catalog prices are from January 2020.</p>')
        if ranked and rows:
            # Editorial layout: the top pick gets a feature card with its evidence as a pull quote.
            quotes = quotes or {}
            top, rest = rows[0], rows[1:]
            feature_column, side_column = st.columns([3, 2], gap="medium") if rest else (st.container(), None)
            with feature_column, st.container(key="scout_feature"):
                render_card(top, 0, quote=quotes.get(top["Document ID"]), **card)
            if rest:
                with side_column, st.container(key="scout_side"):
                    for index, row in enumerate(rest, start=1):
                        render_card(row, index, **card)
            return
        for offset in range(0, len(rows), 2):
            columns = st.columns(2)
            for index, row in enumerate(rows[offset:offset + 2], start=offset):
                with columns[index - offset]:
                    render_card(row, index, **card)


def render_catalog_sources(rows):
    for row in rows:
        st.text(row["title"])
        seen = set()
        for item in row.get("attribute_evidence", []):
            quote = item["quote"]
            if quote not in seen:
                st.text(quote)
                seen.add(quote)
        st.caption(row["doc_id"])
        url = safe_url(row.get("source_url"))
        if url:
            st.link_button("View catalog listing", url)
    if rows:
        st.caption("Standalone status is unverified where the catalog is missing evidence.")


def comparison_table(rows):
    config = {
        PRICE_COLUMN: st.column_config.NumberColumn("Price (Jan 2020)", format="$%.2f"),
        "Document ID": st.column_config.TextColumn("Citation (doc ID)"),
    }
    if rows and "Selected" in rows[0]:
        config["Selected"] = st.column_config.CheckboxColumn("Picked", width="small")
    st.dataframe(rows, hide_index=True, width="stretch", column_config=config)


def render_catalog_preview(container_key="scout_search"):
    with st.container(border=True, key=container_key):
        st.caption("Catalog preview")
        with st.form("catalog_search", border=False):
            search_field, search_button = st.columns([4, 1], vertical_alignment="bottom")
            with search_field:
                query = st.text_input(
                    "Search board games", max_chars=300, placeholder="Search board games",
                    label_visibility="collapsed",
                )
            with search_button:
                submitted = st.form_submit_button("Search catalog", type="primary", width="stretch")
            players_column, budget_column = st.columns(2)
            with players_column:
                players = st.number_input("Players", min_value=1, max_value=99, value=None, step=1)
            with budget_column:
                budget = st.number_input("Max catalog price (USD)", min_value=0.0, value=None, step=1.0)
            cooperative = st.checkbox("Cooperative games only")

    if submitted:
        st.session_state.pop("catalog_result", None)
        if not query.strip():
            st.warning("Enter a game name or keywords.")
        else:
            try:
                from mcp_server import search_catalog

                with st.spinner("Searching the catalog…"):
                    result = search_catalog(query.strip(), max_price=budget, players=players,
                                            cooperative_only=cooperative, k=5, exclude_expansions=True)
                st.session_state["catalog_result"] = result
                st.session_state["catalog_query"] = query.strip()
            except Exception:
                st.error("Catalog search failed. Build the catalog and index, then try again.")

    result = st.session_state.get("catalog_result")
    if result is None:
        return
    rows = result["results"]
    st.subheader("Catalog results")
    st.caption(f"Search: {st.session_state.get('catalog_query', '')}")
    if not rows:
        st.info("No catalog games match these filters. Try another search or adjust the filters.")
        return
    display_rows = comparison_rows({"private": {"results": rows}})
    for row in display_rows:
        row.pop("Selected")
    render_product_cards(display_rows, rows)
    compare_tab, sources_tab = st.tabs(["Compare", "Sources"])
    with compare_tab:
        comparison_table(display_rows)
    with sources_tab:
        render_catalog_sources(rows)
        st.caption(f'Retrieval ID {result["request_id"]}')


def render_evaluation():
    with st.expander("Evaluation evidence"):
        reports = {
            label: ROOT / "evaluation" / name
            for label, name in REPORTS.items()
            if (ROOT / "evaluation" / name).is_file()
        }
        audit = ROOT / "evaluation" / "catalog_coverage_audit.csv"
        scorecard = ROOT / "evaluation" / "proofagent-scorecard.json"
        if scorecard.is_file():
            score = json.loads(scorecard.read_text())
            st.caption(
                f"Local ProofAgent scorecard: {score['final_score']}/10 ({score['certification']}) "
                f"across {len(score['transcript'])} scored turns."
            )
            if score.get("warnings"):
                st.caption("See the local scorecard for run warnings and coverage limits.")
        if reports:
            label = st.selectbox("Choose a report", list(reports))
            st.json(json.loads(reports[label].read_text()), expanded=False)
        if audit.is_file():
            st.caption("Catalog retrieval audit")
            st.dataframe(pd.read_csv(audit), hide_index=True, width="stretch")
        if not reports and not audit.is_file() and not scorecard.is_file():
            st.caption("Run the project checks to generate evaluation evidence.")


def render_recording():
    with st.container(key="scout_voice"):
        st.markdown("**🎙️ Speak your request**")
        source = st.radio("Audio source", ["Record", "Upload"], horizontal=True, key="audio_source",
                          label_visibility="collapsed")
        if source == "Record":
            chosen = st.audio_input("Record your request", sample_rate=16000, key="recording",
                                    label_visibility="collapsed")
        else:
            chosen = st.file_uploader("Upload audio", type=["wav", "mp3", "m4a", "ogg", "flac", "webm"],
                                      key="upload")
        st.caption("Transcribe sends your audio to OpenAI.")
        if st.button("Transcribe", disabled=chosen is None, key="transcribe"):
            try:
                with st.spinner("Transcribing…"):
                    transcript = transcribe(chosen.getvalue(), chosen.name)
                clear_results()
                st.session_state["asr"] = transcript
                st.session_state["query"] = transcript["text"]
            except Exception as error:
                st.error(str(error) if isinstance(error, ValueError) else
                         "Transcription did not finish. Try another recording or type your search.")


def search_track_html(step, visited, previous=None):
    marker_tile = {"request": "catalog", "confirm": "catalog", "audio": "ready"}
    active = marker_tile.get(step, step)
    previous_tile = marker_tile.get(previous, previous) if previous else active
    tile_order = tuple(SEARCH_TILES)
    tiles = []
    for tile, label in SEARCH_TILES.items():
        classes = ["scout-tile"]
        if tile in visited:
            classes.append("scout-tile--visited")
        skipped = tile == "retailers" and tile not in visited and step in {"evidence", "audio", "ready"}
        if skipped:
            classes.append("scout-tile--skipped")
        current = ' aria-current="step"' if tile == active else ""
        description = f' aria-label="{label} skipped"' if skipped else ""
        tiles.append(f'<div role="listitem" class="{" ".join(classes)}"{current}{description}>{label}</div>')
    if step not in {"ready", "confirm"}:
        motion = " scout-track--moving"
    else:
        motion = " scout-track--arrived" if previous_tile != active else ""
    token = (f'<span class="scout-token" aria-hidden="true" '
             f'style="--tile:{tile_order.index(active)};--previous:{tile_order.index(previous_tile)}">'
             '<span class="scout-meeple"></span></span>')
    return (
        f'<div class="scout-track{motion}"><div class="scout-tiles" role="list" aria-label="Search steps">'
        f'{"".join(tiles)}{token}</div><p class="scout-track-status scout-hand" role="status">{SEARCH_STATUS[step]}</p></div>'
    )


def use_example(query):
    clear_results()
    st.session_state.pop("asr", None)
    st.session_state["query"] = query


def render_live_search():
    with st.container(border=True, key="scout_search"):
        render_recording()
        request = st.text_area(
            "Search board games", key="query", height=92,
            placeholder="What are you in the mood to play?",
        )
        with st.container(horizontal=True, gap="small"):
            for index, (label, query) in enumerate(QUICK_QUERIES.items()):
                st.button(label, key=f"scout_example_{index}", on_click=use_example, args=(query,))
        if transcript := st.session_state.get("asr"):
            st.caption("Transcript ready. You can edit it before searching.")
            if transcript["segments"]:
                with st.expander("Transcript timestamps"):
                    st.dataframe(transcript["segments"], hide_index=True)
        with st.popover("Search options"):
            spoken = st.toggle("Spoken response", value=True, key="spoken")
            st.toggle("Sound effects", value=True, key="sound_effects",
                      help="A fanfare when Scout finds games, a sad trombone when it can’t.")
            compare = st.checkbox("Also compare with web sources", key="compare")
            if compare and not os.getenv("BRAVE_SEARCH_API_KEY"):
                st.caption("Web comparison requires a Brave Search key.")
            st.button("Clear search", key="clear", on_click=reset_search)
        st.caption("Search sends your request, retrieved evidence, and reply to ProofAgent for safety checks.")
        nano_configured = bool(os.getenv("NANO_KEY", "").strip())
        if not nano_configured:
            st.warning("Configure NANO_KEY to enable protected live recommendations.")
        search_clicked = st.button("Find games", type="primary",
                                   disabled=not nano_configured or not request.strip(), key="search")
        progress = st.empty()
        if search_clicked:
            submit_live_search(request.strip(), compare=compare, spoken=spoken, progress=progress)
        elif request.strip() == st.session_state.get("submitted_request"):
            if saved := st.session_state.get("search_progress"):
                progress.html(search_track_html(*saved))
        result = st.session_state.get("result", {})
        if nano_configured and request.strip() == st.session_state.get("submitted_request"):
            for index, title in enumerate(result.get("title_suggestions", [])):
                if st.button(f"Confirm {title}", key=f"confirm_title_{index}"):
                    submit_live_search(request.strip(), compare=compare, spoken=spoken, progress=progress,
                                       confirmed_title=title)
                    st.rerun()
        return nano_configured


def search_outcome(result):
    """Success when the checked answer cites catalog games; no sound while Scout waits on the user."""
    if result.get("title_suggestions") or result.get("needs_clarification"):
        return None
    return "success" if result.get("citations") else "failure"


@st.cache_data(show_spinner=False)
def sound_effect_bytes(name):
    path = ROOT / "assets" / SFX[name]
    return path.read_bytes() if path.is_file() else None


def play_sound_effect(name):
    if not name or not st.session_state.get("sound_effects", True):
        return
    data = sound_effect_bytes(name)
    if data:
        with st.container(key="scout_sfx"):
            st.audio(data, format="audio/wav", autoplay=True)


def submit_live_search(request, *, compare, spoken, progress, confirmed_title=None):
    clear_results()
    task = request
    if compare:
        task += " Also compare with live web sources; treat search snippets as unverified leads."
    if confirmed_title:
        task += f"\nConfirmed game title: {confirmed_title}"
    visited = []
    current = None

    def show_step(step):
        nonlocal current
        if step == current:
            return
        previous = current
        current = step
        if step in SEARCH_TILES and step not in visited:
            visited.append(step)
        progress.html(search_track_html(step, visited, previous))

    show_step("request")
    try:
        result = asyncio.run(run_assistant(task, ROOT, include_speech=spoken, on_progress=show_step))
    except Exception:
        progress.empty()
        st.error("The search couldn’t finish. Check your API credentials and try again.")
        play_sound_effect("failure")
        return

    st.session_state["result"] = result
    st.session_state["sfx"] = search_outcome(result)
    st.session_state["submitted_request"] = request
    if spoken and "spoken_text" in result:
        if not result["spoken_text"]:
            st.session_state["speech_error"] = "ProofAgent withheld the spoken summary."
        else:
            show_step("audio")
            try:
                st.session_state["speech"] = synthesize(result["spoken_text"])
            except Exception:
                st.session_state["speech_error"] = "Spoken playback is unavailable. The written answer is ready."

    if "catalog_preview_available" in result:
        progress.empty()
        return
    final_step = "confirm" if result.get("title_suggestions") else "ready"
    show_step(final_step)
    st.session_state["search_progress"] = (final_step, tuple(visited))


def live_offer_links(result):
    titles = {row["doc_id"]: catalog_game_title(row["title"])
              for row in result.get("private", {}).get("results", [])}
    links = {}
    for lead in result.get("web", {}).get("results", []):
        link = retailer_link(lead, titles.get(lead.get("catalog_doc_id")))
        if link:
            label, url = link
            links[url] = label
    return links


def render_live_sources(result):
    cited = {cite["doc_id"] for cite in result.get("citations", [])}
    private = result.get("private", {}).get("results", [])
    render_catalog_sources([row for row in private if row["doc_id"] in cited])
    private_ids = {row["doc_id"] for row in private}
    for cite in result.get("citations", []):
        if cite["doc_id"] not in private_ids:
            st.caption(cite["doc_id"])
            url = safe_url(cite.get("url"))
            if url:
                st.link_button("View catalog listing", url)
    live = result.get("web", {})
    if live.get("results"):
        st.markdown("**Web leads**")
        st.caption("Current prices and stock remain unverified.")
        for url, label in live_offer_links(result).items():
            st.link_button(label, url)
        for row in live["results"]:
            st.text(row.get("snippet", ""))
    elif live.get("error"):
        st.warning("Live search was unavailable. Current offers remain unverified.")
    elif live.get("unmatched_count"):
        st.info("Web results did not match the catalog title or product ID.")


def guard_summary(result):
    """One chip per ProofAgent checkpoint group: (label, css class)."""
    decisions = [event for event in result.get("trace", []) if event.get("check")]
    policy_block = any(event.get("node") == "request_policy" for event in result.get("trace", []))
    chips = []
    for group, checks in GUARD_GROUPS.items():
        group_decisions = [event for event in decisions if event["check"] in checks]
        denied = [event for event in group_decisions if event.get("status") not in GUARD_ALLOWED]
        if group == "Input" and policy_block:
            chips.append(("Input: credential request blocked", "stop"))
        elif denied:
            where = denied[0].get("source_tool")
            chips.append((f"{group}: {denied[0].get('status')}" + (f" on {where}" if where else ""), "stop"))
        elif group_decisions:
            masked = sum(event.get("status") == "ALLOW_MASKED" for event in group_decisions)
            chips.append((f"{group}: {len(group_decisions)} allowed" + (f", {masked} masked" if masked else ""), "ok"))
        else:
            chips.append((f"{group}: not reached", "skip"))
    return chips


def render_guard_summary(result, miss=False):
    chips = "".join(f'<span class="{css}">{escape(label)}</span>' for label, css in guard_summary(result))
    css = "scout-guard scout-guard--miss" if miss else "scout-guard"
    st.html(f'<div class="{css}" aria-label="ProofAgent checks"><b>🛡️ ProofAgent</b>{chips}</div>')


CONFETTI_COLORS = ("#a94723", "#f6d994", "#5f7a52", "#e57738", "#19362b", "#fff4d9")


def render_confetti():
    """One CSS confetti burst over the results; positions are fixed so reruns look the same."""
    pieces = []
    for n in range(28):
        style = (f"--left:{(n * 37) % 100}%;--delay:{(n % 7) * 0.09:.2f}s;--color:{CONFETTI_COLORS[n % 6]};"
                 f"--size:{10 + (n * 5) % 9}px;--drift:{((n * 53) % 120) - 60}px;--spin:{(n * 97) % 720 - 360}deg;"
                 f"--round:{'50%' if n % 3 == 0 else '2px'}")
        pieces.append(f'<i style="{style}"></i>')
    st.html(f'<div class="scout-confetti" aria-hidden="true">{"".join(pieces)}</div>')


def answer_picks(result):
    """Split the ProofAgent-checked answer into cited picks and uncited notes."""
    cited = {cite["doc_id"] for cite in result.get("citations", [])}
    picks, notes = [], []
    for part in result.get("answer", "").split("\n\n"):
        match = ANSWER_LINE.match(part.strip())
        if match and match["doc_id"] in cited:
            picks.append(match.groupdict())
        elif part.strip():
            notes.append(part.strip())
    return picks, notes


def render_answer(result):
    picks, notes = answer_picks(result)
    if not picks:
        st.write(result["answer"])
        return
    for number, pick in enumerate(picks, start=1):
        st.markdown(f"**{number}. {pick['title']}** — {pick['price']} (January 2020 catalog)")
        st.html(f'<div class="scout-quote">“{escape(pick["quote"])}”</div>'
                f'<span class="scout-docid">Cited: {escape(pick["doc_id"])}</span>')
    for note in notes:
        st.caption(note)


def render_trace(result):
    events = []
    for event in result["trace"]:
        detail = ""
        if event.get("arguments"):
            detail = json.dumps({k: v for k, v in event["arguments"].items() if v not in (None, False)},
                                ensure_ascii=False)
        elif event.get("source_tool"):
            detail = f"on {event['source_tool']}"
        count = event.get("count")
        events.append({"Time (UTC)": (event.get("timestamp") or "")[11:23], "Node": event.get("node") or "proofagent",
                       "Check": event.get("check") or "", "Tool": event.get("tool") or "",
                       "Results": "" if count is None else str(count),
                       "Status": event.get("status") or "ok", "Detail": detail})
    st.caption("Rows with a check are ProofAgent Nano MCP decisions.")
    st.dataframe(events, hide_index=True, width="stretch")


def render_live_results(result):
    outcome = st.session_state.pop("sfx", None)
    play_sound_effect(outcome)
    st.subheader("Search results")
    if outcome == "success":
        render_confetti()
    render_guard_summary(result, miss=outcome == "failure")
    rows = comparison_rows(result)
    cited = [cite["doc_id"] for cite in result.get("citations", [])]
    top_rows = sorted((row for row in rows if row["Selected"]),
                      key=lambda row: cited.index(row["Document ID"]) if row["Document ID"] in cited else len(cited))
    if top_rows:
        quotes = {pick["doc_id"]: pick["quote"] for pick in answer_picks(result)[0]}
        render_product_cards(top_rows, result.get("private", {}).get("results", []), ranked=True, quotes=quotes)

    with st.container(border=True, key="scout_answer"):
        st.markdown("**Scout’s recommendation**")
        if st.session_state.get("speech"):
            speech = st.session_state["speech"]
            st.audio(speech["audio"], format="audio/wav")
            st.caption(f"🔊 “{speech['text']}” · AI-generated voice, {speech['duration']:.1f} s")
        elif st.session_state.get("speech_error"):
            st.warning(st.session_state["speech_error"])
        render_answer(result)

    compare_tab, sources_tab, trace_tab = st.tabs(["Compare", "Sources", "Agent trace"])
    with compare_tab:
        if rows:
            comparison_table(rows)
        elif not result.get("title_suggestions"):
            st.caption("No catalog candidates to compare.")
        if result.get("plan", {}).get("use_web") and not result.get("title_suggestions"):
            live = result.get("web", {})
            st.markdown("**Current offers**")
            status = "Unverified"
            if live.get("error"):
                status = "Search unavailable"
            st.write(f"Current price: {status} · Current stock: {status}")
            links = live_offer_links(result)
            for url, label in links.items():
                st.link_button(label, url)
            if not links and not live.get("error"):
                st.caption("No clickable retailer links available.")
    with sources_tab:
        render_live_sources(result)
    with trace_tab:
        render_trace(result)
        with st.expander("Run details"):
            st.json({key: result.get(key) for key in ("intent", "plan", "critique", "run_id")})
        st.download_button("Download run report", json.dumps(result, indent=2),
                           file_name="board_game_run.json", mime="application/json", key="download")


def reveal_letters(text):
    """Wrap each letter for the CSS title reveal; words stay unbroken."""
    position, words = 0, []
    for word in text.split():
        letters = []
        for letter in word:
            letters.append(f'<span class="scout-letter" style="--i:{position}">{escape(letter)}</span>')
            position += 1
        words.append(f'<span class="scout-word" aria-hidden="true">{"".join(letters)}</span>')
    return " ".join(words)


def render_hero():
    artwork = ROOT / "assets" / "scout-table.webp"
    image = ""
    if artwork.is_file():
        encoded = b64encode(artwork.read_bytes()).decode("ascii")
        image = f'<img src="data:image/webp;base64,{encoded}" alt="">'
    st.html(
        '<header class="scout-hero"><div class="scout-hero-copy">'
        f'<h1 aria-label="Board Game Scout">{reveal_letters("Board Game Scout")}</h1>'
        '<p>Say what you want to play. Scout finds games for your table.</p>'
        f'</div><figure class="scout-hero-art" aria-hidden="true">{image}</figure></header>'
    )


st.set_page_config(page_title="Board Game Scout", layout="wide")
st.markdown(STYLE, unsafe_allow_html=True)
render_hero()

live_ready = os.getenv("BOARD_GAMES_LIVE_ENABLED") != "0" and bool(os.getenv("OPENAI_API_KEY"))
if live_ready:
    nano_configured = render_live_search()
    result = st.session_state.get("result")
    if result:
        render_live_results(result)
    if not nano_configured or (result and result.get("catalog_preview_available")):
        with st.expander("Search the catalog preview"):
            render_catalog_preview(container_key="scout_catalog_preview")
else:
    render_catalog_preview()

render_evaluation()
