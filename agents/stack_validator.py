
import re


REQUIRED_TECHNOLOGIES = [
    "Python",
    "FastAPI",
    "SQLite",
    "SQLAlchemy",
    "Pydantic"
]

FORBIDDEN_TECHNOLOGIES = [
    "Express",
    "PostgreSQL",
    "Sequelize",
    "MongoDB",
    "Mongoose",
    "Joi"
]


def validate_technology_stack(solution):

    if not isinstance(solution, str):
        return ["The development proposal must be text."]

    text = solution.lower()

    missing = [
        technology
        for technology in REQUIRED_TECHNOLOGIES
        if not re.search(
            r"\b" + re.escape(technology.lower()) + r"\b",
            text
        )
    ]

    forbidden = []

    negative_patterns = [
        r"\bdo not replace\b",
        r"\bdo not use\b",
        r"\bmust not use\b",
        r"\bshould not use\b",
        r"\bnever use\b",
        r"\bavoid using\b",
        r"\bavoid\b",
        r"\bnot selected\b",
        r"\bnot chosen\b",
        r"\bnot used\b",
        r"\bnot approved\b",
        r"\bprohibited\b",
        r"\bforbidden\b",
        r"\brejected\b",
        r"\binstead of\b"
    ]

    alternative_patterns = [
        r"\balternative\b",
        r"\boptional\b",
        r"\bbackup\b"
    ]

    rejection_patterns = [
        r"\bnot selected\b",
        r"\bnot chosen\b",
        r"\bnot used\b",
        r"\bnot adopted\b",
        r"\brejected\b",
        r"\bnot approved\b"
    ]

    clauses = re.split(r"[.!?;]+", text)

    for technology in FORBIDDEN_TECHNOLOGIES:

        pattern = (
            r"\b" + re.escape(technology.lower()) + r"\b"
        )

        for clause in clauses:

            matches = list(re.finditer(pattern, clause))

            for match in matches:

                preceding_text = clause[:match.start()]
                following_text = clause[match.end():]

                explicitly_rejected = any(
                    re.search(negative, preceding_text)
                    for negative in negative_patterns
                )

                explicitly_rejected_after = any(
                    re.search(
                        r"^\s*" + negative,
                        following_text
                    )
                    for negative in negative_patterns
                )

                alternative_not_selected = (
                    any(
                        re.search(p, following_text[:250])
                        for p in alternative_patterns
                    )
                    and any(
                        re.search(p, following_text[:250])
                        for p in rejection_patterns
                    )
                )

                if (
                    explicitly_rejected
                    or explicitly_rejected_after
                    or alternative_not_selected
                ):
                    continue

                forbidden.append(technology)
                break

            if technology in forbidden:
                break

    issues = []

    if missing:
        issues.append(
            "Required technologies are missing: "
            + ", ".join(missing)
            + "."
        )

    if forbidden:
        issues.append(
            "Unapproved technology choices detected: "
            + ", ".join(forbidden)
            + ". The implementation must use Python, "
            "FastAPI, SQLite, SQLAlchemy, and Pydantic."
        )

    return issues
