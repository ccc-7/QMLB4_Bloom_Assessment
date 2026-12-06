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
    st.caption("Method: Verb Rule. Confidence is unavailable because the rules are not calibrated.")
    with st.form("question_classification"):
        question = st.text_area("Question", key="question")
        context = st.text_area("Context (optional)", key="context")
        submitted = st.form_submit_button("Classify question")
    if submitted:
        # Render the result of this submission in the same script run.
        result = classify_question(question, context or None)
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
elif page == "Model Comparison":
    st.write("Planned methods", list(METHODS))
    st.info("Verb Rule is available in Question Classification. Other methods and the comparison protocol are TODO. No performance results yet.")
else:
    st.info("TODO: this feature is not implemented in the initialization milestone.")
