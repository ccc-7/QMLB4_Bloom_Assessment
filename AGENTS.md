# QMLB4 development rules

- Reuse the existing Anaconda bloom environment (Python 3.11). Inspect before installing.
- Never modify data/source CSV files, fill blank Answer Bloom, or silently relabel data.
- Candidate labels, including Codex labels, are not human gold. Structural checks are not semantic review.
- Keep the six Bloom labels and prescribed 14-column schema exact; use Analyse.
- Enforce Group ID isolation across train/dev/test before any future training or evaluation.
- All future experiment records and reports must state candidate label status.
- Use contracts.py for all four classifiers; answer analysis stays independent.
- Keep algorithms outside Streamlit; route application work through services.
- Do not call APIs, train models, generate questions, commit, push or set remotes without authorization.
- Keep raw data, private materials, secrets and experiment caches ignored.
- Record incomplete work honestly in PROJECT_STATUS.md. Do not copy old repository history or workflows.
- Run: python -m unittest discover -s tests -v
