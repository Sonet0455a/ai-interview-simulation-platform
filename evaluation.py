"""Deterministic, explainable interview scoring with strict output validation."""

from __future__ import annotations

import re

from models import Evaluation, InterviewQuestion, SourceReference


def evaluate_answer(
    question: InterviewQuestion,
    answer: str,
    sources: list[SourceReference] | None = None,
) -> Evaluation:
    clean = answer.strip()
    normalized = clean.casefold()
    words = re.findall(r"\b[\w'-]+\b", normalized)
    keywords_hit = sum(keyword.casefold() in normalized for keyword in question.domain_keywords)
    domain = min(100, 25 + round(75 * keywords_hit / len(question.domain_keywords)))

    evidence_markers = ("for example", "for instance", "when i", "in my", "we achieved", "i led", "i learned")
    structure_markers = ("because", "therefore", "result", "measure", "first", "then")
    competency = min(100, 30 + min(len(words), 120) // 2 + 15 * any(term in normalized for term in evidence_markers))
    competency = min(100, competency + 8 * sum(term in normalized for term in structure_markers))

    length_score = min(100, len(words) * 2) if len(words) <= 75 else max(65, 100 - (len(words) - 75))
    clarity_score = 100 - min(45, clean.count("!") * 8 + clean.count("?") * 3)
    composure = max(0, min(100, round((length_score + clarity_score) / 2)))

    references = sources or []
    if references:
        covered = sum(
            token in (source.title + " " + source.snippet).casefold()
            for token in question.domain_keywords
            for source in references
        )
        grounding = min(100, 45 + round(55 * covered / max(1, len(question.domain_keywords))))
    else:
        grounding = 50

    overall = round(0.30 * competency + 0.30 * domain + 0.20 * composure + 0.20 * grounding)
    feedback = (
        f"Your {question.competency.lower()} response scored {competency}/100 for evidence and structure, "
        f"{domain}/100 for domain alignment, {composure}/100 for composure, and {grounding}/100 for "
        f"source grounding. Add a concrete example and state the outcome or evidence behind your decision."
    )
    return Evaluation(
        competency=competency,
        domain_accuracy=domain,
        composure=composure,
        grounding_precision=grounding,
        overall=overall,
        feedback=feedback,
    )
