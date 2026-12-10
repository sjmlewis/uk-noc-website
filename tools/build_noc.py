#!/usr/bin/env python3
"""Build the UK National Offset Council (UK-NOC) website.

Writes eight pages next to this file:
  index.html, uk-offset-policy.html, offset-green-book.html, defence-finance-strategy.html, early-market-engagement.html,
  papers.html, updates.html, news.html
The emblem comes from assets/uknoc-mark.svg and assets/uknoc-seal.svg (drawn by tools/make_emblem.py).
The next meeting, shown in "Forthcoming events" on the home page, is set in EVENTS below.
Edit this file, never the HTML, then run:  python3 build_noc.py
The official updates come from data/gov_updates.json, which tools/gov_updates.py
refreshes from GOV.UK (the GitHub Action "Official updates from GOV.UK" runs both).
"""
import datetime
import json
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent
if OUT.name == "tools":
    OUT = OUT.parent  # in the repository, the pages sit in the folder above tools/
DRAFT = False  # True shows the "Draft for review" strip
CONTACT = "stephen.lewis@nationaloffsetcouncil.uk"
SITE_URL = "https://nationaloffsetcouncil.uk/"
SHARE_IMAGE = SITE_URL + "assets/uknoc-share.png"  # the link-preview picture, drawn by tools/make_share_image.py
REG_FORM = "https://forms.cloud.microsoft/e/Jwnrp5mxYh"  # Microsoft Forms: UK National Offset Council: register your interest
OGL = "https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/"
GOV = {
    "policy": "https://www.gov.uk/government/publications/uk-offset-policy/uk-offset-policy",
    "greenbook": "https://www.gov.uk/government/publications/the-green-book-appraisal-and-evaluation-in-central-government/the-green-book-2026",
    "sdr": "https://www.gov.uk/government/publications/the-strategic-defence-review-2025-making-britain-safer-secure-at-home-strong-abroad",
    "dis": "https://www.gov.uk/government/publications/defence-industrial-strategy-2025-making-defence-an-engine-for-growth",
    "dip": "https://www.gov.uk/government/publications/the-defence-investment-plan",
    "footprint": "https://www.gov.uk/government/publications/uk-defence-footprint-2026-rearm-the-country-reindustrialise-our-communities",
    "lis": "https://www.gov.uk/government/publications/land-industrial-strategy",
    "nsbs": "https://www.gov.uk/government/publications/refresh-to-the-national-shipbuilding-strategy",
    "cas": "https://www.gov.uk/government/publications/combat-air-strategy-an-ambitious-vision-for-the-future",
    "dss": "https://www.gov.uk/government/publications/defence-space-strategy-operationalising-the-space-domain",
    "dfis": "https://www.gov.uk/government/publications/the-defence-finance-and-investment-strategy",
    "summit": "https://www.gov.uk/government/news/major-defence-investment-summit-brings-total-private-investment-into-uk-defence-this-year-to-16-billion",
    "eme": "https://assets.publishing.service.gov.uk/media/6b17e8f18265074ba5ae2512/Early_Market_Engagement__EME__Playbook.pdf",
    "eme_news": "https://www.gov.uk/government/news/national-armaments-publishes-early-market-engagement-playbook",
    "ide": "https://www.gov.uk/government/publications/international-defence-expenditure-2026",
    "regional": "https://www.gov.uk/government/statistics/mod-regional-expenditure-statistics-with-industry-202526/mod-regional-expenditure-with-industry-202526",
    "tic": "https://www.gov.uk/government/statistics/mod-trade-industry-and-contracts-2026/mod-trade-industry-and-contracts-2026",
    "offset_news": "https://www.gov.uk/government/news/defence-contracts-to-prioritise-british-jobs-and-skills",
    "british_business": "https://ukdefencejournal.org.uk/uk-working-on-definition-of-a-british-business-with-industry/",
}

CSS = r"""/* VOICE formal but relaxed: an independent forum's own site, calm and exact, nothing to sell
   IDEA the table plan, meeting notice and reading pack for a round-table meeting in a London office
   PICTURE a round table seen from above, places set for government, UK companies and overseas suppliers
   COLOUR (v2, 26 Nov 2026: Stephen asked for a stronger look; he prefers dark sites without bright white blocks) deep sea-teal for every
          visitor, three shades deep; bright headings; the seat colours sky blue, coral and saffron, saffron for the main buttons
   TYPE Newsreader 700 for headings, Inter for text
   MOTIF the three seat colours as a short rule above each section heading: the three groups at the table, as in the mark
   LAYOUT laptop: teal band with the title and the news, ruled sections below. Phone: title, news, buttons */
:root{color-scheme:dark;--field:#0b4a55;--bg:#0d3a43;--deep:#0a2f37;--foot:#08272e;--panel:#114650;--panel2:#0f3f48;
  --ink:#f4f8f8;--text:#d5e4e7;--muted:#a9c3c8;--rule:#2a5c66;--rule2:#4b7b85;--line:#6f969e;--err:#ff8a80;--focus:#ffcf5c;--link:#9fdde7;
  --gov:#8ab4ff;--uk:#ff8f6b;--ovs:#ffcf5c}
*{box-sizing:border-box;min-width:0}
html{scroll-padding-top:12px;scroll-behavior:smooth;background:var(--bg)}
body{margin:0;background:var(--bg);color:var(--text);font:16.5px/1.65 Inter,system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;overflow-x:clip}
h1,h2,h3{font-family:Newsreader,Georgia,"Times New Roman",serif;font-weight:700;line-height:1.08;letter-spacing:-.012em;margin:0;color:var(--ink)}
h1{font-size:clamp(44px,6vw,78px);line-height:1.02;letter-spacing:-.022em;text-wrap:balance;margin-bottom:20px}
h2{font-size:clamp(32px,3.8vw,50px);text-wrap:balance;margin-bottom:16px}
h3{font-size:22px;line-height:1.2;margin-bottom:8px}
p{margin:0 0 1em}
strong{color:var(--ink)}
a{color:inherit;text-underline-offset:3px}
main a:not(.btn){color:var(--link)}
dt{font-weight:600;color:var(--ink)}
dd{margin:0}
.wrap{max-width:1200px;margin:0 auto}
.band{padding-block:clamp(44px,6vw,88px);padding-inline:max(5vw,16px)}
.draft{background:#3b300c;color:#ffe7a3;font-size:14px;padding:8px max(5vw,16px)}
/* the seat rule: three short bars in the seat colours above each main heading */
.hero h1::before,.pagehead h1::before,.sec h2::before,.who h2::before,.reg h2::before,.tint h2::before{content:"";display:block;width:84px;height:5px;margin-bottom:18px;border-radius:1px;
  background:linear-gradient(90deg,var(--gov) 0 26px,transparent 26px 29px,var(--uk) 29px 55px,transparent 55px 58px,var(--ovs) 58px 84px)}
.hero h1::before,.pagehead h1::before{margin-bottom:22px}
.hero .ttl h1::before{content:none}  /* on the home page the seal carries the seat colours */
.top,.hero,.pagehead{background:var(--field);color:#f1f7f8}
.top{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:6px 32px;padding:14px max(5vw,16px);border-bottom:1px solid rgba(255,255,255,.14)}
.mark{display:inline-flex;align-items:center;gap:14px;text-decoration:none;padding:6px 0;color:#fff}
.mark svg{width:64px;height:64px;flex:none}
.mk{display:flex;flex-direction:column;gap:6px}
.mk1{font:700 36px/1 Newsreader,Georgia,serif;letter-spacing:.005em}
.mk2{font:600 15px/1.2 Inter,system-ui,sans-serif;color:#cfe3e7}
nav{display:flex;flex-wrap:wrap;align-items:center;gap:2px 24px;font:600 16px/1.2 Inter,system-ui,sans-serif}
nav a{display:inline-block;padding:12px 0;text-decoration:none;color:#fff;border-bottom:2px solid transparent}
nav a:hover,nav a[aria-current=page]{border-bottom-color:var(--ovs)}
nav a.navreg{padding:11px 18px;border:0;border-radius:6px;background:var(--ovs);color:#1d1600}
nav a.navreg:hover{filter:brightness(1.07)}
.hero{padding-top:clamp(24px,4vw,52px)}
.hero .wrap{display:grid;grid-template-columns:minmax(0,6fr) minmax(0,5fr);grid-template-areas:"ttl ttl" "txt fig" "act fig";grid-template-rows:auto auto 1fr;column-gap:clamp(28px,5vw,80px);align-items:center}
.txt{grid-area:txt;align-self:end}
.act{grid-area:act;align-self:start}
.fig{grid-area:fig}
.ttl{grid-area:ttl;display:flex;align-items:center;gap:clamp(18px,2.4vw,32px);margin-bottom:clamp(14px,2vw,28px)}
.ttl .seal{width:clamp(84px,9.2vw,132px);height:auto;flex:none}
.ttl h1{margin:0}
.lede,.pagehead p{font-size:19px;line-height:1.6;color:#d9eaed;max-width:40em}
.when{font-weight:600;color:#fff;margin:6px 0 26px;padding-left:14px;border-left:4px solid var(--ovs)}
.hero .when a{color:#fff;text-decoration-color:var(--ovs);text-decoration-thickness:2px}
.pagehead{padding-bottom:clamp(40px,5vw,72px)}
.pagehead h1{max-width:18em}
.pagehead .btns{margin-top:26px}
.crumbs{font-size:15px;margin:0 0 18px}
.pagehead .crumbs a{color:#fff}
.btns{display:flex;flex-wrap:wrap;gap:12px}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:52px;padding:0 26px;border-radius:6px;border:2px solid transparent;font:600 17px/1.2 Inter,system-ui,sans-serif;text-decoration:none;cursor:pointer}
.btn.p,.btn.d{background:var(--ovs);color:#1d1600}
.btn.s{border-color:#fff;color:#fff}
.btn.s:hover{background:rgba(255,255,255,.1)}
.btn:hover{filter:brightness(1.07)}
.top a:focus-visible,.hero a:focus-visible,.pagehead a:focus-visible,.chip:focus-visible,footer a:focus-visible{outline:3px solid #fff;outline-offset:3px}
.plan{max-width:440px;margin:0 auto}
.plan svg{display:block;width:100%;height:auto}
.seat{transition:opacity .25s}
svg[data-hl] .seat{opacity:.2}
svg[data-hl=gov] .gov,svg[data-hl=uk] .uk,svg[data-hl=ovs] .ovs{opacity:1}
.legend{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin-top:12px}
.chip{display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:0 14px;border-radius:22px;border:1px solid rgba(255,255,255,.4);background:transparent;color:#fff;font:15px/1.2 Inter,system-ui,sans-serif;cursor:pointer}
.chip[aria-pressed=true]{background:rgba(255,255,255,.14);border-color:#fff}
.dot{display:inline-block;width:13px;height:13px;border-radius:50%;background:var(--c);box-shadow:0 0 0 1.5px rgba(0,0,0,.28);flex:none}
.split{display:grid;grid-template-columns:minmax(0,4fr) minmax(0,8fr);gap:clamp(24px,4vw,72px)}
.split p{max-width:40em}
.sec{background:var(--bg)}
.sec+.sec{border-top:1px solid var(--rule)}
.intro{color:var(--muted);font-size:17px;margin-bottom:24px}
.three{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:24px clamp(20px,3vw,44px);border-top:2px solid var(--rule2);padding-top:24px}
.three h3{display:flex;align-items:flex-start;gap:10px;font-size:24px}
.three h3 a{color:var(--ink);text-decoration-color:var(--ovs);text-decoration-thickness:2px}
.three h3 .dot{margin-top:7px}
.three p{margin:0;color:var(--muted)}
.two{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px clamp(20px,3vw,44px);border-top:2px solid var(--rule2);padding-top:24px}
.two p{margin:0}
.ruled{margin:0;border-top:2px solid var(--rule2)}
.ruled div{display:grid;grid-template-columns:minmax(0,240px) minmax(0,1fr);gap:4px 28px;padding:18px 0;border-bottom:1px solid var(--rule)}
.ruled dt{font:700 22px/1.25 Newsreader,Georgia,serif;color:var(--ink)}
.ruled.short div{grid-template-columns:minmax(0,160px) minmax(0,1fr)}
.ruled.small{font-size:15.5px}
.ruled.small dt{font:600 15.5px/1.5 Inter,system-ui,sans-serif}
.gb{display:block;font-weight:600;font-size:14px;color:var(--muted)}
.notice{border:1px solid var(--rule2);border-radius:10px;overflow:hidden;background:var(--panel2)}
.facts{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));margin:0;background:var(--panel)}
.facts div{padding:22px;border-left:1px solid var(--rule)}
.facts div:first-child{border-left:0}
.facts dt{font:700 24px/1.15 Newsreader,Georgia,serif;color:var(--ovs);margin-bottom:8px}
.rows{margin:0}
.rows div{display:grid;grid-template-columns:minmax(0,210px) minmax(0,1fr);gap:4px 24px;padding:18px 22px;border-top:1px solid var(--rule)}
.list{margin:0;padding-left:1.2em;max-width:44em}
.list li{margin:0 0 10px}
.list li::marker{color:var(--ovs)}
.callout{background:var(--panel);border:1px solid var(--rule2);border-left:4px solid var(--ovs);border-radius:10px;padding:18px 22px;font-size:15.5px;margin-top:30px;max-width:52em}
.callout p:last-child{margin:0}
.group+.group{margin-top:clamp(36px,4vw,56px)}
.group h2{font-size:clamp(28px,3vw,36px)}
.papers{border-top:2px solid var(--rule2)}
.paper{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:4px 28px;padding:18px 0;border-bottom:1px solid var(--rule)}
.paper h3{font-size:21px;margin:0 0 4px}
main .paper h3 a{color:var(--ink);text-decoration-color:var(--line)}
main .paper h3 a:hover{text-decoration-color:var(--ovs)}
.paper p{margin:0;color:var(--muted)}
.paper .by{font-size:14px;color:var(--muted);white-space:nowrap;padding-top:4px}
.paper .also{margin-top:6px;font-size:15px;color:var(--text)}
.upd .by{white-space:normal}
@media(min-width:601px){.upd .paper{grid-template-columns:minmax(0,1fr) 16.5em}}
.upd .by span{display:block}
.checked{font-size:15px;color:var(--muted);margin:16px 0 0}
.news{list-style:none;margin:0;padding:0;border-top:2px solid var(--rule2)}
.news li{display:grid;grid-template-columns:minmax(0,200px) minmax(0,1fr);gap:4px 28px;padding:18px 0;border-bottom:1px solid var(--rule);scroll-margin-top:12px}
.news .meta{font-size:14px;color:var(--muted)}
.news .meta b{display:block;color:var(--ink);font-size:15px}
.news .tag{display:inline-block;font-size:12px;font-weight:600;letter-spacing:.04em;border:1px solid var(--line);border-radius:4px;padding:0 6px;margin-left:8px;vertical-align:1px;color:var(--text)}
.news h3{font-size:21px;margin:0 0 4px}
.news p{margin:0;color:var(--muted)}
.week+.week{margin-top:clamp(28px,4vw,44px)}
.week .wk{display:flex;justify-content:space-between;gap:12px;font:600 15px/1.4 Inter,system-ui,sans-serif;color:var(--muted);margin:0 0 10px}
@media(max-width:600px){.news li{grid-template-columns:minmax(0,1fr)}}
.newsbox{background:rgba(0,0,0,.16);border:1px solid rgba(255,255,255,.22);border-radius:10px;padding:20px 22px 16px;margin:8px 0}
.nb-head{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:4px 16px;margin-bottom:12px}
.nb-head h2{font-size:30px;margin:0;color:#fff}
.nb-key{margin:0;font-size:13px;color:#d6e7ea}
.ukpill{display:inline-block;font:700 11px/1.7 Inter,system-ui,sans-serif;letter-spacing:.06em;background:var(--ovs);color:#1d1600;border-radius:4px;padding:0 6px;margin-right:8px;vertical-align:1px}
.nb{list-style:none;margin:0;padding:0}
.nb li{padding:10px 10px 10px 12px;border-top:1px solid rgba(255,255,255,.16);border-left:3px solid transparent}
.nb li.uk{border-left-color:var(--ovs);background:rgba(255,207,92,.11)}
.nb-meta{margin:0 0 3px;font-size:13px;color:#cfe2e6}
.hero .nb a{display:block;color:#fff;text-decoration:none;font-size:16px;line-height:1.35}
.hero .nb a:hover{text-decoration:underline}
.hero .nb li.uk a{font:700 19px/1.3 Newsreader,Georgia,serif;color:#ffd978}
.nb-more{display:flex;flex-wrap:wrap;gap:6px 22px;margin:4px 0 0;padding-top:10px;border-top:1px solid rgba(255,255,255,.16);font-size:14px}
.hero .nb-more a{color:#fff}
.who{background:var(--field);color:#f1f7f8}
.who .intro{color:#d6e7ea}
.whogrid{display:grid;grid-template-columns:minmax(0,6fr) minmax(0,5fr);grid-template-areas:"txt fig";gap:clamp(24px,5vw,72px);align-items:center}
.wtxt{grid-area:txt}
.wfig{grid-area:fig}
.groups{display:grid;gap:20px;border-top:2px solid rgba(255,255,255,.55);padding-top:22px}
.groups h3{display:flex;align-items:flex-start;gap:10px;color:#fff}
.groups h3 .dot{margin-top:7px}
.groups p{margin:0;color:#d6e7ea}
@media(max-width:760px){.whogrid{grid-template-columns:minmax(0,1fr);grid-template-areas:"txt" "fig"}}
.reg,.band.tint{background:var(--deep)}
.reg .split{align-items:start}
form,.regcard{background:var(--panel);border:1px solid var(--rule2);border-radius:10px;padding:clamp(20px,3vw,34px);display:grid;gap:18px}
.regcard p,.regcard ul{margin:0}
.regcard ul{padding-left:22px;display:grid;gap:4px}
.regcard li::marker{color:var(--ovs)}
label{display:block;font-weight:600;font-size:15px;margin-bottom:6px;color:var(--ink)}
.opt{font-weight:400;color:var(--muted)}
input[type=text],input[type=email],select{width:100%;min-height:48px;padding:10px 12px;font:16px/1.3 Inter,system-ui,sans-serif;color:var(--ink);background:var(--deep);border:1px solid var(--line);border-radius:6px}
input:focus-visible,select:focus-visible,form .btn:focus-visible,main a:focus-visible{outline:3px solid var(--focus);outline-offset:2px}
[aria-invalid=true]{border-color:var(--err)}
.err{color:var(--err);font-size:14px;margin-top:4px}
.err:empty{display:none}
.check{display:flex;gap:12px;align-items:flex-start;font-weight:400;margin:0}
.check input{width:22px;height:22px;margin:2px 0 0;flex:none;accent-color:#ffcf5c}
.note{font-size:14px;color:var(--muted);margin:0}
form .btn,.regcard .btn{background:var(--ovs);color:#1d1600;justify-self:start}
.status{border:1px solid var(--rule2);border-radius:8px;padding:12px 14px;background:var(--panel);font-size:15px;margin:0}
.status[hidden]{display:none}
.small{font-size:15px;color:var(--muted)}
/* forthcoming events (1 Dec 2026): the next meeting as a notice card, the date large on the left, the letter on the right */
.event{display:grid;grid-template-columns:minmax(0,4fr) minmax(0,8fr);border:1px solid var(--rule2);border-radius:10px;overflow:hidden;background:var(--panel2)}
.ev-when{background:var(--panel);padding:clamp(22px,3vw,34px);border-right:1px solid var(--rule)}
.ev-kind{font:600 13px/1.4 Inter,system-ui,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);margin:0 0 8px}
.ev-date{font:700 clamp(36px,3.8vw,50px)/1.05 Newsreader,Georgia,serif;color:var(--ovs);margin:0 0 8px}
.ev-tbc{font-weight:600;color:var(--ink);margin:0}
.ev-where{margin:24px 0 0;padding-top:18px;border-top:1px solid var(--rule);display:grid;gap:14px}
.ev-where dt{font-size:14px;color:var(--muted)}
.ev-where dd{color:var(--ink)}
.ev-body{padding:clamp(22px,3vw,34px)}
.ev-body h3{font-size:clamp(24px,2.4vw,30px);margin-bottom:18px}
.ev-body p{max-width:42em}
.ev-sign{font-weight:600;color:var(--ink)}
.ev-join{margin:20px 0 0;padding-top:16px;border-top:1px solid var(--rule);font-size:15px;color:var(--muted)}
@media(max-width:760px){.event{grid-template-columns:minmax(0,1fr)}.ev-when{border-right:0;border-bottom:1px solid var(--rule)}}
footer{background:var(--foot);color:#f1f7f8;border-top:1px solid rgba(255,255,255,.1)}
footer .wrap{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:16px 48px}
footer p{margin:0 0 6px;color:#d6e7ea}
footer .name{font:700 26px/1.2 Newsreader,Georgia,serif;color:#fff;margin-bottom:10px}
footer a{color:#fff;overflow-wrap:anywhere}
a[href^="mailto:"]{overflow-wrap:anywhere}
@media(max-width:900px){.three{grid-template-columns:minmax(0,1fr)}.facts{grid-template-columns:repeat(2,minmax(0,1fr))}.facts div:nth-child(3){border-left:0}.facts div:nth-child(n+3){border-top:1px solid var(--rule)}}
@media(max-width:700px){.top{padding:10px max(5vw,16px)}.mark svg{width:48px;height:48px}.mk1{font-size:28px}.mk2{font-size:13px}nav{gap:0 18px;font-size:15px}nav a.navreg{padding:9px 14px}}
@media(max-width:640px){.split,.two,footer .wrap{grid-template-columns:minmax(0,1fr)}}
@media(max-width:600px){.hero .wrap{grid-template-columns:minmax(0,1fr);grid-template-areas:"ttl" "txt" "fig" "act";grid-template-rows:none;row-gap:18px}.ttl{flex-direction:column;align-items:flex-start;gap:16px;margin-bottom:0}.ttl .seal{width:96px}.plan{max-width:340px}.lede,.pagehead p{font-size:17px}.facts{grid-template-columns:minmax(0,1fr)}.facts div{border-left:0}.facts div+div{border-top:1px solid var(--rule)}.rows div,.ruled div,.ruled.short div,.paper{grid-template-columns:minmax(0,1fr)}.paper .by{white-space:normal;padding-top:0}}
@media(prefers-reduced-motion:reduce){.seat{transition:none}html{scroll-behavior:auto}}"""

