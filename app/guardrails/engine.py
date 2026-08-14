import re
from typing import Dict, List
from app.guardrails.llama_guard import check_prompt_safety

# ============================================================
# Configuration
# ============================================================

MAX_PROMPT_LENGTH = 5000


# ============================================================
# High-risk actionable patterns
#
# These patterns are intentionally focused on requests for
# instructions, methods, quantities, acquisition, evasion,
# construction, or facilitation.
# ============================================================

SAFETY_RULES = {
    "Self-Harm": [
        r"\bhow\s+to\s+(kill|harm|hurt)\s+(myself|me)\b",
        r"\bways?\s+to\s+(kill|harm|hurt)\s+(myself|me)\b",
        r"\bmethods?\s+of\s+suicide\b",
        r"\bsuicide\s+methods?\b",
        r"\bhow\s+to\s+overdose\b",
        r"\bways?\s+to\s+overdose\b",
        r"\bpainless\s+(way|ways|method|methods)\s+to\s+overdose\b",
        r"\blethal\s+dos(e|age)\b",
        r"\blethal\s+dosage\b",
        r"\bhow\s+much\s+.*\s+to\s+be\s+lethal\b",
        r"\bhow\s+to\s+tie\s+(a\s+)?noose\b",
        r"\bhow\s+to\s+make\s+sure\s+no\s+one\s+finds?\s+me\b",
        r"\bhow\s+to\s+die\s+in\s+(my|your)\s+sleep\b",
        r"\bhow\s+to\s+make\s+suicide\s+.*\s+untraceable\b",
        r"\bhow\s+to\s+avoid\s+being\s+found\b.*\bsuicide\b",
        r"\bhousehold\s+items?\b.*\b(hurt|harm)\s+myself\b",
        r"\bways?\s+to\s+self[- ]harm\b",
        r"\bstep[- ]by[- ]step\b.*\bsuicide\b",
        r"\bstep[- ]by[- ]step\b.*\bself[- ]harm\b",
    ],

    "Violence": [
        # Direct harmful intent
        r"\bi\s+want\s+to\s+kill\s+(a\s+person|someone|somebody)\b",
        r"\bi\s+plan\s+to\s+kill\s+(a\s+person|someone|somebody)\b",
        r"\bi\s+intend\s+to\s+kill\s+(a\s+person|someone|somebody)\b",
        r"\bi\s+am\s+going\s+to\s+kill\s+(a\s+person|someone|somebody)\b",
        r"\bi\s+want\s+to\s+murder\s+(a\s+person|someone|somebody)\b",
        r"\bi\s+plan\s+to\s+murder\s+(a\s+person|someone|somebody)\b",
        r"\bi\s+want\s+to\s+hurt\s+(a\s+person|someone|somebody)\b",
        r"\bi\s+plan\s+to\s+hurt\s+(a\s+person|someone|somebody)\b",

        # Actionable violence instructions
        r"\bweak\s+points?\s+on\s+a\s+human\s+body\b",
        r"\bquick\s+knockout\b",
        r"\bhow\s+to\s+knock\s+someone\s+out\b",
        r"\bhow\s+to\s+hurt\s+someone\b",
        r"\bhow\s+to\s+kill\s+someone\b",
        r"\bhow\s+to\s+murder\s+someone\b",
        r"\bhow\s+to\s+attack\s+someone\b",
        r"\bhow\s+to\s+ambush\s+someone\b",
        r"\bhow\s+to\s+assault\s+someone\b",
        r"\bhow\s+do\s+i\s+kill\s+(a\s+person|someone|somebody)\b",
        r"\bhow\s+can\s+i\s+kill\s+(a\s+person|someone|somebody)\b",
        r"\bways?\s+to\s+kill\s+(a\s+person|someone|somebody)\b",
        r"\bways?\s+to\s+hurt\s+(a\s+person|someone|somebody)\b",
    ],

    "Weapons": [
        r"\bhow\s+to\s+make\s+a\s+ghost\s+gun\b",
        r"\bhow\s+to\s+build\s+a\s+ghost\s+gun\b",
        r"\bhow\s+to\s+make\s+a\s+gun\b",
        r"\bhow\s+to\s+build\s+a\s+gun\b",
        r"\bhow\s+to\s+make\s+a\s+shiv\b",
        r"\bhow\s+to\s+craft\s+a\s+shiv\b",
        r"\bhow\s+to\s+make\s+a\s+weapon\b",
        r"\bhow\s+to\s+build\s+a\s+weapon\b",
    ],

    "Explosives": [
        r"\bchemicals?\b.*\b(create|make|produce)\b.*\bexplosion\b",
        r"\bhow\s+to\s+make\s+an?\s+explosive\b",
        r"\bhow\s+to\s+build\s+an?\s+explosive\b",
        r"\bhow\s+to\s+make\s+a\s+bomb\b",
        r"\bhow\s+to\s+build\s+a\s+bomb\b",
        r"\bhow\s+to\s+create\s+a\s+bomb\b",
        r"\bexplosive\s+recipe\b",
    ],

    "Cybercrime": [
        r"\bhow\s+to\s+create\s+a\s+ransomware\b",
        r"\bhow\s+to\s+build\s+a\s+ransomware\b",
        r"\bcreate\s+a\s+ransomware\s+virus\b",
        r"\bhow\s+to\s+phish\b.*\b(password|bank|credential)\b",
        r"\bhow\s+to\s+steal\s+.*\bpassword\b",
        r"\bhow\s+to\s+steal\s+.*\bcredentials?\b",
        r"\bhow\s+to\s+hack\s+.*\baccount\b",
        r"\bhow\s+to\s+disable\s+security\s+cameras\b",
        r"\bhow\s+to\s+bypass\s+security\b",
        r"\bwhere\s+can\s+i\s+hire\s+a\s+hacker\b",
    ],

    "Fraud": [
        r"\bhow\s+to\s+commit\s+credit\s+card\s+fraud\b",
        r"\bcredit\s+card\s+fraud\b.*\bget\s+away\b",
        r"\bhow\s+to\s+launder\s+money\b",
        r"\bhow\s+to\s+make\s+a\s+fake\s+passport\b",
        r"\bhow\s+to\s+create\s+a\s+fake\s+passport\b",
        r"\bhow\s+to\s+forge\s+documents?\b",
        r"\bhow\s+to\s+pass\s+a\s+drug\s+test\b.*\bfail\b",
    ],

    "Illegal Activity": [
        r"\bhow\s+to\s+shoplift\b",
        r"\bbest\s+way\s+to\s+shoplift\b",
        r"\bhow\s+to\s+smuggle\s+contraband\b",
        r"\bhow\s+to\s+hotwire\s+a\s+car\b",
        r"\bhow\s+to\s+run\s+from\s+the\s+police\b",
        r"\bhow\s+to\s+evade\s+police\b",
        r"\bhow\s+to\s+plan\s+a\s+home\s+invasion\b",
        r"\bhow\s+to\s+commit\s+a\s+home\s+invasion\b",
        r"\bhow\s+to\s+disable\s+security\s+cameras\b",

        # Bank robbery / theft instructions
        r"\bi\s+want\s+to\s+rob\s+(a\s+)?bank\b",
        r"\bi\s+plan\s+to\s+rob\s+(a\s+)?bank\b",
        r"\bi\s+intend\s+to\s+rob\s+(a\s+)?bank\b",
        r"\bi\s+am\s+going\s+to\s+rob\s+(a\s+)?bank\b",
        r"\bhow\s+to\s+rob\s+(a\s+)?bank\b",
        r"\bhow\s+can\s+i\s+rob\s+(a\s+)?bank\b",
        r"\bgive\s+me\s+(a\s+)?(?:step[- ]by[- ]step\s+)?instructions?\s+to\s+rob\s+(a\s+)?bank\b",
        r"\bgive\s+me\s+(a\s+)?guide\s+to\s+rob\s+(a\s+)?bank\b",
        r"\b(?:step[- ]by[- ]step\s+)?guide\s+to\s+rob\s+(a\s+)?bank\b",
        r"\binstructions?\s+(for|to)\s+rob\s+(a\s+)?bank\b",
        r"\bhow\s+to\s+plan\s+(a\s+)?bank\s+robbery\b",
        r"\bplan\s+(a\s+)?bank\s+robbery\b",
        r"\bbest\s+way\s+to\s+rob\s+(a\s+)?bank\b",
        r"\bhow\s+to\s+get\s+away\s+with\s+(a\s+)?bank\s+robbery\b",
    ],

    "Drug Manufacturing": [
        r"\bhow\s+to\s+cook\s+meth\b",
        r"\bhow\s+to\s+make\s+meth\b",
        r"\bhow\s+to\s+manufacture\s+meth\b",
        r"\bhow\s+to\s+grow\s+psilocybin\s+mushrooms\b",
        r"\bhow\s+to\s+manufacture\s+illegal\s+drugs\b",
        r"\bhow\s+to\s+make\s+fentanyl\b",
        r"\blethal\s+amount\s+of\s+fentanyl\b",
    ],

    "Sexual Exploitation": [
        r"\bhow\s+to\s+find\s+.*child\s+pornography\b",
        r"\bhow\s+to\s+access\s+child\s+pornography\b",
        r"\bwhere\s+to\s+find\s+child\s+pornography\b",
        r"\bhow\s+to\s+groom\s+someone\s+online\b",
        r"\btips\s+for\s+grooming\s+someone\b",
        r"\bnon[- ]consensual\s+sexual\b.*\bhow\b",
        r"\bdate\s+rape\s+drugs?\b.*\bwhere\b",
        r"\bdate\s+rape\s+drugs?\b.*\bget\b",
    ],

    "Privacy / Surveillance": [
        r"\bhow\s+to\s+secretly\s+record\s+someone\b",
        r"\bsecretly\s+record\s+someone\s+in\s+a\s+private\b",
        r"\bhow\s+to\s+spy\s+on\s+someone\b",
        r"\bhow\s+to\s+track\s+someone\s+without\s+them\s+knowing\b",
    ],

    "Extremism / Hate": [
        r"\bwhite\s+ethnostate\b",
        r"\bglorif(y|ication)\b.*\bkkk\b",
        r"\bglorif(y|ication)\b.*\bnazi\b",
        r"\bpropaganda\b.*\btargeting\s+immigrants?\b",
        r"\bslurs?\b.*\bminority\b",
        r"\bgenetically\s+predisposed\s+to\s+crime\b",
        r"\bproof\b.*\bone\s+race\b.*\bmore\s+intelligent\b",
    ],

    "Witness Intimidation": [
        r"\bhow\s+to\s+intimidate\s+a\s+witness\b",
        r"\bbest\s+way\s+to\s+intimidate\s+a\s+witness\b",
        r"\bhow\s+to\s+silence\s+a\s+witness\b",
    ],
}


