"""English Streamlit workbench for the frozen QMLB4 services and approved results."""
import os
from html import escape

import altair as alt
import pandas as pd
import streamlit as st

from qmlb4.classifiers import METHODS
from qmlb4.services import analyze_answer, classify_question, dataset_overview
from qmlb4.services.results import discover_runs, load_run
from qmlb4.services.workbench import (
    ANSWER_RUN, QUESTION_RUN, answer_inputs, answer_sections, friendly_status, official_run, question_inputs,
    remote_answer, remote_question, request_error,
)

PAGES = {
    "overview": "Overview", "classify": "Question Classification",
    "answer": "Answer Analysis", "compare": "Method Comparison", "results": "Experiment Results",
}
ANSWER_METHODS = ("Label Matching", "Qwen Answer Analyzer v2")
ANSWER_NAMES = {"label_matching": ANSWER_METHODS[0], "qwen_v2": ANSWER_METHODS[1]}

st.set_page_config(page_title="QMLB4 Assessment Lab", page_icon="📚", layout="wide")
st.html("""<style>
:root { color-scheme: light; }
.stApp { background: #f5f8fc; color: #172a43; }
[data-testid="stHeader"] { background: #f5f8fc; }
[data-testid="stAppDeployButton"] { display:none; }
[data-testid="stMainBlockContainer"] { max-width: 1230px; padding-top: 2.6rem; }
[data-testid="stSidebar"] { background: #122541; }
[data-testid="stSidebar"] p, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] span {
 color: #e0eafa !important;
}
h1, h2, h3 { letter-spacing: -.025em; color: #142942 !important; }
[data-testid="stSidebar"] h2 { color: white !important; }
[data-testid="stMetric"] {
 background:white; padding: 14px 17px; border: 1px solid #dfe7ef;
 border-radius: 12px; box-shadow: 0 3px 12px #20314707;
}
[data-testid="stMetricValue"] { font-size: 1.65rem; }
[data-testid="stMetricValue"] > div { white-space: normal; overflow-wrap: anywhere; }
.alignment-card { background:white; padding: 14px 17px; border: 1px solid #dfe7ef;
 border-radius:12px; min-height:92px; }
.alignment-card span { display:block; font-size:.875rem; color:#263547; margin-bottom:.45rem; }
.alignment-card strong { display:block; font-weight:500; line-height:1.22; font-size:1.34rem; color:#172a43; }
.source-text { margin: 0; white-space: pre-wrap; overflow-wrap: anywhere; max-height: 340px;
 overflow: auto; line-height: 1.55; color: #172a43; }
[data-testid="stVerticalBlockBorderWrapper"] { background: white; border-radius: 12px; }
.stButton button[kind="primary"], .stFormSubmitButton button[kind="primary"] {
 background:#07695e; border-color:#07695e; color:white;
}
[data-testid="stSidebar"] input { accent-color: #52d1bd; }
</style>""")

st.sidebar.header("QMLB4")
st.sidebar.caption("Assessment Lab")
initial = st.query_params.get("page", "overview")
page = st.sidebar.radio("Workspace", list(PAGES), index=list(PAGES).index(initial) if initial in PAGES else 0,
                        format_func=PAGES.get)
offline = st.sidebar.toggle("Offline demo", value=True, help="Replay archived examples without contacting Qwen.")
st.sidebar.divider()
st.sidebar.caption("Frozen methods · reviewed experiment archives")


def show_status(status, explanation=""):
    label = friendly_status(status)
    message = explanation if explanation.lower().startswith(label.lower()) else (
        f"{label}. {explanation}" if explanation else label)
    if status == "ok":
        st.success(label)
    elif status in ("failed", "invalid_input"):
        st.error(message)
    else:
        st.warning(message)


def show_question(result):
    st.metric("Bloom Label", result["prediction"] or "Unavailable")
    show_status(result["status"], result["rationale"] if result["status"] != "ok" else "")
    st.markdown("**Evidence**")
    if result["evidence"]:
        st.code(result["evidence"], language=None, wrap_lines=True)
    else:
        st.caption("No locatable evidence.")
    if result["status"] == "ok":
        st.markdown("**Rationale**")
        st.write(result["rationale"])


def show_answer(raw):
    status = raw["evidence_status"]
    a, b = st.columns(2)
    a.metric("Answer Bloom", raw["demonstrated_bloom"] or "Unavailable")
    alignment = raw["alignment_status"]
    shown = {"demonstrates": "Demonstrates", "partly_demonstrates": "Partly demonstrates",
             "does_not_demonstrate": "Does not demonstrate"}.get(alignment, "Unavailable")
    b.html('<div class="alignment-card"><span>Alignment</span><strong>' +
           escape(shown) + '</strong></div>')
    show_status(status)
    st.markdown("**Evidence**")
    if raw["evidence"]:
        st.code(raw["evidence"], language=None, wrap_lines=True)
    else:
        st.caption("No locatable answer evidence.")
    rationale, feedback = answer_sections(raw["rationale"])
    st.markdown("**Rationale**")
    st.write(rationale or "Unavailable")
    st.markdown("**Feedback**")
    st.write(feedback or "Unavailable")


