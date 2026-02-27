# ⚡ TurboStream AI: Premium Reddit UI & Mod Copilot

TurboStream is a full-stack, locally-hosted AI Copilot and UI overhaul built specifically for Reddit. It transforms the standard Reddit interface into a distraction-free, premium SaaS environment and features a fully autonomous Llama 3.1 agent that scrapes subreddits to draft highly personalized moderator applications.

## ✨ Features
* **Premium UI Overhaul:** Aggressive DOM manipulation bypasses React state locks to force a dark charcoal aesthetic, Glassmorphism post cards, and muted flairs.
* **Clutter Annihilation:** An aggressive JavaScript "Text Bulldozer" actively hunts down and vaporizes "Ask" buttons, ads, and the "Games on Reddit" sidebar inside Shadow DOMs.
* **Local AI Copilot (Ollama):** Integrates with a local Llama 3.1 model to read subreddit rules and top posts in real-time.
* **Smart Persona Injector:** Automatically weaves the user's real-life background (Coding, PC Hardware, Motorcycles, Gaming, Sanskrit) into Modmail pitches based on the target subreddit's niche.
* **The Ghost Typewriter:** Physically types the AI-generated application into the Reddit message box simulating human keystrokes.
* **One-Click Ignition:** Includes a `.bat` launcher to silently spin up the Python server and Ollama engine in the background.

## 🛠️ Tech Stack
* **Frontend:** Vanilla JavaScript, CSS3 (Chrome Extension)
* **Backend:** Python, Flask
* **AI:** Ollama (Llama 3.1)

## 🚀 Installation & Setup
1. Clone this repository.
2. Ensure [Ollama](https://ollama.com/) is installed and running `llama3.1`.
3. Install the required Python packages: `pip install flask flask-cors`
4. In Chrome, go to `chrome://extensions/`, enable **Developer Mode**, and click **Load unpacked**. Select this repository folder.
5. Double-click `Start_Copilot.bat` to launch the backend engine.

## 💻 Usage
Once the extension is loaded and the backend is running, navigate to Reddit. The UI will automatically upgrade. Click the `⚡ TurboStream` widget in the bottom right to search for open Mod jobs and draft applications!