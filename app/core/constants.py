PERFORMANCE_CATEGORIES: dict[str, list[str]] = {
    "Technical": [
        "Technical Knowledge",
        "Code Practices",
        "Quality of Deliverables",
        "Problem-Solving",
    ],
    "Functional": [
        "Feature Understanding",
        "Big Picture and Connected Impact",
        "Attention to Detail",
        "End-User Perspective",
    ],
    "AI Adoption and Responsible Usage": [
        "Awareness and Responsible Coding with AI Tools",
    ],
    "Communication": [
        "Team and Stakeholder Communication",
        "Presenting Ideas and Written/Verbal Skills",
        "Conflict Handling and Professionalism",
    ],
    "Energy and Drive": [
        "Enthusiasm and Initiative",
        "Learning and Adaptability",
    ],
    "Responsibilities and Trust": [
        "Ownership and Commitments",
        "Mistakes and Setback Management",
        "Reliability",
    ],
    "Teamwork": [
        "Collaboration and Cross-Functional Work",
        "Mentorship",
    ],
    "Managing Processes and Work": [
        "Multi-tasking and Prioritization",
        "Process Adoption",
        "Balancing Extra Responsibilities",
    ],
    "Leadership": [
        "Vision and Direction",
        "Team Development and Guidance",
        "Decision-Making",
        "Accountability",
        "Stakeholder Management",
    ],
}

# Flat list for validation
ALL_RATING_ITEMS: list[tuple[str, str]] = [
    (category, item)
    for category, items in PERFORMANCE_CATEGORIES.items()
    for item in items
]

IDP_CATEGORIES = ["technical", "behavioral", "functional"]

MEETING_DURATION_MINUTES = 60