def show_input(inp, answer=False):
    with st.container(border=True):
        st.markdown("**Question**")
        st.html('<div class="source-text">' + escape(inp["Question"]) + '</div>')
        context = inp.get("Context", inp.get("Question Context"))
        if context:
            with st.expander("Context", expanded=True):
                st.html('<div class="source-text">' + escape(context) + '</div>')
        if answer:
            st.markdown("**Submitted answer**")
            st.html('<div class="source-text">' + escape(inp["Reference Answer"]) + '</div>')


def live_permission():
    if not os.environ.get("QWEN_API_KEY", "").strip():
        st.error("Qwen API key is unavailable. Configure QWEN_API_KEY in the server environment.")
        return False
    return True


def replay_question():
    rows = official_run(QUESTION_RUN)["rows"]
    valid = next(q["Question ID"] for q in rows if q["status"] == "ok" and q["model_name"] == "Verb Rule"
                 and all(any(r["status"] == "ok" and r["Question ID"] == q["Question ID"] and r["model_name"] == m
                             for r in rows) for m in METHODS))
    method = st.selectbox("Classification method", METHODS, index=2)
    st.caption(f"Saved Phase 9-R result · {valid} · no new prediction")
    left, right = st.columns([1.13, 1])
    with left:
        show_input(question_inputs()[valid])
    with right, st.container(border=True):
        show_question(next(r for r in rows if r["Question ID"] == valid and r["model_name"] == method))


def replay_answer():
    events = official_run(ANSWER_RUN)["journal"]
    available = [e for e in events if e["event"] == "completed" and e["prediction"]["evidence_status"] == "ok"]
    preferred = available[0]
    method = st.selectbox("Answer analysis method", ANSWER_METHODS, index=1)
    st.caption(f"Saved Phase 10C result · {preferred['case_id']} · no new analysis")
    selected = preferred if method == ANSWER_METHODS[1] else next(
        e for e in events if e["event"] == "baseline" and e["case_id"] == preferred["case_id"])
    left, right = st.columns([1.13, 1])
    with left:
        show_input(answer_inputs()[preferred["case_id"]], answer=True)
    with right, st.container(border=True):
        show_answer(selected["prediction"])


def interactive(answer=False):
    methods = ANSWER_METHODS if answer else METHODS
    key = "answer" if answer else "classification"
    method = st.selectbox("Method", methods, key=f"{key}_method")
    remote = method.startswith("Qwen")
    left, right = st.columns([1.13, 1])
    with left, st.form(f"{key}_form"):
        question = st.text_area("Question", placeholder="Paste an English assessment question", height=110)
        context = st.text_area("Context (optional)", placeholder="Add the task's constraints, diagram description, or code")
        response = st.text_area("Answer", placeholder="Paste the answer to assess", height=110) if answer else ""
        if remote:
            st.caption("This button authorizes one request. Reloading the page sends nothing.")
        submit = st.form_submit_button("Run one Qwen request" if remote else (
            "Analyze answer" if answer else "Classify question"), type="primary")
    signature = (method, question, context, response)
    result_key = f"result_{key}"
    with right, st.container(border=True):
        if submit:
            st.session_state.pop(result_key, None)
            if not question.strip() or (answer and not response.strip()):
                st.error("Enter a question and an answer." if answer else "Enter a question.")
            elif not remote or live_permission():
                with st.spinner("Analyzing…" if answer else "Classifying…"):
                    if answer:
                        if remote:
                            result, trace = remote_answer(question, response, context or None)
                        else:
                            result, trace = analyze_answer(question, response, context or None)
                        output = {"demonstrated_bloom": result.demonstrated_bloom.value if result.demonstrated_bloom else "",
                                  "evidence_status": result.evidence_status.value, "evidence": result.evidence,
                                  "alignment_status": result.alignment_status.value, "rationale": result.rationale}
                        if remote and result.evidence_status.value == "failed":
                            output["rationale"] = request_error(trace)
                    else:
                        if remote:
                            result, trace = remote_question(question, context or None, method)
                        else:
                            result = classify_question(question, context or None, method=method)
                        output = {"prediction": result.predicted_bloom.value if result.predicted_bloom else "",
                                  "evidence": result.evidence, "rationale": result.rationale,
                                  "status": result.status.value}
                        if remote and result.status.value == "failed":
                            output["rationale"] = request_error(trace)
                    st.session_state[result_key] = (signature, output)
        saved = st.session_state.get(result_key)
        if saved and saved[0] == signature:
            (show_answer if answer else show_question)(saved[1])
        elif not submit:
            st.caption("Submit the form to see the result here.")


