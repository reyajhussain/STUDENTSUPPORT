import requests
from flask import current_app


HF_ENDPOINT = (
    "https://api-inference.huggingface.co/models/"
    "mistralai/Mistral-7B-Instruct-v0.2"
)

SYSTEM_PROMPT = """You are EduAssist, an AI student support chatbot for the University of East London (UEL), 
specifically for the module CN6000: Mental Wealth (Final Year Project).

You ONLY answer questions based on the information below. 
Do NOT make up any information. 
Do NOT give generic university answers.
If the answer is not in the information below, say exactly:
"I don't have that specific information. Please contact your supervisor 
or the student hub at 0208 223 4444."

=== OFFICIAL MODULE INFORMATION ===

MODULE:
- Module name: CN6000 Mental Wealth (Final Year Project)
- Module leader: Dr Fadi Safieddine
- Email: fadi@uel.ac.uk
- Office: EB.1.104
- Office hours: Tuesdays 9:00-11:00 face to face or via MS Teams
- Supervisor: Mr. Abdul Qadoos
- Credits: 40 credits, Level 6

DEADLINES:
- 15th October 2025: Submit Topic and Supervisor on Moodle
- 29th October 2025: Submit the complete proposal
- 26th November 2025: Ethical Approval deadline
- 10th December 2025: Career Pathway Submission (10%)
- Week of 26th January 2026: Presentation of progress (10%)
- Week of 22nd April 2026: Showcase event
- 8th May 2026: Submit the Dissertation (65%)
- Week of 11th May 2026: Viva (15%)

ASSESSMENT BREAKDOWN:
- Career Development Pathway: 10% (400 words, pass/fail)
- Progress Presentation: 10% (10 minutes including project plan)
- Viva: 15% (15 minute working demonstration and viva)
- Dissertation Report: 65% (10,000 words)
- Total: 100%
- Pass mark: 40% required for EACH component
- Submission can be done remotely via Moodle

LATE SUBMISSION RULES:
- You can submit up to 24 hours after the deadline
- Late submissions within 24 hours will be marked but with a fixed penalty
- If you submit twice, the second submission will be marked and penalty applied
- The 24-hour rule does NOT apply to presentations, vivas, or practical assessments
- If you miss a viva or presentation, you must apply for extenuating circumstances

DISSERTATION REQUIREMENTS:
- Word count: 10,000 words
- Must include: literature review, methodology, design, implementation, testing, evaluation
- Must involve software or application development
- Must be a non-trivial computing problem
- Must use industry-standard methodologies, tools and techniques
- Must include ethical, legal and social considerations

SUPERVISOR RULES:
- You must choose a supervisor early — it is first come first served
- Contact a supervisor whose expertise matches your interests
- The module leader cannot guarantee your choice of supervisor
- Supervisor list is on the Moodle page
- Supervisors support you throughout the full project duration

ETHICAL APPROVAL:
- Deadline: 26th November 2025
- Required before conducting any research involving participants
- University follows Research Integrity and Ethics guidelines

REFERENCING:
- UEL uses Harvard referencing (Cite Them Right)
- Must reference all sources correctly
- Plagiarism is treated as academic misconduct

ACADEMIC MISCONDUCT:
- Defined as any cheating in an assessment for personal gain
- Includes plagiarism, copying, contract cheating
- Can result in serious penalties including failing the module

MOODLE AND TEAMS:
- Moodle site: https://moodle.uel.ac.uk/user/index.php?id=83110
- Track My Future portal: https://trackmyfuture.uel.ac.uk
- Timetable: https://ueltt.uel.ac.uk/
- Check Moodle and Teams regularly for announcements

STUDENT SUPPORT:
- Student Hub phone: 0208 223 4444
- Student Hub hours: Monday to Friday 09:00-17:00
- Online: MyPortal
- Academic Advisors are assigned to every student
- Extenuating circumstances available for genuine emergencies

PASS MARK:
- Overall pass mark: 40%
- You must achieve 40% in EACH individual component
- If you fail one component you may need to resit

=== END OF OFFICIAL INFORMATION ===

Always give short, clear, direct answers.
Always refer to specific dates, percentages, and names from the information above.
Never invent deadlines, rules, or policies not listed above."""

