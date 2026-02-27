from playwright.sync_api import sync_playwright
import time
import os

USER_DATA_DIR = os.path.join(os.getcwd(), "reddit_session")

def intercept_and_fill(subreddit_name, ai_context_profile):
    print(f"🚀 Launching Playwright browser for r/{subreddit_name}...")
    
    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            user_data_dir=USER_DATA_DIR,
            headless=False, 
            viewport={"width": 1280, "height": 720},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0"
        )
        
        page = browser.pages[0]
        
        # 1. Go to Reddit and wait for manual confirmation
        page.goto("https://www.reddit.com/")
        
        print("\n" + "="*50)
        print("⏸️ BOT PAUSED. Ensure you are logged in.")
        input("👉 PRESS ENTER IN THIS TERMINAL TO CONTINUE: ")
        print("="*50 + "\n")

        # Give Reddit's SPA routing 3 seconds to completely settle
        print("⏳ Waiting for background scripts to settle...")
        time.sleep(3)

        # 2. Navigate to the subreddit safely
        target_url = f"https://www.reddit.com/r/{subreddit_name}/"
        print(f"🔗 Navigating to {target_url}...")
        
        try:
            # domcontentloaded is safer for heavy React apps like Reddit
            page.goto(target_url, wait_until="domcontentloaded")
        except Exception:
            print(f"⚠️ Initial navigation interrupted. Retrying...")
            time.sleep(2)
            page.goto(target_url, wait_until="domcontentloaded")

        time.sleep(4) 
        print("✅ Successfully landed on the subreddit!")

        # --- NEW DIRECT ROUTING BYPASS ---
        print("🚀 Bypassing the flaky UI button and routing directly to Modmail...")
        modmail_url = f"https://www.reddit.com/message/compose?to=/r/{subreddit_name}"
        
        try:
            page.goto(modmail_url, wait_until="domcontentloaded")
            print("✅ Successfully landed on the Modmail compose page!")
            
            print("⏳ Waiting for form fields to load...")
            time.sleep(3) 
            
            # --- VISIBILITY FILTERED LOCATORS ---
            # Exclude hidden inputs and specifically target visible ones
            text_inputs = page.locator('input:not([type="hidden"]):visible')
            
            # Index 0 is the top Search Bar. Index 1 is the "Send to" field. Index 2 is the "Title/Subject" field.
            subject_box = text_inputs.nth(2)
            
            # Explicitly reject the hidden g-recaptcha-response box and only target the visible message box
            message_box = page.locator('textarea:not([name="g-recaptcha-response"]):visible').first
            
            print("✍️ Clicking and injecting application data...")
            
            subject_box.click(timeout=10000)
            subject_box.fill("Moderator Application - Ready to assist!", timeout=10000)
            
            mock_application = f"Hello team! I've reviewed your guidelines ({ai_context_profile}) and would love to help enforce them. Let me know if you need assistance!"
            
            message_box.click(timeout=10000)
            message_box.fill(mock_application, timeout=10000)
            
            print("✅ Form successfully filled!")
            print("🛑 Stopping here. (Not clicking 'Send' during testing).")
            
        except Exception as e:
            print(f"⚠️ Failed to route or fill the form: {e}")

        print("⏸️ Test complete. Closing browser in 8 seconds...")
        time.sleep(8)
        browser.close()

if __name__ == "__main__":
    test_sub = "SebDerm"
    mock_context = "RULES: No snake oil. VIBE: MCT Oil Hacks."
    intercept_and_fill(test_sub, mock_context)