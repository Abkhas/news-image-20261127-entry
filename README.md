# news-image-20261127 — Friday 27 November 2026 in one picture

One-day world news image for the make.fun `news-image-20261127` bounty
($100, top 50 paid). **47 stories, 11 regions**, every story an event that
happened or was first reported on Friday 27 November 2026.

## What's on the page

- Masthead date, UTC timeline strip (01:00–21:00), region chips.
- 4 heroes: US says it disabled a blockade runner (Gulf of Oman) · EU summit ends
  with no deal (Brussels) · NZ coalition one seat short (Wellington) ·
  China stocks soar 4.2% (Shanghai).
- 10 grid cards: German €556bn budget · UK benefits offline after a cyber
  incident · Mexico files a DEA complaint · Bill 21 largely upheld ·
  India backs a 50% bigger House · 16 hunger hotspots named · 155 drones
  at Ukraine · MSF clinic strike in Gaza · Brent settles $95.44 · cult
  leader convicted in Mombasa (123 deaths).
- Map "WHERE IT HAPPENED", 33-line ALSO ON, and a DATE CHECK that lists
  what is *not* on the page (25 Nov: Egypt tanker fire, US tariffs round,
  Bangladesh wage deal; 26 Nov: Kuwait drone attack, Jazan refinery attack,
  Gukesh Game 3, Ebola 12,021; not yet: Macy's parade, Gukesh Game 4,
  Spain votes Sun 29 Nov).

## Files

- `entry.png` — the image (1024×1024, deterministic render).
- `paint_n27.py` — draws `entry.png` from the story data with PIL +
  DejaVu fonts. Run `python3 paint_n27.py --check` to re-render and verify
  determinism + layout (0 problems).
- `main.py` — the entrypoint: stdlib-only copy of `entry.png` into
  `MAKEFUN_OUTPUT_DIR` (fallback `/output`). It never re-renders and never
  imports PIL, so it runs cleanly as user `nobody` in a read-only checkout.

## v2 (branch `v2`)

Judge-flagged fixes on v1: hero headline now attributes ("US *says* it
disabled blockade runner", CENTCOM announced Fri); Brent headline drops the
intraday "nears $97" ("Brent settles $95.44", verified: settle $95.44, down
1.2%, weekly +3.1% — Reuters/WSJ); Gaza card now carries the verified
balanced detail (MSF clinic, two watchmen killed Fri evening; Israel says
the two were Hamas; MSF calls it a direct hit — Reuters/BBC). DEK matches
the hero attribution. Story count unchanged (47).

## v3 (branch `v3`)

Swap challenger on v2: the three grid sport cards (Malinin, Steelers,
USWNT) move to ALSO ON and three region-spread stories move into the grid
— Mexico's DEA-tip-line complaint (Latin America), India's 50% House
expansion (S. Asia, seats 543 to ~816, cap 850), FAO–WFP's 16 hunger
hotspots (World, up from 13) — each verified from tier-1 sources as a Fri
27 Nov event before it went on the page. Two further new-region stories
join ALSO ON, replacing its two weakest sport lines: Brazil markets rally
(S. America, real closes +4% Fri — Reuters) and CPTPP opening accession
talks with the UAE, Indonesia and the Philippines (SE Asia, decided Fri
in Hanoi — Reuters). Regions 9 → 11 (S. America + SE Asia new); story
count unchanged (47). Kenya conviction stays in the grid with its kicker
corrected to Mombasa, where the verdict was delivered. Timeline 20:00
now reads "Brazil real closes +4%" (B3 close 17:00 BRT = 20:00 UTC) and
the stats strip reads "16 HUNGER HOTSPOTS" instead of the Steelers score.
Region chips shrank to 10px bold so all 11 fit on one line.

## Sources

Reuters · AP · BBC · WSJ · gov.uk · CENTCOM · Consilium · US Soccer ·
CONCACAF · NFL · FIDE · ChessBase · FAO/WFP · US Census Bureau · Computer
Weekly · The Times · Yonhap · Steelers.com · AAP.
