import os
import json

# Try to use LangChain + OpenAI when possible, otherwise fallback to simple rule-based analysis.
USE_LANGCHAIN = False
try:
    from langchain.llms import OpenAI
    from langchain.prompts import PromptTemplate
    USE_LANGCHAIN = True
except Exception:
    USE_LANGCHAIN = False

def _fallback_analysis(feedback_text: str):
    # Simple heuristic sentiment & category detection (fallback)
    text = feedback_text.lower()
    positive_words = ['good', 'great', 'excellent', 'helpful', 'happy', 'satisfied', 'love']
    negative_words = ['bad', 'poor', 'frustrat', 'delay', 'angry', 'hate', 'terrible', 'problem', 'issue']
    categories = {
        "Academics": ['teacher', 'lecture', 'exam', 'grading', 'curriculum', 'class'],
        "Facilities": ['hostel', 'canteen', 'facility', 'building', 'clean', 'toilet', 'library'],
        "Communication": ['email', 'call', 'message', 'notice', 'inform', 'communication'],
        "Administration": ['fee', 'admission', 'office', 'application', 'admin', 'registration'],
    }

    sentiment = "Neutral"
    if any(w in text for w in positive_words) and not any(w in text for w in negative_words):
        sentiment = "Positive"
    elif any(w in text for w in negative_words) and not any(w in text for w in positive_words):
        sentiment = "Negative"
    else:
        # mixed or not clear
        sentiment = "Neutral"

    detected_category = "General"
    for cat, keywords in categories.items():
        if any(k in text for k in keywords):
            detected_category = cat
            break

    summary = (feedback_text[:200] + '...') if len(feedback_text) > 200 else feedback_text
    return {"sentiment": sentiment, "category": detected_category, "summary": summary}

def analyze_feedback(feedback_text: str):
    # If LangChain + OpenAI is installed and OPENAI_API_KEY is set, use it.
    if USE_LANGCHAIN and os.environ.get("OPENAI_API_KEY"):
        try:
            llm = OpenAI(temperature=0, model_name="gpt-3.5-turbo")
            prompt = PromptTemplate.from_template("""You are an assistant that analyzes parent feedback.
Given the feedback delimited by triple quotes, produce JSON with keys:
sentiment (Positive/Negative/Neutral),
category (one of: Academics, Facilities, Communication, Administration, General),
summary (one short 1-2 sentence summary).
Feedback: """'''{feedback}'''"""")
            formatted = prompt.format(feedback=feedback_text)
            resp = llm(formatted)
            # Attempt to parse JSON from response; if not parsable, return fallback
            try:
                parsed = json.loads(resp)
                return parsed
            except Exception:
                # try to extract JSON substring
                import re
                m = re.search(r'\{.*\}', resp, re.S)
                if m:
                    try:
                        return json.loads(m.group(0))
                    except Exception:
                        return _fallback_analysis(feedback_text)
                return _fallback_analysis(feedback_text)
        except Exception:
            return _fallback_analysis(feedback_text)
    else:
        return _fallback_analysis(feedback_text)
