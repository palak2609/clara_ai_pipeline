# Clara AI Pipeline

## What This Does

This program reads call transcripts and creates AI agent configurations automatically.

It takes two types of files:
- Demo calls - creates first version
- Onboarding calls - updates the configuration

## How It Works

Step 1: Read demo transcript
Step 2: Extract company name, hours, services
Step 3: Save as v1 files

Step 4: Read onboarding transcript  
Step 5: Update the information
Step 6: Save as v2 files with changelog



## What Gets Created

**memo.json** - stores company info like:
- company name
- business hours
- services they offer
- what counts as emergency

**agent_spec.json** - AI agent setup with:
- agent name
- voice style
- instructions for handling calls
- business rules

**changelog.txt** - shows what changed from v1 to v2

## Running the Program

Before running, add your transcript files:

**For demo calls:**
- Create a .txt file with the demo transcript
- Save it in the dataset/demo/ folder
- Example: dataset/demo/demo1.txt

**For onboarding calls:**
- Create a .txt file with the onboarding transcript  
- Save it in the dataset/onboarding/ folder
- Example: dataset/onboarding/onboard1.txt

Then run:

```bash
python pipeline.py
```

Results will be in outputs/accounts/

## Adding New Calls

If you get new demo or onboarding transcripts:

1. Save demo calls as .txt files in dataset/demo/
2. Save onboarding calls as .txt files in dataset/onboarding/
3. Run python pipeline.py again

The program will process all files and create accounts automatically. Each demo file creates a new account (account_1, account_2, etc). The matching onboarding file updates that account.

## Example

Demo call says: "We are ABC Fire Protection, hours 9am to 5pm"
Program creates v1 with those hours

Onboarding call says: "Hours should be 8am to 6pm"  
Program creates v2 with updated hours and logs the change