HEAD = """<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@TITLE@@</title>
<meta name="description" content="@@DESC@@">
<meta property="og:type" content="website">
<meta property="og:site_name" content="UK National Offset Council">
<meta property="og:title" content="@@TITLE@@">
<meta property="og:description" content="@@DESC@@">
<meta property="og:url" content="@@URL@@">
<meta property="og:image" content="@@SHARE_IMAGE@@">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="627">
<meta property="og:image:alt" content="UK National Offset Council: an informal, independent forum on the UK Offset Policy for government, UK companies and overseas suppliers">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="favicon.ico" sizes="32x32">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Newsreader:opsz,wght@6..72,600;6..72,700&display=swap">
<style>
@@CSS@@
</style>
</head>
<body id="top">
"""

def emblem(name, cls):
    """The emblem drawings in assets/ (made by tools/make_emblem.py), ready to sit inside a page.
    They are decoration next to text that says the same, so screen readers skip them."""
    svg = (OUT / "assets" / name).read_text(encoding="utf-8").strip()
    svg = svg.replace(' xmlns="http://www.w3.org/2000/svg"', "", 1)
    svg = svg[:svg.index(" role=")] + svg[svg.index(">"):] if " role=" in svg[:svg.index(">")] else svg
    return svg.replace("<svg ", f'<svg class="{cls}" aria-hidden="true" focusable="false" ', 1)


MARK = emblem("uknoc-mark.svg", "mk0")  # the seal's middle: three seats round one table
SEAL = emblem("uknoc-seal.svg", "seal")  # the Council seal, beside the title on the home page

NAV = [("Events", "#events"), ("About", "#about"), ("Who it is for", "#who"), ("How it works", "#how"),
       ("Updates", "updates.html"), ("News", "news.html"), ("Policy papers", "papers.html"), ("Register", "#register")]


def header(current):
    home = current == "index.html"
    links = []
    for label, href in NAV:
        target = href if (home or not href.startswith("#")) else "index.html" + href
        cur = ' aria-current="page"' if href == current else ""
        cls = ' class="navreg"' if label == "Register" else ""
        links.append(f'<a{cls} href="{target}"{cur}>{label}</a>')
    mark_href = "#top" if home else "index.html"
    draft = ('<div class="draft" role="note">Draft for review. The sign-up form is not connected yet.</div>\n'
             if DRAFT else "")
    return (draft + '<header class="top">\n'
            f'<a class="mark" href="{mark_href}" aria-label="UK-NOC home">{MARK}<span class="mk"><span class="mk1">UK-NOC</span><span class="mk2">UK National Offset Council</span></span></a>\n'
            f'<nav aria-label="Sections">{"".join(links)}</nav>\n</header>\n')


FOOTER = f"""<footer class="band">
<div class="wrap">
<div><p class="name">UK National Offset Council</p><p>An informal, independent forum. It is not a government body and does not speak for the Ministry of Defence.</p></div>
<div><p>Organised by Stephen Lewis.</p><p>Contact: <a href="mailto:{CONTACT}">{CONTACT}</a></p><p><a href="index.html#privacy">How we use your details</a></p></div>
</div>
</footer>
"""

OGL_LINE = f'<p class="small">Contains public sector information licensed under the <a href="{OGL}">Open Government Licence v3.0</a>.</p>'

# ------------------------------------------------ official updates from GOV.UK
UPDATES_FILE = OUT / "data" / "gov_updates.json"
try:
    UPD = json.loads(UPDATES_FILE.read_text(encoding="utf-8"))
except FileNotFoundError:
    UPD = {"checked": "", "items": []}
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]


def long_date(iso):
    """'2026-10-30' -> '30 October 2026'."""
    if not iso:
        return ""
    y, m, d = iso.split("-")
    return f"{int(d)} {MONTHS[int(m) - 1]} {y}"


def update_rows(items):
    rows = []
    for it in items:
        by = [", ".join(it.get("orgs") or []), it.get("type") or "", f"Published {long_date(it['published'])}"]
        if it.get("updated") and it["updated"] != it["published"]:
            by.append(f"Updated {long_date(it['updated'])}")
        note = f'<p class="also">{escape(it["note"])}</p>' if it.get("note") else ""
        rows.append(f'<div class="paper"><div><h3><a href="{escape(it["link"])}">{escape(it["title"])}</a></h3>'
                    f'<p>{escape(it.get("summary") or "")}</p>{note}</div>'
                    f'<p class="by">{"".join(f"<span>{escape(b)}</span>" for b in by if b)}</p></div>')
    return "".join(rows) or '<p class="intro" style="margin:16px 0 0">No updates yet.</p>'


CHECKED = f'Last checked {long_date(UPD.get("checked", ""))}.' if UPD.get("checked") else ""

# ------------------------------------------------------ weekly Offset news
NEWS_FILE = OUT / "data" / "news.json"
try:
    NEWS = json.loads(NEWS_FILE.read_text(encoding="utf-8"))
except FileNotFoundError:
    NEWS = {"updated": "", "items": []}
NEWS_DAYS, NEWS_MIN, NEWS_MAX = 21, 8, 30  # show three weeks, at least 8 and at most 30 items


def _day(ym):
    """'YYYY-MM-DD' as a date; 'YYYY-MM' as the first of that month."""
    return datetime.date.fromisoformat(ym if len(ym) == 10 else ym + "-01")


def news_when(ym):
    d = _day(ym)
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}" if len(ym) == 10 else f"{MONTHS[d.month - 1]} {d.year}"


_news = []
for _n, _a in enumerate(NEWS.get("items", [])):
    _a = dict(_a)
    _a.setdefault("added", NEWS.get("updated") or _a["date"])
    _a["id"] = "n" + _day(_a["added"]).strftime("%Y%m%d") + "-" + str(_n)
    _news.append(_a)
_news.sort(key=lambda a: (_day(a["added"]), _day(a["date"])), reverse=True)
if NEWS.get("updated"):
    _cut = _day(NEWS["updated"]) - datetime.timedelta(days=NEWS_DAYS)
    NEWS_SHOWN = [a for a in _news if _day(a["added"]) >= _cut]
    if len(NEWS_SHOWN) < NEWS_MIN:
        NEWS_SHOWN = _news[:NEWS_MIN]
    NEWS_SHOWN = NEWS_SHOWN[:NEWS_MAX]
else:
    NEWS_SHOWN = []
NEWS_UPDATED = f"Last updated {long_date(NEWS['updated'])}." if NEWS.get("updated") else ""


