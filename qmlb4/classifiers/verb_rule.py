"""Conservative, deterministic directive rules; never reads dataset labels.

Clause-leading directives and explicit definition/comparison questions are candidates.
Context can resolve the overloaded verb 'evaluate',
but cannot supply an instruction absent from the question. Unknown constructions
abstain. Multiple levels abstain rather than selecting the highest Bloom level.
"""
import re
from qmlb4.contracts import Bloom, QuestionPrediction, Status

_RULES = {
    "define": (Bloom.REMEMBER, "recalling a definition"),
    "list": (Bloom.REMEMBER, "recalling named items"),
    "name": (Bloom.REMEMBER, "recalling a name"),
    "recall": (Bloom.REMEMBER, "retrieving learned information"),
    "enumerate": (Bloom.REMEMBER, "recalling named items"),
    "explain": (Bloom.UNDERSTAND, "explaining meaning or behavior"),
    "summarise": (Bloom.UNDERSTAND, "summarising meaning"),
    "summarize": (Bloom.UNDERSTAND, "summarising meaning"),
    "describe": (Bloom.UNDERSTAND, "describing meaning or behavior"),
    "paraphrase": (Bloom.UNDERSTAND, "restating meaning"),
    "calculate": (Bloom.APPLY, "executing a calculation"),
    "compute": (Bloom.APPLY, "executing a computation"),
    "trace": (Bloom.APPLY, "executing a supplied procedure step by step"),
    "apply": (Bloom.APPLY, "using a learned procedure"),
    "simulate": (Bloom.APPLY, "executing a specified process"),
    "analyse": (Bloom.ANALYSE, "examining parts and relationships"),
    "analyze": (Bloom.ANALYSE, "examining parts and relationships"),
    "compare": (Bloom.ANALYSE, "examining relationships between alternatives"),
    "contrast": (Bloom.ANALYSE, "examining differences between alternatives"),
    "justify": (Bloom.EVALUATE, "supporting a judgment with reasons"),
    "critique": (Bloom.EVALUATE, "judging strengths and weaknesses"),
    "appraise": (Bloom.EVALUATE, "making an assessment"),
    "design": (Bloom.CREATE, "producing a design"),
    "create": (Bloom.CREATE, "producing a new artifact"),
    "devise": (Bloom.CREATE, "producing a proposed solution"),
    "invent": (Bloom.CREATE, "producing a novel solution"),
}
# Segment boundaries permit separate instructions while keeping the original text intact.
_BOUNDARY = re.compile(r"[.!?;\n]+|,\s*|\b(?:and|then)\s+", re.I)
_PREFIX = re.compile(r"^\s*(?:(?:\([a-z0-9]+\)|[a-z0-9]+[.)])\s*)?"
                     r"(?:(?:please|(?:can|could|would) you|you must|you should|"
                     r"you are (?:asked|required) to|your task is to)\s+)?"
                     r"(?P<verb>[a-z]+)\b", re.I)
_SCENARIO_PREFIX = re.compile(r"^\s*(?:given|assuming|using|based on)\b", re.I)
_QUESTION_RULES = (
    (re.compile(r"^\s*what is the definition of\s+\S", re.I),
     Bloom.REMEMBER, "recalling a definition"),
    (re.compile(r"^\s*what (?:is the difference|are the differences) between\s+\S", re.I),
     Bloom.ANALYSE, "examining differences between alternatives"),
)
_NUMERIC = re.compile(r"\b(?:expression|numeric|numerical|arithmetic)\b", re.I)
_JUDGMENT = re.compile(r"\b(?:criteria|trade-offs|tradeoffs|suitability|strengths|weaknesses)\b", re.I)

class VerbRuleClassifier:
    """A limited linguistic baseline, not a calibrated cognitive-level model."""

    def predict(self, question: str, context: str | None = None) -> QuestionPrediction:
        if not isinstance(question, str) or not question.strip():
            return QuestionPrediction(None, None, "", "Enter a non-blank question.", Status.INVALID_INPUT)
        if context is not None and not isinstance(context, str):
            return QuestionPrediction(None, None, "", "Context must be text when supplied.", Status.INVALID_INPUT)
        hits = []
        ambiguous = False
        start = 0
        spans = []
        separator = ""
        for boundary in _BOUNDARY.finditer(question):
            spans.append((start, boundary.start(), separator))
            separator = boundary.group()
            start = boundary.end()
        spans.append((start, len(question), separator))
        active_directive = False
        previous_clause = ""
        for begin, end, separator in spans:
            clause = question[begin:end]
            # A conjunction/list within background prose must not become a command.
            linked = bool(re.match(r"(?:and|then)\b|,", separator.strip(), re.I))
            scenario = separator.lstrip().startswith(",") and _SCENARIO_PREFIX.match(previous_clause)
            if linked and not active_directive and not scenario:
                previous_clause = clause
                continue
            if not linked:
                active_directive = False
            previous_clause = clause
            for pattern, bloom, reason in _QUESTION_RULES:
                if pattern.match(clause):
                    hits.append((bloom, clause.strip(), reason))
                    active_directive = True
                    break
            match = _PREFIX.match(clause)
            if not match:
                continue
            verb = match.group("verb").lower()
            if verb == "evaluate":
                active_directive = True
                # Evaluate may mean calculation or judgment. Contradictory cues abstain.
                cues = clause + " " + (context or "")
                numeric, judgment = bool(_NUMERIC.search(cues)), bool(_JUDGMENT.search(cues))
                if numeric == judgment:
                    ambiguous = True
                    continue
                rule = (Bloom.APPLY, "evaluating a numerical expression") if numeric else (
                    Bloom.EVALUATE, "making a judgment against criteria")
            else:
                rule = _RULES.get(verb)
            if rule is not None:
                active_directive = True
                # Preserve exact capitalization and spacing in the evidence substring.
                evidence = clause[match.start("verb"):].rstrip()
                hits.append((rule[0], evidence, rule[1]))
        if ambiguous or len({hit[0] for hit in hits}) > 1:
            return QuestionPrediction(None, None, "",
                "Abstained: ambiguous or conflicting requested actions cannot be resolved reliably.", Status.ABSTAINED)
        if not hits:
            return QuestionPrediction(None, None, "",
                "Abstained: no supported directive or question form was found.", Status.ABSTAINED)
        bloom, evidence, reason = hits[0]
        return QuestionPrediction(bloom, None, evidence,
            f"The explicit directive requests {reason}, mapped by the Verb Rule baseline to {bloom.value}. "
            "This lexical rule does not establish the full cognitive demand; confidence is uncalibrated.", Status.OK)
