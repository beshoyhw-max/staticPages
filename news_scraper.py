import requests
import json
import pandas as pd
from datetime import datetime, timedelta
import time
import os

# --- Token Management ---
# REPLACED WITH GOOGLE GEMINI API KEY
GOOGLE_API_KEY = "YOUR_GOOGLE_API_KEY_HERE"
# --- End Token Management ---

url = "News"

headers = {
    "accept": "application/json, text/plain, */*",
    "accept-language": "en-US,en;q=0.9",
    "content-type": "application/json;charset=UTF-8",
    "cookie": "cookie"
}

countries = [
    {"english": "Mali", "chinese": "马里"},
    {"english": "Eritrea", "chinese": "厄立特里亚"},
    {"english": "", "chinese": "刚果（布）"},
    {"english": "Djibouti", "chinese": "吉布提"},
    {"english": "", "chinese": "南苏丹"},
    {"english": "Equatorial Guinea", "chinese": "赤道几内亚"},
    {"english": "Gabon", "chinese": "加蓬"},
    {"english": "Chad", "chinese": "乍得"},
    {"english": "Central African Republic", "chinese": "中非"},
    {"english": "Benin", "chinese": "贝宁"},
    {"english": "Burkina Faso", "chinese": "布基纳法索"},
    {"english": "Togo", "chinese": "多哥"},
    {"english": "Guinea", "chinese": "几内亚"},
    {"english": "Mauritania", "chinese": "毛里塔尼亚"},
    {"english": "Cape Verde", "chinese": "佛得角"},
    {"english": "Gambia", "chinese": "冈比亚"},
    {"english": "Guinea-Bissau", "chinese": "几内亚比绍"},
    {"english": "Niger", "chinese": "尼日尔"},
    {"english": "Tunisia", "chinese": "突尼斯"},
    {"english": "Morocco", "chinese": "摩洛哥"},
     {"english": "Cameroon", "chinese": "喀麦隆"},
    {"english": "Senegal", "chinese": "塞内加尔"},
    {"english": "Algeria", "chinese": "阿尔及利亚"},
    {"english": "", "chinese": "刚果（金）"}


]