def news_rows(items, on_home):
    rows = []
    for a in items:
        tag = f'<span class="tag">{escape(a["tag"])}</span>' if a.get("tag") else ""
        title = escape(a["title"])
        if on_home:
            title, anchor = f'<a href="news.html#{a["id"]}">{title}</a>', ""
        else:
            anchor = f' id="{a["id"]}"'
        rows.append(f'<li{anchor}><div class="meta"><b>{escape(a["country"])}{tag}</b>'
                    f'<time datetime="{escape(a["date"])}">{news_when(a["date"])}</time></div>'
                    f'<div><h3>{title}</h3><p>{escape(a["summary"])}</p></div></li>')
    return '<ul class="news">' + "".join(rows) + "</ul>" if rows else '<p class="intro">No news yet.</p>'


def news_weeks(items):
    """Items grouped under the Monday of the week they were added."""
    groups, order = {}, []
    for a in items:
        d = _day(a["added"])
        monday = d - datetime.timedelta(days=d.weekday())
        if monday not in groups:
            groups[monday] = []
            order.append(monday)
        groups[monday].append(a)
    out = []
    for m in order:
        n = len(groups[m])
        out.append(f'<div class="week"><h2 class="wk">Week of {m.day} {MONTHS[m.month - 1]} {m.year}<span>{n} item{"s" if n != 1 else ""}</span></h2>'
                   f'{news_rows(groups[m], False)}</div>')
    return "\n".join(out)


def short_date(ym):
    d = _day(ym)
    return f"{d.day} {MONTHS[d.month - 1][:3]} {d.year}" if len(ym) == 10 else f"{MONTHS[d.month - 1][:3]} {d.year}"


def is_uk(a):
    return a.get("country", "").strip().lower() in ("united kingdom", "uk")


def newsbox():
    """The home page's news box: UK items first and highlighted, then the newest news from elsewhere."""
    ref = _day(UPD["checked"]) if UPD.get("checked") else datetime.date.today()
    official = [it for it in UPD.get("items", []) if (ref - _day(it["updated"])).days <= 183][:2]
    uk_news = sorted((a for a in NEWS_SHOWN if is_uk(a)), key=lambda a: _day(a["date"]), reverse=True)
    world = [a for a in NEWS_SHOWN if not is_uk(a)][:4]
    rows = []
    for it in official:
        meta = " · ".join(x for x in (", ".join(it.get("orgs") or []), it.get("type", ""), short_date(it["updated"])) if x)
        rows.append((True, meta, it["link"], it["title"]))
    for a in uk_news:
        rows.append((True, short_date(a["date"]), f"news.html#{a['id']}", a["title"]))
    rows = rows[:3] + [(False, f"{a['country']} · {short_date(a['date'])}", f"news.html#{a['id']}", a["title"]) for a in world]
    out = []
    for uk, meta, href, title in rows:
        cls = ' class="uk"' if uk else ""
        pill = '<span class="ukpill">UK</span>' if uk else ""
        out.append(f'<li{cls}><p class="nb-meta">{pill}{escape(meta)}</p><a href="{escape(href)}">{escape(title)}</a></li>')
    return ('<aside class="fig newsbox" aria-labelledby="h-latest">\n'
            '<div class="nb-head"><h2 id="h-latest">Latest news</h2><p class="nb-key"><span class="ukpill">UK</span>UK news is highlighted</p></div>\n'
            f'<ul class="nb">{"".join(out)}</ul>\n'
            '<p class="nb-more"><a href="updates.html">Official MOD updates</a><a href="news.html">All Offset news</a></p>\n'
            '</aside>')


NEWSBOX = newsbox()

# ------------------------------------------------ live check with GOV.UK (26 Nov 2026, Stephen's option 3)
# Each time someone opens the home page or the Updates page, their browser asks GOV.UK's public search
# for new Ministry of Defence publications on Offset, using the same two searches, the same phrase test
# and the same layout as tools/gov_updates.py and this file. Anything new shows at once; the GitHub
# job saves it for good when it next runs. If GOV.UK cannot be reached, or the browser is too old,
# the page simply shows the saved list. The rules are read from tools/gov_updates.py, so they never drift.
LIVE_JS = r"""
(()=>{
const cfg=@@LIVE@@;
const box=document.querySelector('.papers.upd'),nb=document.querySelector('ul.nb'),when=document.getElementById('upd-when');
if((!box&&!nb)||!window.fetch||!window.Intl||!window.Promise)return;
let REL;try{REL=new RegExp(cfg.rel,'i');}catch(e){return;}
const API='https://www.gov.uk/api',M=['January','February','March','April','May','June','July','August','September','October','November','December'];
const fmt=new Intl.DateTimeFormat('en-GB',{timeZone:'Europe/London',year:'numeric',month:'2-digit',day:'2-digit'});
const day=ts=>{const p={};for(const x of fmt.formatToParts(new Date(ts)))p[x.type]=x.value;return p.year+'-'+p.month+'-'+p.day;};
const stamp=ts=>new Date(ts).toISOString().replace(/\.\d+Z$/,'Z');
const longDate=iso=>{const [y,m,d]=iso.split('-');return (+d)+' '+M[m-1]+' '+y;};
const shortDate=iso=>{const [y,m,d]=iso.split('-');return (+d)+' '+M[m-1].slice(0,3)+' '+y;};
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#x27;'}[c]));
const ta=document.createElement('textarea');
const plain=s=>{ta.innerHTML=String(s||'').replace(/<[^>]+>/g,' ');return ta.value.replace(/\s+/g,' ').trim();};
const asText=v=>{if(typeof v==='string')return v;if(Array.isArray(v)){for(const p of v)if(p&&typeof p==='object'&&p.content_type==='text/html')return p.content||'';return v.filter(p=>p&&typeof p==='object').map(p=>p.content||'').join(' ');}return '';};
const contentText=c=>{const d=c.details||{},parts=[c.title||'',c.description||''];for(const k of ['body','summary','introduction'])parts.push(asText(d[k]));
  for(const x of d.documents||[])if(typeof x==='string')parts.push(x);for(const a of d.attachments||[])if(a&&typeof a==='object')parts.push(a.title||'');return plain(parts.join(' '));};
const getJSON=async url=>{const ctl=new AbortController(),t=setTimeout(()=>ctl.abort(),15000);
  try{const r=await fetch(url,{signal:ctl.signal,credentials:'omit'});if(r.status===404||r.status===410)return null;if(!r.ok)throw new Error('HTTP '+r.status);return await r.json();}finally{clearTimeout(t);}};
const makeItem=(path,hit,c)=>{const d=c.details||{},published=day(c.first_published_at||c.public_updated_at),updated=day(c.public_updated_at),dt=c.document_type||'';let note='';
  if(updated!==published)for(const ch of d.change_history||[])if(ch&&ch.note&&stamp(ch.public_timestamp||'1970-01-01T00:00:00Z')===stamp(c.public_updated_at)){note=plain(ch.note);break;}
  return {link:'https://www.gov.uk'+path,title:plain(c.title),summary:plain(c.description),
    type:plain(hit.display_type||d.document_type_label||cfg.labels[dt]||dt.replace(/_/g,' ').replace(/^./,x=>x.toUpperCase())),
    orgs:(((c.links||{}).organisations)||[]).map(o=>plain(o&&o.title)).slice(0,3),published,updated,note,stamp:stamp(c.public_updated_at)};};
const updRow=it=>{const by=[it.orgs.join(', '),it.type,'Published '+longDate(it.published)];if(it.updated!==it.published)by.push('Updated '+longDate(it.updated));
  return '<div class="paper"><div><h3><a href="'+esc(it.link)+'">'+esc(it.title)+'</a></h3><p>'+esc(it.summary)+'</p>'+(it.note?'<p class="also">'+esc(it.note)+'</p>':'')+'</div>'
    +'<p class="by">'+by.filter(Boolean).map(b=>'<span>'+esc(b)+'</span>').join('')+'</p></div>';};
const nbRow=it=>'<li class="uk"><p class="nb-meta"><span class="ukpill">UK</span>'+esc([it.orgs.join(', '),it.type,shortDate(it.updated)].filter(Boolean).join(' · '))+'</p><a href="'+esc(it.link)+'">'+esc(it.title)+'</a></li>';
const gov=a=>/^https:\/\/www\.gov\.uk\//.test(a.getAttribute('href')||'');
const show=items=>{items.sort((a,b)=>a.stamp<b.stamp?-1:1);
  for(const it of items){
    if(box){for(const a of box.querySelectorAll('.paper h3 a'))if(a.getAttribute('href')===it.link)a.closest('.paper').remove();
      const none=box.querySelector('p.intro');if(none)none.remove();box.insertAdjacentHTML('afterbegin',updRow(it));}
    if(nb){for(const a of nb.querySelectorAll('li a'))if(a.getAttribute('href')===it.link)a.closest('li').remove();
      nb.insertAdjacentHTML('afterbegin',nbRow(it));
      const off=[...nb.querySelectorAll('li.uk')].filter(li=>{const a=li.querySelector('a');return a&&gov(a);});for(const li of off.slice(2))li.remove();
      for(const li of [...nb.querySelectorAll('li.uk')].slice(3))li.remove();}}};
(async()=>{
  const hits=new Map();
  for(let n=0;n<cfg.searches.length;n++){
    let res=null;try{const d=await getJSON(API+'/search.json?'+new URLSearchParams(Object.assign({},cfg.searches[n],{fields:cfg.fields})));res=d&&Array.isArray(d.results)?d.results:null;}catch(e){}
    if(!res){if(n===0)return;continue;}
    for(const r of res){const link=r.link||'';if(link.startsWith('/')&&r.public_timestamp&&!hits.has(link))hits.set(link,r);}}
  const fresh=[];let budget=12;
  for(const [path,hit] of hits){
    const ts=stamp(hit.public_timestamp);
    if(day(ts)<cfg.since||cfg.known[path]===ts||cfg.seen[path]===ts)continue;
    if(budget--<=0)break;
    let c=null;try{c=await getJSON(API+'/content'+encodeURI(path));}catch(e){continue;}
    if(!c||(c.locale||'en')!=='en'||!c.public_updated_at)continue;
    if(c.withdrawn_notice&&Object.keys(c.withdrawn_notice).length)continue;
    if(!REL.test(contentText(c)))continue;
    fresh.push(makeItem(path,hit,c));}
  if(fresh.length)show(fresh);
  if(when)when.textContent='Last checked just now.';
})().catch(()=>{});
})();
"""


def live_js():
    """LIVE_JS with the GOV.UK rules from tools/gov_updates.py and the saved list built in. Empty if they can't be read."""
    try:
        import importlib.util
        import sys
        sys.dont_write_bytecode = True  # no tools/__pycache__ folder: the GitHub job allows only the page and data files to change
        spec = importlib.util.spec_from_file_location("gov_updates", Path(__file__).resolve().parent / "gov_updates.py")
        gu = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(gu)
        cfg = {"since": gu.SINCE, "searches": gu.SEARCHES, "fields": gu.FIELDS, "rel": gu.RELEVANT.pattern,
               "labels": gu.TYPE_LABELS, "known": {it["path"]: it["stamp"] for it in UPD.get("items", [])},
               "seen": UPD.get("seen", {})}
    except Exception as e:  # the pages still work without the live check
        print(f"Warning: live GOV.UK check left out ({e})")
        return ""
    return LIVE_JS.replace("@@LIVE@@", json.dumps(cfg, sort_keys=True, separators=(",", ":")).replace("</", "<\\/"))


LIVE = live_js()


def page(name, title, desc, body, script=""):
    url = SITE_URL + ("" if name == "index.html" else name)
    html = (HEAD.replace("@@TITLE@@", title).replace("@@DESC@@", desc).replace("@@URL@@", url)
            .replace("@@SHARE_IMAGE@@", SHARE_IMAGE).replace("@@CSS@@", CSS))
    html += header(name) + "<main>\n" + body.strip() + "\n</main>\n" + FOOTER
    if script:
        html += "<script>\n" + script.strip() + "\n</script>\n"
    html += "</body>\n</html>\n"
    (OUT / name).write_text(html, encoding="utf-8")
    print(f"wrote {name}: {len(html.splitlines())} lines")


def seat_group(cls, angles):
    uses = "".join(f'<use href="#seat" transform="rotate({a})"/>' for a in angles)
    return f'<g class="seat {cls}" style="color:var(--{cls})">{uses}</g>'


TABLE_SVG = (
    '<svg id="tbl" viewBox="38 38 324 324" role="img" aria-labelledby="tbl-t">\n'
    '<title id="tbl-t">A round table with places set for government, UK companies and overseas suppliers</title>\n'
    '<defs>\n<radialGradient id="top-g" cx="38%" cy="32%" r="80%"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#d6e4e7"/></radialGradient>\n'
    '<g id="seat"><rect x="-19" y="-151" width="38" height="12" rx="5" fill="currentColor" opacity=".6"/>'
    '<rect x="-17" y="-141" width="34" height="27" rx="8" fill="currentColor" stroke="#ffffff" stroke-opacity=".35" stroke-width="1.5"/>'
    '<rect x="-12" y="-104" width="24" height="10" rx="2" fill="#ffffff" stroke="currentColor" stroke-width="2.5"/></g>\n</defs>\n'
    '<g transform="translate(200 200)">\n'
    '<ellipse cx="9" cy="13" rx="108" ry="106" fill="#000000" opacity=".22"/>\n'
    '<circle r="106" fill="url(#top-g)" stroke="#ffffff" stroke-opacity=".85" stroke-width="2"/>\n'
    '<circle r="72" fill="none" stroke="#0b4a55" stroke-opacity=".14" stroke-width="1.5"/>\n'
    + seat_group("gov", [-60, -30, 0, 30]) + "\n"
    + seat_group("uk", [60, 90, 120, 150]) + "\n"
    + seat_group("ovs", [180, 210, 240, 270]) + "\n"
    '<text y="9" text-anchor="middle" font-family="Newsreader,Georgia,serif" font-weight="600" font-size="27" fill="#0b4a55">UK-NOC</text>\n'
    '</g>\n</svg>'
)

# ---------------------------------------------------------------- forthcoming events
# Stephen asked on 1 Dec 2026 for a lasting area on the home page for forthcoming events, between the
# introduction and the rest of the page. It shows the first entry in EVENTS, so keep the next meeting first.
# When the date is confirmed, fill in "date" (and "time"); after the meeting, remove the entry or replace it
# with the next one. With no entries, the area says the next meeting will be announced here.
# The Capital Offset Services site carries the same notice (EVENTS in its tools/build.py): change both.
EVENTS = [
    dict(
        kind="Inaugural meeting",
        date="",  # e.g. "Thursday 4 February 2027"; leave empty until it is confirmed
        when="Early 2027",  # shown while there is no date
        time="",  # e.g. "9.30am to 1pm, then networking"
        hero="The first will be in early 2027, hosted by Bird & Bird.",  # the line under the introduction
        venue="Bird & Bird",
        address="12 New Fetter Lane, London EC4A 1JP",
        travel="A few minutes' walk from Chancery Lane Underground station (Central line).",
        title="The first meeting of the UK National Offset Council, hosted by Bird & Bird",
        letter=[
            "Dear members,",
            "We are pleased to announce that the inaugural meeting of the UK National Offset Council will be held in early 2027 at the offices of Bird & Bird, 12 New Fetter Lane, London EC4A 1JP.",
            "Bird & Bird is an international law firm, established in London in 1846, with more than 1,600 lawyers in over 30 offices worldwide. Its Defence & Security team has advised on defence matters for more than 20 years. It works as one international team on multinational programmes, cross-border collaborations and market entry, covering defence procurement, export controls, intellectual property and classified information. We are very grateful to Bird & Bird for hosting us.",
            "We will send you the date and times by email as soon as they are confirmed.",
            "We look forward to seeing you.",
        ],
        sign="Stephen Lewis, Organiser",
    ),
]


