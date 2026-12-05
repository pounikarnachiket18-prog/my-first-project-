---
name: rbi-grade-a-ca
description: RBI Grade A (General/DR) exam prep. Use when the user gives current-affairs PDFs (weekly or monthly compilations), a YouTube strategy video, or asks for a study plan, ranked current affairs, revision notes, practice MCQs, or "the same as October" for a new month. Turns raw CA material into exam-focused revision notes PDFs: full detail plus background for banking/finance/economy news, short cards for the rest, organisation HQs and heads, scheme background, yellow-only highlights.
---

# RBI Grade A current-affairs and study skill

This skill repeats the workflow built in December 2026 for the RBI Grade A (General) exam on **18 January 2027**, with the user studying **6 hours a day**. It covers every kind of request the user made:

| User says something like | Do this |
|---|---|
| "Make a study plan" | Section 1 |
| A YouTube link + "analyse the video / what to study" | Section 2 |
| Uploads CA PDFs + "divide most important to least important, based on the strategy" | Section 3 (ranking) |
| "Give me the full content, highlighted" | Section 4 (full notes) |
| "Too much, make it brief, delete irrelevant news" | Section 5 (drop list) |
| "Too small, give full data for the important part + background, brief for the rest" | Section 6: **this is the format the user settled on. Default to it** |
| "Add organisation HQs and heads" / "background for govt schemes" | Section 6, the 🏛️ and 📘 boxes |
| "Practice test / MCQs" | Section 7 |
| "Give me the PDF" | Always deliver a PDF (Section 8) and send it with SendUserFile |

The user writes short, informal messages with typos. Work out what they mean and act; don't ask for confirmation of small things. When they say "give me the PDF", they want the PDF file sent, not a link to markdown.

---

## 0. Exam facts and strategy (the basis for every ranking)

Source: the EduTap strategy video analysed on 5 December 2026 (`rbi-grade-a/video-notes-edutap-strategy.md`). Check it against the official notification on rbi.org.in.

- **Paper 1 (objective, 135 min, sectional timing):** Reasoning 50, Quant 50, General Awareness 50, English 20 = 170 marks.
- **Paper 2:** descriptive English, typed (2 essays + 1 précis), 30 marks, 45 min.
- **Interview:** 40 marks. **Merit is out of 240.** Negative marking is 1/3. There is **no ESI or Finance & Management paper**, so banking and finance are tested only inside GA.

**GA priority, from the strategy:**
1. **Tier 1, must study:** banking, finance and economy news. RBI (policy, notifications, licences, appointments), SEBI, IRDAI, PFRDA, Ministry of Finance, monetary policy, GDP and inflation forecasts, small savings, GST Council, disinvestment, MSP, digital payments and CBDC, bank MD/CEO appointments.
2. **Tier 2, very important:** miscellaneous GA. Awards (Nobel, national), appointments, defence exercises and inductions, summits and visits, sports, obituaries, books, important days and themes, GI tags, UNESCO.
3. **Tier 3, important (5–8 questions):** schemes, reports and indices, rankings, committees, RBI/regulatory notifications of lower weight.
4. **Tier 4, least important:** MoUs, corporate deals and tie-ups, state-level news, product launches, minor portals.

**Month priority:** October–December and January up to about the 10th are high priority; study them properly. August–September are covered through MCQs only.

---

## 1. Study plan

The existing plan is `rbi-grade-a/STUDY_PLAN.md` (44 days, 5 Dec 2026 – 18 Jan 2027). Daily blocks: CA 1 h, GA static/banking 45 min, Quant 1.5 h, Reasoning 1.5 h, English or descriptive 45 min, revision 30 min. Phase A topics (Days 1–25), Phase B mocks (26–38), Phase C revision (39–44). If asked again, update this file rather than starting from scratch, and check that every date matches its weekday (use Python `datetime`).

## 2. Strategy video analysis

1. Get the transcript. Ask the user to paste it if no transcript tool works. Don't spend paid credits (vidIQ, Composio) without the user's OK.
2. Pull out: exam pattern, section weights, timing, what to study per section, CA months and sources, books, and common mistakes.
3. Write it to `rbi-grade-a/video-notes-<channel>-<topic>.md`, render a PDF with pandoc plus Playwright (Section 8), and update the study plan if the pattern changed.

## 3. Ranking CA PDFs by the strategy

1. Extract text: `pdftotext -raw` for the article bodies and `pdftotext -layout` for the "Exam Hints" blocks. Each AffairsCloud news item ends with an "Exam Hints" list.
2. Parse into items `{sec, title, hints[]}` (`scripts/parse.py`). Fix broken titles with a `fix` dict.
3. Give every item a tier (Section 0) in `T = {1: [...], 2: [...], 3: [...], 4: [...]}` and a one-line **static link** note (`note`) for Tier 1–3 items (`scripts/build.py`).
4. Inside Tier 1, put the highest-yield items first: monetary policy, then RBI actions, SEBI, MoF, GDP forecasts, and the rest.

## 4. Full highlighted notes

`scripts/full.py` cuts out each article's full text, and `scripts/render_full.py` renders every item with its full article, a "⚡ Must-remember facts" box and a static-link box. Keep **every** fact. The user explicitly said "don't give me small info of any news".

## 5. Brief version: what to delete