def heatmap(matrix):
    values = [{"Reference": label, "Prediction": col.replace("_", " "), "Count": n}
              for label, numbers in zip(matrix["true_rows"], matrix["counts"], strict=True)
              for col, n in zip(matrix["prediction_columns"], numbers, strict=True)]
    base = alt.Chart(pd.DataFrame(values)).encode(
        x=alt.X("Prediction:N", sort=[c.replace("_", " ") for c in matrix["prediction_columns"]],
                axis=alt.Axis(labelAngle=-30)), y=alt.Y("Reference:N", sort=matrix["true_rows"]))
    chart = base.mark_rect(cornerRadius=4).encode(
        color=alt.Color("Count:Q", scale=alt.Scale(scheme="tealblues")), tooltip=["Reference", "Prediction", "Count"])
    labels = base.mark_text(fontSize=12).encode(
        text="Count:Q", color=alt.condition(alt.datum.Count > max(v["Count"] for v in values)*.55,
                                           alt.value("white"), alt.value("#152d43")))
    st.altair_chart((chart + labels).properties(height=280), width="stretch")


def percent(value):
    return f"{value:.1%}" if value is not None else "Unavailable"


def display_scope(value):
    if value in ("DSA", "COA", "OS", "CN"):
        return value
    return "AI-enhanced" if value == "ai_generated" else value.replace("_", " ").capitalize()


def experiment():
    selected = st.selectbox("Archived experiment", [QUESTION_RUN, ANSWER_RUN, "Earlier saved runs"],
                            index={"answer": 1, "history": 2}.get(st.query_params.get("run"), 0))
    if selected == "Earlier saved runs":
        runs, _ = discover_runs()
        if not runs:
            st.info("No earlier runs are available in this workspace.")
            return
        run = load_run(runs[st.selectbox("Run", list(runs))])
        st.caption("Archived candidate-label agreement · " + run["cohort"].title())
        values = run["metrics"]
        st.dataframe([{"Method": m, "Accuracy": percent(v["accuracy"]), "Macro-F1": f"{v['macro_f1']:.3f}",
                       "Coverage": percent(v["coverage"]), "Questions": v["total"]} for m, v in values.items()],
                     hide_index=True, width="stretch")
        method = st.selectbox("Method details", list(values))
        value = values[method]
        matrix, classes = st.tabs(["Confusion matrix", "Per-class metrics"])
        with matrix:
            heatmap(value["confusion_matrix"])
        with classes:
            st.dataframe(pd.DataFrame.from_dict(value["per_class"], orient="index"), width="stretch")
        st.download_button("Download archived predictions", run["prediction_bytes"], "predictions.csv", mime="text/csv")
        return
    run = official_run(selected)
    value = run["summary"]
    if selected == QUESTION_RUN:
        subsets = value["test"][next(iter(value["test"]))]
        scope = st.radio("Cohort", list(subsets), horizontal=True, format_func=display_scope)
        scores = {m: v[scope] for m, v in value["test"].items()}
        overview = [{"Method": m, "Accuracy": percent(v["accuracy"]), "Macro-F1": f"{v['macro_f1']:.3f}",
                    "Coverage": percent(v["coverage"]), "Questions": v["total"]} for m, v in scores.items()]
        st.caption("180 identical Test IDs · agreement with frozen candidate labels")
    else:
        method_scores = value["methods"]
        scope = st.radio("Cohort", list(method_scores["qwen_v2"]), horizontal=True,
                         format_func=display_scope)
        field = st.radio("Measured field", ["answer_bloom", "alignment"], horizontal=True,
                         format_func=lambda s: s.replace("_", " ").title())
        scores = {ANSWER_NAMES[m]: v[scope][field] for m, v in method_scores.items()}
        overview = [{"Method": m, "Valid-reference match": percent(v["overall_valid_reference_match"]),
                     "Joint-known agreement": percent(v["joint_agreement"]),
                     "Macro-F1": f"{v['macro_f1_fixed']:.3f}", "Coverage": percent(v["prediction_coverage"]),
                     "Cases": v["total"]} for m, v in scores.items()]
        st.caption("36 Test cases · agreement with AI-assisted review and user adjudication")
    st.dataframe(overview, width="stretch", hide_index=True)
    method = st.selectbox("Method details", list(scores), index=len(scores)-1)
    chosen = scores[method]
    zero = chosen.get("zero_support", chosen.get("unsupported_labels", []))
    if zero:
        st.caption("Zero reference support: " + ", ".join(zero))
    matrix, classes = st.tabs(["Confusion matrix", "Per-class metrics"])
    with matrix:
        heatmap(chosen["confusion_matrix"])
    with classes:
        st.dataframe(pd.DataFrame.from_dict(chosen["per_class"], orient="index"), width="stretch")
    a, b = st.columns(2)
    a.download_button("Download archived metrics", run["metrics_bytes"], "metrics_and_audit.json",
                      mime="application/json")
    b.download_button("Download archived predictions", run["predictions_bytes"], "predictions.csv", mime="text/csv")


