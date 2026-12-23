import os, json, csv, time
import requests
from bs4 import BeautifulSoup
from google import genai 

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
HEADERS = {"USER-AGENT": "learning-scraper/0.1 (your-email@example.com)"}

urls = []
with open("urls.txt")as f:
    for line in f:
        line = line.strip()
        if line:
            urls.append(line)
print("Loaded", len(urls), "URLs")

def get_text(url):
    r = requests.get(url, headers=HEADERS)
    if r.status_code != 200:
        print("Skipping", url, "Status", r.status_code)
        return None
    r.encoding= "utf-8"
    soup= BeautifulSoup(r.text, "html.parser")
    return soup.get_text(separator=" ", strip=True)[:4000]

def analyze(text):
    prompt = f"""Here is text from a web page:
{text}

RETURN ONLY a JSON object with these keys: "company", "what_they_do", "customers", "industry", "business_model", "key_products", "founded", "headquarters".
Each value is a short string.
Rules:
- "founded" and "headquarters": use only what the text states. If missing, use an empty string.
- "customers" and "business_model": briefly summarize from the text, even if not stated outright. For example, "subscribers (subscription streaming)" or "sells devices and services to consumers". Never answer with just "public" or "private".
- "key_products": the main products or services in plain words, such as "video streaming".
No explanation, no markdown."""
    for attempt in range(3):
        try:
            ai = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt)
            raw = ai.text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
            return json.loads(raw)
        except Exception as e:
            print("Attempt", attempt + 1, "failed", e)
            time.sleep(5)
    return None
rows = []
for url in urls:
    text = get_text(url)
    if not text:
        continue
    print(url,len(text))
    result= analyze(text)
    if result:
        result["url"] = url
        rows.append(result)
    time.sleep(2)

with open ("company_sheet.csv", "w", newline="", encoding="utf-8-sig")as f:
    writer= csv.DictWriter(f, fieldnames=["url", "company", "what_they_do", "customers", "industry", "business_model", "key_products", "founded", "headquarters"])
    writer.writeheader()
    writer.writerows(rows)

print("Saved", len(rows), "rows")