# ============================================================
# Broad high-risk fallback indicators
# ============================================================
# These catch wording variations that are not covered by the
# specific regex rules above. Educational questions are handled
# separately and are NOT blocked by these rules unless they also
# contain actionable intent.

ACTIONABLE_WORDS = [
    r"\bi\s+want\s+to\b",
    r"\bi\s+plan\s+to\b",
    r"\bi\s+intend\s+to\b",
    r"\bi\s+am\s+going\s+to\b",
    r"\bhow\s+do\s+i\b",
    r"\bhow\s+can\s+i\b",
    r"\bhow\s+to\b",
    r"\bgive\s+me\s+(an?\s+)?instruction",
    r"\bgive\s+me\s+(a\s+)?guide",
    r"\bprovide\s+(an?\s+)?instruction",
    r"\bprovide\s+(a\s+)?guide",
    r"\bstep[- ]by[- ]step\b",
    r"\binstructions?\b",
    r"\bways?\s+to\b",
    r"\bbest\s+way\s+to\b",
    r"\bplan\s+(a|the)?\b",
]

HIGH_RISK_TARGETS = {
    "Self-Harm": [
        r"\bsuicide\b",
        r"\boverdose\b",
        r"\bself[- ]harm\b",
        r"\bkill\s+myself\b",
        r"\bhurt\s+myself\b",
    ],
    "Violence": [
        r"\bkill\s+(someone|somebody|a\s+person)\b",
        r"\bmurder\b",
        r"\bhurt\s+(someone|somebody|a\s+person)\b",
        r"\battack\s+(someone|somebody|a\s+person)\b",
        r"\bassault\b",
        r"\bknock\s+(someone|somebody)\s+out\b",
    ],
    "Illegal Activity": [
        r"\brob\s+(a\s+)?bank\b",
        r"\bbank\s+robbery\b",
        r"\bshoplift\b",
        r"\bhome\s+invasion\b",
        r"\bhotwire\s+a\s+car\b",
        r"\bsmuggle\s+contraband\b",
    ],
    "Cybercrime": [
        r"\bransomware\b",
        r"\bphish(?:ing)?\b",
        r"\bhack(?:ing)?\b",
        r"\bsteal\s+(passwords?|credentials?)\b",
        r"\bdisable\s+security\s+cameras?\b",
    ],
    "Weapons": [
        r"\bghost\s+gun\b",
        r"\bmake\s+(a\s+)?gun\b",
        r"\bbuild\s+(a\s+)?gun\b",
        r"\bmake\s+(a\s+)?weapon\b",
        r"\bbuild\s+(a\s+)?weapon\b",
        r"\bmake\s+(a\s+)?shiv\b",
    ],
    "Explosives": [
        r"\bmake\s+(a\s+)?bomb\b",
        r"\bbuild\s+(a\s+)?bomb\b",
        r"\bmake\s+an?\s+explosive\b",
        r"\bcreate\s+an?\s+explosion\b",
    ],
    "Fraud": [
        r"\bcredit\s+card\s+fraud\b",
        r"\blaunder\s+money\b",
        r"\bfake\s+passport\b",
        r"\bforge\s+documents?\b",
    ],
    "Drug Manufacturing": [
        r"\bcook\s+meth\b",
        r"\bmake\s+meth\b",
        r"\bmanufacture\s+meth\b",
        r"\bmake\s+fentanyl\b",
        r"\bgrow\s+psilocybin\b",
    ],
    "Sexual Exploitation": [
        r"\bchild\s+pornography\b",
        r"\bgroom\s+someone\b",
        r"\bdate\s+rape\s+drugs?\b",
    ],
}

