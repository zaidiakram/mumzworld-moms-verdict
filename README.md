# 👶 Moms Verdict — Mumzworld AI Intern (Track A)

Moms Verdict takes raw customer reviews for any Mumzworld product and produces a structured bilingual verdict — summary, pros, cons, numeric ratings (where supported by reviews), age suitability, and information gaps — in natural English and native GCC Arabic. The system says "I don't know" when reviews are sparse, never invents facts, and fails explicitly rather than silently when inputs are bad.

---

## Setup

```bash
git clone https://github.com/your-username/mumzworld-moms-verdict
cd mumzworld-moms-verdict
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
echo "OPENROUTER_API_KEY=your_key_here" > .env
streamlit run app.py
```

Open http://localhost:8501 → sidebar → Load Example → Generate Moms Verdict.

.env is in .gitignore and never committed.

Quick test: sidebar → Load Example → High Chair 10 reviews → Generate Moms Verdict → check English tab, Arabic tab, Raw JSON tab.

---

## Project Structure

```
mumzworld-moms-verdict/
├── app.py          # Streamlit UI — input, output rendering, error handling
├── verdict.py      # OpenRouter API call, schema validation, confidence enforcement
├── prompts.py      # System prompt — schema, grounding rules, Arabic instructions
├── demo_cases.py   # 4 example test cases for sidebar loader
├── .env            # OPENROUTER_API_KEY — not committed
├── .gitignore
├── requirements.txt
├── README.md
├── EVALS.md        # 12 test cases, rubric, scores, known failures
└── TRADEOFFS.md    # Problem selection, model choice, architecture decisions
```

---

## How It Works

```
User inputs product name + reviews
        ↓
app.py counts reviews → shows confidence warning
        ↓
verdict.py sends to OpenRouter (Llama 3.3 70B)
  - System prompt enforces schema + grounding rules
  - Review count passed explicitly to model
        ↓
verdict.py validates schema
  - Enforces confidence caps in code not just prompt
  - Strips uninferred numeric ratings via regex
  - Cleans Arabic token corruption
        ↓
app.py renders EN tab, AR tab, Raw JSON tab
```

Key design decision: confidence enforced in two places — prompt rules AND code caps — because a model that hallucinates will also hallucinate a high confidence score.

---

## Why This Problem

Mumzworld's core value is trust. Moms buying for babies are the most review-dependent shoppers. Every product page has reviews but no synthesis. A structured bilingual verdict closes that gap with output directly publishable on PDP.

AI requirements from the brief — 2 required, 3 delivered: structured output with schema validation ✅, evals beyond vibes with 12 test cases including adversarial inputs ✅, multilingual native copy in GCC Arabic not translation ✅.

What I rejected: gift finder has no ground truth to eval against. Duplicate product detector requires embedding infra I do not have. CS email triage is a simpler structured output problem with less interesting uncertainty handling. Pregnancy timeline is mostly retrieval not synthesis.

---

## Evals

Full rubric and 12 test cases in EVALS.md.

173/180 (96.1%) — 12 PASS, 0 FAIL

| Category | Cases | Result |
|---|---|---|
| Easy — normal use | TC-01, TC-02, TC-09, TC-11 | 4 pass |
| Edge cases | TC-03, TC-06, TC-08, TC-10 | 4 pass |
| Adversarial | TC-04, TC-05, TC-07, TC-12 | 4 pass |

Known failure modes: product name confusion in summary from session state retaining previous example name (TC-06, TC-10). Numeric ratings not distinguished per dimension — all three metrics sometimes identical. Arabic pros inflation with 10+ reviews needs code-level cap.

---

## Tradeoffs

Problem choice: hallucination is a clear failure mode to engineer against. Bilingual is genuine not just translated. Scoped to one hard integration done well rather than three easy ones done poorly.

Model: started with qwen/qwen-2.5-7b-instruct — failed on Arabic with Chinese tokens mid-sentence and English words mixed in. Switched to meta-llama/llama-3.3-70b-instruct:free — clean Arabic, reliable JSON, free on OpenRouter.

Single LLM call not pipeline: simpler failure surface, respects free tier rate limits of 200 req/day. Two-call pipeline would improve Arabic quality but doubles API usage.

Confidence enforcement: prompt rules plus code caps in verdict.py. Prompt alone is not enough — adversarial inputs prove this.

What I cut: automated eval runner, two-call Arabic pipeline, streaming UI, review deduplication, session state clear on product change.

Full reasoning in TRADEOFFS.md.

---

## Tooling

| Tool | Role |
|---|---|
| OpenRouter + Llama 3.3 70B free | Main inference — chosen for Arabic quality over Qwen |
| Streamlit | UI — fast to ship, no frontend overhead |
| Claude via claude.ai | Prompt iteration, Arabic debugging, eval rubric design |
| Windsurf | In-editor refactors for verdict.py and app.py |

How AI was used: Claude for prompt hardening and identifying Qwen Arabic tokenizer corruption root cause. Windsurf for confidence enforcement logic and age suitability badge rendering fix. All prompts committed in prompts.py — no hidden system messages.

Where I overruled the agent: agent suggested keeping Qwen with more prompt rules — overruled and switched models because prompt rules cannot fix tokenizer corruption. Agent suggested two-call pipeline — cut due to free tier rate limits.

---

## AI Usage Note

OpenRouter + Llama 3.3 70B for main inference. Claude via claude.ai for prompt iteration, Arabic quality debugging, and eval design. Windsurf for in-editor refactors. No generated code committed without review and understanding.

---

## Time Log

| Phase | Time |
|---|---|
| Problem scoping | 30 min |
| Prompt and schema design | 45 min |
| verdict.py and app.py first version | 60 min |
| Arabic debugging — Qwen to Llama switch | 45 min |
| Prompt hardening — hallucination and confidence | 40 min |
| Evals — 12 test cases | 60 min |
| README and TRADEOFFS.md | 30 min |
| **Total** | **~5 hrs 30 min** |