import pandas as pd
from google import genai
from agent import run_agent
from logger import log

INPUT_PATH = r"..\support_tickets\support_tickets.csv"
OUTPUT_PATH = r"..\support_tickets\output.csv"

client = genai.Client()
MODEL = "gemini-2.5-flash"

df = pd.read_csv(INPUT_PATH)

results = []

log("RUN_START", f"{len(df)} tickets")

for i, row in df.iterrows():

    issue = str(row.get("Issue", "")).strip()
    subject = str(row.get("Subject", "")).strip()
    company = str(row.get("Company", "")).strip()

    if company.lower() == "nan":
        company = ""

    query = f"{subject}\n{issue}\n{company}"

    log("TICKET", f"{i+1}")

    try:
        out = run_agent(client, MODEL, query)

        results.append({
            "issue": issue,
            "subject": subject,
            "company": company,
            "response": out["response"],
            "product_area": out["product_area"],
            "status": out["status"],
            "request_type": out["request_type"],
            "justification": out["justification"]
        })

    except Exception as e:
        log("ERROR", str(e))

        results.append({
            "issue": issue,
            "subject": subject,
            "company": company,
            "response": "Escalated due to system error.",
            "product_area": "unknown",
            "status": "escalated",
            "request_type": "invalid",
            "justification": "Runtime failure fallback."
        })

    log("SEPARATOR", "----------------")

pd.DataFrame(results).to_csv(OUTPUT_PATH, index=False)

log("RUN_END", "Completed")

print("✅ Done")