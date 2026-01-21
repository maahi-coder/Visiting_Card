import re

def extract_details(ocr_results):
    data = {
        "name": "",
        "company": "",
        "phone": "",
        "email": "",
        "address": ""
    }

    texts = []
    candidates = []

    for box, text, conf in ocr_results:
        if conf < 0.3:  # Lowered threshold to catch more text
            continue

        # box = [[x1,y1],[x2,y2],[x3,y3],[x4,y4]]
        height = abs(box[0][1] - box[2][1])
        y_pos = box[0][1]

        candidates.append({
            "text": text,
            "height": height,
            "y": y_pos,
            "conf": conf
        })

        texts.append(text)

    full_text = " ".join(texts)

    # -------- PHONE --------
    # Supports: +91-9876543210, +91 9876543210, 9876543210, (91) 9876543210, etc.
    phone_patterns = [
        r'\+91[\s\-]?\d{10}',
        r'\(\d{2}\)[\s\-]?\d{8}',
        r'\b\d{10}\b',
        r'\d{3}[\s\-]\d{3}[\s\-]\d{4}'
    ]
    for pattern in phone_patterns:
        phone_match = re.search(pattern, full_text)
        if phone_match:
            data["phone"] = phone_match.group(0).strip()
            break

    # -------- EMAIL --------
    email_match = re.search(
        r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
        full_text
    )
    if email_match:
        data["email"] = email_match.group(0)

    # -------- NAME = First 2-3 words from top (usually near top of card) --------
    top_candidates = sorted(candidates, key=lambda x: x["y"])[:8]
    for c in top_candidates:
        text_clean = c["text"].strip()
        words = text_clean.split()
        
        # Accept 1-3 words, mostly letters (allows some punctuation)
        if 1 <= len(words) <= 3:
            if all(w.replace(".", "").replace("-", "").isalpha() for w in words):
                if c["conf"] > 0.5:  # Higher confidence for names
                    data["name"] = text_clean.title()
                    break

    # -------- COMPANY = Look for keywords or large text in middle section --------
    # Exclude very top (likely name) and very bottom (likely address)
    middle_candidates = [c for c in candidates if 0.15 < (c["y"] / 2000) < 0.85]  # Approximate middle
    medium_height_candidates = [c for c in middle_candidates if 15 < c["height"] < 80]
    
    if medium_height_candidates:
        company = max(medium_height_candidates, key=lambda x: x["height"])
        data["company"] = company["text"].strip().title()
    elif middle_candidates:
        company = max(middle_candidates, key=lambda x: x["height"])
        data["company"] = company["text"].strip().title()

    # -------- ADDRESS = keywords + context --------
    address_keywords = ["no", "floor", "nagar", "road", "street", "city", "state", 
                       "chennai", "india", "bangalore", "mumbai", "delhi", "apt", "suite"]
    addr = []
    for t in texts:
        t_lower = t.lower()
        if any(k in t_lower for k in address_keywords):
            addr.append(t.strip())

    data["address"] = " ".join(addr) if addr else ""

    return data
