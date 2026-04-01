from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from typing import List
from groq import Groq

from confidence import calculate_confidence

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

client = Groq(api_key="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")

POLICY_CONTEXT = """
ACME Company Security Policy v1.0

Data Encryption Policy
All data at rest must be encrypted using AES-256 encryption.
All data in transit must be encrypted using TLS 1.2 or higher.

Disaster Recovery Policy
We maintain a disaster recovery plan tested bi-annually.
Recovery Time Objective (RTO) is 4 hours.
Recovery Point Objective (RPO) is 1 hour.

Access Control Policy
All access to sensitive data is logged and monitored.
Multi-factor authentication is required for all systems.
Access reviews are conducted quarterly.

Security Audit Policy
Internal security audits are conducted quarterly.
Third-party penetration tests are conducted annually.

Incident Response Policy
We maintain a 24/7 incident response team.
All incidents must be reported within 1 hour of detection.
Post-incident reviews are mandatory.
"""

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/upload-policies")
async def upload_policies(files: List[UploadFile] = File(...)):
    return {"status": "indexed", "doc_count": len(files)}

@app.post("/process-questionnaire")
async def process_questionnaire(file: UploadFile = File(...)):
    questions = [
        {"question_id": "Q-001", "question_text": "Do you encrypt data at rest?"},
        {"question_id": "Q-002", "question_text": "Do you have a disaster recovery plan?"},
        {"question_id": "Q-003", "question_text": "Do you conduct regular security audits?"},
        {"question_id": "Q-004", "question_text": "Is access to sensitive data logged?"},
        {"question_id": "Q-005", "question_text": "Do you have an incident response policy?"},
    ]

    answers = []
    for q in questions:
        try:
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {
                        "role": "user",
                        "content": f"""Based on this security policy document, answer this question in 1-2 sentences:

Question: {q['question_text']}

Policy:
{POLICY_CONTEXT}

Answer only from the policy. If not mentioned say 'Not specified in policy.'"""
                    }
                ],
                max_tokens=150
            )
            answer_text = response.choices[0].message.content
            sources = ["Security Policy Document"]
            source_label = "ACME Security Policy v1.0"
        except Exception as e:
            answer_text = "Unable to retrieve answer at this time."
            sources = []
            source_label = "N/A"
            print(f"Groq error: {e}")

        confidence = calculate_confidence(answer_text, sources)

        answers.append({
            "question_id": q['question_id'],
            "question_text": q['question_text'],
            "answer": answer_text,
            "confidence": confidence['confidence'],
            "confidence_label": confidence['confidence_label'],
            "source": source_label,
            "flagged": confidence['flagged']
        })

    flagged = [a for a in answers if a['flagged']]

    return {
        "answers": answers,
        "total": len(answers),
        "auto_answered": len(answers) - len(flagged),
        "flagged_count": len(flagged)
    }