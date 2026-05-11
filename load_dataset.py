import re
import requests
import json
from datasets import load_dataset

# Configuration
URL = "http://25.28.213.117:1234/v1/chat/completions" # Adjust if your IP changed
DATASET_NAME = "TAUR-Lab/MuSR"

def extract_facts_with_llama(narrative, suspects):
    """
    Sends the mystery narrative to Llama 3.1 to extract Prolog-ready facts.
    """
    system_prompt = (
        "You are a logic extraction tool. Extract facts from the story as JSON. "
        "Rules:\n"
        "1. Identify suspects, their locations, and their motives.\n"
        "2. Normalize all names to lowercase with underscores (e.g., 'Detective Smith' -> 'detective_smith').\n"
        "3. Ensure the 'subject' field matches names in the provided suspect list.\n"
        "4. Output ONLY JSON."
    )

    user_content = f"""Story: {narrative}
Suspects: {suspects}

JSON Output Format:
{{
  "facts": [
    {{"type": "suspect", "subject": "name"}},
    {{"type": "location", "subject": "name", "value": "place"}},
    {{"type": "motive", "subject": "name", "value": "reason"}}
  ]
}}"""

    payload = {
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content}
        ],
        "temperature": 0.1, # Slightly above 0 helps Llama with formatting
        "model": "llama-3.1", 
        "response_format": {"type": "text"}
    }

    try:
        response = requests.post(URL, json=payload, timeout=120)
        response_data = response.json()
    
        # Debug print if 'choices' is missing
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
    puzzle = ds[0] # Using the first mystery
    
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