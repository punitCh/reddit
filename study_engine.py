import urllib.request
import json

def study_subreddit(subreddit_name):
    print(f"🔍 Initializing deep study on r/{subreddit_name}...")
    headers = {
        'User-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0'
    }
    
    # 1. Fetching the Rules
    rules_url = f"https://www.reddit.com/r/{subreddit_name}/about/rules.json"
    rules_data = []
    try:
        req = urllib.request.Request(rules_url, headers=headers)
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode('utf-8'))
            for rule in data.get('rules', []):
                rules_data.append(rule['short_name'])
        print(f"✅ Extracted {len(rules_data)} strict rules.")
    except Exception as e:
        print(f"⚠️ Could not fetch rules: {e}")

    # 2. Fetching the "Vibe" (Top 5 Posts this Month)
    vibe_url = f"https://www.reddit.com/r/{subreddit_name}/top.json?sort=top&t=month&limit=5"
    top_posts = []
    try:
        req = urllib.request.Request(vibe_url, headers=headers)
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode('utf-8'))
            for post in data['data']['children']:
                top_posts.append(post['data']['title'])
        print(f"✅ Analyzed top {len(top_posts)} highest-upvoted posts.")
    except Exception as e:
        print(f"⚠️ Could not fetch top posts: {e}")

    # 3. Compiling the Knowledge Base Profile
    profile = f"""
    SUBREDDIT: r/{subreddit_name}
    CORE RULES: {', '.join(rules_data) if rules_data else 'None found.'}
    SUCCESSFUL CONTENT VIBE (Highest Upvotes): 
    - {' | '.join(top_posts) if top_posts else 'No top posts found.'}
    """
    
    return profile

# Test it on one of the targets we found earlier
if __name__ == "__main__":
    test_sub = "SebDerm"
    knowledge_profile = study_subreddit(test_sub)
    print("\n" + "="*40)
    print("🧠 GENERATED AI CONTEXT PROFILE:")
    print("="*40)
    print(knowledge_profile)