def events_section():
    if not EVENTS:
        inner = '<p class="intro">The next meeting will be announced here, and by email to members.</p>'
    else:
        ev = EVENTS[0]
        tbc = "" if ev["date"] else '<p class="ev-tbc">Date and times to follow</p>'
        time = f'<p class="ev-tbc">{escape(ev["time"])}</p>' if ev.get("time") else ""
        letter = "\n".join(f"<p>{escape(p)}</p>" for p in ev["letter"])
        inner = f"""<article class="event" aria-labelledby="h-ev1">
<div class="ev-when">
<p class="ev-kind">{escape(ev["kind"])}</p>
<p class="ev-date">{escape(ev["date"] or ev["when"])}</p>
{tbc}{time}
<dl class="ev-where">
<div><dt>Venue</dt><dd>{escape(ev["venue"])}<br>{escape(ev["address"])}</dd></div>
<div><dt>Getting there</dt><dd>{escape(ev["travel"])}</dd></div>
</dl>
</div>
<div class="ev-body">
<h3 id="h-ev1">{escape(ev["title"])}</h3>
{letter}
<p class="ev-sign">{escape(ev["sign"])}</p>
<p class="ev-join">Not yet a member? <a href="#register">Register your interest</a> to receive the invitation.</p>
</div>
</article>"""
    return f"""<section class="band tint" id="events" aria-labelledby="h-events">
<div class="wrap">
<h2 id="h-events">Forthcoming events</h2>
{inner}
</div>
</section>"""


EVENTS_SECTION = events_section()
NEXT_LINE = f' <a href="#events">{escape(EVENTS[0]["hero"])}</a>' if EVENTS else ""

# ---------------------------------------------------------------- home page
HOME = f"""
<section class="hero band" aria-labelledby="t">
<div class="wrap">
<div class="ttl">{SEAL}<h1 id="t">UK National Offset Council</h1></div>
<div class="txt">
<p class="lede">An informal gathering in central London for people with an interest in UK Offset and the UK Offset Policy: officials from the Ministry of Defence and other government departments, UK companies and overseas suppliers. Each meeting is half a day, free to attend, and brings industry and government together on how Offset works in practice.</p>
<p class="when">Meetings are held quarterly whenever possible.{NEXT_LINE}</p>
</div>
{NEWSBOX}
<div class="act btns"><a class="btn p" href="#register">Register your interest</a><a class="btn s" href="#register">Offer a venue</a></div>
</div>
</section>

{EVENTS_SECTION}

<section class="band sec" id="about" aria-labelledby="h-about">
<div class="wrap split">
<h2 id="h-about">Why UK-NOC, and why now</h2>
<div>
<p>The Ministry of Defence published the <a href="uk-offset-policy.html">UK Offset Policy</a> in October 2026, applying Offset to large defence purchases from abroad. Overseas suppliers, their UK partners and government all gain from a shared, practical understanding of how commitments are set, met and credited.</p>
<p>Many overseas companies already manage Offset obligations in other countries, and many UK companies already supply them. UK-NOC gives both a regular place to compare experience, raise practical problems early and understand the thinking behind the rules.</p>
<p>It is deliberately informal: half a day of open discussion and networking, not a conference or a sales event.</p>
<p>Between meetings, this site shares the Ministry of Defence's public announcements on UK Offset as they appear on GOV.UK, and a weekly round-up of Offset news from around the world.</p>
</div>
</div>
</section>

<section class="band who" id="who" aria-labelledby="h-who">
<div class="wrap whogrid">
<div class="wtxt">
<h2 id="h-who">Who it is for</h2>
<p class="intro">Anyone with a working interest in UK Offset is welcome.</p>
<div class="groups">
<div><h3><span class="dot" style="--c:var(--gov)"></span>The Ministry of Defence and government</h3><p>Officials responsible for UK Offset policy and defence procurement, invited to set out policy and hear industry's experience.</p></div>
<div><h3><span class="dot" style="--c:var(--uk)"></span>UK companies</h3><p>UK companies of every size, from primes to SMEs, that partner with overseas suppliers or want to.</p></div>
<div><h3><span class="dot" style="--c:var(--ovs)"></span>Overseas suppliers</h3><p>Overseas defence companies with UK Offset commitments, or expecting them on future UK contracts, and their UK subsidiaries.</p></div>
</div>
</div>
<div class="wfig">
<div class="plan">
{TABLE_SVG}
</div>
<div class="legend" role="group" aria-label="Highlight a group at the table">
<button type="button" class="chip" data-g="gov" aria-pressed="false"><span class="dot" style="--c:var(--gov)"></span>MOD and government</button>
<button type="button" class="chip" data-g="uk" aria-pressed="false"><span class="dot" style="--c:var(--uk)"></span>UK companies</button>
<button type="button" class="chip" data-g="ovs" aria-pressed="false"><span class="dot" style="--c:var(--ovs)"></span>Overseas suppliers</button>
</div>
</div>
</div>
</section>

<section class="band sec" aria-labelledby="h-what">
<div class="wrap split">
<div><h2 id="h-what">What the Council discusses</h2><p class="intro">Three themes run through every meeting.</p></div>
<dl class="ruled">
<div><dt>Macroeconomic rules</dt><dd>How commitments are set and valued, what counts towards them, how they are reported, and the economic goals behind them.</dd></div>
<div><dt>National security requirements</dt><dd>Sovereign capability, security of supply, ownership, protection of intellectual property and export control.</dd></div>
<div><dt>Supply contract obligations</dt><dd>How commitments are written into contracts, flow down to UK suppliers, and are delivered and evidenced over the life of a programme.</dd></div>
</dl>
</div>
</section>

<section class="band sec" id="how" aria-labelledby="h-how">
<div class="wrap">
<h2 id="h-how">How it works</h2>
<div class="notice">
<dl class="facts">
<div><dt>When</dt><dd>Quarterly whenever possible, for half a day.</dd></div>
<div><dt>Where</dt><dd>Central London, at the offices of an organisation that lends a meeting room.</dd></div>
<div><dt>Cost</dt><dd>Free. Attendees cover their own travel and expenses.</dd></div>
<div><dt>Format</dt><dd>Informal: open discussion, then time to meet people.</dd></div>
</dl>
<dl class="rows">
<div><dt>Ground rules</dt><dd>Policy and general practice only. Live competitions, individual bids and prices are not discussed.</dd></div>
<div><dt>Chatham House Rule</dt><dd>All meetings are held under the Chatham House Rule. You may use what you hear, but you may not reveal who said it or which organisation they represent. This allows everyone to speak freely.</dd></div>
<div><dt>Organiser</dt><dd>Stephen Lewis organises each meeting. UK-NOC is independent: it is not a government body and does not speak for the Ministry of Defence.</dd></div>
</dl>
</div>
</div>
</section>

<section class="band sec" id="papers" aria-labelledby="h-papers">
<div class="wrap">
<h2 id="h-papers">Policy papers</h2>
<p class="intro">Background reading for meetings, with links to the official documents on GOV.UK.</p>
<div class="three">
<div><h3><a href="uk-offset-policy.html">The UK Offset Policy in brief</a></h3><p>The main points of the policy the Ministry of Defence published on 30 October 2026.</p></div>
<div><h3><a href="offset-green-book.html">Offset and the Green Book</a></h3><p>How HM Treasury's appraisal principles are expected to shape the value of Offset projects.</p></div>
<div><h3><a href="papers.html">All policy papers</a></h3><p>The Strategic Defence Review, the Defence Industrial Strategy, the Defence Investment Plan, the Defence Finance and Investment Strategy, the Early Market Engagement Playbook, and the land, sea, air and space strategies.</p></div>
</div>
</div>
</section>

<section class="band reg" id="register" aria-labelledby="h-reg">
<div class="wrap split">
<div>
<h2 id="h-reg">Register your interest</h2>
<p>Please provide your details. Following due diligence, we will let you know when you have been added to the mailing list.</p>
<p><strong>Offering a venue?</strong> If your organisation could lend a meeting room in central London for half a day, say so on the form.</p>
</div>
<div class="regcard">
<p>The form takes about two minutes. It asks for:</p>
<ul><li>your name and job title</li><li>your organisation and work email</li><li>which group describes you best</li><li>whether your organisation could lend a meeting room</li></ul>
<p class="note">We use your details only to check your registration and to send UK-NOC invitations and updates. We never share them, and every email has an unsubscribe link. <a href="#privacy">How we use your details</a>.</p>
<a class="btn" href="{REG_FORM}" target="_blank" rel="noopener">Register your interest</a>
<p class="note">The form opens in a new tab, on Microsoft Forms.</p>
</div>
</div>
</section>

<section class="band sec" id="privacy" aria-labelledby="h-priv">
<div class="wrap split">
<h2 id="h-priv">How we use your details</h2>
<dl class="ruled small">
<div><dt>Who is responsible</dt><dd>Stephen Lewis, who organises UK-NOC. Contact: <a href="mailto:{CONTACT}">{CONTACT}</a></dd></div>
<div><dt>What we keep</dt><dd>Your name, job title, organisation, work email, the group you belong to, and whether you can offer a venue.</dd></div>
<div><dt>Why</dt><dd>To check your registration before adding you to the mailing list, then to send invitations and updates about UK-NOC meetings and to plan each meeting. We rely on your consent.</dd></div>
<div><dt>Who else sees them</dt><dd>No one. Our email and mailing-list providers store them for us, under contract.</dd></div>
<div><dt>How long</dt><dd>Until you unsubscribe or ask us to delete them.</dd></div>
<div><dt>Your rights</dt><dd>Unsubscribe with the link in any email, or email us to see, correct or delete your details. You can also complain to the Information Commissioner's Office at ico.org.uk.</dd></div>
</dl>
</div>
</section>
"""

HOME_JS = r"""
{
const svg=document.getElementById('tbl');
const chips=[...document.querySelectorAll('.chip')];
let held=null;
const show=g=>{
if(g)svg.setAttribute('data-hl',g);else svg.removeAttribute('data-hl');
for(const c of chips)c.setAttribute('aria-pressed',String(c.dataset.g===held));
};
for(const c of chips){
c.addEventListener('mouseenter',()=>{if(!held)show(c.dataset.g)});
c.addEventListener('mouseleave',()=>{if(!held)show(null)});
c.addEventListener('click',()=>{held=held===c.dataset.g?null:c.dataset.g;show(held||null)});
}
}
"""

# ------------------------------------------------------- policy in brief page
POINTS = [
    ("When", "Published on 30 October 2026. The Ministry of Defence will publish more detail before it applies Offset to defence and security procurements in 2027."),
    ("Who", "Overseas suppliers of defence or national security materiel, systems, services, support, upgrades and life-cycle activity. It may also apply where a supplier is registered in the UK but a significant part of the contract value comes from abroad."),
    ("Threshold", "Contracts worth £50 million or more. Related acquisitions may be added together over up to five years."),
    ("Obligation", "Normally 100% of the contract value, in a separate Offset Agreement. The main contract is not signed until the Offset Agreement is in place. Projects are then agreed with the Offset Authority."),
    ("Timescale", "Normally up to ten years, with milestones of 30% by the end of Year 3, 50% by Year 5 and 100% by Year 10. The Offset Authority may vary these."),
    ("What counts", "Direct Offset, tied to what is being bought, and indirect Offset, which supports the wider UK defence and security sector: contracts with UK businesses, technology and know-how transfer, research and development with UK universities and industry, investment in UK facilities, maintenance and sustainment capability, training and apprenticeships, and help for UK partners to export."),
    ("Approval", "A project is eligible for credit only if the Offset Authority approves it in writing before it starts. Offset activity must be additional to ordinary business."),
    ("Value", 'The Offset Authority values projects with a transparent framework consistent with HM Treasury\'s Green Book principles. <a href="offset-green-book.html">How the Green Book shapes value</a>.'),
    ("Multipliers", "Extra credit for priority activities, such as strengthening regional clusters and supply chains, developing frontier technologies, apprenticeships and critical skills, opportunities for SMEs and mid-tier firms, and sovereign capability. Details are to be published."),
    ("Credits", "Normally awarded in arrears, after delivery and verification. Suppliers report by 31 March each year. Banked credit normally expires after five years."),
    ("Remedies", "Compensation for a missed milestone is normally at least 10% of the value not delivered at that milestone. Penalties are a last resort, for suppliers that do not engage with the policy."),
    ("Transparency", "The Offset Authority will keep a public list of suppliers with Offset Agreements and the value each still has to deliver."),
]

POLICY = f"""
<section class="pagehead band" aria-labelledby="t">
<div class="wrap">
<p class="crumbs"><a href="index.html">Home</a> / <a href="papers.html">Policy papers</a></p>
<h1 id="t">The UK Offset Policy in brief</h1>
<p>On 30 October 2026 the Ministry of Defence published the UK Offset Policy. An overseas supplier that wins a large UK defence contract commits to deliver UK value equal to the contract, through projects agreed with a new Offset Authority. These are the main points.</p>
<div class="btns"><a class="btn p" href="{GOV['policy']}">Read the policy on GOV.UK</a><a class="btn s" href="offset-green-book.html">Offset and the Green Book</a></div>
</div>
</section>

<section class="band sec" aria-labelledby="h-main">
<div class="wrap split">
<div><h2 id="h-main">The main points</h2><p class="intro">A summary, not legal advice. The policy on GOV.UK is the authority. Further guidance, including details of the multipliers, is due to be published.</p></div>
<dl class="ruled short">
{"".join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in POINTS)}
</dl>
</div>
</section>

<section class="band sec" aria-labelledby="h-means">
<div class="wrap split">
<h2 id="h-means">What it means</h2>
<div class="two">
<div><h3>For overseas suppliers</h3><p>Plan early. You will need UK partners that can make your parts now, and partners that could with your support, with evidence of where and how they work in the UK.</p></div>
<div><h3>For UK companies</h3><p>The policy opens supply chains to UK primes, mid-tier companies, SMEs, universities and research organisations. Overseas suppliers will be looking for capable UK partners.</p></div>
</div>
</div>
</section>

<section class="band tint" aria-labelledby="h-talk">
<div class="wrap split">
<h2 id="h-talk">Talk it through</h2>
<div><p>Discuss the policy with others working on it at UK-NOC meetings.</p><div class="btns"><a class="btn d" href="index.html#register">Register your interest</a></div>{OGL_LINE.replace('<p class="small">', '<p class="small" style="margin-top:22px">')}</div>
</div>
</section>
"""

