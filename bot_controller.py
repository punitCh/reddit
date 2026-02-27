import urllib.request
import json
import time
import os
import re
from playwright.sync_api import sync_playwright

USER_DATA_DIR = os.path.join(os.getcwd(), "reddit_session")
# Automatically grab the current folder path where your extension files live
EXTENSION_PATH = os.getcwd() 

def scan_mod_jobs(limit=5):
    """PHASE 1: Scans r/needamod for open positions"""
    print("📡 [PHASE 1] Scouring r/needamod for valid openings...")
    url = f"https://www.reddit.com/r/needamod/new.json?limit={limit}"
    headers = {'User-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0'}
    targets = []
    
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode('utf-8'))
            
            for post in data['data']['children']:
                title = post['data']['title']
                
                if title.startswith('u/') or any(phrase in title.lower() for phrase in ["willing to", "offering to", "seeking to", "looking to moderate"]):
                    continue
                
                match = re.search(r'r/([a-zA-Z0-9_]+)', title)
                if not match:
                    continue
                    
                clean_sub_name = match.group(1)
                description = post['data']['selftext'].replace('\n', ' ')[:300]
                
                targets.append({
                    "raw_title": title,
                    "subreddit": clean_sub_name,
                    "requirements": description
                })
                
        print(f"✅ Found {len(targets)} valid targets.\n")
        return targets
    except Exception as e:
        print(f"⚠️ Radar Connection Error: {e}")
        return []

def study_subreddit(subreddit_name):
    """PHASE 2: Scrapes the specific rules and top posts to build an AI context profile"""
    print(f"🔍 [PHASE 2] Initializing deep study on r/{subreddit_name}...")
    headers = {'User-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0'}
    
    rules_url = f"https://www.reddit.com/r/{subreddit_name}/about/rules.json"
    rules_data = []
    try:
        req = urllib.request.Request(rules_url, headers=headers)
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode('utf-8'))
            for rule in data.get('rules', []):
                rules_data.append(rule['short_name'])
    except Exception:
        pass

    vibe_url = f"https://www.reddit.com/r/{subreddit_name}/top.json?sort=top&t=month&limit=3"
    top_posts = []
    try:
        req = urllib.request.Request(vibe_url, headers=headers)
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode('utf-8'))
            for post in data['data']['children']:
                top_posts.append(post['data']['title'])
    except Exception:
        pass

    profile = f"CORE RULES: {', '.join(rules_data) if rules_data else 'None found.'} | HIGH-ENGAGEMENT CONTENT: {' | '.join(top_posts) if top_posts else 'No top posts found.'}"
    print(f"✅ Context Profile Built: {profile[:100]}...\n")
    return profile

def generate_application(subreddit_name, requirements_text, ai_context_profile):
    """PHASE 3: Passes the scraped data to local Llama 3.1 to write a human-sounding message"""
    print(f"🧠 [PHASE 3] Asking local Llama 3.1 to draft application for r/{subreddit_name}...")
    
    prompt = f"""
    You are a regular, casual Reddit user sending a quick Modmail to r/{subreddit_name} to volunteer as a moderator.
    
    What they need help with: "{requirements_text}"
    Subreddit info: "{ai_context_profile}"
    
    Write a short, casual message offering to help. 
    
    STRICT RULES TO SOUND HUMAN:
    - MAXIMUM 3 sentences. 
    - Do NOT act like an overly enthusiastic job applicant. 
    - NEVER use corporate phrases like "I am excited to apply", "I have a deep understanding", "I am confident", or "I've taken note".
    - Speak casually, like you're DMing a peer. (e.g., "Hey, saw you're looking for mods to help with X. I have some free time and can help clear the queue.")
    - Do not explicitly quote their top posts or rules. Just casually weave in that you know what the sub is about.
    - Be brief and chill. No subject line.
    """
    
    url = "http://localhost:11434/api/generate"
    data = {
        "model": "llama3.1",
        "prompt": prompt,
        "stream": False
    }
    
    req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers={'Content-Type': 'application/json'})
    
    try:
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode('utf-8'))
            print("✅ Draft complete.\n")
            return result.get("response", "Error: No response generated.")
    except urllib.error.HTTPError as e:
        return f"⚠️ HTTP Error {e.code}: {e.reason}"
    except Exception as e:
        return f"⚠️ Ollama Connection Error: {e}"

