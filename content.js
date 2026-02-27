// --- 1. THE TEXT BULLDOZER (The Ultimate Clutter Killer) ---
const nukeClutter = () => {
    // A. Fast Ad Kill
    document.querySelectorAll('shreddit-ad-post').forEach(e => e.remove());

    // B. Deep Shadow DOM Text Hunt
    const huntText = (root) => {
        // Grab every single element in the current layer
        const elements = root.querySelectorAll('*');
        
        elements.forEach(el => {
            // 1. If this element has a hidden Shadow DOM, dive into it recursively
            if (el.shadowRoot) {
                huntText(el.shadowRoot);
            }

            // 2. Kill the "Ask" Button
            if ((el.tagName === 'A' || el.tagName === 'BUTTON') && 
               (el.getAttribute('aria-label') === 'Ask' || (el.textContent || '').trim().toUpperCase() === 'ASK')) {
                el.style.setProperty('display', 'none', 'important');
                if (el.parentElement) el.parentElement.style.setProperty('display', 'none', 'important');
            }

            // 3. Kill "GAMES ON REDDIT" 
            // We specifically check if this is the deepest element holding the text
            if (el.childNodes.length > 0 && el.childNodes[0].nodeType === Node.TEXT_NODE) {
                const exactText = (el.textContent || '').trim().toUpperCase();
                
                if (exactText === 'GAMES ON REDDIT') {
                    // We found the exact label! Now we grab the whole menu holding it and vaporize it.
                    const menu = el.closest('faceplate-accordion') || el.closest('details') || el.parentElement.parentElement;
                    if (menu) menu.style.setProperty('display', 'none', 'important');
                }
                
                // Extra failsafe for the game itself
                if (exactText.includes('TWO SPIES') || exactText === 'DISCOVER MORE GAMES') {
                    const listItem = el.closest('li') || el.closest('faceplate-tracker');
                    if (listItem) listItem.style.setProperty('display', 'none', 'important');
                }
            }
        });
    };

    // Start the hunt from the very top of the page
    huntText(document);
};

// --- 2. The React "Magic Trick" ---
const setReactValue = (element, value) => {
    if (!element) return;
    element.focus();
    if (element.tagName === 'TEXTAREA') {
        Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, "value").set.call(element, value);
    } else if (element.tagName === 'INPUT') {
        Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, "value").set.call(element, value);
    } else {
        element.value = value;
    }
    element.dispatchEvent(new Event('input', { bubbles: true, composed: true }));
    element.dispatchEvent(new Event('change', { bubbles: true }));
    element.dispatchEvent(new KeyboardEvent('keydown', { bubbles: true, cancelable: true, key: 'a', charCode: 65, keyCode: 65 }));
    element.dispatchEvent(new KeyboardEvent('keyup', { bubbles: true, cancelable: true, key: 'a', charCode: 65, keyCode: 65 }));
    element.blur();
};

// --- 3. The Ghost Typewriter ---
const typeText = async (element, text) => {
    if (!element) return;
    element.focus();
    let currentText = "";
    
    for (let i = 0; i < text.length; i++) {
        currentText += text[i];
        
        if (element.tagName === 'TEXTAREA') {
            Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, "value").set.call(element, currentText);
        } else if (element.tagName === 'INPUT') {
            Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, "value").set.call(element, currentText);
        } else {
            element.value = currentText;
        }
        
        element.dispatchEvent(new Event('input', { bubbles: true, composed: true }));
        await new Promise(r => setTimeout(r, Math.random() * 25 + 5));
    }
    
    element.dispatchEvent(new Event('change', { bubbles: true }));
    element.dispatchEvent(new KeyboardEvent('keydown', { bubbles: true, cancelable: true, key: 'a', charCode: 65, keyCode: 65 }));
    element.dispatchEvent(new KeyboardEvent('keyup', { bubbles: true, cancelable: true, key: 'a', charCode: 65, keyCode: 65 }));
    element.blur();
};

// --- 4. The Deep Piercer (For Modmail Textboxes) ---
const getElements = (selector) => {
    const elements = [];
    const search = (root) => {
        elements.push(...root.querySelectorAll(selector));
        root.querySelectorAll('*').forEach(child => {
            if (child.shadowRoot) search(child.shadowRoot);
        });
    };
    search(document.body);
    return elements;
};

