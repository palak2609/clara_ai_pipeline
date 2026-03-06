import os
import re
import json
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEMO_FOLDER = os.path.join(BASE_DIR, "dataset", "demo")
ONBOARDING_FOLDER = os.path.join(BASE_DIR, "dataset", "onboarding")
OUTPUTS_FOLDER = os.path.join(BASE_DIR, "outputs", "accounts")

def read_transcripts(folder):
    transcripts = {}
    
    if not os.path.exists(folder):
        return transcripts
    
    for file in os.listdir(folder):
        if file.endswith(".txt"):
            path = os.path.join(folder, file)
            with open(path, "r", encoding="utf-8") as f:
                transcripts[file] = f.read()
    
    return transcripts


def extract_account_info(transcript):
    text = transcript.lower()
    data = {}
    
    company_match = re.search(r"we are ([a-zA-Z0-9 ]+?)(?:\.|,|\n)", text)
    if company_match:
        data["company_name"] = company_match.group(1).strip().title()
    else:
        data["company_name"] = "Unknown Company"
    
    hours_match = re.search(r"(\d+\s*am\s*to\s*\d+\s*pm)", text)
    if hours_match:
        data["business_hours"] = hours_match.group(1)
    else:
        data["business_hours"] = "Not specified"
    
    services = []
    if "sprinkler" in text:
        services.append("sprinkler repair")
    if "fire alarm" in text:
        services.append("fire alarm service")
    if "hvac" in text:
        services.append("HVAC service")
    if "plumbing" in text:
        services.append("plumbing service")
    
    data["services_supported"] = services
    
    emergencies = []
    if "sprinkler leak" in text or "leak" in text:
        emergencies.append("sprinkler leak")
    if "fire alarm trigger" in text or "alarm trigger" in text:
        emergencies.append("fire alarm triggered")
    if "no heat" in text or "no cooling" in text:
        emergencies.append("HVAC failure")
    
    data["emergency_definition"] = emergencies
    data["emergency_routing"] = "transfer to technician"
    
    return data


def generate_agent_spec(account_data, version):
    company = account_data.get("company_name", "Unknown Company")
    business_hours = account_data.get("business_hours", "Not specified")
    services = account_data.get("services_supported", [])
    emergencies = account_data.get("emergency_definition", [])
    routing = account_data.get("emergency_routing", "transfer to technician")
    
    system_prompt = f"""You are Clara, an AI voice assistant for {company}.

BUSINESS HOURS: {business_hours}

SERVICES PROVIDED:
{chr(10).join(f"- {service}" for service in services)}

EMERGENCY DEFINITIONS:
{chr(10).join(f"- {emergency}" for emergency in emergencies)}

BUSINESS HOURS CALL FLOW:
1. Greet the caller warmly and professionally
2. Ask how you can help them today
3. Collect caller's name and phone number
4. Determine the nature of their request
5. Route or transfer the call to the appropriate technician
6. If transfer fails, apologize and assure them someone will call back shortly
7. Ask if there's anything else you can help with
8. Close the call politely

AFTER HOURS CALL FLOW:
1. Greet the caller and inform them it's after business hours
2. Ask if this is an emergency situation
3. If emergency:
   - Collect name, phone number, and address immediately
   - Get brief description of the emergency
   - Attempt transfer to on-call technician ({routing})
   - If transfer fails, assure them emergency dispatch will contact them within 15 minutes
4. If non-emergency:
   - Collect name, phone number, and brief message
   - Inform them someone will contact them during business hours
5. Ask if there's anything else
6. Close the call professionally

TONE: Professional, empathetic, and efficient
"""
    
    agent_spec = {
        "agent_name": f"Clara - {company}",
        "voice_style": "professional",
        "language": "en-US",
        "system_prompt": system_prompt,
        "business_hours": business_hours,
        "services_supported": services,
        "emergency_definition": emergencies,
        "emergency_routing": routing,
        "version": version,
        "generated_at": datetime.now().isoformat()
    }
    
    return agent_spec


def save_account_memo(account_id, data, version="v1"):
    base_path = os.path.join(OUTPUTS_FOLDER, account_id, version)
    os.makedirs(base_path, exist_ok=True)
    
    file_path = os.path.join(base_path, "memo.json")
    
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)
    
    print(f"✓ Saved {version}/memo.json for {account_id}")


def save_agent_spec(account_id, agent_spec, version="v1"):
    base_path = os.path.join(OUTPUTS_FOLDER, account_id, version)
    os.makedirs(base_path, exist_ok=True)
    
    file_path = os.path.join(base_path, "agent_spec.json")
    
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(agent_spec, f, indent=4)
    
    print(f"✓ Saved {version}/agent_spec.json for {account_id}")


