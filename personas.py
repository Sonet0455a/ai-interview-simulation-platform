"""Board configurations and track-aware dynamic interviewer behavior."""

from models import InterviewQuestion, PersonaId, PersonaProfile, Track

PERSONAS: dict[PersonaId, PersonaProfile] = {
    PersonaId.BALANCED: PersonaProfile(
        id=PersonaId.BALANCED,
        title="Balanced Panel",
        style="Measured, structured, and evidence-seeking",
        members=["Domain specialist", "Psychologist", "Panel chair"],
        prompt="Invite a concise answer, test the candidate's reasoning, and balance challenge with fairness.",
    ),
    PersonaId.CHALLENGE: PersonaProfile(
        id=PersonaId.CHALLENGE,
        title="Challenge Board",
        style="Rigorous, probing, and composed",
        members=["Psychiatrist", "Senior examiner", "Cross-questioner"],
        prompt="Probe assumptions and trade-offs firmly without hostility, personal judgments, or clinical diagnosis.",
    ),
    PersonaId.SUPPORTIVE: PersonaProfile(
        id=PersonaId.SUPPORTIVE,
        title="Supportive Mentor",
        style="Encouraging, reflective, and developmental",
        members=["Lecturer", "Psychologist", "Career mentor"],
        prompt="Help the candidate clarify evidence and learn; offer constructive, specific feedback.",
    ),
}

TRACK_PANELISTS: dict[Track, tuple[str, ...]] = {
    Track.UPSC: (
        "UPSC Board Chair",
        "Public Administration and Policy Specialist",
        "Constitutional Affairs Assessor",
        "Ethics and Situational Judgment Assessor",
        "Communication and Personality Assessor",
    ),
    Track.SSB: ("Services Selection Board Assessor",),
    Track.BANKING: ("Banking and Financial-Services Interviewer",),
    Track.CORPORATE: ("Corporate Hiring Manager",),
    Track.LEGAL: ("Senior Legal Interviewer",),
}

TRACK_EVALUATION_RUBRICS: dict[Track, tuple[tuple[str, int], ...]] = {
    Track.UPSC: (
        ("Integrity and impartiality", 25),
        ("Analytical judgment and balanced reasoning", 25),
        ("Public-service orientation and empathy", 20),
        ("Governance and constitutional awareness", 15),
        ("Clarity and composure", 15),
    ),
    Track.SSB: (
        ("Initiative and responsibility", 25),
        ("Teamwork and leadership", 25),
        ("Resilience and adaptability", 25),
        ("Communication and composure", 25),
    ),
    Track.BANKING: (
        ("Customer focus and fair treatment", 25),
        ("Risk judgment and compliance", 30),
        ("Financial understanding", 25),
        ("Clear communication", 20),
    ),
    Track.CORPORATE: (
        ("Ownership and execution", 30),
        ("Problem solving and impact", 30),
        ("Collaboration", 20),
        ("Learning agility", 20),
    ),
    Track.LEGAL: (
        ("Legal reasoning", 30),
        ("Ethics and professional judgment", 25),
        ("Research and authority", 25),
        ("Advocacy and clarity", 20),
    ),
}


def board_members(track: Track, persona: PersonaId) -> list[str]:
    profile = PERSONAS[persona]
    panelists = TRACK_PANELISTS[track]
    return list(dict.fromkeys((*panelists, *profile.members)))


def evaluation_rubric(track: Track) -> tuple[tuple[str, int], ...]:
    """Return weighted, track-specific coaching criteria."""
    return TRACK_EVALUATION_RUBRICS[track]


def dynamic_follow_up(question: InterviewQuestion, answer: str, persona: PersonaId) -> str:
    """Select a style-aware prompt that encourages evidence without generating claims."""
    normalized = answer.casefold()
    asks_for_evidence = not any(
        marker in normalized for marker in ("for example", "for instance", "when i", "in my", "we achieved")
    )
    if persona == PersonaId.CHALLENGE:
        return "Which assumption in your answer is most vulnerable, and what evidence would change your conclusion?"
    if persona == PersonaId.SUPPORTIVE and asks_for_evidence:
        return f"Can you add one specific example that shows your {question.competency.lower()} in practice?"
    if asks_for_evidence:
        return f"What specific example best demonstrates your {question.competency.lower()}?"
    return question.follow_up
