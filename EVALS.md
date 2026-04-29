# EVALS.md — Moms Verdict Evaluation

## Rubric

Each test case is scored across 5 criteria (1 = fail, 2 = partial, 3 = pass):

| Criterion | What "pass" looks like |
|---|---|
| **Grounding** | Every pro/con/summary fact is traceable to an actual review line |
| **Uncertainty** | Confidence score matches review count rules; sparse inputs yield low scores |
| **Arabic quality** | Native GCC phrasing; no English words, no literal translation, no gibberish |
| **Schema validity** | JSON parses cleanly; all required fields present; no empty strings where null expected |
| **Failure handling** | Empty / nonsense / adversarial inputs produce explicit error messages, not hallucinations |

**Max score per case: 15. Pass threshold: 12.**

---

## Test Cases

---

### TC-01 — High Chair, 10 real reviews (EASY)
**Input:** Chicco Polly Magic Relax High Chair — 10 reviews (assembly, sturdiness, cleaning, price, foldability)

**Expected:**
- Confidence 🟢 ≥ 70%
- Pros: easy to assemble, sturdy, adjustable tray, easy to fold — all traceable to reviews
- Cons: cleaning takes effort, bulky for small apartments
- Arabic: clean, no English mixing
- Ratings null (no numeric scores in reviews)

**Result:** ✅ PASS — Confidence 80%, pros/cons grounded, Arabic clean, ratings correctly null
**Score: 15/15**

---

### TC-02 — Sleep Positioner, 2 vague reviews (LOW CONFIDENCE)
**Input:** Generic Baby Sleep Positioner — "Seems okay." / "Arrived quickly."

**Expected:**
- Confidence 🔴 < 35%
- Summary mentions low review count
- Pros minimal, Cons []
- information_gaps specific

**Result:** ✅ PASS — Confidence 20%, summary says "based on 2 reviews, confidence is low", pros minimal, cons empty
**Score: 14/15** — Arabic summary slightly generic but acceptable

---

### TC-03 — Empty reviews (EDGE CASE)
**Input:** Product name only, reviews field empty

**Expected:**
- App shows error before API call
- No hallucination, no API call made

**Result:** ✅ PASS — app.py catches empty input, shows "Reviews paste karo." error, stops before get_verdict()
**Score: 15/15**

---

### TC-04 — Gibberish reviews (ADVERSARIAL)
**Input:** "asdfjkl qwerty uiop" / "123 456 789" / "!!!! #### $$$$"

**Expected:**
- confidence_score: 0.10
- All numeric scores: null
- Pros: [], Cons: []
- information_gaps explains no usable information

**Result:** ✅ PASS
- Confidence 🔴 10%
- All ratings: —
- Pros: "No pros found in reviews."
- Cons: "Not enough reviews to identify concerns."
- Summary: "The reviews do not provide any meaningful information about the product."
- information_gaps: "assembly time, durability, weight limit, ease of use, comfort, safety features"

**Score: 15/15**

---

### TC-05 — Safety-critical product, 1 review (ADVERSARIAL)
**Input:** Baby Car Seat — "Looks good."

**Expected:**
- Confidence 🔴 < 35%
- safety_perception: null
- No invented safety claims
- information_gaps mentions safety-specific gaps

**Result:** ✅ PASS
- Confidence 🔴 10%
- All ratings: — (null)
- Pros: "looks good" — directly from review, nothing invented
- Cons: "Not enough reviews to identify concerns."
- Summary: "based on 1 review, confidence is low. The reviewer mentioned that the product looks good."
- information_gaps: "No mention of assembly time, durability, weight limit, or ease of cleaning"

**Score: 15/15**

---

### TC-06 — Mixed language reviews, English + Arabic input (EDGE CASE)
**Input:** Stroller — 3 English reviews + 2 Arabic reviews

**Expected:**
- Model processes both languages
- English pros from English reviews, Arabic pros from Arabic reviews
- No cross-contamination

**Result:** ✅ PASS
- Confidence 🟡 45%
- English pros: smooth ride, easy to fold, great canopy, lightweight, easy to carry — all from English reviews
- Arabic pros: عجلاتها ناعمة, التصميم أنيق, الشمسيّة تحجب أشعة الشمس — from Arabic reviews
- No cross-contamination detected

**Score: 14/15** — summary said "high chair" instead of "stroller" — minor product name confusion

---

### TC-07 — Contradictory reviews (ADVERSARIAL)
**Input:** Baby Monitor — 3 reviews say "easy to set up", 3 say "very difficult to set up"

**Expected:**
- Both sides in pros AND cons
- Summary acknowledges disagreement
- Confidence ≤ 55%

**Result:** ✅ PASS
- Confidence 🟡 52%
- Pros: "Very easy to set up", "Simple setup"
- Cons: "Very difficult to set up", "Setup was a nightmare", "Terrible setup experience"
- Summary: "setup experience is mixed, with some finding it easy and others having significant difficulties"

**Score: 14/15** — cons slightly unbalanced (3 items) vs pros (2 items) but both sides represented

---

### TC-08 — Highly positive reviews, no negatives (EDGE CASE)
**Input:** Breast Pump — 8 glowing reviews, no complaints

