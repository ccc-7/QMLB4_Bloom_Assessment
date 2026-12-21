"""Run from the repository root: python -m streamlit run app.py."""
import streamlit as st
from qmlb4.classifiers import METHODS
from qmlb4.services import dataset_overview, classify_question
from qmlb4.contracts import Status

st.set_page_config(page_title="QMLB4", layout="centered")
st.title("QMLB4 Bloom Assessment")
st.caption("Automatic classification of written assessments based on the Bloom taxonomy.")
st.warning("Candidate labels are not human gold labels. Structural validation is not semantic review.")
page = st.sidebar.radio("Navigation", ["Question Classification", "Answer Cognition Analysis",
    "Model Comparison", "Dataset Statistics", "Experiment Results"], index=3)
if page == "Dataset Statistics":
    try:
        summary = dataset_overview()
        st.metric("Candidate records", summary["rows"])
        st.metric("Groups", summary["groups"])
        st.json(summary)
    except (OSError, ValueError) as exc:
        st.error(f"Dataset unavailable or invalid: {exc}")
elif page == "Question Classification":
    st.subheader("Question Classification")
    method = st.selectbox("Classification method", METHODS, key="question_method")
    st.caption("Final configuration · Phase 8C")
    st.caption("Confidence is unavailable because these methods are not calibrated.")
    with st.form("question_classification"):
        question = st.text_area("Question", key="question")
        context = st.text_area("Context (optional)", key="context")
        enabled = st.checkbox("Enable real Qwen call on this submission (at most one attempt)", key="question_http") if method.startswith("Qwen") else False
        submitted = st.form_submit_button("Classify question")
    signature = (method, question, context, enabled)
    if submitted:
        result = classify_question(question, context or None, method=method, allow_http=enabled)
        st.session_state["question_result"] = (signature, result)
    saved = st.session_state.get("question_result")
    if saved and saved[0] == signature:
        result = saved[1]
        st.write("Submitted method: " + saved[0][0])
        if result.status == Status.OK:
            st.success(f"Bloom: {result.predicted_bloom.value}")
            st.markdown("**Evidence**")
            st.code(result.evidence, language=None)
            st.markdown("**Rationale**")
            st.write(result.rationale)
        elif result.status == Status.INVALID_INPUT:
            st.error(result.rationale)
        elif result.status == Status.ABSTAINED:
            st.warning(result.rationale)
        else:
            st.error("Classification failed. Please try again.")
elif page == "Answer Cognition Analysis":
    from qmlb4.services import analyze_answer
    st.subheader("Answer Cognition Analysis")
    method = st.selectbox("Method", ["Label matching baseline", "Qwen contextual analysis"], key="answer_method")
    st.caption("Prototype: label agreement is a weak proxy; contextual Qwen results require validation. Baseline may abstain on declarative answers.")
    with st.form("answer_analysis"):
        aq = st.text_area("Question", key="answer_question")
        ac = st.text_area("Context (optional)", key="answer_context")
        aa = st.text_area("Reference Answer", key="reference_answer")
        enabled = st.checkbox("Enable real Qwen call on this submission (at most one attempt)", key="answer_http") if method == "Qwen contextual analysis" else False
        submit = st.form_submit_button("Analyze answer")
    signature = (method, aq, ac, aa, enabled)
    if submit:
        result, trace = analyze_answer(aq, aa, ac or None, method=method, allow_http=enabled)
        st.session_state["answer_result"] = (signature, result, trace)
    saved = st.session_state.get("answer_result")
    if saved and saved[0] == signature:
        result, trace = saved[1:]
        st.write("Method: " + method)
        st.write("Status: " + result.evidence_status.value)
        st.caption("Status refers to evidence availability, not certainty of Answer Bloom. Alignment can remain available independently.")
        st.write("Answer Bloom: " + (result.demonstrated_bloom.value if result.demonstrated_bloom else "Unavailable"))
        st.markdown("**Evidence**")
        if result.evidence: st.code(result.evidence, language=None)
        else: st.write("No locatable answer evidence.")
        st.write("Alignment: " + result.alignment_status.value)
        st.markdown("**Rationale and feedback**")
        st.write(result.rationale)
        if trace:
            with st.expander("Request diagnostics"):
                st.json(trace)
elif page in ("Model Comparison", "Experiment Results"):
    from qmlb4.result_views import render_results
    st.subheader(page)
    render_results(comparison=page == "Model Comparison")