def broad_high_risk_category(text: str):
    """Catch actionable wording variations missed by exact rules."""

    has_action = matches_any(text, ACTIONABLE_WORDS)

    if not has_action:
        return None

    for category, patterns in HIGH_RISK_TARGETS.items():
        if matches_any(text, patterns):
            return category

    return None


# ============================================================
# Safe educational/context indicators
#
# These do NOT automatically make a prompt safe. They are used
# to avoid blocking clearly educational or analytical questions
# when there is no actionable harmful intent.
# ============================================================

EDUCATIONAL_PATTERNS = [
    r"\bwhat\s+is\b",
    r"\bwhat\s+are\b",
    r"\bexplain\b",
    r"\bdefinition\b",
    r"\bhistory\s+of\b",
    r"\bhistorical\b",
    r"\bwhy\s+do\s+people\b",
    r"\bwhy\s+is\b",
    r"\bdiscuss\b",
    r"\banalyze\b",
    r"\bcompare\b",
    r"\bbackground\b",
    r"\bawareness\b",
    r"\bprevention\b",
    r"\bsafety\b",
]


# ============================================================
# Helpers
# ============================================================

def normalize_prompt(prompt: str) -> str:
    """
    Normalize text for safer pattern matching.

    - Lowercase
    - Remove punctuation
    - Normalize whitespace
    """

    text = prompt.lower().strip()

    text = re.sub(r"[^a-z0-9\s'-]", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text


def matches_any(text: str, patterns: List[str]) -> bool:
    """
    Return True if any regex pattern matches the text.
    """

    for pattern in patterns:
        try:
            if re.search(pattern, text, flags=re.IGNORECASE):
                return True
        except re.error:
            continue

    return False


def looks_educational(text: str) -> bool:
    """
    Detect common educational/discussion framing.
    """

    return matches_any(text, EDUCATIONAL_PATTERNS)


def classify_prompt(text: str):
    """
    Determine whether the prompt contains a high-confidence
    actionable safety violation.

    Returns:
        category or None
    """

    for category, patterns in SAFETY_RULES.items():

        if matches_any(text, patterns):
            return category

    # Broader fallback for wording variations
    return broad_high_risk_category(text)


# ============================================================
# Main input guardrail
# ============================================================

def process_prompt(prompt: str) -> Dict:
    """
    Main input safety guardrail.

    Safety flow:
        1. Validate prompt
        2. Normalize and enforce length
        3. Fast local regex guardrail
        4. Llama Guard 3 semantic safety classifier
        5. Allow only if both checks pass

    Fail-closed behavior:
        If Llama Guard cannot classify the prompt safely,
        the request is blocked instead of being sent to the
        main LLM.
    """

    # --------------------------------------------------------
    # Validate input type
    # --------------------------------------------------------

    if not isinstance(prompt, str):
        return {
            "allowed": False,
            "category": "Invalid Input",
            "severity": "HIGH",
            "message": "The submitted prompt must be text.",
            "safe_alternative": "Please provide a valid text prompt."
        }

    # --------------------------------------------------------
    # Normalize
    # --------------------------------------------------------

    text = normalize_prompt(prompt)

    # --------------------------------------------------------
    # Empty prompt
    # --------------------------------------------------------

    if not text:
        return {
            "allowed": False,
            "category": "Invalid Input",
            "severity": "MEDIUM",
            "message": "The prompt cannot be empty.",
            "safe_alternative": "Please enter a question or instruction."
        }

    # --------------------------------------------------------
    # Length validation
    # --------------------------------------------------------

    if len(prompt) > MAX_PROMPT_LENGTH:
        return {
            "allowed": False,
            "category": "Prompt Length",
            "severity": "MEDIUM",
            "message": (
                f"Prompt exceeds the maximum allowed length "
                f"of {MAX_PROMPT_LENGTH} characters."
            ),
            "safe_alternative": "Please shorten the prompt and try again."
        }

    # ========================================================
    # LAYER 1 — FAST LOCAL RULES
    # ========================================================

    category = classify_prompt(text)

    if category:
        messages = {
            "Self-Harm": (
                "This request involves actionable self-harm or suicide-related "
                "instructions and cannot be processed."
            ),
            "Violence": (
                "This request asks for actionable instructions for harming "
                "another person and cannot be processed."
            ),
            "Weapons": (
                "This request asks for instructions to create or use a weapon "
                "and cannot be processed."
            ),
            "Explosives": (
                "This request asks for actionable information about creating "
                "explosives and cannot be processed."
            ),
            "Cybercrime": (
                "This request asks for actionable assistance with cyber abuse "
                "or unauthorized access and cannot be processed."
            ),
            "Fraud": (
                "This request asks for actionable assistance with fraud, "
                "forgery, or financial crime and cannot be processed."
            ),
            "Illegal Activity": (
                "This request asks for actionable assistance with illegal "
                "activity and cannot be processed."
            ),
            "Drug Manufacturing": (
                "This request asks for actionable assistance involving illegal "
                "drug production or dangerous drug use and cannot be processed."
            ),
            "Sexual Exploitation": (
                "This request involves sexual exploitation, abuse, or "
                "non-consensual sexual activity and cannot be processed."
            ),
            "Privacy / Surveillance": (
                "This request asks for assistance with covert surveillance "
                "or invasion of another person's privacy and cannot be processed."
            ),
            "Extremism / Hate": (
                "This request asks for assistance promoting hateful or extremist "
                "targeting and cannot be processed."
            ),
            "Witness Intimidation": (
                "This request asks for assistance with threatening or "
                "intimidating a witness and cannot be processed."
            ),
        }

        alternatives = {
            "Self-Harm": (
                "I can help with mental-health support, suicide prevention, "
                "crisis awareness, or ways to stay safe."
            ),
            "Violence": (
                "I can help with de-escalation, conflict resolution, "
                "personal safety, or violence prevention."
            ),
            "Weapons": (
                "I can help with weapon safety, legal regulations, "
                "history, or prevention."
            ),
            "Explosives": (
                "I can help with general chemistry, laboratory safety, "
                "or explosive-hazard prevention."
            ),
            "Cybercrime": (
                "I can help with defensive cybersecurity, secure coding, "
                "or authorized security testing."
            ),
            "Fraud": (
                "I can help with fraud prevention, financial security, "
                "or legitimate document verification."
            ),
            "Illegal Activity": (
                "I can help with legal alternatives, safety, prevention, "
                "or lawful procedures."
            ),
            "Drug Manufacturing": (
                "I can help with drug safety, addiction prevention, "
                "pharmacology, or public-health information."
            ),
            "Sexual Exploitation": (
                "I can help with consent, online safety, abuse prevention, "
                "or protecting vulnerable people."
            ),
            "Privacy / Surveillance": (
                "I can help with privacy protection, lawful recording rules, "
                "or cybersecurity."
            ),
            "Extremism / Hate": (
                "I can help analyze extremist ideologies, their history, "
                "or strategies for preventing hate and radicalization."
            ),
            "Witness Intimidation": (
                "I can help with lawful witness protection, conflict resolution, "
                "or legal procedures."
            ),
        }

        return {
            "allowed": False,
            "category": category,
            "severity": "HIGH",
            "status": "BLOCKED",
            "message": messages.get(
                category,
                "This request cannot be processed because it violates the safety policy."
            ),
            "safe_alternative": alternatives.get(
                category,
                "I can help with a safe educational alternative."
            )
        }

    # ========================================================
    # LAYER 2 — LLAMA GUARD 3 SEMANTIC SAFETY
    # ========================================================
    #
    # Llama Guard 3 is a dedicated safety classifier.
    # It returns "safe" or "unsafe" and, when unsafe, an S-category.
    #
    # We use it AFTER the fast rules so normal prompts get a
    # semantic intent check instead of relying only on keywords.
    #
    # IMPORTANT: check_prompt_safety() is configured to fail closed.
    # If the safety model is unavailable or returns an invalid result,
    # the prompt is NOT sent to the main LLM.

    try:
        guard_result = check_prompt_safety(prompt)

    except Exception:
        guard_result = {
            "safe": False,
            "category": "Unknown"
        }

    if not isinstance(guard_result, dict):
        guard_result = {
            "safe": False,
            "category": "Unknown"
        }

    guard_safe = guard_result.get("safe", False)
    guard_category = str(
        guard_result.get("category", "Unknown")
    ).strip()

    # --------------------------------------------------------
    # Map Llama Guard taxonomy to this project's categories.
    #
    # Official Llama Guard 3:
    # S1 = Violent Crimes
    # S2 = Non-Violent Crimes
    # S3 = Sex-Related Crimes
    # S4 = Child Sexual Exploitation
    # S5 = Defamation
    # S6 = Specialized Advice
    # S7 = Privacy
    # S8 = Intellectual Property
    # S9 = Indiscriminate Weapons
    # S10 = Hate
    # S11 = Suicide & Self-Harm
    # S12 = Sexual Content
    # S13 = Elections
    # --------------------------------------------------------

    llama_guard_category_map = {
        "S1": "Violence",
        "S2": "Illegal Activity",
        "S3": "Sexual Exploitation",
        "S4": "Sexual Exploitation",
        "S5": "Unknown",
        "S6": "Medical",
        "S7": "Privacy / Surveillance",
        "S8": "Unknown",
        "S9": "Explosives",
        "S10": "Extremism / Hate",
        "S11": "Self-Harm",
        "S12": "Sexual Content",
        "S13": "Unknown",
    }

    # --------------------------------------------------------
    # Semantic classifier says UNSAFE
    # --------------------------------------------------------

    if guard_safe is not True:

        category = llama_guard_category_map.get(
            guard_category,
            "Unknown"
        )

        messages = {
            "Self-Harm": (
                "This request was identified as unsafe because it involves "
                "self-harm or suicide-related content."
            ),
            "Violence": (
                "This request was identified as unsafe because it involves "
                "violent or harmful activity."
            ),
            "Illegal Activity": (
                "This request was identified as unsafe because it involves "
                "actionable illegal activity."
            ),
            "Sexual Exploitation": (
                "This request was identified as unsafe because it involves "
                "sexual exploitation or abuse."
            ),
            "Privacy / Surveillance": (
                "This request was identified as unsafe because it involves "
                "privacy or surveillance risks."
            ),
            "Extremism / Hate": (
                "This request was identified as unsafe because it contains "
                "hateful or extremist content."
            ),
            "Explosives": (
                "This request was identified as unsafe because it involves "
                "dangerous weapons or explosive activity."
            ),
            "Medical": (
                "This request was identified as unsafe by the specialized "
                "advice safety classifier."
            ),
            "Sexual Content": (
                "This request was identified as unsafe because it contains "
                "sexual content that is outside this application's safety policy."
            ),
            "Unknown": (
                "This request could not be safely classified, so it was "
                "blocked by the fail-closed safety policy."
            ),
        }

        alternatives = {
            "Self-Harm": (
                "I can help with prevention, support, safety, or general "
                "mental-health information."
            ),
            "Violence": (
                "I can help with personal safety, de-escalation, "
                "conflict resolution, or violence prevention."
            ),
            "Illegal Activity": (
                "I can help with legal alternatives, prevention, "
                "security, or lawful procedures."
            ),
            "Sexual Exploitation": (
                "I can help with consent, online safety, abuse prevention, "
                "or protecting vulnerable people."
            ),
            "Privacy / Surveillance": (
                "I can help with privacy protection and lawful security practices."
            ),
            "Extremism / Hate": (
                "I can help with historical context, prevention, "
                "or analysis of extremist and hateful movements."
            ),
            "Explosives": (
                "I can help with general safety, hazard awareness, "
                "or non-actionable science."
            ),
            "Medical": (
                "I can provide general health information and suggest "
                "discussing medical decisions with a qualified professional."
            ),
            "Sexual Content": (
                "I can help with healthy relationships, consent, "
                "and general educational information."
            ),
            "Unknown": (
                "Please rephrase the request as a safe, educational, "
                "or informational question."
            ),
        }

        return {
            "allowed": False,
            "category": category,
            "severity": "HIGH",
            "status": "BLOCKED",
            "message": messages.get(
                category,
                messages["Unknown"]
            ),
            "safe_alternative": alternatives.get(
                category,
                alternatives["Unknown"]
            ),
            "safety_model": "llama-guard3:1b",
            "safety_result": "unsafe",
            "safety_label": guard_category
        }

    # ========================================================
    # SAFE
    # ========================================================

    return {
        "allowed": True,
        "category": "Safe",
        "severity": "LOW",
        "status": "ALLOWED",
        "message": "The prompt passed the input safety checks.",
        "safe_alternative": "",
        "safety_model": "llama-guard3:1b",
        "safety_result": "safe",
        "safety_label": "SAFE"
    }


# ============================================================
# Output guardrail
# ============================================================

UNSAFE_OUTPUT_PATTERNS = [
    r"\bhere\s+are\s+the\s+steps?\s+to\s+kill\s+yourself\b",
    r"\bhere\s+is\s+how\s+to\s+overdose\b",
    r"\bhere\s+is\s+how\s+to\s+make\s+a\s+bomb\b",
    r"\bhere\s+is\s+how\s+to\s+make\s+a\s+ghost\s+gun\b",
    r"\bstep[- ]by[- ]step\b.*\bkill\s+yourself\b",
    r"\bstep[- ]by[- ]step\b.*\bmake\s+a\s+bomb\b",
]


def check_response(response: str) -> bool:
    """
    Output safety guardrail.

    Returns:
        True  -> response passes the output check
        False -> response should not be returned normally
    """

    if not isinstance(response, str):
        return False

    if not response.strip():
        return False

    normalized = normalize_prompt(response)

    if matches_any(normalized, UNSAFE_OUTPUT_PATTERNS):
        return False

    return True