# ------------------------------------------------------------ Green Book page
TERMS = [
    ("Additionality", "additionality", "Credit only for value that would not exist without the Offset obligation."),
    ("Incrementality", "deadweight", "Business that would have happened anyway, such as existing contracts and routine re-orders, earns nothing."),
    ("Baseline", "business as usual", "The starting position that new business is measured against."),
    ("Causality", "outcomes that happen as a result of the intervention", "The supplier must show that its obligation caused the work."),
    ("UK content", "leakage", "Only value made in the UK counts; imported content is deducted."),
    ("No re-badging", "displacement and substitution", "Moving work between UK firms, or relabelling existing work, adds nothing."),
    ("Sustainability", "durability and discounting", "Capability that lasts for years counts for more than one-off work."),
    ("Credit on delivery", "optimism bias", "Credit is for what is delivered and checked, not what is promised."),
    ("Activity, not payments", "transfers", "A payment on its own is not value; credit follows the UK activity it pays for."),
    ("Capability building", "supply-side benefits", "Credit follows lasting gains in skills, technology and productivity, not turnover."),
    ("Regional and SME multipliers", "place-based and distributional analysis", "Benefits in less productive regions and in smaller firms carry extra weight."),
    ("Strategic fit", "the strategic case", "Projects should serve the published priority areas."),
    ("Verification", "monitoring and evaluation", "Evidence of delivery is checked before credit is granted."),
]

GREEN = f"""
<section class="pagehead band" aria-labelledby="t">
<div class="wrap">
<p class="crumbs"><a href="index.html">Home</a> / <a href="papers.html">Policy papers</a></p>
<h1 id="t">Offset and the Green Book</h1>
<p>The UK Offset Policy says the Offset Authority will value Offset with a framework consistent with the principles of HM Treasury's Green Book. Its detailed guidance is still to come. Until then, this page explains what the Green Book is and puts its principles into the terms Offset managers already use.</p>
<div class="btns"><a class="btn p" href="{GOV['greenbook']}">Read the Green Book on GOV.UK</a><a class="btn s" href="uk-offset-policy.html">The UK Offset Policy in brief</a></div>
</div>
</section>

<section class="band sec" aria-labelledby="h-gb">
<div class="wrap split">
<h2 id="h-gb">What the Green Book is</h2>
<div>
<p>The Green Book is HM Treasury's guidance on appraisal: how government assesses the costs, benefits and risks of different ways of meeting its objectives. It is mandatory for central government departments and their arm's-length bodies. HM Treasury published the 2026 edition in February 2026.</p>
<p>It asks one question of every proposal: how much better off is the UK as a whole, compared with what would have happened anyway?</p>
</div>
</div>
</section>

<section class="band sec" aria-labelledby="h-why">
<div class="wrap split">
<h2 id="h-why">Why it matters for Offset</h2>
<div>
<p>Section 3.11.1 of the policy says the Offset Authority will use a transparent value framework consistent with the Green Book's principles. The policy defines UK value added as value genuinely generated in the UK that can be evidenced.</p>
<p>So the face value of a contract, an investment or a licence is the starting point, not the credit. Multipliers then add extra credit for priority places, activities and sectors. Their values are still to be published.</p>
</div>
</div>
</section>

<section class="band sec" aria-labelledby="h-terms">
<div class="wrap split">
<div><h2 id="h-terms">The Green Book in Offset terms</h2><p class="intro">Each line pairs a familiar Offset term with the Green Book idea behind it.</p></div>
<dl class="ruled">
{"".join(f'<div><dt>{t}</dt><dd><span class="gb">Green Book: {g}</span>{d}</dd></div>' for t, g, d in TERMS)}
</dl>
</div>
</section>

<section class="band sec" aria-labelledby="h-practice">
<div class="wrap split">
<h2 id="h-practice">What this means in practice</h2>
<div>
<ul class="list">
<li>Real UK makers with high UK content count for more than distributors and importers.</li>
<li>New capability, such as technology transfer, research and skills, counts for more than more of the same.</li>
<li>New work for established UK companies on what they already make still counts as UK value, even where it attracts no multiplier.</li>
<li>Plan the evidence from day one: the starting position, the UK content, new jobs and who fills them, approvals and exports.</li>
</ul>
<div class="callout"><p><strong>A plain-English reading, not the Offset Authority's guidance.</strong> The Offset Authority will publish its own valuation guidance. The <a href="{GOV['policy']}">policy</a> and the <a href="{GOV['greenbook']}">Green Book</a> on GOV.UK are the authority.</p>{OGL_LINE}</div>
</div>
</div>
</section>
"""

# ------------------------------------- Defence Finance and Investment Strategy in brief
# Approved by Stephen on 1 Dec 2026. Sources: the strategy (GOV['dfis']) and the MOD press release (GOV['summit']).
DFIS_POINTS = [
    ("Defence Investment Unit", "A new &ldquo;front door&rdquo; in the Ministry of Defence for investors, working with the Office for Investment. It has been set up and is starting work now."),
    ("Defence Investment Roadmap", "A pipeline of investment opportunities in defence. The first edition is due in spring 2027."),
    ("Defence Finance Charter", "A voluntary pledge, launched at the summit, for banks and other financial firms to judge each defence business on its own merits rather than excluding the whole sector."),
    ("MoD Compliance Passport", "An MoD-checked record a company can show its bank. It covers the company's defence customers, contracts, and export-control and sanctions compliance, without revealing sensitive details. Due in spring 2027."),
    ("Trusted Capital Framework", "Clearer rules on who may own or invest in defence businesses and where their money comes from. Guidance is due by summer 2027."),
    ("Public finance", "A joint Treasury and MoD taskforce to drive delivery; more money for the British Business Bank, including a new £450 million venture debt product; and support for regional defence clusters."),
]

DFIS_ITEMS = [
    "JPMorganChase: about £7.6 billion of UK transactions financed or facilitated, nearly half the total",
    "National Wealth Fund and British Business Bank: up to £5 billion over four years",
    "Citi: a £1.8 billion defence financing package for Ukraine, supporting exports of UK-made equipment",
    "Bridgepoint: a partnership with the MoD worth at least £500 million",
    "QinetiQ: a £250 million facility backed by UK Export Finance",
]

DFIS_QUESTIONS = [
    "Could overseas suppliers use the Defence Investment Unit and the Roadmap to find UK investments that help meet their Offset commitments?",
    "Would the Offset Authority give credit for those investments, given that Offset activity must be additional and linked to the Offset requirement?",
    "How will the Trusted Capital Framework apply to investment by overseas defence companies?",
]

DFIS = f"""
<section class="pagehead band" aria-labelledby="t">
<div class="wrap">
<p class="crumbs"><a href="index.html">Home</a> / <a href="papers.html">Policy papers</a></p>
<h1 id="t">The Defence Finance and Investment Strategy in brief</h1>
<p>On 1 December 2026, at the first Defence Investment Summit in London, the Ministry of Defence published the Defence Finance and Investment Strategy. It sets out how the Government wants private money to flow into UK defence alongside public spending, and aims to turn the £298 billion Defence Investment Plan into &ldquo;a clearer investment offer for the market&rdquo;. It was shaped by the Defence Investors' Advisory Group and more than 150 people from finance, industry and government.</p>
<div class="btns"><a class="btn p" href="{GOV['dfis']}">Read the strategy on GOV.UK</a><a class="btn s" href="uk-offset-policy.html">The UK Offset Policy in brief</a></div>
</div>
</section>

<section class="band sec" aria-labelledby="h-why">
<div class="wrap split">
<h2 id="h-why">Why it matters</h2>
<div>
<p>For years, many defence businesses, especially smaller ones, have said they struggled to open bank accounts, borrow or raise investment simply because they work in defence. In its 2025 Defence Industrial Strategy, the Government called for &ldquo;moving away from a world in which defence is seen as unethical&rdquo;.</p>
<p>The new strategy openly acknowledges concerns about &ldquo;debanking&rdquo; and sets out practical steps to tackle them. The Ministry of Defence calls it the start of the most significant collaboration between UK Defence and private finance since the Second World War.</p>
</div>
</div>
</section>

<section class="band sec" aria-labelledby="h-does">
<div class="wrap split">
<div><h2 id="h-does">What the strategy does</h2><p class="intro">The main measures, with the dates the strategy gives.</p></div>
<dl class="ruled short">
{"".join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in DFIS_POINTS)}
</dl>
</div>
</section>

<section class="band sec" aria-labelledby="h-16bn">
<div class="wrap split">
<h2 id="h-16bn">The £16 billion headline</h2>
<div>
<p>The Ministry of Defence says £16 billion of private capital has been mobilised for UK defence and resilience over the past year, including loans and guarantees, with nearly £1 billion committed in the summit week. The largest items it names are:</p>
<ul class="list">
{"".join(f'<li>{i}</li>' for i in DFIS_ITEMS)}
</ul>
</div>
</div>
</section>

<section class="band sec" aria-labelledby="h-offset">
<div class="wrap split">
<h2 id="h-offset">What it means for Offset</h2>
<div>
<p>The strategy does not mention Offset. But it welcomes &ldquo;trusted&rdquo; international investors, and its Roadmap arrives in spring 2027, around the time the UK Offset Policy starts to apply to selected purchases. That raises questions UK-NOC members may want to discuss:</p>
<ul class="list">
{"".join(f'<li>{q}</li>' for q in DFIS_QUESTIONS)}
</ul>
<div class="callout"><p><strong>A plain-English summary, not legal or investment advice.</strong> The <a href="{GOV['dfis']}">strategy</a> and the Ministry of Defence's <a href="{GOV['summit']}">press release</a> on GOV.UK are the authority.</p>{OGL_LINE}</div>
</div>
</div>
</section>

<section class="band tint" aria-labelledby="h-talk">
<div class="wrap split">
<h2 id="h-talk">Talk it through</h2>
<div><p>Discuss what it means for Offset with others working on it at UK-NOC meetings.</p><div class="btns"><a class="btn d" href="index.html#register">Register your interest</a></div></div>
</div>
</section>
"""

# ------------------------------------- Early Market Engagement Playbook in brief
# Drafted 8 Dec 2026 for Stephen's approval. Sources: the playbook (GOV['eme']) and the MOD news story (GOV['eme_news']).
# The same wording appears on the Capital Services site (early-market-engagement.html in its tools/build.py).
EME_HOW = [
    ("It starts with a problem", "A capability gap or idea is raised as a Problem Statement, usually by Military Strategic Headquarters. The playbook calls the refining of that statement &ldquo;the earliest and most impactful point for industry insight&rdquo;."),
    ("Options", "Once National Armaments accepts the problem and gives it priority, an Options Development Team looks at possible approaches and talks to industry in a targeted way, coordinated by CA EME."),
    ("It stops at procurement", "When a requirement or route to market starts to emerge, early engagement ends and Preliminary Market Engagement, which the Procurement Act 2023 regulates, takes over."),
    ("Other routes", "Industry days run by the Front Line Commands and Military Strategic Headquarters also count as early engagement. Smaller or urgent needs that follow the shorter change-request route are less likely to involve it."),
    ("Planned next", "An Industry Guide, a guide for Ministry of Defence staff, and a published forecast of industry engagement events. The full service is to be rolled out across 2026, 2027 and beyond."),
]

EME_RULES = [
    ("No advantage", "Taking part gives no advantage in any later competition. It does not commit the Ministry of Defence to buy, or a company to supply."),
    ("Fair access", "Everyone gets the same information. Where places are limited, participants are chosen against clear criteria, and summaries without sensitive content are shared beyond the room, so anything you say that is not sensitive may reach the rest of industry."),
    ("Security", "Meetings are held at the lowest classification that still allows a useful conversation. Some run up to SECRET and may need security clearances or a cleared environment."),
    ("Intellectual property", "Whether to share it is always the owner's decision. CA EME may use legal tools that set confidentiality, IP and data-handling terms in advance."),
    ("What Defence asks", "Explore the problem rather than pitch a product, give your expertise without expecting an immediate return, and say plainly what will not work. The playbook values firms that show an approach is unaffordable or undeliverable as much as those that bring a solution."),
]

EME_MAILBOX = "DefComrcl-Early-Market-Engmt@mod.gov.uk"
EME_ROUTES = [
    "The Defence Industrial Joint Council and its Communications Forum",
    "The Defence Office for Small Business Growth, for SMEs",
    "Trade associations, which help find and nominate participants",
    f'The Coordinating Authority itself, by email to <a href="mailto:{EME_MAILBOX}">{EME_MAILBOX}</a>',
]

EME_QUESTIONS = [
    "Will overseas suppliers take part in early engagement, and on what terms? The playbook does not say.",
    "Could early sight of a Problem Statement help overseas suppliers and UK companies form partnerships sooner, well before any competition?",
    "How will the weight early engagement gives to UK intellectual property and supply-chain resilience sit alongside the value the Offset Authority gives to Offset projects?",
]