`scripts/brief.py` keeps at most 5 points per item and has a `DROP` set. Delete:
- **All of Tier 4**: MoUs, corporate tie-ups, state news, product launches, minor portals.
- **Low-yield Tier 2/3 news**, such as minor sports (F1 and similar), routine conferences, company CSR and repeated stories.

Keep anything with a number, a first or largest, a theme, a winner or a head.

## 6. Final format: Revision Notes (default)

`scripts/revision_notes.py` builds on `simple.py`, `brief.py` and `render_full.py`, and uses `bg.py` and `orgs.py`. Output: `rbi-grade-a/<Month>_<Year>_CA_Revision_Notes.pdf`.

**Layout:**
- **Page 1:** title, legend, how to revise (Day 1 read all, Day 2 recall Tier 1 from the titles, Day 4 and Day 7 read only the yellow and the boxes), and a **⭐ 1-minute cheat sheet** table (policy rates, all GDP forecasts side by side, small savings rates, Nobel winners, defence exercises; adapt to the month).
- **Tier 1, one column, full detail.** For each item:
  1. the full article text;
  2. **⚡ Must-remember facts**: all the exam hints;
  3. **🏛️ Organisations: HQ & heads**: every organisation in the news, with HQ, head and one key fact (`ORG` and `ITEM_ORGS` in `orgs.py`);
  4. **📘 Background (static GA)**: 3–6 bullets of the static knowledge a question could test, such as the governing Act and section, founding year, committee, limits, ratios and history (`BG` in `bg.py`). For a group of related items (for example, several GDP forecasts), write it once and point back to it.
- **Tiers 2 and 3, two-column short cards:** at most 5 points each, plus a small 🏛️ box (HQ and head only), plus a **📘 Scheme background** box for every government scheme in the news (`SCHEME` in `orgs.py`): launch date, ministry, money, coverage, features, what it replaced.

**Style, as the user asked:**
- **Yellow only** (`#FFF176`) for numbers and amounts. Names, dates, places and themes are **plain bold**. No pink, cyan, red or orange; the user said bright multi-colour "looks like a woman wearing lipstick" and asked for eye-friendly colours.
- Neutral greys: thin `#D0D0D0` borders, `#F4F4F4` title strips, a dark slate (`#455A64`) tier bar.
- Body text about 11pt; cards about 10.6pt. The user complained when the text was too small.
- Avoid big white gaps: allow fact and background boxes to break across pages, but keep each bullet whole.

**Accuracy rules for background, HQs and heads:**
- Write only facts you are sure of. Leave out a head's name if unsure; don't guess.
- Heads change. Add a footnote saying they're as of the knowledge date, and tell the user which ones to re-check on official sites.
- Background is static GA written by Claude, not copied from the source PDF.

## 7. Practice MCQs

Write 30–50 **original** MCQs (in your own words) from Tier 1 and 2 facts, in exam style with 5 options. Shuffle answer positions with a seeded RNG so the answer letters are balanced, then add an answer key and one-line explanations. Output: `rbi-grade-a/<Month>_<Year>_CA_Practice_Test_<N>_MCQs.pdf`. These may be committed, since they're original wording.

## 8. Rendering and delivery

- Build HTML with CSS `@page{size:A4;margin:12mm 11mm 14mm 11mm}`, then:
  ```js
  const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();
  await p.goto('file://'+process.cwd()+'/notes.html');
  await p.pdf({path:OUT,preferCSSPageSize:true,printBackground:true,displayHeaderFooter:true,
    headerTemplate:'<span></span>',footerTemplate:'<div style="font-size:7px;width:100%;text-align:center;color:#777">… page <span class=pageNumber></span>/<span class=totalPages></span></div>'});
  await b.close();})()
  ```
- For markdown, use `pandoc -s --metadata pagetitle=...` to make HTML, then render it the same way.
- **Look at 2–3 pages** with the Read tool (`pages`) before sending. Check for cut-off fragments, a second news item merged into one card (stop a card at a repeated label), and stray one-word lines.
- Send the file with **SendUserFile** (`display: render`).
- Work in the scratchpad. Copy `scripts/` there first; the scripts use relative paths (`ca/r1.txt`, `ca/items.json`, `arts.json`).

## 9. Repository rules

- The repo `pounikarnachiket18-prog/my-first-project-` is **public**. **Never commit PDFs or text derived from paid sources** (AffairsCloud and similar). Add them to `.gitignore` under the comment "Study material derived from paid sources: keep local, do not publish". Commit only the plan, the error log, video notes, original MCQs and this skill.
- Commit on the session's working branch and push. Never put the user's email in anything sent outside.

## Scripts

`scripts/` holds the working October 2026 pipeline as a **reference to adapt**, not a fixed tool. Each source PDF's layout differs, so expect to adjust the parsing, the `fix` titles, `T` tiers, `DROP`, `BG`, `ITEM_ORGS` and `SCHEME` for each new month. Run order:

`parse.py` → `build.py` (ranked) → `full.py` → `render_full.py` (full notes) → `brief.py` / `simple.py` (brief) → `revision_notes.py` (final)

`orgs.py`'s `ORG` table (HQ, head and key fact for about 70 regulators, banks, international bodies and agencies) can be reused every month. Refresh the heads when they change.