def classify_article_with_google_api(title, content):
    """
    Uses Google Gemini API to classify an article, with a retry mechanism.
    """
    if not title:
        return "N/A"

    # Use Gemini 2.0 Flash-Lite as it is a cost-effective/free-tier friendly model.
    # If this model name is not yet active in the public API, 'gemini-1.5-flash' is a safe fallback with 1500 RPD.
    # Using 'gemini-2.0-flash-lite-preview-02-05' or 'gemini-2.0-flash-lite' based on recent availability.
    # We will use 'gemini-2.0-flash-lite' which often points to the latest lite version.
    model_name = "gemini-2.0-flash-lite"
    api_url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={GOOGLE_API_KEY}"

    prompt = f"""You are an expert analyst specializing in immediate public safety threats. Your task is to classify news articles based on whether they describe events that are currently putting people's physical safety or business at risk.

**Classification Categories:**
**CLASSIFY AS "security-related" ONLY for articles describing:**
- Active armed violence, shootings, bombings, or attacks
- Ongoing military conflicts or battles
- Natural disasters with immediate casualties or evacuations
- Infrastructure collapses causing injuries/deaths
- Disease outbreaks with high mortality rates
- Mass casualties or emergency situations
- Active terrorist incidents or imminent terrorist threats
- Violent riots or civil unrest with casualties
- Foreigners Deportation without a reason

**CLASSIFY AS "not security-related" for articles about:**
- Diplomatic relations, meetings, or negotiations
- Political appointments, expulsions, or administrative changes
- Defense talks, military agreements, or strategic discussions
- UN operations, peacekeeping deployments, or diplomatic missions
- Policy announcements, regulations, or government decisions
- Economic agreements, business deals, or trade relations
- Research programs, facility closures, or institutional changes
- Political tensions or disagreements (without violence)
- All other news including routine politics, economics, sports, entertainment, technology (unless safety-related), lifestyle, business news, etc.

**Key Question:** "Are people currently being physically harmed, injured, or killed as described in this article?"

**Instructions:**
1. Analyze the article's main topic and themes
2. Consider if the content describes something that could endanger or threaten the safety of people living in the country
3. Include both domestic and international security/safety issues
4. Think about immediate and potential future safety implications
5. On the first line, respond with ONLY ONE WORD: either "security-related" or "not security-related".
6. On the second line, provide a concise summary of the article in Chinese. The summary must not exceed 300 characters.

**Article to Classify:**

Title: {title}

Content: {content or "No content available , Use your reasoning and knowledge to make take the decision."}

**Classification:**"""

    payload = {
        "contents": [{
            "parts": [{"text": prompt}]
        }]
    }

    request_headers = {
        "Content-Type": "application/json"
    }

    for attempt in range(50):
        try:
            # verify=False is used as requested to disable SSL verification
            response = requests.post(api_url, headers=request_headers, json=payload, timeout=60, verify=False)

            if response.status_code == 429:
                print(f"        Rate limit exceeded (429). Retrying in {5 * (attempt + 1)} seconds...")
                time.sleep(5 * (attempt + 1))
                continue

            response.raise_for_status()
            result = response.json()

            # Parse Gemini response
            try:
                raw_content = result['candidates'][0]['content']['parts'][0]['text']
            except (KeyError, IndexError):
                print(f"        Unexpected API response structure: {result}")
                return "API_Error"

            # Check for thinking blocks if using a thinking model (unlikely for Flash-Lite but good practice from original code)
            if "</think>" in raw_content:
                parsed_content = raw_content.split("</think>", 1)[1].lstrip()
                return parsed_content
            else:
                return raw_content

        except requests.exceptions.RequestException as e:
            print(f"        API error (attempt {attempt + 1}/50): {e}")
            if attempt < 49:
                print("        Retrying in 5 seconds...")
                time.sleep(5)

    return "API_Error"

