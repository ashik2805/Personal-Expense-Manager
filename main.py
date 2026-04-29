from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import pandas as pd
import base64
from bs4 import BeautifulSoup

def clean_html(raw_html):
    soup = BeautifulSoup(raw_html, "html.parser")
    return soup.get_text(separator=" ", strip=True)

SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']


# 🔐 Step 1: Authenticate Gmail
def authenticate_gmail():
    flow = InstalledAppFlow.from_client_secrets_file(
        'credentials.json', SCOPES)
    
    creds = flow.run_local_server(port=0)
    return creds


# 🧠 Step 2: Extract email body (handles HTML + nested parts)
def extract_body(payload):
    if 'parts' in payload:
        for part in payload['parts']:
            result = extract_body(part)
            if result:
                return result

    if payload.get('mimeType') in ['text/plain', 'text/html']:
        body = payload.get('body', {}).get('data')
        if body:
            return base64.urlsafe_b64decode(body).decode(errors='ignore')

    return ""


# 📧 Step 3: Fetch Emails
def get_emails():
    creds = authenticate_gmail()
    service = build('gmail', 'v1', credentials=creds)

    results = service.users().messages().list(
        userId='me',
        q="(debited OR spent OR transaction OR UPI OR INR) newer_than:7d"
    ).execute()

    messages = results.get('messages', [])

    email_data = []

    for msg in messages[:10]:  # limit for testing
        txt = service.users().messages().get(
            userId='me', id=msg['id']).execute()

        payload = txt['payload']

        raw_data = extract_body(payload)
        data = clean_html(raw_data)

        if data.strip():  # only keep non-empty emails
            email_data.append(data)

    return email_data


# 🧠 Step: Define function FIRST (before usage)
def extract_expense(text):
    import re
    text_lower = text.lower()

    # 💰 Amount extraction (safe)
    amount = None
    amount_match = re.search(r'(₹|rs\.?|inr)\s?([\d,]+(\.\d{1,2})?)', text_lower)

    if amount_match:
        amount_str = amount_match.group(2)
        if amount_str:
            try:
                amount = float(amount_str.replace(',', ''))
            except:
                amount = None

    # 🏪 Merchant extraction
    merchant = "Unknown"
    patterns = [
        r'at\s([a-zA-Z0-9\s]+)',
        r'to\s([a-zA-Z0-9\s]+)',
    ]

    for p in patterns:
        match = re.search(p, text_lower)
        if match:
            merchant = match.group(1).strip()
            break

    # 🏷️ Categorization
    if any(w in text_lower for w in ["swiggy", "zomato"]):
        category = "Food"
    elif any(w in text_lower for w in ["uber", "ola"]):
        category = "Travel"
    elif any(w in text_lower for w in ["amazon", "flipkart"]):
        category = "Shopping"
    else:
        category = "Others"

    return {
        "amount": amount,
        "merchant": merchant.title(),
        "category": category
    }


# 🚀 Step 4: Run
emails = get_emails()

structured_data = []

for i, email in enumerate(emails):
    expense = extract_expense(email)

    if expense["amount"]:  # only valid expenses
        structured_data.append(expense)

        print(f"\n--- EXPENSE {i+1} ---")
        print(expense)

df = pd.DataFrame(structured_data)

df.to_csv("expenses.csv", index=False)

print("\n✅ Expenses saved to expenses.csv")