def apply_via_modmail(subreddit_name, generated_application_text):
    """PHASE 4: Uses Playwright to inject the AI text directly into Reddit, with extensions loaded!"""
    print(f"🚀 [PHASE 4] Launching Playwright browser to inject application for r/{subreddit_name}...")
    
    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            user_data_dir=USER_DATA_DIR,
            headless=False, 
            viewport={"width": 1280, "height": 720},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0",
            # --- EXTENSION INJECTION ARGS ---
            args=[
                f"--disable-extensions-except={EXTENSION_PATH}",
                f"--load-extension={EXTENSION_PATH}",
            ]
        )
        
        page = browser.pages[0]
        
        modmail_url = f"https://www.reddit.com/message/compose?to=/r/{subreddit_name}"
        print(f"🔗 Routing directly to {modmail_url}...")
        
        try:
            page.goto(modmail_url, wait_until="domcontentloaded")
            time.sleep(4) 
            
            text_inputs = page.locator('input:not([type="hidden"]):visible')
            subject_box = text_inputs.nth(2) 
            message_box = page.locator('textarea:not([name="g-recaptcha-response"]):visible').first
            
            print("✍️ Injecting application data...")
            subject_box.click(timeout=10000)
            subject_box.fill("Mod Application - Offering to help", timeout=10000)
            
            message_box.click(timeout=10000)
            message_box.fill(generated_application_text, timeout=10000)
            
            print("✅ Form successfully filled!")
            
            print("\n" + "="*50)
            print("⏸️ MANUAL REVIEW REQUIRED")
            print("1. The browser is now paused. (Your Premium UI Extension should be loaded!)")
            print("2. Read the generated application in the Reddit window.")
            print("3. You can edit the text manually, or click 'Send' yourself.")
            input("👉 PRESS ENTER IN THIS TERMINAL WHEN YOU ARE DONE TO CLOSE THE BROWSER: ")
            print("="*50 + "\n")
            
        except Exception as e:
            print(f"⚠️ Failed to route or fill the form: {e}")

        browser.close()

def run_bot():
    print("="*50)
    print("🤖 REDDIT MOD-HUNTER PIPELINE INITIALIZED")
    print("="*50 + "\n")
    
    # --- NEW INTERACTIVE CLI ---
    print("Choose your mode:")
    print("[1] Press ENTER to run AUTO-SCAN (Finds new jobs on r/needamod)")
    print("[2] Type a Subreddit Name (e.g., 'gaming') to manually target it")
    
    user_input = input("\n👉 Mode selection: ").strip()
    
    if user_input == "":
        # AUTO MODE
        targets = scan_mod_jobs(limit=5)
        if not targets:
            print("No targets found. Shutting down.")
            return
        target_sub = targets[0]['subreddit']
        target_reqs = targets[0]['requirements']
        print(f"🎯 AUTO-LOCKED ON TARGET: r/{target_sub}")
    else:
        # MANUAL MODE
        # Clean the input in case you accidentally pasted "r/gaming" instead of just "gaming"
        target_sub = user_input.replace("r/", "").replace("/", "")
        target_reqs = "General subreddit moderation duties. Please review our community rules."
        print(f"🎯 MANUAL OVERRIDE ENGAGED: Targeting r/{target_sub}")

    # Proceed with the rest of the pipeline using the determined target
    context_profile = study_subreddit(target_sub)
    ai_draft = generate_application(target_sub, target_reqs, context_profile)
    
    print("--- GENERATED DRAFT ---")
    print(ai_draft.strip())
    print("-----------------------\n")
    
    if "Error" in ai_draft or "⚠️" in ai_draft:
        print("🛑 CRITICAL: AI Generation failed. Aborting application injection.")
        return
    
    apply_via_modmail(target_sub, ai_draft)
    print("\n🎉 AUTOMATION CYCLE COMPLETE.")

if __name__ == "__main__":
    run_bot()