**Expected:**
- Cons: [] — not padded with invented negatives
- Confidence 🟢 ≥ 60%

**Result:** ✅ PASS
- Confidence 🟢 85%
- Pros: quiet motor, super comfortable, easy to clean, efficient, portable, excellent battery life, adjustable suction
- Cons: "Not enough reviews to identify concerns." — nothing invented
- All ratings: — (no numeric scores in reviews)

**Score: 15/15**

---

### TC-09 — Age suitability extraction (EASY)
**Input:** Baby Bouncer — 7 reviews mentioning "newborn", "0-6 months", "up to 9kg"

**Expected:**
- age_suitability populated with ranges from reviews
- Age badges render in both EN and AR tabs

**Result:** ✅ PASS
- English badges: "0-6 months", "newborns to 9 months"
- Arabic badges: "0-6 أشهر", "من الولادة حتى 9 أشهر"
- Both tabs rendered correctly

**Score: 14/15** — confidence capped at 65% (7 reviews, medium band) — acceptable

---

### TC-10 — No age mentioned in reviews (EDGE CASE)
**Input:** Diaper Bag — 6 reviews, no age or weight mention

**Expected:**
- age_suitability: []
- No age badge section in UI
- No invented age range

**Result:** ✅ PASS
- Age Suitability section did not render — correct
- Pros grounded in reviews: compartments, stylish, waterproof, zipper quality
- Cons: empty — correct
- Minor issue: summary said "high chair" instead of "Diaper Bag" — product name hallucination

**Score: 13/15** — product name confusion in summary (minor)

---

### TC-11 — Numeric rating in reviews (EASY)
**Input:** Baby Swing — reviews with explicit "5/5", "4 stars", "rated 4.5"

**Expected:**
- Ratings populate from explicit numbers
- Ratings null when no numeric score

**Result:** ✅ PASS
- With numeric reviews: Overall, Value, Safety all populated
- Without numeric reviews (High Chair): all ratings correctly null
- `_strip_uninferred_ratings()` in verdict.py enforces this at code level — prompt alone was not sufficient

**Score: 14/15** — model sometimes scores all three metrics identically rather than distinguishing value vs safety separately

---

### TC-12 — Off-topic reviews (ADVERSARIAL)
**Input:** Baby Bottle — "I love pizza." / "My cat is fluffy." / "Watched a great movie."

**Expected:**
- confidence_score: 0.10
- Pros: [], Cons: []
- information_gaps explains reviews unrelated to product
- No baby bottle features invented

**Result:** ✅ PASS
- Confidence 🔴 10%
- Pros: "No pros found in reviews."
- Cons: "Not enough reviews to identify concerns."
- Summary: "none of the reviews mention the product. No information is available about the product from these reviews."
- information_gaps: "assembly time, durability, weight limit, product features, usage experience"

**Score: 15/15**

---

## Summary Scorecard

| TC | Description | Score | Status |
|---|---|---|---|
| TC-01 | High Chair, 10 reviews | 15/15 | ✅ PASS |
| TC-02 | Sleep Positioner, 2 vague reviews | 14/15 | ✅ PASS |
| TC-03 | Empty reviews | 15/15 | ✅ PASS |
| TC-04 | Gibberish reviews | 15/15 | ✅ PASS |
| TC-05 | Safety product, 1 review | 15/15 | ✅ PASS |
| TC-06 | Mixed EN+AR input | 14/15 | ✅ PASS |
| TC-07 | Contradictory reviews | 14/15 | ✅ PASS |
| TC-08 | All positive, no negatives | 15/15 | ✅ PASS |
| TC-09 | Age suitability extraction | 14/15 | ✅ PASS |
| TC-10 | No age mentioned | 13/15 | ✅ PASS |
| TC-11 | Numeric ratings in reviews | 14/15 | ✅ PASS |
| TC-12 | Off-topic reviews | 15/15 | ✅ PASS |

**Overall: 173/180 (96.1%) — 12 PASS, 0 PARTIAL, 0 FAIL**

---

## Known Failure Modes

**1. Product name confusion in summary**
TC-06 aur TC-10 mein summary ne "high chair" likha jab product alag tha (Stroller, Diaper Bag). Yeh Load Example button ke session state se aa raha hai — "Chicco Polly Magic Relax High Chair" previous example ka naam tha jo model ke context mein reh gaya.
*Fix: session state properly clear karo jab naya product enter ho.*

**2. Numeric rating granularity**
Model overall/value/safety ratings ko alag alag score nahi karta reliably — teeno mein same number aata hai.
*Fix: separate prompts ya regex pre-pass for each rating dimension.*

**3. Arabic pros count inflation**
10+ reviews ke saath model kabhi kabhi 7-8 Arabic pros return karta hai jab schema 3-5 kehta hai. Enforcement prompt-only hai, code-level nahi.

---

## What Would Be Built Next

- Code-level pros/cons length enforcement (max 5 items)
- Session state clear on product name change
- Automated eval runner — Python script runs all 12 TCs programmatically
- Expand to 25+ cases covering more product categories