"""Track rubrics and curated starter question banks."""

from __future__ import annotations

from dataclasses import dataclass

from models import InterviewQuestion, Track


@dataclass(frozen=True)
class DomainPack:
    track: Track
    summary: str
    competencies: tuple[str, ...]
    questions: tuple[InterviewQuestion, ...]
    search_hint: str


def _q(track: Track, prompt: str, competency: str, keywords: list[str], follow_up: str) -> InterviewQuestion:
    return InterviewQuestion(
        track=track,
        prompt=prompt,
        competency=competency,
        domain_keywords=keywords,
        follow_up=follow_up,
    )


DOMAIN_PACKS: dict[Track, DomainPack] = {
    Track.UPSC: DomainPack(
        track=Track.UPSC,
        summary="Public service motivation, constitutional values, policy reasoning, and administrative judgment.",
        competencies=("Integrity", "Public service", "Analytical judgment", "Empathy", "Leadership"),
        search_hint="India public policy governance latest news",
        questions=(
            _q(Track.UPSC, "How would you balance rapid infrastructure growth with the rights of communities affected by a project?", "Ethical judgment", ["consultation", "rehabilitation", "environment", "transparency", "law"], "What would you do if political pressure conflicted with the documented public interest?"),
            _q(Track.UPSC, "Describe a public-service problem in your district and how you would measure whether your intervention worked.", "Policy analysis", ["baseline", "stakeholders", "implementation", "outcomes", "data"], "How would you adapt if the first set of indicators showed no improvement?"),
            _q(Track.UPSC, "A welfare scheme has low uptake among eligible residents. What steps would you take in your first month?", "Administrative leadership", ["accessibility", "awareness", "grievance", "coordination", "monitoring"], "How would you protect the process from exclusion or local capture?"),
        ),
    ),
    Track.SSB: DomainPack(
        track=Track.SSB,
        summary="Officer-like qualities: initiative, responsibility, teamwork, resilience, and clear communication.",
        competencies=("Initiative", "Teamwork", "Responsibility", "Resilience", "Communication"),
        search_hint="Indian Armed Forces current affairs defence",
        questions=(
            _q(Track.SSB, "Tell the board about a time you took responsibility when a team plan began to fail.", "Responsibility and teamwork", ["decision", "team", "communication", "adapt", "result"], "What feedback did your teammates give you afterward?"),
            _q(Track.SSB, "You are leading a small team with limited time and incomplete information. How do you proceed?", "Leadership under pressure", ["prioritize", "safety", "delegate", "communicate", "review"], "What would make you stop or change the plan?"),
            _q(Track.SSB, "Describe a setback that tested your resilience and the specific habits that helped you recover.", "Resilience", ["setback", "practice", "support", "learn", "improve"], "How do you distinguish perseverance from refusing to change course?"),
        ),
    ),
    Track.BANKING: DomainPack(
        track=Track.BANKING,
        summary="Financial literacy, customer fairness, risk awareness, quantitative reasoning, and integrity.",
        competencies=("Customer focus", "Risk judgment", "Integrity", "Numeracy", "Communication"),
        search_hint="Reserve Bank of India circular banking financial indicators",
        questions=(
            _q(Track.BANKING, "A customer requests a product that may not suit their needs. How would you handle the conversation?", "Customer suitability", ["needs", "risk", "disclosure", "consent", "suitability"], "What would you do if the customer insists after you explain the risks?"),
            _q(Track.BANKING, "How would you explain a change in interest rates to a borrower who is worried about repayments?", "Financial communication", ["rate", "repayment", "impact", "options", "clarity"], "Which information would you verify before giving a specific estimate?"),
            _q(Track.BANKING, "You notice a transaction pattern that seems unusual but may have a legitimate explanation. What do you do?", "Risk and compliance", ["verify", "policy", "confidentiality", "escalate", "record"], "How would you avoid making assumptions about the customer?"),
        ),
    ),
    Track.CORPORATE: DomainPack(
        track=Track.CORPORATE,
        summary="Role-relevant execution, collaboration, measurable impact, learning agility, and stakeholder management.",
        competencies=("Ownership", "Problem solving", "Collaboration", "Impact", "Learning agility"),
        search_hint="business technology industry trends India",
        questions=(
            _q(Track.CORPORATE, "Walk me through a project where your work produced a measurable result.", "Execution and impact", ["goal", "baseline", "action", "result", "learning"], "What trade-off did you make, and how did you validate the result?"),
            _q(Track.CORPORATE, "Two stakeholders disagree on priorities and both have valid concerns. How would you move the work forward?", "Stakeholder management", ["listen", "criteria", "trade-off", "alignment", "decision"], "How would you communicate the decision to the stakeholder whose option was not chosen?"),
            _q(Track.CORPORATE, "Tell me about a time you had to learn a tool or subject quickly to deliver on a commitment.", "Learning agility", ["gap", "plan", "practice", "feedback", "delivery"], "What would you do differently if you had to repeat that learning sprint?"),
        ),
    ),
    Track.LEGAL: DomainPack(
        track=Track.LEGAL,
        summary="Structured legal analysis, ethical duties, statutory interpretation, advocacy, and judicial temperament.",
        competencies=("Legal reasoning", "Ethics", "Research", "Advocacy", "Judgment"),
        search_hint="India Supreme Court latest judgments legislation",
        questions=(
            _q(Track.LEGAL, "How would you structure an argument when the statutory text and the apparent purpose point in different directions?", "Statutory interpretation", ["text", "context", "precedent", "purpose", "authority"], "What would you do if binding precedent appears to cut against your preferred interpretation?"),
            _q(Track.LEGAL, "A client asks you to omit an unfavorable fact from a submission. How do you respond?", "Professional ethics", ["candour", "duty", "disclosure", "client", "court"], "How would you explain your professional obligations while preserving the relationship?"),
            _q(Track.LEGAL, "You are asked to assess a new judgment with limited time. How do you identify its practical significance?", "Legal research", ["holding", "facts", "ratio", "scope", "impact"], "How would you distinguish the binding holding from broader observations?"),
        ),
    ),
}


def questions_for(track: Track) -> tuple[InterviewQuestion, ...]:
    """Return the validated starter bank for a track."""
    return DOMAIN_PACKS[track].questions