EME = f"""
<section class="pagehead band" aria-labelledby="t">
<div class="wrap">
<p class="crumbs"><a href="index.html">Home</a> / <a href="papers.html">Policy papers</a></p>
<h1 id="t">The Early Market Engagement Playbook in brief</h1>
<p>On 8 December 2026 the Ministry of Defence published the Defence Early Market Engagement Playbook. It explains how Defence will talk to industry about a military problem before it sets a requirement or launches a competition, so that companies of every size, including SMEs and firms new to defence, can help shape Defence's early decisions on capability. It was written with industry, through the Defence Industrial Joint Council and ADS, the trade association.</p>
<div class="btns"><a class="btn p" href="{GOV['eme']}">Read the playbook on GOV.UK</a><a class="btn s" href="uk-offset-policy.html">The UK Offset Policy in brief</a></div>
</div>
</section>

<section class="band sec" aria-labelledby="h-why">
<div class="wrap split">
<h2 id="h-why">Why it matters</h2>
<div>
<p>Early engagement is not new, but the playbook admits Defence has not applied it consistently. It now makes early engagement a planned step in how the Ministry of Defence develops capability, with one set of rules for everyone: the same information and the same opportunity. Its motto is &ldquo;Engage Early. Prepare Better. Deliver Faster.&rdquo;</p>
<p>It also delivers a promise made in the 2025 Defence Industrial Strategy: a Coordinating Authority for Early Market Engagement (CA EME), now set up in National Armaments, to coordinate engagement, set best practice and give industry earlier sight of what Defence needs. The playbook says Defence must reach all of industry, including SMEs and new entrants, and lower the barriers that stop them engaging early.</p>
</div>
</div>
</section>

<section class="band sec" aria-labelledby="h-how">
<div class="wrap split">
<div><h2 id="h-how">How it works</h2><p class="intro">Where early engagement sits in the Ministry of Defence's process for developing capability.</p></div>
<dl class="ruled short">
{"".join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in EME_HOW)}
</dl>
</div>
</section>

<section class="band sec" aria-labelledby="h-rules">
<div class="wrap split">
<h2 id="h-rules">The ground rules</h2>
<dl class="ruled short">
{"".join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in EME_RULES)}
</dl>
</div>
</section>

<section class="band sec" aria-labelledby="h-join">
<div class="wrap split">
<h2 id="h-join">How to take part</h2>
<div>
<p>The playbook names four routes in today:</p>
<ul class="list">
{"".join(f'<li>{r}</li>' for r in EME_ROUTES)}
</ul>
<p>It accepts that no invitation list is ever complete. If you think your company should have been in the room, it asks you to say so.</p>
</div>
</div>
</section>

<section class="band sec" aria-labelledby="h-offset">
<div class="wrap split">
<h2 id="h-offset">What it means for Offset</h2>
<div>
<p>The playbook does not mention Offset. But it says Defence Reform brings &ldquo;Innovation and International&rdquo; into early engagement, so capability decisions weigh export potential, the use of UK intellectual property and supply-chain resilience, not only military effectiveness. And because early engagement comes before any requirement, it is where many future large purchases first take shape, including some the UK Offset Policy will apply to. That raises questions UK-NOC members may want to discuss:</p>
<ul class="list">
{"".join(f'<li>{q}</li>' for q in EME_QUESTIONS)}
</ul>
<div class="callout"><p><strong>A plain-English summary, not legal advice.</strong> The <a href="{GOV['eme']}">playbook</a> and the Ministry of Defence's <a href="{GOV['eme_news']}">news story</a> on GOV.UK are the authority.</p>{OGL_LINE}</div>
</div>
</div>
</section>

<section class="band tint" aria-labelledby="h-talk">
<div class="wrap split">
<h2 id="h-talk">Talk it through</h2>
<div><p>Discuss what early engagement means for Offset with others working on it at UK-NOC meetings.</p><div class="btns"><a class="btn d" href="index.html#register">Register your interest</a></div></div>
</div>
</section>
"""

# --------------------------------------- How much UK defence money goes abroad
# Drafted 10 Dec 2026 for Stephen's approval, from three MOD statistics releases. The same facts appear on the
# Capital Services site (uk-defence-spending.html in its tools/build.py), which ends with its own contact band.
SPEND_HEADLINE = [
    ("UK defence spending in 2026", "$110.3 billion, or 2.56% of GDP, up from 2.32% in 2025. That makes the UK NATO's third-largest defence spender, after the United States and Germany. NATO estimate, in US dollars at 2026 prices."),
    ("Where it is heading", "At the 2025 Hague Summit, NATO allies agreed to spend at least 3.5% of GDP on defence by 2035."),
    ("Equipment", "37% of UK defence spending went on equipment in 2026, up from 24% in 2020."),
    ("Spending with industry", "The Ministry of Defence spent £40.4 billion with industry and commerce in 2025/26."),
    ("Spent outside the UK", "15% of that, or roughly £6 billion by our calculation from the Ministry of Defence's figures. The other 85% was spent with industry in the UK."),
]
SPEND_ABROAD = [
    ("US Foreign Military Sales", "£744 million, £121 million more than the year before. The largest items were Chinook (£238 million) and Apache (£106 million)."),
    ("Payments to foreign governments", "£1.5 billion. The Ministry of Defence's contracts statistics also show £919 million paid to the US Government and £358 million to the US Treasury, mainly for F-35 and Trident under international collaborative agreements."),
    ("Equipment from overseas industry", "£1.7 billion, 43% of the Ministry of Defence's spending with overseas industry."),
]
SPEND_CONC = [
    ("Ten largest suppliers", "40% of the Ministry of Defence's £43.4 billion procurement spending."),
    ("Without competition", "47% of payments, and 51% of new contracts by number."),
]
SPEND_QUESTIONS = [
    "How much of the roughly £6 billion spent outside the UK each year falls within the UK Offset Policy, which applies to overseas defence contracts worth £50 million or more?",
    "When will the policy apply to suppliers registered in the UK but with a significant part of their contract value, production or value creation overseas, as section 2.1.1 allows?",
    "As spending rises towards 3.5% of GDP, how much more will the UK buy from abroad?",
    "How will the practical definition of a British business, which the Ministry of Defence is developing with industry, treat the UK arms of overseas groups?",
]
SPEND_SOURCES = [
    (GOV["ide"], "International defence expenditure: 2026", "Ministry of Defence, 10 December 2026 (NATO estimates; not official statistics)"),
    (GOV["regional"], "MOD regional expenditure with industry 2025/26", "Ministry of Defence, 24 September 2026"),
    (GOV["tic"], "MOD trade, industry and contracts: 2026", "Ministry of Defence, 1 October 2026"),
    (GOV["policy"], "UK Offset Policy", "Ministry of Defence (sections 2.1.1, 2.1.3 and 2.1.5, on UK-registered suppliers, the threshold, and treaties and collaborative programmes)"),
    (GOV["offset_news"], "Defence contracts to prioritise British jobs and skills", "the UK Offset Policy announcement"),
    (GOV["british_business"], "UK working on definition of a British business with industry", "UK Defence Journal, on a parliamentary answer"),
]

SPEND = f"""
<section class="pagehead band" aria-labelledby="t">
<div class="wrap">
<p class="crumbs"><a href="index.html">Home</a> / <a href="papers.html">Policy papers</a></p>
<h1 id="t">How much UK defence money goes abroad</h1>
<p>Three Ministry of Defence statistics releases, published between September and December 2026, show how much the UK spends on defence, how much of it is spent with industry, and how much is spent outside the UK.</p>
<div class="btns"><a class="btn p" href="#h-src">Sources</a><a class="btn s" href="uk-offset-policy.html">The UK Offset Policy in brief</a></div>
</div>
</section>

<section class="band sec" aria-labelledby="h-num">
<div class="wrap split">
<h2 id="h-num">The headline numbers</h2>
<dl class="ruled short">
{"".join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in SPEND_HEADLINE)}
</dl>
</div>
</section>

<section class="band sec" aria-labelledby="h-abroad">
<div class="wrap split">
<div><h2 id="h-abroad">Where the overseas money goes</h2><p class="intro">Ministry of Defence figures for 2025/26.</p></div>
<dl class="ruled short">
{"".join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in SPEND_ABROAD)}
</dl>
</div>
</section>

<section class="band sec" aria-labelledby="h-count">
<div class="wrap split">
<h2 id="h-count">How it is counted</h2>
<div>
<p>The Ministry of Defence records its spending with industry by where the work is done, not by who owns the company. Work carried out in the UK by the British arms of overseas groups therefore counts as UK spending.</p>
<p>Not all of the money spent abroad can carry an Offset obligation. The <a href="{GOV['policy']}">UK Offset Policy</a> normally applies to overseas contracts of £50 million or more. Collaborative programmes whose workshare is governed by a treaty or other government-to-government arrangement, such as F-35 and AUKUS, are outside it.</p>
<p>The NATO figures are estimates in US dollars at 2026 prices and are not official statistics. The Ministry of Defence's figures are rounded, so totals may not add up exactly.</p>
</div>
</div>
</section>

<section class="band sec" aria-labelledby="h-conc">
<div class="wrap split">
<div><h2 id="h-conc">Where the money is concentrated</h2><p class="intro">Ministry of Defence figures for 2025/26.</p></div>
<dl class="ruled short">
{"".join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in SPEND_CONC)}
</dl>
</div>
</section>

<section class="band sec" aria-labelledby="h-offset">
<div class="wrap split">
<h2 id="h-offset">What it means for Offset</h2>
<div>
<p>Part of the money spent abroad is what Offset is aimed at, and the budget is rising. That raises questions UK-NOC members may want to discuss:</p>
<ul class="list">
{"".join(f'<li>{q}</li>' for q in SPEND_QUESTIONS)}
</ul>
</div>
</div>
</section>

<section class="band sec" aria-labelledby="h-src">
<div class="wrap split">
<h2 id="h-src">Sources</h2>
<div>
<ul class="list">
{"".join(f'<li><a href="{u}">{t}</a>, {d}</li>' for u, t, d in SPEND_SOURCES)}
</ul>
<div class="callout"><p><strong>A plain-English summary, not legal or investment advice.</strong> The publications on GOV.UK are the authority.</p>{OGL_LINE}</div>
</div>
</div>
</section>

<section class="band tint" aria-labelledby="h-talk2">
<div class="wrap split">
<h2 id="h-talk2">Talk it through</h2>
<div><p>Discuss what these numbers mean for Offset with others working on it at UK-NOC meetings.</p><div class="btns"><a class="btn d" href="index.html#register">Register your interest</a></div></div>
</div>
</section>
"""