// --- 5. TurboStream AI Widget ---
const injectTurboStreamSidebar = () => {
    if (!document.body) return;
    
    let turboContainer = document.getElementById('turbostream-root');
    
    if (!turboContainer) {
        turboContainer = document.createElement('div');
        turboContainer.id = 'turbostream-root';
        turboContainer.style.cssText = 'position:fixed; bottom:20px; right:20px; width:300px; background:#1a1a1b; border:1px solid #d4af37; border-radius:8px; color:#fff; z-index:999999; font-family:sans-serif; box-shadow: 0px 4px 12px rgba(0,0,0,0.5); display:flex; flex-direction:column;';
        
        turboContainer.innerHTML = `
            <div id="ts-header" style="padding:10px 15px; background:#222; border-bottom:1px solid #333; border-radius:8px 8px 0 0; cursor:pointer; display:flex; justify-content:space-between; align-items:center;">
                <h3 style="margin:0; color:#d4af37; font-size:16px;">⚡ TurboStream</h3>
                <span id="ts-toggle-icon" style="color:#878A8C; font-weight:bold;">−</span>
            </div>
            
            <div id="ts-body" style="padding:15px; max-height: 70vh; overflow-y: auto;">
                <div id="ts-main-menu">
                    <p style="font-size:12px; color:#878A8C; margin:0 0 10px 0;">Search open Mod positions:</p>
                    <div style="display:flex; gap:5px; margin-bottom: 15px;">
                        <input type="text" id="ts-custom-search" placeholder="Any topic..." style="flex-grow:1; background:#111; border:1px solid #444; color:white; padding:8px; border-radius:4px; font-size:12px;">
                        <button id="ts-search-btn" style="background:#d4af37; color:black; border:none; padding:8px 12px; border-radius:4px; cursor:pointer; font-weight:bold;">🔍</button>
                    </div>
                    <p style="font-size:10px; color:#666; margin:0 0 5px 0;">QUICK TAGS</p>
                    <div id="ts-categories" style="display:flex; flex-wrap:wrap; gap:5px; margin-bottom: 15px;"></div>
                </div>

                <div id="ts-results-menu" style="display:none;">
                    <button id="ts-back-btn" style="background:none; border:none; color:#d4af37; cursor:pointer; padding:0; margin-bottom:10px; font-weight:bold; font-size:14px;">← Back to Search</button>
                    <p id="ts-results-status" style="font-size:12px; color:#878A8C;">Searching...</p>
                    <div id="ts-job-list" style="display:flex; flex-direction:column; gap:8px;"></div>
                </div>

                <div id="ts-ai-controls" style="display:none;">
                    <p style="font-size:12px; color:#878A8C; margin:0 0 5px 0;">Ready to apply?</p>
                    <button id="ai-mod-btn" style="display:block; width:100%; padding: 10px; background: #d4af37; color: black; border: none; border-radius: 8px; cursor: pointer; font-weight: bold; font-size: 14px; transition: 0.2s;">🤖 Draft AI App</button>
                    <div id="ts-xray-panel" style="display:none; margin-top:15px; padding:10px; background:#000; border:1px solid #333; border-radius:5px; font-size:11px; color:#00FF41; font-family:monospace; line-height: 1.4;">
                        <div id="ts-xray-content">Initializing scanner...</div>
                    </div>
                </div>
            </div>
        `;

        document.body.appendChild(turboContainer);

        const header = document.getElementById('ts-header');
        const body = document.getElementById('ts-body');
        const toggleIcon = document.getElementById('ts-toggle-icon');

        header.onclick = () => {
            if (body.style.display === 'none') {
                body.style.display = 'block';
                toggleIcon.innerText = '−';
                turboContainer.style.borderRadius = '8px';
                header.style.borderRadius = '8px 8px 0 0';
            } else {
                body.style.display = 'none';
                toggleIcon.innerText = '+';
                turboContainer.style.borderRadius = '8px';
                header.style.borderRadius = '8px';
            }
        };

        const mainMenu = document.getElementById('ts-main-menu');
        const resultsMenu = document.getElementById('ts-results-menu');
        const jobList = document.getElementById('ts-job-list');
        const statusText = document.getElementById('ts-results-status');

        const performSearch = async (searchTerm) => {
            if (!searchTerm.trim()) return;
            mainMenu.style.display = 'none';
            resultsMenu.style.display = 'block';
            statusText.innerText = `Searching r/needamod for '${searchTerm}'...`;
            jobList.innerHTML = '';

            try {
                const response = await fetch('http://127.0.0.1:5000/find-jobs', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ category: searchTerm })
                });
                
                const data = await response.json();
                statusText.innerText = data.jobs.length > 0 ? `Found ${data.jobs.length} open positions:` : `No open positions found for '${searchTerm}'.`;

                data.jobs.forEach(job => {
                    const jobBtn = document.createElement('button');
                    jobBtn.innerHTML = `<strong>r/${job.subreddit}</strong><br><span style="font-size:10px; color:#ccc;">${job.title}</span>`;
                    jobBtn.style.cssText = 'background:#222; border:1px solid #444; color:white; padding:8px; border-radius:5px; cursor:pointer; text-align:left; transition:0.2s;';
                    jobBtn.onmouseover = () => jobBtn.style.borderColor = '#d4af37';
                    jobBtn.onmouseout = () => jobBtn.style.borderColor = '#444';
                    
                    jobBtn.onclick = () => {
                        window.location.href = `https://www.reddit.com/message/compose?to=/r/${job.subreddit}`;
                    };
                    jobList.appendChild(jobBtn);
                });
            } catch (err) {
                statusText.innerText = "❌ Python Server Offline";
            }
        };

        document.getElementById('ts-search-btn').onclick = () => performSearch(document.getElementById('ts-custom-search').value);
        document.getElementById('ts-custom-search').addEventListener('keypress', function (e) {
            if (e.key === 'Enter') performSearch(this.value);
        });

        const categories = ["PC Hardware", "Coding", "Motorcycles", "Gaming", "India", "Entertainment", "NSFW"];
        const catContainer = document.getElementById('ts-categories');
        
        categories.forEach(cat => {
            const btn = document.createElement('button');
            btn.innerText = cat;
            btn.style.cssText = 'background:#333; color:white; border:none; padding:5px 10px; border-radius:15px; cursor:pointer; font-size:11px; transition:0.2s;';
            btn.onmouseover = () => btn.style.background = '#d4af37';
            btn.onmouseout = () => btn.style.background = '#333';
            btn.onclick = () => performSearch(cat);
            catContainer.appendChild(btn);
        });

        document.getElementById('ts-back-btn').onclick = () => {
            resultsMenu.style.display = 'none';
            mainMenu.style.display = 'block';
            document.getElementById('ts-custom-search').value = ''; 
        };

        document.getElementById('ai-mod-btn').onclick = async (e) => {
            const btn = e.target;
            const xrayPanel = document.getElementById('ts-xray-panel');
            const xrayContent = document.getElementById('ts-xray-content');
            
            e.preventDefault();
            btn.innerText = '⏳ AI is scanning...';
            btn.style.background = '#878A8C';
            btn.style.color = '#fff';
            
            xrayPanel.style.display = 'block';
            xrayContent.innerHTML = 'Connecting to backend... <span style="color:#d4af37">▋</span><br>Scraping target subreddit...';
            
            const urlParams = new URLSearchParams(window.location.search);
            let subName = urlParams.get('to') || "";
            subName = subName.replace('/r/', '').replace('r/', '');

            if (!subName) subName = prompt("Could not detect Subreddit. Enter name manually:");
            if (!subName) {
                btn.innerText = '🤖 Draft AI App';
                btn.style.background = '#d4af37';
                btn.style.color = 'black';
                xrayPanel.style.display = 'none';
                return;
            }

            let draftText = "";
            let contextData = "";
            try {
                const response = await fetch('http://127.0.0.1:5000/draft-app', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ subreddit: subName })
                });
                if (!response.ok) throw new Error("Server Error");
                const data = await response.json();
                draftText = data.draft;
                contextData = data.context_found;
            } catch (err) {
                btn.innerText = '❌ Backend Offline';
                btn.style.background = '#EA0027';
                xrayContent.innerHTML = '<span style="color:#EA0027">ERROR: Could not reach Python Engine.</span>';
                return; 
            }

            xrayContent.innerHTML = `
                <strong style="color:#d4af37">TARGET LOCKED: r/${subName}</strong><br><br>
                ${contextData.replace(/\n/g, '<br>')}<br><br>
                <span style="color:#00FF41">Analyzing vibe & personalizing draft...</span>
            `;

            btn.innerText = '✍️ Typing Message...';

            try {
                const allInputs = getElements('input, textarea');
                for (let input of allInputs) {
                    const identifier = (input.getAttribute('name') || input.placeholder || input.id || '').toLowerCase();
                    if (identifier.includes('subject') || identifier.includes('title')) {
                        setReactValue(input, "Moderator Application - Ready to assist");
                        break;
                    }
                }
            } catch (err) {}

            try {
                const textAreas = getElements('textarea, [contenteditable="true"]');
                let messageBox = null;
                for (let t of textAreas) {
                    const identifier = t.getAttribute('name') || t.id || '';
                    if (!identifier.includes('g-recaptcha')) { messageBox = t; break; }
                }
                if (messageBox) {
                    await typeText(messageBox, draftText);
                }
            } catch (err) {}

            btn.innerText = '✅ Draft Injected!';
            btn.style.background = '#46D160';
            xrayContent.innerHTML += `<br><br><span style="color:#46D160; font-weight:bold;">Mission Accomplished. Ready to Send.</span>`;
            
            setTimeout(() => {
                btn.innerText = '🤖 Draft AI App';
                btn.style.background = '#d4af37';
                btn.style.color = 'black';
                setTimeout(() => { xrayPanel.style.display = 'none'; }, 5000);
            }, 3000);
        };
    }

    const body = document.getElementById('ts-body');
    const mainMenu = document.getElementById('ts-main-menu');
    const resultsMenu = document.getElementById('ts-results-menu');
    const aiControls = document.getElementById('ts-ai-controls');

    if (body.style.display !== 'none') {
        if (window.location.href.includes('/message/compose')) {
            mainMenu.style.display = 'none';
            resultsMenu.style.display = 'none';
            aiControls.style.display = 'block';
        } else {
            aiControls.style.display = 'none';
            if (resultsMenu.style.display === 'none') {
                mainMenu.style.display = 'block';
            }
        }
    }
};

// --- 6. Polling Engine ---
const init = () => {
    nukeClutter(); // Runs every second to enforce clean UI
    injectTurboStreamSidebar();
};

setInterval(init, 1000);