def update_account_from_onboarding(v1_data, transcript):
    text = transcript.lower()
    updated_data = v1_data.copy()
    changes = []
    
    hours_match = re.search(r"(\d+\s*am\s*to\s*\d+\s*pm)", text)
    if hours_match:
        new_hours = hours_match.group(1)
        if new_hours != v1_data.get("business_hours"):
            updated_data["business_hours"] = new_hours
            changes.append(f"business_hours: '{v1_data.get('business_hours')}' → '{new_hours}'")
    
    if "dispatch" in text:
        if "emergency_routing" not in v1_data or v1_data["emergency_routing"] != "transfer to dispatch":
            updated_data["emergency_routing"] = "transfer to dispatch"
            changes.append(f"emergency_routing: '{v1_data.get('emergency_routing', 'not set')}' → 'transfer to dispatch'")
    
    if "direct" in text and "technician" in text:
        if v1_data.get("emergency_routing") != "transfer directly to technician":
            updated_data["emergency_routing"] = "transfer directly to technician"
            changes.append(f"emergency_routing: '{v1_data.get('emergency_routing', 'not set')}' → 'transfer directly to technician'")
    
    return updated_data, changes


def save_changelog(account_id, changes):
    base_path = os.path.join(OUTPUTS_FOLDER, account_id)
    os.makedirs(base_path, exist_ok=True)
    
    file_path = os.path.join(base_path, "changelog.txt")
    
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(f"CHANGELOG - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 60 + "\n\n")
        f.write("Changes from v1 to v2:\n\n")
        
        if changes:
            for change in changes:
                f.write(f"• {change}\n")
        else:
            f.write("No changes detected.\n")
    
    print(f"✓ Saved changelog.txt for {account_id}")


def process_demo_pipeline():
    print("\n" + "=" * 60)
    print("DEMO PIPELINE - Generating v1 Configurations")
    print("=" * 60)
    
    demo_calls = read_transcripts(DEMO_FOLDER)
    
    if not demo_calls:
        print("⚠ No demo transcripts found")
        return {}
    
    print(f"\nFound {len(demo_calls)} demo transcript(s)")
    
    account_mapping = {}
    account_counter = 1
    
    for filename, transcript in demo_calls.items():
        print(f"\n--- Processing: {filename} ---")
        
        account_id = f"account_{account_counter}"
        account_mapping[filename] = account_id
        
        account_data = extract_account_info(transcript)
        print(f"Company: {account_data.get('company_name')}")
        print(f"Services: {', '.join(account_data.get('services_supported', []))}")
        
        save_account_memo(account_id, account_data, version="v1")
        
        agent_spec = generate_agent_spec(account_data, version="v1")
        save_agent_spec(account_id, agent_spec, version="v1")
        
        account_counter += 1
    
    return account_mapping


def process_onboarding_pipeline(account_mapping):
    print("\n" + "=" * 60)
    print("ONBOARDING PIPELINE - Generating v2 Configurations")
    print("=" * 60)
    
    onboarding_calls = read_transcripts(ONBOARDING_FOLDER)
    
    if not onboarding_calls:
        print("⚠ No onboarding transcripts found")
        return
    
    print(f"\nFound {len(onboarding_calls)} onboarding transcript(s)")
    
    account_counter = 1
    
    for filename, transcript in onboarding_calls.items():
        print(f"\n--- Processing: {filename} ---")
        
        account_id = f"account_{account_counter}"
        v1_memo_path = os.path.join(OUTPUTS_FOLDER, account_id, "v1", "memo.json")
        
        if not os.path.exists(v1_memo_path):
            print(f"⚠ No v1 configuration found for {account_id}, skipping")
            account_counter += 1
            continue
        
        with open(v1_memo_path, "r", encoding="utf-8") as f:
            v1_data = json.load(f)
        
        updated_data, changes = update_account_from_onboarding(v1_data, transcript)
        
        if changes:
            print(f"Changes detected: {len(changes)}")
            for change in changes:
                print(f"  • {change}")
        else:
            print("No changes detected")
        
        save_account_memo(account_id, updated_data, version="v2")
        
        agent_spec = generate_agent_spec(updated_data, version="v2")
        save_agent_spec(account_id, agent_spec, version="v2")
        
        save_changelog(account_id, changes)
        
        account_counter += 1


def main():
    print("\n" + "=" * 60)
    print("CLARA AI AUTOMATION PIPELINE")
    print("=" * 60)
    
    account_mapping = process_demo_pipeline()
    
    if account_mapping:
        process_onboarding_pipeline(account_mapping)
    
    print("\n" + "=" * 60)
    print("PIPELINE COMPLETE")
    print("=" * 60)
    print(f"\nOutputs saved to: {OUTPUTS_FOLDER}")


if __name__ == "__main__":
    main()