def fetch_data_for_country(english_name, chinese_name):
    end_date = datetime.now().strftime("%Y-%m-%d 00:00:00")
    start_date = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d 00:00:00")
    page_size = 100
    excel_file = f"{chinese_name}.xlsx"

    # --- RESUME LOGIC ---
    all_data = []
    start_page = 1

    # Track existing titles to prevent duplicates if we resume mid-page
    existing_titles = set()

    if os.path.exists(excel_file):
        print(f"    Found existing file for {chinese_name}. Checking progress...")
        try:
            df_existing = pd.read_excel(excel_file)
            existing_count = len(df_existing)

            if existing_count > 0:
                # Calculate start page: (250 rows // 100) + 1 = Start at Page 3
                start_page = (existing_count // page_size) + 1

                # Load existing data to memory so we append to it
                all_data = df_existing.to_dict('records')

                # Populate the set of existing titles for fast duplicate checking
                for row in all_data:
                    if 'news_headline' in row and row['news_headline']:
                        existing_titles.add(row['news_headline'])

                print(f"    Resuming {chinese_name} from Page {start_page} (Found {existing_count} existing records).")
            else:
                print(f"    File exists but is empty. Starting from Page 1.")
        except Exception as e:
            print(f"    Error reading existing file: {e}. Starting from scratch.")
            start_page = 1
            all_data = []
    else:
        print(f"    No existing file for {chinese_name}. Starting from Page 1.")

    data = {
        "contentSearchKey1": "",
        "contentSearchKey2": "",
         "creation_date_end": end_date,
        "creation_date_start": start_date,
        "site_name": [],
        "titleOrContentSearchKey1": "",
        "titleOrContentSearchKey2": "",
        "titleSearchKey1": f"{chinese_name},{english_name}",
        "titleSearchKey2": "",
        "pageSize": page_size,
        "pageIndex": start_page
    }

    while True:
        print(f"    Fetching Page {data['pageIndex']} for {chinese_name}...")
        try:
            response = requests.post(url, headers=headers, data=json.dumps(data), verify=False)
        except requests.exceptions.RequestException as e:
            print(f"    Network Error on Page {data['pageIndex']}: {e}")
            print("    Stopping this country to save progress.")
            break

        if response.status_code == 200:
            try:
                response_data = response.json()
            except json.JSONDecodeError:
                print("    Error: Failed to decode JSON. Cookie might be invalid.")
                break

            # Verify structure
            if "result" not in response_data or response_data["result"] is None:
                print(f"    API returned unexpected structure: {response_data}")
                print("    !!! YOUR COOKIE HAS LIKELY EXPIRED. STOP, UPDATE COOKIE, AND RESTART !!!")
                break

            result_wrapper = response_data.get("result", {}).get("data", [])

            if not result_wrapper:
                print("    No data wrapper found. Ending fetch.")
                break

            result_data = result_wrapper[0].get("data", [])

            if not result_data:
                print("    Page is empty. Finished fetching.")
                break

            processed_data = []
            new_items_count = 0

            for item in result_data:
                item["country"] = chinese_name
                title = item.get("news_headline")
                content = item.get("news_abstract")

                # --- DUPLICATE CHECK ---
                # If we resumed mid-page, this title might already be in Excel.
                if title in existing_titles:
                    # Skip without calling AI API
                    continue

                print(f"    Classifying article: {title}")
                classification_result = classify_article_with_google_api(title, content)

                if classification_result and classification_result not in ["N/A", "Auth_Error", "API_Error"]:
                    lines = classification_result.split('\n', 1)
                    classification = lines[0].strip()
                    summary = lines[1].strip() if len(lines) > 1 else ""
                else:
                    classification = classification_result
                    summary = ""

                item["classification"] = classification
                item["summary"] = summary

                processed_data.append(item)
                existing_titles.add(title) # Add to set to prevent duplicates within this run
                new_items_count += 1

            # Add processed data to main list
            all_data.extend(processed_data)
            print(f"    Processed {new_items_count} NEW articles (Skipped {len(result_data) - new_items_count} duplicates).")

            # --- INCREMENTAL SAVE ---
            # Save after EVERY page so if it crashes, data is safe
            columns_to_keep = ["news_abstract", "news_headline", "news_publish_date", "news_url", "site_name", "country", "classification", "summary"]
            df = pd.DataFrame(all_data)
            df = df[columns_to_keep] if set(columns_to_keep).issubset(df.columns) else df
            df.to_excel(excel_file, index=False)
            print(f"    > Progress saved to {excel_file} (Total rows: {len(df)})")

            # Check if we are done
            total = response_data.get("result", {}).get("data", [{}])[0].get("total", 0)

            # If we have collected all data OR the page returned was partial
            if len(all_data) >= total or len(result_data) < data["pageSize"]:
                print("    Reached end of data for this country.")
                break

            data["pageIndex"] += 1
        else:
            print(f"    Error: HTTP {response.status_code}")
            print(f"    Response: {response.text}")
            print("    !!! COOKIE EXPIRED OR API ERROR. STOPPING. !!!")
            break

    return pd.DataFrame(all_data)

# Initialize an empty DataFrame to store all data
all_data_df = pd.DataFrame()

for country in countries:
    english_name = country["english"]
    chinese_name = country["chinese"]
    print(f"Fetching data for {english_name} ({chinese_name})...")
    df_country = fetch_data_for_country(english_name, chinese_name)
    all_data_df = pd.concat([all_data_df, df_country], ignore_index=True)

# Save the combined data to a big merged Excel file
all_data_df.to_excel("news_data.xlsx", index=False)
print("All data has been processed and saved to news_data.xlsx.")