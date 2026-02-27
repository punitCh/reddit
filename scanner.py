import urllib.request
import json

def generate_application(subreddit_name, requirements_text):
    print(f"🧠 Asking local Llama 3.1 to draft application for {subreddit_name}...")
    
    # The prompt instructing the AI how to act
    prompt = f"""
    You are an experienced, helpful Reddit user applying to be a moderator for the subreddit {subreddit_name}.
    Read their specific requirements here: "{requirements_text}"
    
    Write a short, friendly Modmail message applying for the position. 
    Directly address their specific needs mentioned in the text. 
    Keep it strictly under 150 words. Be conversational, human, and professional. 
    Do not use generic AI buzzwords like "delve" or "testament". Start the message directly.
    """
    
    url = "http://localhost:11434/api/generate"
    data = {
        "model": "llama3.1",
        "prompt": prompt,
        "stream": False # We want the whole response at once, not streamed
    }
    
    # Send the request to your local Ollama server
    req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers={'Content-Type': 'application/json'})
    
    try:
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode('utf-8'))
            return result.get("response", "Error: No response generated.")
    except Exception as e:
        return f"⚠️ Ollama Connection Error (Is Ollama running?): {e}"

def scan_mod_jobs():
    url = "https://www.reddit.com/r/needamod/new.json?limit=15"
    headers = {
        'User-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0'
    }
    
    print("📡 Scouring r/needamod for valid openings...\n")
    req = urllib.request.Request(url, headers=headers)
    
    try:
        with urllib.request.urlopen(req) as response:
            if response.status == 200:
                data = json.loads(response.read().decode('utf-8'))
                
                apps_generated = 0
                
                for post in data['data']['children']:
                    if apps_generated >= 2: # Stop after generating 2 applications
                        print("✅ Finished generating test batch.")
                        break
                        
                    title = post['data']['title']
                    title_lower = title.lower()
                    
                    # The Strict Filter
                    if title.startswith('u/') or any(phrase in title_lower for phrase in ["willing to", "offering to", "seeking to", "looking to moderate"]):
                        continue
                        
                    post_url = f"https://www.reddit.com{post['data']['permalink']}"
                    description = post['data']['selftext'].replace('\n', ' ')
                    short_desc = description[:300]
                    
                    print(f"🔹 Target Found: {title}")
                    
                    # Call the AI to write the application
                    draft = generate_application(title, short_desc)
                    
                    print(f"\n✉️  --- DRAFT APPLICATION ---")
                    print(f"{draft.strip()}")
                    print(f"---------------------------\n")
                    
                    apps_generated += 1
                    
            else:
                print(f"⚠️ Blocked! Status Code: {response.status}")
                
    except Exception as e:
        print(f"⚠️ Connection Error: {e}")

if __name__ == "__main__":
    scan_mod_jobs()