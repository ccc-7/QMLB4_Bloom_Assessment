"""Streamlit rendering for read-only result services."""
import streamlit as st
import pandas as pd
from qmlb4.services.results import discover_runs,load_run,linked_questions,comparison_ids

def render_results(comparison=False):
    st.warning("Exploratory agreement with candidate labels")
    runs,messages=discover_runs()
    for message in messages: st.warning(message)
    if not runs:
        st.info("No complete local experiment runs found (report.json and predictions.csv required).")
        return
    run_id=st.selectbox("Run ID",list(runs),key="selected_run")
    try: run=load_run(runs[run_id])
    except (OSError,ValueError,TypeError,KeyError) as exc:
        st.error("Cannot display this run: "+str(exc));return
    for message in run['warnings']: st.warning(message)
    st.write("Cohort: "+run['cohort'])
    st.write("Dataset SHA-256: "+(run['dataset_hash'] or 'Unavailable'))
    st.write("Recorded label status: "+str(run['report'].get('label_status','Unavailable; candidate labels assumed')))
    st.download_button("Download report.json",data=run['report_bytes'],file_name=run_id+'_report.json',mime='application/json')
    st.download_button("Download predictions.csv",data=run['prediction_bytes'],file_name=run_id+'_predictions.csv',mime='text/csv')
    if not comparison:
        table=[]
        for name,m in run['metrics'].items():
            matched=sum(r['status']=='ok' and r['prediction']==r['candidate_label'] for r in run['by_method'][name].values())
            table.append(dict(Method=name,Matches=matched,Total=m['total'],Accuracy=m['accuracy'],
                **{'Macro-F1':m['macro_f1']},Coverage=m['coverage'],Failed=m['status_counts']['failed'],
                Abstained=m['status_counts']['abstained'],Invalid=m['status_counts']['invalid_input']))
        st.dataframe(pd.DataFrame(table),hide_index=True)
        name=st.selectbox("Method details",run['methods'])
        m=run['metrics'][name]
        st.caption("Row-derived metrics; all cohort rows are in the denominator. Undefined ratios are zero.")
        st.dataframe(pd.DataFrame.from_dict(m['per_class'],orient='index'))
        cm=m['confusion_matrix']
        st.write("Confusion matrix: true labels in rows; predictions in columns")
        st.dataframe(pd.DataFrame(cm['counts'],index=cm['true_rows'],columns=cm['prediction_columns']))
        if "by_source" in m:
            st.subheader("Results by question source")
            st.caption("Supported-class Macro-F1 averages classes with at least one candidate label in the subset.")
            st.dataframe(pd.DataFrame([
                {"Source": kind.replace("_", " ").capitalize(), "Total": stats["total"],
                 "Accuracy": stats["accuracy"], "Coverage": stats["coverage"],
                 "Six-class Macro-F1": stats["macro_f1"],
                 "Supported-class Macro-F1": stats["macro_f1_supported"],
                 "Classes with zero support": ", ".join(stats["unsupported_labels"])}
                for kind, stats in m["by_source"].items()
            ]), hide_index=True)
    else:
        only=st.checkbox("Only questions where methods disagree",value=False,key='disagreements_only')
        ids=comparison_ids(run,only)
        if not ids: st.info("No questions match this filter.");return
        qid=st.selectbox("Question ID",ids,key='comparison_question')
        linked,message=linked_questions(run)
        if message: st.warning(message)
        if qid in linked:
            st.markdown("**Question**");st.write(linked[qid]['Question'])
            if linked[qid]['Question Context']:
                st.markdown("**Context**");st.write(linked[qid]['Question Context'])
        st.write("Candidate label (not human gold): "+run['by_method'][run['methods'][0]][qid]['candidate_label'])
        for name,bucket in run['by_method'].items():
            row=bucket[qid]
            st.subheader(name)
            st.write("Prediction: "+(row['prediction'] or 'Unavailable')+" | Status: "+row['status'])
            st.markdown("**Evidence**")
            if row['evidence']: st.code(row['evidence'],language=None)
            else: st.write("No evidence recorded.")
            st.markdown("**Rationale**");st.write(row['rationale'] or 'No rationale recorded.')
