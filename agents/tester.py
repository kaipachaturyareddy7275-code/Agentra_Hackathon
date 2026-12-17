
import json
import os
import re
import urllib.request


class TesterAgent:

    def __init__(self):

        self.name = "Tester Agent"
        self.status = "ready"

        self.model = os.getenv(
            "AGENTRA_MODEL",
            "qwen2.5:3b"
        )

        self.api_url = os.getenv(
            "OLLAMA_URL",
            "http://localhost:11434/api/generate"
        )

        self.required_checks = {
            "functional_completeness",
            "technical_consistency",
            "security",
            "error_handling",
            "reliability",
            "testability",
            "implementation_feasibility"
        }

    @staticmethod
    def contains(text, patterns):

        return any(
            re.search(pattern, text, re.IGNORECASE)
            for pattern in patterns
        )

    @staticmethod
    def normalize_heading(heading):
        heading = re.sub(r"^[ \t]*[A-Za-z][.)][ \t]+", "", heading)


        heading = re.sub(
            r"^\s*\d+[\.\)]\s*",
            "",
            heading
        )

        return re.sub(
            r"[^a-z0-9]+",
            " ",
            heading.lower()
        ).strip()

    
    @classmethod
    def extract_section(cls, text, aliases):

        if not isinstance(text, str):
            return None

        normalized_aliases = {
            cls.normalize_heading(alias)
            for alias in aliases
        }

        headings = []

        # Markdown headings define section boundaries.
        markdown_pattern = re.compile(
            r"(?m)^[ \t]{0,3}(#{1,6})[ \t]+(.+?)[ \t]*#*[ \t]*$"
        )

        for match in markdown_pattern.finditer(text):
            headings.append({
                "name": cls.normalize_heading(match.group(2)),
                "level": len(match.group(1)),
                "start": match.start(),
                "content_start": match.end(),
                "end": len(text),
                "kind": "markdown"
            })

        # Also support standalone uppercase headings, but never treat
        # bullet points as headings.
        uppercase_pattern = re.compile(
            r"(?m)^[ \t]{0,3}([A-Z][A-Z0-9 ._()/&:-]{2,99})[ \t]*$"
        )

        for match in uppercase_pattern.finditer(text):
            raw_heading = match.group(1).strip()
            headings.append({
                "name": cls.normalize_heading(raw_heading),
                "level": None,
                "start": match.start(),
                "content_start": match.end(),
                "end": len(text),
                "kind": "uppercase"
            })

        headings.sort(key=lambda item: item["start"])

        # A Markdown heading ends at the next heading of the same
        # or higher level. An uppercase heading ends at the next
        # recognized heading.
        for index, heading in enumerate(headings):
            for following in headings[index + 1:]:
                if (
                    heading["kind"] == "uppercase"
                    or following["kind"] == "uppercase"
                    or following["level"] <= heading["level"]
                ):
                    heading["end"] = following["start"]
                    break

        # Prefer a directly named section when one exists.
        for heading in headings:
            if heading["name"] in normalized_aliases:
                return text[
                    heading["content_start"]:heading["end"]
                ].strip()

        # Scenario labels written as bold bullets are only valid
        # inside the main Reliability and Error Handling section.
        parent_aliases = {
            "reliability and error handling",
            "error handling",
            "reliability",
            "error handling and reliability"
        }

        parent = next(
            (
                heading for heading in headings
                if heading["name"] in parent_aliases
            ),
            None
        )

        if parent is None:
            return None

        parent_text = text[
            parent["content_start"]:parent["end"]
        ]

        bullet_pattern = re.compile(
            r"(?m)^[ \t]*[-*][ \t]+\*\*(.+?)\*\*[ \t]*:?[ \t]*"
        )

        matches = list(bullet_pattern.finditer(parent_text))

        for index, match in enumerate(matches):
            label = cls.normalize_heading(match.group(1))

            if label not in normalized_aliases:
                continue

            section_start = match.start()
            section_end = (
                matches[index + 1].start()
                if index + 1 < len(matches)
                else len(parent_text)
            )

            return parent_text[section_start:section_end].strip()

        return None


    def validate_error_handling(self, solution):

        if not isinstance(solution, str):
            return ["The proposal must be a valid text document."]

        text = solution

        missing = []

        has_database = self.contains(text, [
            r"\bdatabase\b",
            r"\bpostgres(?:ql)?\b",
            r"\bmysql\b",
            r"\bsqlite\b",
            r"\bmongodb\b",
            r"\bsequelize\b",
            r"\borm\b"
        ])

        has_authentication = self.contains(text, [
            r"\bauthentication\b",
            r"\bauth\b",
            r"\blogin\b",
            r"\bjwt\b",
            r"\bsession\b",
            r"\bcredentials\b"
        ])

        has_api = self.contains(text, [
            r"\bapi\b",
            r"\bendpoint\b",
            r"\bhttp\b",
            r"\bservice communication\b",
            r"\bservice calls\b"
        ])

        has_validation = self.contains(text, [
            r"\binput\b",
            r"\bvalidation\b",
            r"\brequest data\b",
            r"\bforms?\b",
            r"\bjoi\b"
        ])

        # 1. Database connection failures.

        if has_database:

            section = self.extract_section(
                text,
                [
                    "DATABASE CONNECTION FAILURE",
                    "DATABASE CONNECTION FAILURES"
                ]
            )

            if not section:

                missing.append(
                    "Missing DATABASE CONNECTION FAILURE section."
                )

            else:

                bounded_retries = self.contains(section, [
                    r"\bbounded retries\b",
                    r"\blimited retries\b",
                    r"\bretry limit\b",
                    r"\bmaximum retries\b",
                    r"\bmax(?:imum)? of \d+ retries\b",
                    r"\bup to \d+ retries\b",
                    r"\b\d+ retries\b",
                    r"\b\d+ retry attempts\b",
                    r"\bup to \d+ times\b",
                    r"\bat most \d+ (?:retries|attempts|times)\b",
                    r"\bno more than \d+ (?:retries|attempts|times)\b",
                    r"\bfail fast\b"
                ])

                retry_strategy = self.contains(section, [
                    r"\bretry\b",
                    r"\bbackoff\b",
                    r"\breconnect\b",
                    r"\bfail fast\b"
                ])

                safe_failure = self.contains(section, [
                    r"\b503\b",
                    r"\bservice unavailable\b",
                    r"\bdatabase unavailable\b",
                    r"\btemporarily unavailable\b",
                    r"\breject writes\b",
                    r"\bsafe failure response\b",
                    r"\bunavailable response\b"
                ])

                if not bounded_retries:
                    missing.append(
                        "Database connection failures: specify "
                        "a bounded retry limit."
                    )

                if not retry_strategy:
                    missing.append(
                        "Database connection failures: explain "
                        "the retry or reconnection strategy."
                    )

                if not safe_failure:
                    missing.append(
                        "Database connection failures: explain "
                        "the safe behavior when the database "
                        "remains unavailable."
                    )

        # 2. Database transaction failures.

        if has_database:

            section = self.extract_section(
                text,
                [
                    "DATABASE TRANSACTION FAILURE",
                    "DATABASE TRANSACTION FAILURES"
                ]
            )

            if not section:

                missing.append(
                    "Missing DATABASE TRANSACTION FAILURE section."
                )

            else:

                transaction = self.contains(section, [
                    r"\btransaction\b",
                    r"\btransactions\b"
                ])

                rollback = self.contains(section, [
                    r"\brollback\b",
                    r"\broll back\b",
                    r"\brolling back\b"
                ])

                consistency = self.contains(section, [
                    r"\bpartial updates\b",
                    r"\bpartial changes\b",
                    r"\binconsistent data\b",
                    r"\bdata consistency\b",
                    r"\bdata integrity\b",
                    r"\batomicity\b",
                    r"\batomic\b"
                ])

                if not transaction:
                    missing.append(
                        "Database transactions: explain how "
                        "transactions are implemented."
                    )

                if not rollback:
                    missing.append(
                        "Database transactions: explain how "
                        "failed transactions are rolled back."
                    )

                if not consistency:
                    missing.append(
                        "Database transactions: explain how "
                        "partial or inconsistent updates are prevented."
                    )

        # 3. Authentication failures.

        if has_authentication:

            section = self.extract_section(
                text,
                [
                    "AUTHENTICATION FAILURE",
                    "AUTHENTICATION FAILURES"
                ]
            )

            if not section:

                missing.append(
                    "Missing AUTHENTICATION FAILURE section."
                )

            else:

                invalid_auth = self.contains(section, [
                    r"\binvalid credentials\b",
                    r"\bexpired token\b",
                    r"\bexpired jwt\b",
                    r"\binvalid token\b",
                    r"\bexpired session\b",
                    r"\bmissing token\b",
                    r"\bunauthenticated\b"
                ])

                rejection = self.contains(section, [
                    r"\breject\b",
                    r"\bdeny\b",
                    r"\b401\b",
                    r"\bunauthorized\b"
                ])

                if not invalid_auth:
                    missing.append(
                        "Authentication failures: explain how "
                        "invalid, missing or expired credentials "
                        "are detected."
                    )

                if not rejection:
                    missing.append(
                        "Authentication failures: specify how "
                        "unauthenticated requests are rejected "
                        "with HTTP 401."
                    )

        # 4. Authorization failures.

        if has_authentication or self.contains(text, [
            r"\bauthorization\b",
            r"\bpermissions?\b",
            r"\bownership\b"
        ]):

            section = self.extract_section(
                text,
                [
                    "AUTHORIZATION FAILURE",
                    "AUTHORIZATION FAILURES"
                ]
            )

            if not section:

                missing.append(
                    "Missing AUTHORIZATION FAILURE section."
                )

            else:

                access_check = self.contains(section, [
                    r"\bownership\b",
                    r"\bownership check\b",
                    r"\bverify (?:the )?(?:resource )?owner(?:ship)?\b",
                    r"\bcheck (?:the )?(?:resource )?owner(?:ship)?\b",
                    r"\bbelongs to the (?:authenticated )?user\b",
                    r"\bresource owner\b",
                    r"\bpermission check\b",
                    r"\baccess control\b",
                    r"\buser permissions\b",
                    r"\baccess rights\b"
                ])

                denial = self.contains(section, [
                    r"\b403\b",
                    r"\bforbidden\b",
                    r"\baccess denied\b",
                    r"\baccess is denied\b",
                    r"\bdeny access\b",
                    r"\bunauthorized resource access\b"
                ])

                if not access_check:
                    missing.append(
                        "Authorization failures: explain how "
                        "resource ownership or permissions are checked."
                    )

                if not denial:
                    missing.append(
                        "Authorization failures: explain how "
                        "unauthorized access is denied with HTTP 403."
                    )

        # 5. Input validation failures.

        if has_validation:

            section = self.extract_section(
                text,
                [
                    "INPUT VALIDATION FAILURE",
                    "INPUT VALIDATION FAILURES"
                ]
            )

            if not section:

                missing.append(
                    "Missing INPUT VALIDATION FAILURE section."
                )

            else:

                validation = self.contains(section, [
                    r"\bjoi\b",
                    r"\binput validation\b",
                    r"\brequest validation\b",
                    r"\bvalidate input\b",
                    r"\bvalidation middleware\b"
                ])

                rejection = self.contains(section, [
                    r"\breject invalid\b",
                    r"\breject the request\b",
                    r"\b400\b",
                    r"\bbad request\b",
                    r"\bvalidation error response\b",
                    r"\bfield errors\b"
                ])

                if not validation:
                    missing.append(
                        "Input validation failures: explain "
                        "how input is validated."
                    )

                if not rejection:
                    missing.append(
                        "Input validation failures: explain "
                        "how invalid input is rejected with HTTP 400."
                    )

        # 6. API and service communication failures.

        if has_api:

            section = self.extract_section(
                text,
                [
                    "API AND SERVICE FAILURE",
                    "API AND SERVICE FAILURES",
                    "API AND SERVICE FAILURE HANDLING"
                ]
            )

            if not section:

                missing.append(
                    "Missing API AND SERVICE FAILURE section."
                )

            else:

                timeout = self.contains(section, [
                    r"\btimeout\b",
                    r"\btime out\b",
                    r"\brequest deadline\b"
                ])

                recovery = self.contains(section, [
                    r"\bcontrolled retries\b",
                    r"\blimited retries\b",
                    r"\bretry limit\b",
                    r"\bretry\b",
                    r"\b503\b",
                    r"\b502\b",
                    r"\b504\b",
                    r"\bservice unavailable\b",
                    r"\bgraceful failure\b",
                    r"\bfail safely\b"
                ])

                if not timeout:
                    missing.append(
                        "API and service failures: explain "
                        "how request timeouts are detected."
                    )

                if not recovery:
                    missing.append(
                        "API and service failures: explain "
                        "the retry strategy or safe failure response."
                    )

        # 7. Unexpected application exceptions.

        exception_section = self.extract_section(
            text,
            [
                "UNEXPECTED EXCEPTIONS",
                "UNEXPECTED APPLICATION EXCEPTIONS",
                "UNEXPECTED EXCEPTION HANDLING"
            ]
        )

        if not exception_section:

            missing.append(
                "Missing UNEXPECTED EXCEPTIONS section."
            )

        else:

            centralized = self.contains(
                exception_section,
                [
                    r"\bcentralized exception handling\b",
                    r"\bcentralized error handling\b",
                    r"\berror handling middleware\b",
                    r"\bexception handling middleware\b",
                    r"\bglobal error handler\b",
                    r"\bglobal exception handler\b",
                    r"\bcentralized error middleware\b",
                    r"\bcentralized exception middleware\b"
                ]
            )

            logging = self.contains(
                exception_section,
                [
                    r"\blogging\b",
                    r"\blog errors\b",
                    r"\blog the error\b",
                    r"\blog the exception\b",
                    r"\blogged\b"
                ]
            )

            safe_response = self.contains(
                exception_section,
                [
                    r"\b500\b",
                    r"\binternal server error\b",
                    r"\bgeneric error message\b",
                    r"\bsafe error response\b",
                    r"\bsafe responses\b"
                ]
            )

            hidden_details = self.contains(
                exception_section,
                [
                    r"\bhide internal details\b",
                    r"\bno stack traces\b",
                    r"\b(?:stack traces?|internal details)[,\s]+(?:(?:are|is|will be|must be|should be)\s+)?(?:excluded|hidden|omitted|not exposed|not returned)\b",
                    r"\b(?:not expose|not reveal|without exposing|does not expose|will not expose|never expose) internal details\b",
                    r"\bstack traces? (?:are|will be|must be|should be) not (?:shown|returned|exposed)\b"
                ]
            )

            cleanup = self.contains(
                exception_section,
                [
                    r"\bclose (?:the )?(?:database )?connections?\b",
                    r"\brelease (?:the )?(?:database )?connections?\b",
                    r"\bclose (?:the )?resources?\b",
                    r"\brelease (?:the )?resources?\b",
                    r"\bclean up (?:the )?resources?\b",
                    r"\bcleanup of (?:the )?resources?\b",
                    r"\bresource cleanup\b",
                    r"\bfinally\b.{0,100}\b(?:close|release|cleanup)\b",
                    r"\b(?:close|release|cleanup)\b.{0,100}\bfinally\b"
                ]
            )

            if not centralized:
                missing.append(
                    "Unexpected exceptions: explain how "
                    "centralized exception handling catches errors."
                )

            if not logging:
                missing.append(
                    "Unexpected exceptions: explain how "
                    "exceptions are logged."
                )

            if not safe_response:
                missing.append(
                    "Unexpected exceptions: specify a safe "
                    "HTTP 500 response."
                )

            if not hidden_details:
                missing.append(
                    "Unexpected exceptions: explain how "
                    "internal details and stack traces are "
                    "kept out of client responses."
                )

            if not cleanup:
                missing.append(
                    "Unexpected exceptions: explain how "
                    "database connections and other resources "
                    "are released."
                )

        return missing

    def execute(self, solution):

        try:

            if (
                not isinstance(solution, str)
                or len(solution.strip()) < 30
            ):

                raise ValueError(
                    "Solution is too short to evaluate"
                )

            prompt = f"""
You are the Tester Agent in AGENTRA.

Evaluate this software development proposal objectively.

IMPORTANT:
- Evaluate the proposal, not executable code.
- Never claim code was executed.
- Evaluate only information present in the proposal.
- Do not invent missing information.
- Do not demand irrelevant technologies.
- Give credit for reasonable implementation strategies.

EVALUATE EXACTLY THESE SEVEN CHECKS:

1. functional_completeness:
Are the important application features explained?

2. technical_consistency:
Are the architecture and technologies compatible?

3. security:
Are relevant authentication, authorization,
input validation and data protection concerns addressed?

4. error_handling:
Are relevant failure scenarios explained with
concrete detection, actions and responses?

Consider database, transaction, authentication,
authorization, validation, API and exception failures
where relevant to the application.

Do not require irrelevant scenarios.

5. reliability:
Does the proposal explain dependable operation
and data protection?

6. testability:
Does the proposal explain how important components
and behaviors can be tested?

7. implementation_feasibility:
Is the proposal realistic to implement?

DECISION RULES:

- Every check must be a boolean.
- Include exactly seven checks.
- Report every failed check.
- Give specific and actionable feedback.
- passed must match the checks.
- If all checks pass, issues must be empty.

RETURN ONLY VALID JSON:

{{
    "passed": false,
    "test_result": "Evaluation summary",
    "checks": {{
        "functional_completeness": true,
        "technical_consistency": true,
        "security": true,
        "error_handling": false,
        "reliability": true,
        "testability": true,
        "implementation_feasibility": true
    }},
    "issues": [
        {{
            "check": "error_handling",
            "description": "Specific deficiency and required improvement."
        }}
    ]
}}

PROPOSAL:

{solution}
"""

            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "keep_alive": "10m",
                "format": "json",
                "options": {
                    "temperature": 0.1,
                    "num_ctx": 8192,
                    "num_predict": 700
                }
            }

            request = urllib.request.Request(
                self.api_url,
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Content-Type": "application/json"
                },
                method="POST"
            )

            with urllib.request.urlopen(
                request,
                timeout=240
            ) as response:

                result = json.loads(
                    response.read().decode("utf-8")
                )

            ai_result = json.loads(
                result.get("response", "{}")
            )

            passed = ai_result.get("passed")
            checks = ai_result.get("checks")
            raw_issues = ai_result.get("issues")
            test_result = ai_result.get("test_result")

            if not isinstance(passed, bool):
                raise ValueError(
                    "Invalid testing decision"
                )

            if not isinstance(checks, dict):
                raise ValueError(
                    "Invalid testing checks"
                )

            if set(checks.keys()) != self.required_checks:
                raise ValueError(
                    "Missing or unexpected testing checks"
                )

            if not all(
                isinstance(checks[key], bool)
                for key in self.required_checks
            ):
                raise ValueError(
                    "Invalid testing check values"
                )

            if (
                not isinstance(test_result, str)
                or not test_result.strip()
            ):
                raise ValueError(
                    "Empty testing summary"
                )

            if not isinstance(raw_issues, list):
                raise ValueError(
                    "Invalid testing issues"
                )

            # Validate AI-generated issue structure.

            ai_issues = {}

            for item in raw_issues:

                if not isinstance(item, dict):
                    raise ValueError(
                        "Invalid testing issue format"
                    )

                check = item.get("check")
                description = item.get("description")

                if check not in self.required_checks:
                    raise ValueError(
                        "Invalid issue check"
                    )

                if (
                    not isinstance(description, str)
                    or not description.strip()
                ):
                    raise ValueError(
                        "Invalid issue description"
                    )

                ai_issues[check] = description.strip()

            # Independently validate error handling.

            missing_error_details = (
                self.validate_error_handling(solution)
            )

            checks["error_handling"] = (
                len(missing_error_details) == 0
            )

            # Build final issues from the corrected checks.

            issues = []

            for check in self.required_checks:

                if checks[check]:
                    continue

                if check == "error_handling":

                    description = (
                        "The proposal needs more concrete "
                        "error-handling details:\n- "
                        + "\n- ".join(missing_error_details)
                    )

                else:

                    description = ai_issues.get(
                        check,
                        "The proposal needs more specific "
                        "implementation details for this area."
                    )

                issues.append(
                    f"{check}: {description}"
                )

            # Python determines the final decision.

            final_passed = all(
                checks[key]
                for key in self.required_checks
            )

            # Temporary debugging log.

            with open(
                "tester_debug.log",
                "a",
                encoding="utf-8"
            ) as debug_file:

                debug_file.write(
                    "\n\n========== TESTER EVALUATION ==========\n"
                )

                debug_file.write(
                    f"CHECKS: {checks}\n"
                )

                debug_file.write(
                    f"MISSING ERROR DETAILS: "
                    f"{missing_error_details}\n"
                )

                debug_file.write(
                    f"AI ISSUES: {ai_issues}\n"
                )

                debug_file.write(
                    f"FINAL PASSED: {final_passed}\n"
                )

                debug_file.write(
                    "\n========== ACTUAL PROPOSAL ==========\n"
                )

                debug_file.write(solution)

                debug_file.write(
                    "\n========== END PROPOSAL ==========\n"
                )

            if final_passed:
                issues = []

            self.status = (
                "success"
                if final_passed
                else "revision_required"
            )

            return {
                "agent": self.name,
                "checks": checks,
                "test_result": (
                    test_result.strip()
                    if final_passed
                    else "Proposal evaluation completed. "
                    "Some checks require revision."
                ),
                "passed": final_passed,
                "issues": issues,
                "status": self.status,
                "evaluation_type": "proposal_evaluation",
                "model": self.model
            }

        except Exception as error:

            self.status = "error"

            return {
                "agent": self.name,
                "checks": {},
                "test_result": (
                    "Proposal evaluation could not be completed."
                ),
                "passed": False,
                "issues": [],
                "error": str(error),
                "status": "error",
                "evaluation_type": "proposal_evaluation",
                "model": self.model
            }