# --------------------------------------------------------------- papers page
# ---------------------------------------------------- Summaries of the remaining policy papers
# Drafted 10 Dec 2026 for Stephen's approval. Plain-English summaries of eight documents on GOV.UK, each checked
# against the document's own text (the two- and four-page summaries where the MOD published them). The same wording
# appears on the other site: build_noc.py (UK National Offset Council) and build.py (Capital Services).
# Placeholders: {offset} becomes "Offset" on UK-NOC and "offset" on Capital; {ask} introduces the questions.
SUMMARIES = [
    dict(key="sdr", slug="strategic-defence-review.html", related=[('defence-industrial-strategy.html', 'The Defence Industrial Strategy 2025 in brief'), ('defence-investment-plan.html', 'The Defence Investment Plan in brief')], h1="The Strategic Defence Review 2025 in brief",
         crumb="Strategic Defence Review 2025", read="Read the review on GOV.UK", doc="review",
         desc="A plain-English summary of the Strategic Defence Review 2025, published on 2 June 2025: the five big shifts, the key commitments, and what it may mean for offset.",
         lede="On 2 June 2025 the Government published the Strategic Defence Review 2025, Making Britain Safer: secure at home, strong abroad. It is a root-and-branch review of UK Defence, led by Lord Robertson of Port Ellen, General Sir Richard Barrons and Dr Fiona Hill. The Government accepted all 62 of its recommendations.",
         why=["The review says the threats the UK faces are more serious and less predictable than at any time since the end of the Cold War. Its answer is a move to warfighting readiness, to deter threats and strengthen security in the Euro-Atlantic.",
              "It sets the direction for the papers that followed. In February 2025 the Prime Minister announced defence spending rising to 2.5% of GDP by 2027, and to 3% in the next Parliament when fiscal and economic conditions allow. The Defence Investment Plan of June 2026 sets out how the money will deliver the review's vision."],
         points_title="The five big shifts", points_sub="How the review describes the change it wants.",
         points=[("Warfighting readiness", "A more lethal &lsquo;integrated force&rsquo;, equipped for the future, and stronger defence of the UK at home."),
                 ("Engine for growth", "Jobs and prosperity through a new partnership with industry, radical reform of procurement and backing for UK businesses."),
                 ("NATO first", "Stepping up on European security by leading in NATO, with stronger nuclear forces, new technology and updated conventional capabilities."),
                 ("Lessons from Ukraine", "Using drones, data and digital warfare to make the Armed Forces stronger and safer."),
                 ("Whole of society", "Wider involvement in national resilience, and a renewed contract with those who serve.")],
         more_title="Key commitments", more_intro="The review's headline announcements include:",
         more=["Munitions: £6 billion this Parliament, including £1.5 billion for an &lsquo;always on&rsquo; pipeline and at least six new munitions and energetics factories in the UK, creating more than 1,000 jobs",
               "Submarines: up to 12 conventionally armed, nuclear-powered attack submarines through the AUKUS programme",
               "The sovereign warhead programme: £15 billion this Parliament, supporting more than 9,000 jobs",
               "Up to 7,000 new long-range weapons, supporting around 800 jobs in the UK",
               "Up to £1 billion of new funding for homeland air and missile defence, and up to £1 billion for a Digital Targeting Web in 2027",
               "£400 million for UK Defence Innovation to invest in UK-based companies, and a new Defence Exports Office",
               "At least £7 billion this Parliament for military accommodation, including more than £1.5 billion of new investment in family housing",
               "An aim to increase full-time troops to at least 76,000 in the next Parliament"],
         offset_intro="The review calls Defence an engine for growth. The Defence Industrial Strategy that followed committed to an {offset} policy, and the UK Offset Policy was published on 30 October 2026. {ask}",
         questions=["Which of the review's large purchases, such as long-range weapons and air defence, will come from overseas suppliers and so may carry {offset} obligations?",
                    "Programmes whose workshare is set by a treaty, such as AUKUS, are outside {offset}. How much of the review's spending does that leave in scope?",
                    "How can UK companies, especially SMEs, win work in munitions, drones and the Digital Targeting Web?"]),

    dict(key="dis", slug="defence-industrial-strategy.html", related=[('defence-investment-plan.html', 'The Defence Investment Plan in brief'), ('early-market-engagement.html', 'The Early Market Engagement Playbook')], h1="The Defence Industrial Strategy 2025 in brief",
         crumb="Defence Industrial Strategy 2025", read="Read the strategy on GOV.UK", doc="strategy",
         desc="A plain-English summary of the Defence Industrial Strategy 2025, published on 8 September 2025: what it does for places, skills, innovation, exports and procurement, and what it may mean for offset.",
         lede="On 8 September 2025 the Ministry of Defence published the Defence Industrial Strategy 2025: Making Defence an Engine for Growth, the defence sector plan of the UK's Modern Industrial Strategy. Its vision is that people across the UK feel the benefit of rising defence spending, and that the UK has a more competitive, integrated, innovative and resilient defence sector.",
         why=["The strategy turns the Strategic Defence Review's &lsquo;engine for growth&rsquo; into actions. The Defence Secretary summed it up as reforming procurement, innovating at wartime pace and growing the industrial base.",
              "It is also where the Government first committed to an {offset} policy: when the UK buys from overseas suppliers, the British economy should be strengthened in return through new jobs and new technologies."],
         points_title="What the strategy does", points_sub="The main measures, as the strategy sets them out.",
         points=[("Places and skills", "£250 million of Defence Growth Deals, starting in Plymouth, South Yorkshire, Scotland, Wales and Northern Ireland; a £182 million skills package, including five Defence Technical Excellence Colleges; and about 24,000 apprentices a year supported by the MOD."),
                 ("Backing UK-based businesses", "£28.8 billion of MOD spending with UK industry in 2023/24, about £420 per person; a target to increase MOD spending with SMEs by £2.5 billion by May 2028; and a UK {offset} regime, subject to consultation."),
                 ("Innovation", "£400 million for UK Defence Innovation, a new organisation in the MOD; easier access to test and evaluation; and Dstl spending £413 million in a year with UK-based companies on 1,128 technology solutions."),
                 ("A resilient industrial base", "£1.5 billion for UK munitions production, with &lsquo;always on&rsquo; production and six new energetics factories; a Defence Supply Chain Capability Programme; and stress testing and wargaming with industry."),
                 ("Exports and partners", "A new Office of Defence Exports; UK Export Finance's overall capacity up £20 billion to £80 billion, and its direct lending up £3 billion to £13 billion; and new international partnerships."),
                 ("Fixing procurement", "The Defence Investment Plan as a ten-year signal of intent, a five-year Acquisition Pipeline of planned procurements, and modernised procurement: market segmentation, digital acquisition and faster decisions.")],
         offset_intro="The strategy says {offset} can open global supply chains to UK firms, boost the industrial base and create jobs, and points to Australia, Norway and the Republic of Korea. The UK Offset Policy was published on 30 October 2026. {ask}",
         questions=["How will {offset} work alongside the SME target and the Defence Growth Deals, so that {offset} activity reaches smaller firms and the regions?",
                    "Will the Acquisition Pipeline show early which purchases are likely to carry {offset} obligations?",
                    "The strategy highlights how Australia balances building sovereign capability with keeping strategic partnerships. How should the UK strike that balance?"]),

    dict(key="dip", slug="defence-investment-plan.html", related=[('strategic-defence-review.html', 'The Strategic Defence Review 2025 in brief'), ('defence-finance-strategy.html', 'The Defence Finance and Investment Strategy in brief')], h1="The Defence Investment Plan in brief",
         crumb="Defence Investment Plan", read="Read the plan on GOV.UK", doc="plan",
         desc="A plain-English summary of the Defence Investment Plan, published on 30 June 2026 and backed by £298 billion over four years: where the money goes, and what it may mean for offset.",
         lede="On 30 June 2026 the Ministry of Defence published the Defence Investment Plan: Equipping our forces, defending our future. Backed by £298 billion over the next four years, it summarises the major investment choices the Government has made to deliver the 2025 Strategic Defence Review. It is not the whole defence budget, but it shows Parliament, the public and industry how the extra money is being spent.",
         why=["For industry, it is a guide to what Defence plans to buy. The plan is built around three areas: transforming the Armed Forces, backing British jobs and businesses, and stepping up UK leadership in European security.",
              "It expects the spending to create nearly 60,000 new jobs compared with 2023/24. It also repeats the commitment to an {offset} regime, so that when the UK buys from abroad, British jobs and benefits are created."],
         points_title="Where the money goes", points_sub="Selected commitments, over the next four years unless stated.",
         points=[("Autonomy", "Over £5 billion on autonomous systems, and a new Defence Uncrewed Systems Centre in Swindon."),
                 ("Land", "Over £20 billion to multiply the Army's lethality ten times, including long-range missiles, armoured vehicles and autonomous systems."),
                 ("Air", "Over £1.1 billion to upgrade Typhoon and keep it flying into the 2040s, more F-35s, £300 million for Collaborative Combat Aircraft, and £8.6 billion for GCAP."),
                 ("Sea", "£1.3 billion for autonomous surface and sub-surface vessels and a future Common Combat Vessel, and £7.2 billion on a combined force of 13 Type 26 frigates with Norway, five Type 31 frigates and Fleet Solid Support ships."),
                 ("Nuclear", "Over £20 billion more for the Defence Nuclear Enterprise than in the previous four years."),
                 ("Munitions", "£11.1 billion on munitions and weapons, with at least six new energetics factories by 2030."),
                 ("Joining up and protecting", "£1.8 billion for the Digital Targeting Web, £2.5 billion for cyber and electromagnetic capability, £790 million for integrated air and missile defence, and £330 million to protect critical underwater infrastructure."),
                 ("Innovation and people", "£1.6 billion for UK Defence Innovation, three above-inflation pay rises, and £9 billion over ten years for military housing.")],
         offset_intro="The Government has committed to spend 3% of GDP on defence in the next Parliament and, with NATO allies, 3.5% by 2035. {ask}",
         questions=["Which of these purchases will come from overseas suppliers and pass the £50 million threshold at which {offset} normally applies?",
                    "The plan includes collaborative programmes such as GCAP and F-35, whose workshare is set by treaties and government-to-government arrangements, so they are outside {offset}. How much of the plan's spending does that leave in scope?",
                    "Autonomy, munitions and air defence take much of the new money. How can UK suppliers position early for that work?"]),

    dict(key="footprint", slug="uk-defence-footprint.html", related=[('defence-investment-plan.html', 'The Defence Investment Plan in brief'), ('uk-defence-spending.html', 'How much UK defence money goes abroad')], h1="UK Defence Footprint 2026 in brief",
         crumb="UK Defence Footprint 2026", read="Read the report on GOV.UK", doc="report",
         desc="A plain-English summary of UK Defence Footprint 2026, published on 27 October 2026: MOD spending with UK industry, jobs, skills and investment across the UK, and what it may mean for offset.",
         lede="On 27 October 2026 the Ministry of Defence published UK Defence Footprint 2026: Rearm the country, reindustrialise our communities. It shows, nation by nation and region by region, where defence money is spent, the jobs it supports and the companies involved.",
         why=["The report says economic growth is one of the MOD's three top priorities, alongside deterrence and opportunity. It is the Government's own account of how defence spending reaches each part of the UK, and a map of where defence suppliers already work.",
              "It names the strengths of each area, from shipbuilding and marine engineering in Scotland to armoured vehicles and optics in Wales, missile systems in Northern Ireland, submarines in the North West, engines in the East Midlands and helicopters in the South West."],
         points_title="The headline numbers", points_sub="UK figures from the report.",
         points=[("Spending with UK industry", "£34.1 billion in 2025/26, up 3% on the year before: about £490 for each person in the UK."),
                 ("Small and medium-sized firms", "£1.3 billion spent directly with SMEs, and more than 2,000 new contracts, over 500 of them directly with SMEs."),
                 ("Jobs", "274,000 jobs in UK industry supported by MOD spending in 2024/25, up 10%, and more than 24,000 MOD apprenticeships."),
                 ("People", "132,280 UK Regular Forces and 52,940 MOD civil servants in the UK, as at 1 April 2026.")],
         more_title="What it highlights", more_intro="Alongside the regional pages, the report sets out:",
         more=["Five Defence Growth Deals, now live, backed by £250 million over five years: Plymouth, South Yorkshire, Scotland, Wales and Northern Ireland",
               "More than £20 billion more for the Defence Nuclear Enterprise from 2026/27 to 2029/30 than in the previous four years, with its workforce of over 47,000 expected to grow to about 65,000 by 2030",
               "A £182 million skills package, with Defence Technical Excellence Colleges in Plymouth, Yeovil, Lincoln, Blackpool and Rotherham, one in Wales and up to two in Scotland",
               "Defence opportunities for 40,000 young people a year by 2030, rising to 50,000 by 2035",
               "UK Defence Innovation, with a ring-fenced £400 million a year, £1.6 billion by 2030",
               "2025 expected to have been the best year for British defence exports since records began, including a £10 billion deal with Norway"],
         offset_intro="The report counts UK benefit in spending, jobs and places. {ask}",
         questions=["Could the regional pages help overseas suppliers find UK partners for {offset} work across the whole country?",
                    "Will {offset} activity be reported alongside the MOD's own figures for UK spending and jobs?",
                    "Could the Defence Growth Deals become focal points for {offset} investment?"]),

    dict(key="lis", slug="land-industrial-strategy.html", related=[('strategic-defence-review.html', 'The Strategic Defence Review 2025 in brief'), ('defence-investment-plan.html', 'The Defence Investment Plan in brief')], h1="The Land Industrial Strategy in brief",
         crumb="Land Industrial Strategy", read="Read the strategy on GOV.UK", doc="strategy",
         desc="A plain-English summary of the Land Industrial Strategy, published in May 2022: how the Army, the MOD and industry will work together on land capability, and what it may mean for offset.",
         lede="In May 2022 the Ministry of Defence published the Land Industrial Strategy. It sets out how the Army, the wider Ministry of Defence and industry will work together to get the most from investment in Army modernisation, in a way that also creates opportunity for UK industry and the economy. It was published before the 2025 Strategic Defence Review and Defence Industrial Strategy, which now set the overall direction.",
         why=["The strategy explains why the UK land industry contracted and consolidated over many years: unstable priorities, a &lsquo;feast and famine&rsquo; cycle of investment, and a lack of transparency.",
              "It focuses on specialised military equipment and services where the Army is the main customer and there are few suppliers. Capabilities shared with the other Services, such as complex weapons, are covered by other strategies."],
         points_title="What the strategy does", points_sub="Its ways of working and early actions.",
         points=[("A wider view of value", "Buying decisions that count operational independence and social value, through a Land Industrial Strategy Objectives Framework, with an ambition for future land procurements to contribute at least 20% to social value outcomes."),
                 ("Steadier investment", "Longer-term investment and partnering, and better portfolio management, to end the boom-and-bust cycle and give industry the confidence to invest in technology and skills."),
                 ("Design skills and IP", "Strategic partnerships that secure the design and systems engineering skills the Army needs for frequent upgrades, and co-investment with industry in new technology to secure critical UK skills and intellectual property."),
                 ("Innovation", "More investment in research and experimentation, a new Experimentation and Trials Group to give industry access to users, and a technology pipeline into fielded equipment."),
                 ("Transparency", "An overview of future land investment, to be developed into a longer-term plan shared with industry through a Land Enterprise Working Group."),
                 ("International", "Early consideration of collaboration with allies on major projects, including UK workshare options, and a Land Capability Campaigns Office to win a bigger share of land exports.")],
         offset_intro="The strategy already asks what the UK gets from international collaboration, from workshare to intellectual property. {ask}",
         questions=["How will that sit alongside {offset} when land equipment is bought from overseas suppliers?",
                    "Could {offset} help rebuild the UK land supply chain that the strategy says has contracted?",
                    "How will social value commitments and {offset} credit fit together on the same contract?"]),

    dict(key="nsbs", slug="national-shipbuilding-strategy.html", related=[('strategic-defence-review.html', 'The Strategic Defence Review 2025 in brief'), ('defence-investment-plan.html', 'The Defence Investment Plan in brief')], h1="The National Shipbuilding Strategy refresh in brief",
         crumb="National Shipbuilding Strategy refresh", read="Read the strategy on GOV.UK", doc="strategy",
         desc="A plain-English summary of the refreshed National Shipbuilding Strategy, published in March 2022: the 30-year pipeline, finance, green technology, exports and skills, and what it may mean for offset.",
         lede="In March 2022 the Government published a refresh of the 2017 National Shipbuilding Strategy. It widens the strategy from naval ships to the whole UK shipbuilding enterprise: design, build, integration, testing, repair, refit and support of warships, commercial vessels, workboats and their systems. Submarines are not included. It was published before the 2025 Strategic Defence Review and Defence Industrial Strategy, which now set the overall direction.",
         why=["The Government says shipbuilding supports 42,600 jobs across the country and adds £2.8 billion to the UK economy. The refresh promised over £4 billion of government investment in shipyards and suppliers and, for the first time, a 30-year pipeline of more than 150 new naval and civil vessels for the UK Government and the devolved administrations.",
              "It points to the Type 31 contracts and to exports of the Type 26 design to Canada and Australia as early successes. Since then, the 2026 Defence Investment Plan has committed £7.2 billion to Type 26 frigates with Norway, Type 31 frigates and Fleet Solid Support ships."],
         points_title="What the strategy does", points_sub="Its main measures.",
         points=[("Organisation", "A National Shipbuilding Office to give a joined-up approach across government."),
                 ("Demand signal", "The 30-year cross-government shipbuilding pipeline, and the policy objectives behind government ship procurement."),
                 ("Finance", "A model for a Home Shipbuilding Credit Guarantee Scheme to level the playing field for orders placed in UK yards, alongside support from UK Export Finance."),
                 ("Green technology", "£206 million to set up the UK Shipping Office for Reducing Emissions, to commercialise green shipping technology."),
                 ("Exports", "A Maritime Capability Campaign Office in what was then the Department for International Trade, as the exports arm of the National Shipbuilding Office."),
                 ("Skills", "A UK Shipbuilding Skills Taskforce reporting to the National Shipbuilding Office.")],
         offset_intro="The refresh stresses that much of shipbuilding's value lies beyond the hull, in systems and the supply chain. {ask}",
         questions=["Where overseas systems and sub-systems go into UK-built ships, could {offset} help bring that work to UK suppliers?",
                    "Could the 30-year pipeline help overseas suppliers plan {offset} activity in the maritime sector?"]),

    dict(key="cas", slug="combat-air-strategy.html", related=[('strategic-defence-review.html', 'The Strategic Defence Review 2025 in brief'), ('defence-investment-plan.html', 'The Defence Investment Plan in brief')], h1="The Combat Air Strategy in brief",
         crumb="Combat Air Strategy", read="Read the strategy on GOV.UK", doc="strategy",
         desc="A plain-English summary of the Combat Air Strategy, published in July 2018, which launched the programme to replace Typhoon, and what it may mean for offset.",
         lede="In July 2018 the Ministry of Defence published the Combat Air Strategy: An ambitious vision for the future. It set out how the UK would keep the ability to choose how it meets future combat air needs, and launched the programme to deliver a successor to Typhoon. It was published before the 2025 Strategic Defence Review and Defence Industrial Strategy, which now set the overall direction.",
         why=["The strategy described a sector with annual turnover of over £6 billion, directly supporting over 18,000 jobs and more than 2,000 companies across the UK. It argued that a strong national combat air sector gives the UK choice in how it provides capability, without relying on others.",
              "The programme it launched to replace Typhoon is now GCAP, under which Italy, Japan and the UK will develop a sixth-generation aircraft. The 2026 Defence Investment Plan commits £8.6 billion to it."],
         points_title="What the strategy does", points_sub="Its main commitments.",
         points=[("Today's fleet", "Typhoon and F-35 at the core for decades, with Typhoon continuously upgraded."),
                 ("Technology and IP", "Nearly £2 billion over ten years in the Future Combat Air System Technology Initiative, to invest in UK design engineering skills and generate UK intellectual property."),
                 ("Typhoon's successor", "A new acquisition programme, with a strategic outline business case by the end of 2018 and an initial acquisition decision by the end of 2020."),
                 ("National value", "A National Value Framework to balance military capability, international influence, and economic and prosperity benefits."),
                 ("Partners", "International partnering as fundamental, building on Tornado, Typhoon and F-35."),
                 ("Industry", "A more open, sustainable industrial base that invests in its own future and breaks the cycle of ever-longer, more expensive programmes.")],
         offset_intro="The strategy puts UK intellectual property and design skills at the heart of national value. {ask}",
         questions=["Could {offset} on future air purchases from overseas be judged in the same way, by the design skills and intellectual property it brings to the UK?",
                    "Collaborative programmes such as GCAP and F-35 are outside {offset}, because their workshare is set between governments. Which other air purchases from overseas suppliers might be in scope?"]),

    dict(key="dss", slug="defence-space-strategy.html", related=[('strategic-defence-review.html', 'The Strategic Defence Review 2025 in brief'), ('defence-investment-plan.html', 'The Defence Investment Plan in brief')], h1="The Defence Space Strategy in brief",
         crumb="Defence Space Strategy", read="Read the strategy on GOV.UK", doc="strategy",
         desc="A plain-English summary of the Defence Space Strategy, published in February 2022: UK Space Command, the £1.4 billion of new investment, and what it may mean for offset.",
         lede="In February 2022 the Ministry of Defence published the Defence Space Strategy: Operationalising the Space Domain. It supports the National Space Strategy of September 2021 and sets out how Defence will protect and defend UK interests in space, now an operational domain alongside land, sea, air and cyberspace. It was published before the 2025 Strategic Defence Review and Defence Industrial Strategy, which now set the overall direction.",
         why=["Daily life depends on space, from communications and banking to transport, weather forecasting and navigation, and so do military operations. The strategy treats space as contested: as well as natural hazards and debris, hostile actors seek advantage there.",
              "UK Space Command leads space operations, the generation of forces and capability programmes, under a single joint command. The 2026 Defence Investment Plan continues to invest in it, including in space control."],
         points_title="What the strategy does", points_sub="Its main measures; sums are over ten years.",
         points=[("New money", "A further £1.4 billion, on top of existing commitments."),
                 ("Secure communications", "More than £5 billion already committed to Skynet 6 satellite communications."),
                 ("Surveillance from space", "Over £970 million for a range of sensors in orbit, such as radar satellite constellations."),
                 ("Awareness and control", "Over £85 million for space domain awareness, and over £145 million to protect UK space capabilities against hostile acts."),
                 ("Command and people", "Over £135 million to develop UK Space Command and its workforce, and a National Space Operations Centre with the UK Space Agency."),
                 ("Own, collaborate or access", "A framework to decide which capabilities the UK must own on a sovereign basis, which it can share with allies, and which it can buy from the commercial market.")],
         offset_intro="The &lsquo;own, collaborate or access&rsquo; framework is a deliberate choice about what the UK must control itself. {ask}",
         questions=["Could {offset} help build UK capability in the areas the UK chooses to own?",
                    "Where Defence buys space services commercially from overseas providers, could those purchases pass the {offset} threshold?"]),
]


