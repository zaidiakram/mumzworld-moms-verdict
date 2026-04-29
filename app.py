import streamlit as st
from verdict import get_verdict
from demo_cases import EXAMPLES


if "product" not in st.session_state:
    st.session_state["product"] = ""
if "reviews" not in st.session_state:
    st.session_state["reviews"] = ""

# ── Page config ───────
st.set_page_config(
    page_title="Moms Verdict | Mumzworld",
    page_icon="👶",
    layout="wide"
)

st.title("👶 Moms Verdict")
st.caption(
    "Product reviews → bilingual verdict · "
    "EN + AR · Schema-validated · Uncertainty-aware"
)
st.divider()

# ── Sidebar ───────
with st.sidebar:
    st.subheader("Load Example")
    choice = st.selectbox("Test case", list(EXAMPLES.keys()))

    if st.button("Load Example", use_container_width=True):
        st.session_state["product"] = EXAMPLES[choice]["name"]
        st.session_state["reviews"] = EXAMPLES[choice]["reviews"]
        st.rerun()

# ── Inputs ────────────────────────────────────────────────────
product = st.text_input(
    "Product Name",
    value=st.session_state["product"],
    placeholder="e.g. Chicco Polly Magic Relax High Chair"
)

reviews = st.text_area(
    "Paste Reviews (one per line)",
    value=st.session_state["reviews"],
    height=200,
    placeholder="Paste customer reviews here..."
)

# Review count indicator
count = len([r for r in reviews.strip().split("\n") if r.strip()])
if count > 0:
    if count < 3:
        st.warning(f"⚠️ Only {count} review — confidence will be low")
    elif count < 8:
        st.info(f"ℹ️ {count} reviews — medium confidence")
    else:
        st.success(f"✅ {count} reviews — good confidence")

st.divider()

# ── Generate ──
if st.button("Generate Moms Verdict", type="primary", use_container_width=True):

    if not reviews.strip():
        st.error("Reviews paste karo.")
        st.stop()

    with st.spinner("Analyzing reviews..."):
        try:
            result = get_verdict(product, reviews)
        except Exception as e:
            st.error(f"Error: {e}")
            st.stop()

    st.success("✅ Schema valid")

    conf     = float(result.get("confidence_score", 0))
    conf_pct = int(conf * 100)
    emoji    = "🟢" if conf_pct >= 70 else "🟡" if conf_pct >= 40 else "🔴"

    st.subheader(f"Confidence: {emoji} {conf_pct}%")
    st.progress(conf)
    st.divider()

    tab_en, tab_ar, tab_json = st.tabs([
        "English",
        "Arabic — حكم الأمهات",
        "📄 Raw JSON"
    ])

    # ── English tab ───────────────────────────────────────────
    with tab_en:
        en = result["english"]

        st.subheader("Summary")
        st.write(en.get("summary", "Insufficient data."))

        c1, c2, c3 = st.columns(3)
        c1.metric("⭐ Overall", f"{en['overall_rating']}/5"    if en.get("overall_rating")    else "—")
        c2.metric("💰 Value",   f"{en['value_for_money']}/5"   if en.get("value_for_money")   else "—")
        c3.metric("🛡️ Safety",  f"{en['safety_perception']}/5" if en.get("safety_perception") else "—")

        st.divider()

        col1, col2 = st.columns(2)
        with col1:
            st.subheader("✅ What Moms Love")
            pros = en.get("pros", [])
            if pros:
                for p in pros:
                    st.write(f"• {p}")
            else:
                st.caption("No pros found in reviews.")

        with col2:
            st.subheader("⚠️ Watch Out For")
            cons = en.get("cons", [])
            if cons:
                for c in cons:
                    st.write(f"• {c}")
            else:
                st.caption("Not enough reviews to identify concerns.")

        ages = en.get("age_suitability", [])
        if ages:
            st.divider()
            st.subheader("👶 Age Suitability")
            cols = st.columns(len(ages))
            for i, age in enumerate(ages):
                cols[i].success(age)

        st.divider()
        st.subheader("🔍 What We Don't Know")
        # FIX: model kabhi kabhi list return karta hai string ki jagah
        gaps = en.get("information_gaps", "")
        if isinstance(gaps, list):
            gaps = " ".join(gaps)
        st.info(gaps or "No gaps identified.")

    # ── Arabic tab ────────────────────────────────────────────
    with tab_ar:
        ar = result["arabic"]

        st.subheader("الملخص")
        st.write(ar.get("summary", "بيانات غير كافية."))

        st.divider()

        col1, col2 = st.columns(2)
        with col1:
            st.subheader("✅ ما تحبه الأمهات")
            for p in ar.get("pros", []):
                st.write(f"• {p}")
        with col2:
            st.subheader("⚠️ انتبهي إلى")
            ar_cons = ar.get("cons", [])
            if ar_cons:
                for c in ar_cons:
                    st.write(f"• {c}")
            else:
                st.caption("لا توجد مخاوف واضحة في المراجعات المتاحة.")

        ar_ages = ar.get("age_suitability", [])
        if ar_ages:
            st.divider()
            st.subheader("👶 الفئات العمرية")
            cols = st.columns(len(ar_ages))
            for i, age in enumerate(ar_ages):
                cols[i].success(age)

        st.divider()
        st.subheader("🔍 ما لا نعرفه")
        # FIX: same fix for Arabic gaps
        ar_gaps = ar.get("information_gaps", "")
        if isinstance(ar_gaps, list):
            ar_gaps = " ".join(ar_gaps)
        st.info(ar_gaps or "لا توجد ثغرات.")

    # ── JSON tab ──────────────────────────────────────────────
    with tab_json:
        st.json(result)