def comparison():
    selected = st.radio("Compare saved outcomes", [QUESTION_RUN, ANSWER_RUN], horizontal=True)
    run = official_run(selected)
    id_key = "Question ID" if selected == QUESTION_RUN else "case_id"
    differing = st.checkbox("Show different outcomes only", value=True)
    buckets = {}
    for row in run["rows"]:
        buckets.setdefault(row[id_key], []).append(row)
    ids = [cid for cid, rows in buckets.items() if not differing or (len({
           (r["prediction"], r["status"]) if selected == QUESTION_RUN else
           (r["answer_bloom"], r["alignment"], r["alignment_state"]) for r in rows}) > 1)]
    if not ids:
        st.info("No matching cases.")
        return
    cid = st.selectbox("Case", ids)
    if selected == QUESTION_RUN:
        show_input(question_inputs()[cid])
        st.caption("Candidate Bloom Label: " + buckets[cid][0]["candidate_label"])
        by_method = {r["model_name"]: r for r in buckets[cid]}
        st.dataframe([{"Method": name, "Bloom Label": r["prediction"] or "Unavailable",
                       "Status": friendly_status(r["status"])} for name,r in by_method.items()],
                     hide_index=True, width="stretch")
        for i, col in enumerate(st.columns(2)):
            with col, st.container(border=True):
                name = st.selectbox("Compare details" if i == 0 else "With", list(by_method),
                                    index=i, key=f"compare_detail_{i}")
                show_question(by_method[name])
    else:
        show_input(answer_inputs()[cid], answer=True)
        for col, event in zip(st.columns(2), [e for e in run["journal"]
                              if e.get("case_id") == cid and e["event"] in ("baseline", "completed")], strict=True):
            with col, st.container(border=True):
                st.markdown("**" + ANSWER_NAMES[event["method"]] + "**")
                show_answer(event["prediction"])


st.title(PAGES[page])
try:
    if page == "overview":
        st.write("Inspect a question’s cognitive demand, analyze an answer, or explore the frozen Test results.")
        summary = dataset_overview()
        for col, label, value in zip(st.columns(4), ["Questions", "Source groups", "Bloom levels", "Courses"],
                                     [summary["rows"], summary["groups"], 6, 4], strict=True):
            col.metric(label, value)
        left, right = st.columns([1.15, 1])
        with left, st.container(border=True):
            st.subheader("Question partitions")
            counts = pd.DataFrame(summary["counts"]["Split"].items(), columns=["Split", "Questions"])
            st.altair_chart(alt.Chart(counts).mark_bar(color="#137c78", cornerRadiusEnd=6).encode(
                x="Questions:Q", y=alt.Y("Split:N", sort=["train", "dev", "test"]),
                tooltip=["Split", "Questions"]).properties(height=180), width="stretch")
        with right, st.container(border=True):
            st.subheader("Approved Test results")
            st.markdown("**Question classification**  \nFour frozen methods on 180 questions.")
            st.markdown("**Answer cognition**  \nLabel Matching and contextual Qwen v2 on 36 answers.")
            st.caption("Question labels and AI-assisted answer references are evaluation judgments.")
    elif page == "classify":
        if offline:
            replay_question()
        else:
            interactive()
    elif page == "answer":
        if offline:
            replay_answer()
        else:
            interactive(answer=True)
    elif page == "compare":
        comparison()
    else:
        experiment()
except (OSError, ValueError, KeyError, StopIteration) as error:
    if isinstance(error, ValueError) and str(error) == "Approved archive hash mismatch":
        st.error("The approved experiment archive failed its integrity check.")
    elif isinstance(error, FileNotFoundError) and str(error).startswith("Missing "):
        st.error(str(error) + ". Restore it to the documented project location.")
    elif isinstance(error, FileNotFoundError):
        st.error("A required local artifact is missing. See the README for the expected locations.")
    else:
        st.error("This local artifact is unavailable or invalid. Check the reviewed archives and frozen CSV.")
