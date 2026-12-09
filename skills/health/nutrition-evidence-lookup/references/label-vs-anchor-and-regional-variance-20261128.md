# Physical label vs house anchor vs web panel — 2026-11-28

Owner photographed the actual packs while eating in a hotel. Three pricing layers collided; the label won
every time. Day: Window 2 = 3 slices Sunshine bread + 1 tin Ayam Brand Light Tuna in Olive Oil, eaten by
dipping bread straight into the tin, oil not rinsed.

## Layer 1 — house anchor (what I logged first)

| Row | Value used | Source |
|---|---|---|
| Roti wholemeal, 1 keping | 78 kcal · P 2.9 · 32 g @ 245 kcal/100 g | house anchor from 11–19 Nov sandwich entries |
| Tuna drained 114 g | 213 kcal · P 24.9 · F 12.1 | OpenFoodFacts 9556041611466 = SG label, 186.8 kcal / P 21.8 per 100 g |
| Olive oil from tin | 90 kcal (10 g est) | my estimate, 5–15 g range |

Window 2 = 538 kcal · P 33.6 · C 42.4 · F 26.0 → day 1,014.0 kcal · P 62.15 · deficit 643.2.

## Layer 2 — owner's physical labels

**Sunshine Australian Oat Wholemeal (400 g MY pack)**

- 6.5 servings per pack; 61.5 g (2 keping) = **162 kcal · P 7.1 · F 1.7 (satu 0.6, trans 0.1) · C 27.2
  (gula 3.0) · fiber 4.9 · Na 295 mg**
- per 100 g: **263 kcal · P 11.7 · C 44.3 · F 2.5 · Na 479 mg**
- 3 keping = 92.25 g = 1.5 hidangan → **243.0 kcal · P 10.65 · C 40.8 · F 2.55 · fiber 7.35 · Na 442.5 mg**

Anchor was 32 g/slice at 245 kcal/100 g; reality is 30.75 g/slice at 263 kcal/100 g — +8 kcal on 3 slices
because the density error and the mass error leaned opposite ways. Coincidence, not correction.

**Ayam Brand Light Tuna Chunks in Olive Oil (150 g MY tin)**

- net 150 g; **drained 115 g** (3 × 38 g)
- per 38 g: 70 kcal · P 10.5 · F 2.9 · C 0.0 · Na 81 mg
- per 100 g: **183 kcal · P 27.6 · F 7.5 · C 0.0 · Na 212 mg**
- 3 servings → **210.0 kcal · P 31.5 · F 8.7 · Na 243 mg**
- free oil: 16.5 g (11 % of 150 g, owner-stated basis) − 8.7 g in fish = **7.8 g → 70.2 kcal**
- tin total: **280.2 kcal · P 31.5 · F 16.5 · Na ~318 mg**

## The regional variant that caused the protein miss

Same product page family, read the same day:

| Market | kcal/100 g | P/100 g | F/100 g | C/100 g |
|---|---|---|---|---|
| SG site + OFF 9556041611466 | 186.8 | **21.8** | 10.6 | 0.9 |
| MY tin (owner photo) | 183 | **27.6** | 7.5 | 0.0 |

5.8 g protein per 100 g. On 115 g that is **6.7 g protein** — the difference between a 1.05 g/kg day and a
1.20 g/kg day. Neither panel is wrong; they are different formulations for different markets. Print the
tin's number and say which market the other figure came from.

## Corrected day (revision 4)

| Item | kcal | P | C | F |
|---|---|---|---|---|
| Air kelapa 350 ml | 66.0 | 2.10 | 13.00 | 0.70 |
| Telur Gred B 4 biji | 280.0 | 25.00 | 2.20 | 19.20 |
| Pisang besar 130 g | 130.0 | 1.45 | 29.65 | 0.40 |
| Roti 3 keping | 243.0 | 10.65 | 40.80 | 2.55 |
| Tuna isi 115 g | 210.0 | 31.50 | 0.00 | 8.70 |
| Minyak tin 7.8 g | 70.2 | 0.00 | 0.00 | 7.80 |
| **Total** | **999.2** | **70.70** | **85.65** | **39.35** |

- fiber 7.35 g · Na 760.5 mg · deficit 658.0 (TDEE 1,657.2)
- protein **1.20 g/kg**, floor 70.8 — 0.1 g short, i.e. at the floor
- Atwater 4P+4C+9F = 979.6 vs label 999.2 → **−19.6 kcal (2 %)**; fiber counted at 4 kcal/g in carbohydrate
  but yields ~2, plus label rounding. Do not rescale.

## Reusable checks

1. Serving = 2 slices on Malaysian loaves; 3 slices = 1.5 servings, not 3 × per-slice guess.
2. Panel serving on canned fish is **drained**; verify with protein sanity check against tin net weight.
3. Declared oil − fat inside the drained fish = free oil row. Required whenever he ate from the tin unrinsed.
4. A `provenance` field of `owner_label_photo_text` beats every estimate field in the row.
5. If an ingredient basis is owner-derived (the "11 % oil" figure), say it was not on the label text you saw.