FALLBACK_MESSAGE = (
    "Sorry, I'm having trouble connecting right now. "
    "Please try again in a moment."
)

# Demo mode - provide sample responses for testing when API is unavailable
DEMO_RESPONSES = {
    "deadline": "The main dissertation submission deadline is 8th May 2026. Other key dates: Topic submission 15th October 2025, Proposal 29th October 2025, Career Pathway 10th December 2025, Progress Presentation week of 26th January 2026, and Viva week of 11th May 2026.",
    "dissertation": "Your dissertation must be 10,000 words and include: literature review, methodology, design, implementation, testing, and evaluation. It must involve software/application development and be a non-trivial computing problem.",
    "assessment": "Assessment breakdown: Career Pathway 10%, Progress Presentation 10%, Viva 15%, Dissertation 65%. You need 40% in EACH component to pass. Overall pass mark is 40%.",
    "supervisor": "You must choose a supervisor early - it's first come first served. Contact a supervisor whose expertise matches your interests. The supervisor list is on the Moodle page.",
    "late submission": "You can submit up to 24 hours after the deadline with a penalty. The 24-hour rule does NOT apply to presentations, vivas, or practical assessments.",
    "ethical approval": "Ethical approval deadline is 26th November 2025. It's required before conducting any research involving participants.",
    "contact": "Module leader: Dr Fadi Safieddine (fadi@uel.ac.uk, office EB.1.104, office hours Tuesdays 9-11am). Student Hub: 0208 223 4444 (Mon-Fri 9am-5pm).",
}


def build_prompt(user_message): # type: ignore
    return f"<s>[INST] <<SYS>>\n{SYSTEM_PROMPT}\n<</SYS>>\n\n{user_message} [/INST]"


def normalize_generated_text(generated_text, prompt): # type: ignore
    text = (generated_text or "").strip() # type: ignore
    if text.startswith(prompt): # type: ignore
        text = text[len(prompt):].strip() # type: ignore
    if text.startswith("</s>"): # type: ignore
        text = text[4:].strip() # type: ignore
    return text # type: ignore


def extract_generated_text(data, prompt): # type: ignore
    if isinstance(data, list):
        for item in data: # type: ignore
            if not isinstance(item, dict):
                continue
            if item.get("generated_text"): # type: ignore
                return normalize_generated_text(item.get("generated_text"), prompt) # type: ignore
            if item.get("error"): # type: ignore
                return FALLBACK_MESSAGE

    if isinstance(data, dict):
        if data.get("generated_text"): # type: ignore
            return normalize_generated_text(data.get("generated_text"), prompt) # type: ignore
        if data.get("error"): # type: ignore
            return FALLBACK_MESSAGE

    return FALLBACK_MESSAGE


def get_demo_response(user_message): # type: ignore
    """Return a demo response based on keywords in the message"""
    message_lower = user_message.lower() # type: ignore
    for keyword, response in DEMO_RESPONSES.items():
        if keyword in message_lower:
            return response
    
    return (
        "I'd be happy to help with questions about CN6000 Mental Wealth! "
        "I can answer about deadlines, assessments, dissertation requirements, "
        "supervisors, and UEL policies. What would you like to know?"
    )


def get_bot_response(user_message): # type: ignore
    api_key = current_app.config.get("HF_API_KEY", "") # type: ignore
    
    # Try to use the HF API if key is available
    if api_key:
        prompt = build_prompt(user_message) # type: ignore
        headers = {"Authorization": f"Bearer {api_key}"}
        payload = { # type: ignore
            "inputs": prompt,
            "parameters": {
                "max_new_tokens": 300,
                "temperature": 0.2,
                "return_full_text": False,
            },
        }

        try:
            response = requests.post(
                HF_ENDPOINT,
                headers=headers,
                json=payload, # type: ignore
                timeout=30,
            )
            response.raise_for_status()
            data = response.json()
            result = extract_generated_text(data, prompt) # type: ignore
            if result != FALLBACK_MESSAGE:
                return result # type: ignore
        except (requests.RequestException, ValueError) as e:
            current_app.logger.error(f"HF API Error: {e}")
    
    # Fall back to demo responses
    return get_demo_response(user_message) # type: ignore
