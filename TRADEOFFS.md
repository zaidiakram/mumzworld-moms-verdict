# TRADEOFFS.md — Moms Verdict

## Why This Problem

Mumzworld's core value is trust — moms buying for their babies need reliable, honest information. Product pages show raw reviews but no synthesis. A mom reading 200 reviews to decide on a high chair is a real friction point, and it maps directly to conversion and return rates.

I picked "200 reviews → structured Moms Verdict in EN + AR" over the other examples because:

- **It has a clear failure mode to engineer against:** hallucination. A verdict that invents safety claims for a car seat is worse than no verdict. This made the eval rubric obvious.
- **It is genuinely bilingual, not just translated.** Arabic-speaking GCC moms are not a secondary audience — they are the core user. A system that produces Arabic that reads like Google Translate fails the brief even if the English is perfect.
- **It is honestly scopeable in 5 hours.** Voice memo → calendar (another listed example) would require ASR + NLP + calendar API — three hard integrations. This problem is one hard integration (LLM + structured output) done well.

### What I rejected

| Option | Why rejected |
|---|---|
| Gift finder | Fun, but "curated shortlist" is hard to evaluate — no ground truth |
| Duplicate product detector | Requires embedding infra + catalog data I don't have |
| Customer service triage | Simpler structured output problem — less interesting uncertainty handling |
| Pregnancy timeline | Week-by-week content is mostly retrieval, not synthesis |

---

## Model Choice

**Final: `meta-llama/llama-3.3-70b-instruct:free` via OpenRouter**

Started with `qwen/qwen-2.5-7b-instruct` (free, fast). It failed immediately on Arabic:
- Injected Chinese tokens mid-sentence (Qwen's training corpus is heavily Chinese)
- Mixed English words into Arabic output ("سهلolding", "لم يتمention")
- Hallucinated a random English name ("Devin") in the Arabic summary

Switched to Llama 3.3 70B. Reasons:
- 70B parameters handle bilingual structured JSON reliably — 7B cannot
- Meta's multilingual training data does not have the Chinese token bleed problem
- OpenRouter's free tier includes it — no cost

**What I would use with a budget:** Claude Sonnet or GPT-4o. Both handle Arabic natively and follow structured output schemas more reliably. Llama 70B occasionally inflates pros count (8 items when schema says 3-5).

---

## Architecture Decisions

### Single LLM call, not pipeline
One option was: call LLM twice — once for English verdict, once for Arabic. This would reduce context pressure and likely improve Arabic quality.

I chose single call because:
- Simpler failure surface — one API call to catch, one JSON to validate
- Rate limits on free tier (200 req/day) — doubling calls halves capacity
- Arabic quality with Llama 70B is acceptable in single call

If I had more time: two-call pipeline would be the right architecture. English first, then Arabic with English verdict in context as reference (not for translation, but for factual grounding).

### Confidence score — prompt + code enforcement
Model-generated confidence scores are unreliable. A model that hallucinates will also hallucinate a high confidence score.

I enforce confidence in two places:
1. **Prompt:** explicit rules (`< 3 reviews → below 0.35`)
2. **Code:** `verdict.py` caps the score after the API call regardless of what model returns

This is defense in depth — prompt alone is not enough.

### Rating enforcement — code level, not prompt level
Early testing showed model populating overall_rating, value_for_money, safety_perception from sentiment alone ("great product" → 4.5/5). This is hallucination.

`_strip_uninferred_ratings()` in verdict.py uses regex to detect explicit numeric patterns ("5/5", "4 stars", "rated 4.5") and strips all three ratings to null if none found. Tested across all 12 eval cases — working correctly.

### Arabic cleaner — defense against token corruption
Llama 70B occasionally injects non-Arabic tokens (Vietnamese "phù hợp", incomplete Arabic letters). `_clean_arabic_text()` strips any character outside the Arabic Unicode block before rendering.

### Schema validation — explicit errors, never silent
`verdict.py` raises `ValueError` if required fields are missing. `app.py` catches and displays the error. The app never silently renders partial data.

---

## What I Cut

| Cut | Reason | Would add if more time |
|---|---|---|
| Automated eval runner | Manual testing was faster to ship | Python script that runs all 12 TCs and scores with a judge model |
| Two-call Arabic pipeline | Rate limit concern on free tier | Worth doing with paid key |
| Streaming response | Adds UI complexity | `st.write_stream()` for better perceived performance |
| Review deduplication | Out of scope for 5 hours | Hash-based dedup before sending to model |
| Session state clear on product change | Discovered late in testing | Clear st.session_state on product name edit |

---

## Failure Modes I Know About

1. **Product name confusion in summary** — TC-06 (Stroller) and TC-10 (Diaper Bag) both had "high chair" appear in the summary. Root cause: Streamlit session state retains previous example's product name in context. Fix: clear session state on product name change.

2. **Numeric rating granularity** — when reviewers give explicit scores, model populates all three rating fields but assigns identical values rather than distinguishing overall vs value vs safety. `_strip_uninferred_ratings()` correctly strips ratings when no numeric score exists — but per-dimension scoring needs a separate extraction step.

3. **Arabic pros count inflation** — with 10+ reviews, model sometimes returns 7-8 Arabic pros when schema says 3-5. Prompt-only enforcement is insufficient; needs code-level cap.

4. **Rate limits** — Llama 3.3 70B free tier is 20 req/min, 200 req/day. Sustained eval runs will hit this.

5. **Very long review sets** — 200 real reviews would exceed context window; chunking and aggregation strategy needed for production use.

---

## Time Log

| Phase | Time |
|---|---|
| Problem selection + scoping | 30 min |
| Initial prompt design + schema | 45 min |
| `verdict.py` + `app.py` first working version | 60 min |
| Arabic quality debugging (Qwen → Llama switch) | 45 min |
| Prompt hardening (hallucination + confidence rules) | 40 min |
| Eval design + actual testing (12 cases) | 60 min |
| README + TRADEOFFS.md | 30 min |
| **Total** | **~5 hrs 30 min** |