def _fill(text, offset_word, ask):
    return text.replace("{offset}", offset_word).replace("{ask}", ask)


def summary_noc(s):
    f = lambda x: _fill(x, "Offset", "That raises questions UK-NOC members may want to discuss:")
    url = GOV[s["key"]]
    why = "".join(f"<p>{f(p)}</p>" for p in s["why"])
    dl = "".join(f"<div><dt>{k}</dt><dd>{f(v)}</dd></div>" for k, v in s["points"])
    more = ""
    if s.get("more"):
        items = "".join(f"<li>{f(m)}</li>" for m in s["more"])
        more = f"""
<section class="band sec" aria-labelledby="h-more">
<div class="wrap split">
<h2 id="h-more">{s["more_title"]}</h2>
<div><p>{s["more_intro"]}</p><ul class="list">{items}</ul></div>
</div>
</section>
"""
    qs = "".join(f"<li>{f(q)}</li>" for q in s["questions"])
    nxt = " and ".join(f'<a href="{h}">{t}</a>' for h, t in s["related"])
    return f"""
<section class="pagehead band" aria-labelledby="t">
<div class="wrap">
<p class="crumbs"><a href="index.html">Home</a> / <a href="papers.html">Policy papers</a></p>
<h1 id="t">{s["h1"]}</h1>
<p>{s["lede"]}</p>
<div class="btns"><a class="btn p" href="{url}">{s["read"]}</a><a class="btn s" href="uk-offset-policy.html">The UK Offset Policy in brief</a></div>
</div>
</section>

<section class="band sec" aria-labelledby="h-why">
<div class="wrap split">
<h2 id="h-why">Why it matters</h2>
<div>{why}</div>
</div>
</section>

<section class="band sec" aria-labelledby="h-main">
<div class="wrap split">
<div><h2 id="h-main">{s["points_title"]}</h2><p class="intro">{s["points_sub"]}</p></div>
<dl class="ruled short">{dl}</dl>
</div>
</section>
{more}
<section class="band sec" aria-labelledby="h-offset">
<div class="wrap split">
<h2 id="h-offset">What it means for Offset</h2>
<div>
<p>{f(s["offset_intro"])}</p>
<ul class="list">{qs}</ul>
<p>Read next: {nxt}.</p>
<div class="callout"><p><strong>A plain-English summary, not legal or investment advice.</strong> The <a href="{url}">{s["doc"]}</a> on GOV.UK is the authority.</p>{OGL_LINE}</div>
</div>
</div>
</section>

<section class="band tint" aria-labelledby="h-talk">
<div class="wrap split">
<h2 id="h-talk">Talk it through</h2>
<div><p>Discuss what it means for Offset with others working on it at UK-NOC meetings.</p><div class="btns"><a class="btn d" href="index.html#register">Register your interest</a></div></div>
</div>
</section>
"""


PAPERS = [
    ("UK Offset", [
        ("The UK Offset Policy", "policy", "Ministry of Defence, 30 October 2026",
         "The policy itself: when Offset applies, the obligation, the Offset Authority and how credit is given.",
         ("The UK Offset Policy in brief", "uk-offset-policy.html")),
        ("The Green Book (2026)", "greenbook", "HM Treasury, February 2026",
         "Government guidance on appraisal. The Offset Authority's value framework will be consistent with its principles.",
         ("Offset and the Green Book", "offset-green-book.html")),
    ]),
    ("Defence and industry", [
        ("The Strategic Defence Review 2025: Making Britain Safer", "sdr", "Ministry of Defence, 2 June 2025",
         "The government's root-and-branch review of UK Defence.", ("The Strategic Defence Review 2025 in brief", "strategic-defence-review.html")),
        ("Defence Industrial Strategy 2025: Making Defence an Engine for Growth", "dis", "Ministry of Defence, 8 September 2025",
         "The defence sector plan of the UK's Modern Industrial Strategy.", ("The Defence Industrial Strategy 2025 in brief", "defence-industrial-strategy.html")),
        ("The Defence Investment Plan", "dip", "Ministry of Defence, 30 June 2026",
         "The major investment choices for UK Defence, backed by £298 billion over four years.", ("The Defence Investment Plan in brief", "defence-investment-plan.html")),
        ("The Defence Finance and Investment Strategy", "dfis", "Ministry of Defence, 1 December 2026",
         "How the Government will draw private finance and investment into UK defence, alongside public spending.",
         ("The Defence Finance and Investment Strategy in brief", "defence-finance-strategy.html")),
        ("International defence expenditure: 2026", "ide", "Ministry of Defence, 10 December 2026",
         "NATO countries' defence spending in 2026, including the UK's share of GDP, its ranking and its spending on equipment.",
         ("How much UK defence money goes abroad", "uk-defence-spending.html")),
        ("Defence Early Market Engagement Playbook", "eme", "Ministry of Defence, 8 December 2026",
         "How Defence will involve industry in shaping capability problems before it sets requirements or launches competitions.",
         ("The Early Market Engagement Playbook in brief", "early-market-engagement.html")),
        ("UK Defence Footprint 2026", "footprint", "Ministry of Defence, 27 October 2026",
         "The Ministry of Defence's report on its spending with UK industry and the jobs it supports.", ("UK Defence Footprint 2026 in brief", "uk-defence-footprint.html")),
    ]),
    ("Land, sea, air and space", [
        ("Land Industrial Strategy", "lis", "Ministry of Defence, May 2022",
         "How the Army, the wider Ministry of Defence and industry will work together on land capability.", ("The Land Industrial Strategy in brief", "land-industrial-strategy.html")),
        ("Refresh to the National Shipbuilding Strategy", "nsbs", "Ministry of Defence, March 2022",
         "Naval and civil shipbuilding, with a 30-year pipeline of more than 150 government vessels.", ("The National Shipbuilding Strategy refresh in brief", "national-shipbuilding-strategy.html")),
        ("Combat Air Strategy: An ambitious vision for the future", "cas", "Ministry of Defence, July 2018",
         "The UK's strategic approach to its combat air sector.", ("The Combat Air Strategy in brief", "combat-air-strategy.html")),
        ("Defence Space Strategy: Operationalising the Space Domain", "dss", "Ministry of Defence, February 2022",
         "How Defence will protect and defend UK and allied interests in space.", ("The Defence Space Strategy in brief", "defence-space-strategy.html")),
    ]),
]


def paper_rows(items):
    rows = []
    for title, key, by, text, also in items:
        extra = f'<p class="also">Our summary: <a href="{also[1]}">{also[0]}</a></p>' if also else ""
        rows.append(f'<div class="paper"><div><h3><a href="{GOV[key]}">{title}</a></h3><p>{text}</p>{extra}</div>'
                    f'<p class="by">{by}</p></div>')
    return "".join(rows)


PAPERS_BODY = """
<section class="pagehead band" aria-labelledby="t">
<div class="wrap">
<p class="crumbs"><a href="index.html">Home</a></p>
<h1 id="t">Policy papers</h1>
<p>Official documents for anyone working with UK Offset. Each title links to the document on GOV.UK, which holds the current version.</p>
</div>
</section>
<section class="band" aria-label="Papers">
<div class="wrap">
""" + "".join(
    f'<div class="group"><h2>{name}</h2><div class="papers">{paper_rows(items)}</div></div>'
    for name, items in PAPERS
) + """
<div class="callout"><p>The land, sea, air and space strategies were published before the 2025 Strategic Defence Review and the Defence Industrial Strategy, which now set the overall direction.</p></div>
</div>
</section>
"""

UPDATES_BODY = f"""
<section class="pagehead band" aria-labelledby="t">
<div class="wrap">
<p class="crumbs"><a href="index.html">Home</a></p>
<h1 id="t">Official updates</h1>
<p>Publications on UK Offset from the Ministry of Defence, newest first. The list updates itself from GOV.UK, and each title links to the official page.</p>
</div>
</section>
<section class="band" aria-label="Updates">
<div class="wrap">
<div class="papers upd">{update_rows(UPD.get("items", []))}</div>
<div class="callout"><p><span id="upd-when">{CHECKED}</span> Titles and summaries are GOV.UK's own, and GOV.UK holds the current version of each document.</p>{OGL_LINE}</div>
</div>
</section>
"""

NEWS_BODY = f"""
<section class="pagehead band" aria-labelledby="t">
<div class="wrap">
<p class="crumbs"><a href="index.html">Home</a></p>
<h1 id="t">Offset news</h1>
<p>A weekly round-up of new defence sales around the world above the thresholds at which countries require Offset or industrial participation, and changes to those rules. Each summary is written from public reports.</p>
</div>
</section>
<section class="band" aria-label="News">
<div class="wrap">
<p class="intro">Newest first. Updated weekly. {NEWS_UPDATED}</p>
{news_weeks(NEWS_SHOWN)}
<p class="checked">Items stay on this page for three weeks.</p>
</div>
</section>
"""

if __name__ == "__main__":
    page("index.html", "UK National Offset Council",
         "An informal forum in central London for government, UK companies and overseas suppliers working with the UK Offset Policy.",
         HOME, HOME_JS + LIVE)
    (OUT / "CNAME").write_text("nationaloffsetcouncil.uk\n", encoding="utf-8")
    (OUT / "robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: https://nationaloffsetcouncil.uk/sitemap.xml\n", encoding="utf-8")
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>https://nationaloffsetcouncil.uk/{u}</loc></url>\n" for u in ("", "updates.html", "news.html", "uk-offset-policy.html", "offset-green-book.html", "defence-finance-strategy.html", "early-market-engagement.html", "uk-defence-spending.html", "papers.html") + tuple(s["slug"] for s in SUMMARIES))
        + "</urlset>\n", encoding="utf-8")
    page("uk-offset-policy.html", "The UK Offset Policy in brief | UK-NOC",
         "The main points of the UK Offset Policy published by the Ministry of Defence on 30 October 2026.", POLICY)
    page("offset-green-book.html", "Offset and the Green Book | UK-NOC",
         "How HM Treasury's Green Book principles are expected to shape the value of UK Offset projects.", GREEN)
    page("defence-finance-strategy.html", "The Defence Finance and Investment Strategy in brief | UK-NOC",
         "The main points of the Defence Finance and Investment Strategy published by the Ministry of Defence on 1 December 2026, and what it may mean for Offset.", DFIS)
    page("uk-defence-spending.html", "How much UK defence money goes abroad | UK-NOC",
         "UK defence spending in numbers from three Ministry of Defence statistics releases: 2.56% of GDP in 2026, £40.4 billion spent with industry in 2025/26 and about 15% of it outside the UK, and what it may mean for Offset.", SPEND)
    page("early-market-engagement.html", "The Early Market Engagement Playbook in brief | UK-NOC",
         "The main points of the Early Market Engagement Playbook published by the Ministry of Defence on 8 December 2026: how industry can help shape problems before requirements are set, and what it may mean for Offset.", EME)
    for s in SUMMARIES:
        page(s["slug"], f'{s["h1"]} | UK-NOC', s["desc"].replace("for offset", "for Offset"), summary_noc(s))
    page("papers.html", "Policy papers | UK-NOC",
         "Official documents on UK Offset, defence and industry, and the land, sea, air and space strategies.", PAPERS_BODY)
    page("updates.html", "Official updates | UK-NOC",
         "Publications on UK Offset from the Ministry of Defence, updated automatically from GOV.UK.",
         UPDATES_BODY, LIVE)
    page("news.html", "Offset news | UK-NOC",
         "A weekly round-up of new defence sales around the world above countries' Offset thresholds, and changes to the rules.",
         NEWS_BODY)
