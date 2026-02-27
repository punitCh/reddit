from flask import Flask, request, jsonify
from flask_cors import CORS
import urllib.request
import urllib.parse
import json
import re

app = Flask(__name__)
CORS(app)

# --- NEW: THE SMART PERSONA ENGINE ---
def get_user_persona(subreddit_name):
    sub = subreddit_name.lower()
    
    if any(word in sub for word in ['motorcycle', 'bike', 'ride', 'twoxriders']):
        return "I am an avid rider with an 80-kilometer daily commute handling both city traffic and highways."
    elif any(word in sub for word in ['coding', 'programming', 'dev', 'react', 'csharp', 'webdev']):
        return "I have a strong background in software development, working with .NET, React JS, Azure DevOps, and setting up CI/CD pipelines."
    elif any(word in sub for word in ['pc', 'hardware', 'buildapc', 'amd', 'nvidia', 'pcmasterrace']):
        return "I am really into PC hardware, building rigs, and keeping up with the latest AMD processors and RTX graphics cards."
    elif any(word in sub for word in ['sanskrit', 'india', 'language', 'hinduism']):
        return "I am currently learning Sanskrit, focusing deeply on grammar and practicing vibhakti."
    elif any(word in sub for word in ['clash', 'gaming', 'games', 'mobilegaming']):
        return "I am a big gamer, particularly focused on strategy and deck-building like in Clash Royale."
    else:
        return "I am an active, daily Reddit user who enjoys keeping communities organized."

def study_subreddit(subreddit_name):
    headers = {'User-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0'}
    
    rules_url = f"https://www.reddit.com/r/{subreddit_name}/about/rules.json"
    rules_data = []
    try:
        req = urllib.request.Request(rules_url, headers=headers)
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode('utf-8'))
            for rule in data.get('rules', [])[:2]:
                rules_data.append(rule['short_name'])
    except Exception:
        pass

    vibe_url = f"https://www.reddit.com/r/{subreddit_name}/top.json?sort=top&t=month&limit=1"
    top_post = "No top posts found."
    try:
        req = urllib.request.Request(vibe_url, headers=headers)
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode('utf-8'))
            children = data.get('data', {}).get('children', [])
            if children:
                top_post = children[0]['data']['title']
    except Exception:
        pass

    rules_str = ', '.join(rules_data) if rules_data else 'None found.'
    return f"TOP 2 RULES: {rules_str}\nMOST UPVOTED POST: '{top_post}'"

def generate_application(subreddit_name, requirements_text, ai_context_profile, persona):
    prompt = f"""
    You are a regular, casual Reddit user sending a quick Modmail to r/{subreddit_name} to volunteer as a moderator.
    
    Here is the exact data you scraped about them:
    {ai_context_profile}
    
    Here is your real-life background:
    "{persona}"
    
    Write a short, casual DM offering to help.
    
    STRICT INSTRUCTIONS:
    1. MAXIMUM 4 sentences.
    2. PROVE YOU BELONG: Naturally weave ONE detail from your "real-life background" into the message to establish credibility.
    3. THE MANDATORY CHECKLIST: You MUST mention BOTH of the "Top 2 Rules" AND make a specific, casual reference to the "Most Upvoted Post". 
    4. SOUND HUMAN: No corporate buzzwords. Never say "I am excited to apply", "I have a deep understanding", "I am confident", or "I would love to contribute". 
    5. Speak like a normal internet user just offering a hand.
    6. No subject lines, no formal sign-offs like "Sincerely". Just the raw message.
    """
    
    url = "http://localhost:11434/api/generate"
    data = {"model": "llama3.1", "prompt": prompt, "stream": False}
    req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode('utf-8'))
            return result.get("response", "Error: No response generated.")
    except Exception as e:
        return f"⚠️ Ollama Error: {e}"

@app.route('/draft-app', methods=['POST'])
def draft_app():
    data = request.json
    sub_name = data.get('subreddit')
    
    print(f"\n🚀 Scraping and drafting app for r/{sub_name}...")
    context = study_subreddit(sub_name)
    user_persona = get_user_persona(sub_name)
    
    print(f"🧠 Injecting Persona: {user_persona}")
    draft = generate_application(sub_name, 'General moderation duties', context, user_persona)
    
    # We now send BOTH the draft and the context back to Chrome for the X-Ray UI!
    return jsonify({
        "draft": draft,
        "context_found": context
    })

@app.route('/find-jobs', methods=['POST'])
def find_jobs():
    data = request.json
    category = data.get('category', '')
    print(f"\n🔍 Searching r/needamod for category: {category}")
    
    safe_query = urllib.parse.quote(category)
    url = f"https://www.reddit.com/r/needamod/search.json?q={safe_query}&restrict_sr=on&sort=new&limit=15"
    headers = {'User-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0'}
    
    targets = []
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req) as response:
            api_data = json.loads(response.read().decode('utf-8'))
            
            for post in api_data['data']['children']:
                title = post['data']['title']
                if title.startswith('u/') or any(p in title.lower() for p in ["willing to", "offering to"]):
                    continue
                
                match = re.search(r'r/([a-zA-Z0-9_]+)', title)
                if match:
                    targets.append({
                        "subreddit": match.group(1),
                        "title": title[:60] + "..." if len(title) > 60 else title
                    })
                    
                if len(targets) >= 10:
                    break
                    
        return jsonify({"jobs": targets})
    except Exception as e:
        print(f"Search Error: {e}")
        return jsonify({"jobs": []}), 500

if __name__ == "__main__":
    print("🤖 AI Backend Engine Running on port 5000...")
    app.run(port=5000)