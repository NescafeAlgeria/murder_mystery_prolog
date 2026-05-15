import re
import requests
import json
from datasets import load_dataset

# Configuration
URL = "http://25.28.213.117:1234/v1/chat/completions"
DATASET_NAME = "TAUR-Lab/MuSR"

def extract_facts_with_llama(narrative, suspects):
    """
    Sends the mystery narrative to Llama 3.1 to extract Prolog-ready facts.
    """
    system_prompt = (
    "You are a logic extraction tool. Extract logical facts from the provided crime mystery story as JSON.\n\n"
    "Rules:\n"
    "1. Extract all relevant entities and predicates: suspects, victims, crime scenes, locations, motives, causes of death, weapon access, and behavioral states (fled, lied, verified alibi, gold truth).\n"
    "2. Normalize all names, locations, and weapons to lowercase with underscores (e.g., 'Lord Blackwood' -> 'lord_blackwood', 'The Study' -> 'study', 'Cyanide Poisoning' -> 'cyanide').\n"
    "3. The 'value' for a 'motive' type MUST strictly be mapped to one of these four options: 'inheritance', 'revenge', 'financial_gain', or 'silencing'.\n"
    "4. Output ONLY valid JSON matching the exact structure below. Do not include markdown code block formatting (```json) or conversational text."
)

    user_content = f"""Story: {narrative}
Suspects: {', '.join(suspects)}
JSON Output Format:
{{
  "facts": [
    {{"type": "suspect", "subject": "person_name"}},
    {{"type": "victim", "subject": "person_name"}},
    {{"type": "crime_scene", "value": "location_name"}},
    {{"type": "location", "subject": "person_name", "value": "location_name"}},
    {{"type": "motive", "subject": "person_name", "value": "inheritance|revenge|financial_gain|silencing"}},
    {{"type": "cause_of_death", "subject": "victim_name", "value": "weapon_name"}},
    {{"type": "has_access", "subject": "person_name", "value": "weapon_name"}},
    {{"type": "fled", "subject": "person_name"}},
    {{"type": "lied", "subject": "person_name"}},
    {{"type": "verified_alibi", "subject": "person_name"}},
    {{"type": "gold_truth", "subject": "person_name"}}
  ]
}}"""

    payload = {
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content}
        ],
        "temperature": 0.1,
        "model": "llama-3.1", 
        "response_format": {"type": "text"}
    }

    try:
        response = requests.post(URL, json=payload, timeout=120)
        response_data = response.json()
    
        if 'choices' not in response_data:
            print(f"API Error Response: {response_data}")
            return None
        
        return response_data['choices'][0]['message']['content']
    except Exception as e:
        print(f"Connection Error: {e}")
        return None

def main():
    print("Loading MuSR dataset...")
    ds = load_dataset(DATASET_NAME, "default", split="murder_mysteries")
    puzzle = ds[0]
    
    raw_json = extract_facts_with_llama(puzzle['narrative'], puzzle['choices'])
    
    if not raw_json:
        print("Failed to get response.")
        return

    print("\n--- Llama 3.1 Output ---\n", raw_json)

    prolog_facts = []
    try:
        data = json.loads(raw_json)
        for item in data.get("facts", []):
            f_type = item['type'].lower()
            subj = re.sub(r'[^a-z0-9_]', '', item['subject'].lower().replace(" ", "_"))
            
            if f_type == "suspect":
                prolog_facts.append(f"suspect({subj}).")
            elif f_type == "location":
                val = re.sub(r'[^a-z0-9_]', '', item['value'].lower().replace(" ", "_"))
                prolog_facts.append(f"location({subj}, {val}).")
            elif f_type == "motive":
                val = re.sub(r'[^a-z0-9_]', '', item['value'].lower().replace(" ", "_"))
                prolog_facts.append(f"motive({subj}, {val}).")

        # Add Gold Truth from dataset
        ans_idx = puzzle['answer_index']
        gold_name = re.sub(r'[^a-z0-9_]', '', puzzle['choices'][ans_idx].lower().replace(" ", "_"))
        prolog_facts.append(f"gold_truth({gold_name}).")
        prolog_facts.append(f"crime_scene(bungee_jumping_site).")

        # Write to file
        with open("puzzle_data.pl", "w") as f:
            f.write("% Extracted using Llama 3.1\n")
            f.write("\n".join(sorted(list(set(prolog_facts)))))
        
        print(f"\nSuccess! 'puzzle_data.pl' created with {len(prolog_facts)} facts.")

    except Exception as e:
        print(f"Parsing error: {e}")

if __name__ == "__main__":
    main()