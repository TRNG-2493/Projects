// ExpenseBot chat panel (Project 3, CB-7)
// Sends {message, history} to POST /api/v1/chat and shows the reply.
// A draft can be opened in the normal "Submit New Expense" form; the bot never saves it.

const CHAT_PANEL_HTML = `
    <h3 id="chat-title">ExpenseBot</h3>
    <p id="chat-help">Ask about the expense policy, the status of one of your expenses (by ID), or describe an expense to get a draft.</p>
    <div id="chat-log" role="log" aria-live="polite" aria-label="Conversation with ExpenseBot" tabindex="0"
         style="height: 260px; overflow-y: auto; border: 1px solid #ccc; padding: 8px; background: #fafafa;"></div>
    <form id="chat-form" style="margin-top: 8px;">
        <label for="chat-input">Your message:</label>
        <input type="text" id="chat-input" name="message" maxlength="500" required aria-describedby="chat-help chat-count" style="width: 70%;">
        <button type="submit" id="chat-send">Send</button>
        <button type="button" id="chat-clear">New chat</button>
        <div id="chat-count" aria-live="off" style="font-size: 0.85em; color: #555;">0 / 500</div>
    </form>
    <div id="chat-status" role="status" style="font-style: italic; color: #555;"></div>`;

// The panel builds itself, so the page only needs one <script> tag.
function buildChatPanel() {
    const panel = document.createElement('section');
    panel.id = 'chat-panel';
    panel.setAttribute('aria-labelledby', 'chat-title');
    panel.style.cssText = 'display: none; border: 1px solid #888; padding: 10px; margin-top: 20px; max-width: 640px;';
    panel.innerHTML = CHAT_PANEL_HTML;     // fixed markup only; chat text is always added with textContent
    document.body.appendChild(panel);
}

class ExpenseBotChat {
    constructor() {
        buildChatPanel();
        this.history = [];          // [{role: 'user'|'assistant', content: '...'}]
        this.maxHistory = 6;        // the server only uses the last 6 anyway
        this.panel = document.getElementById('chat-panel');
        this.log = document.getElementById('chat-log');
        this.form = document.getElementById('chat-form');
        this.input = document.getElementById('chat-input');
        this.sendButton = document.getElementById('chat-send');
        this.status = document.getElementById('chat-status');
        this.count = document.getElementById('chat-count');
        this.showWhenSignedIn();
    }

    async showWhenSignedIn() {
        try {
            const response = await fetch('/api/auth/status');
            const data = await response.json();
            if (!(data.authenticated && data.user.role === 'Employee')) {
                return;    // expenses.js redirects to the login page
            }
        } catch (error) {
            return;
        }
        this.panel.style.display = 'block';
        this.form.addEventListener('submit', (e) => {
            e.preventDefault();
            this.send();
        });
        document.getElementById('chat-clear').addEventListener('click', () => this.clear());
        this.input.addEventListener('input', () => {
            this.count.textContent = `${this.input.value.length} / 500`;
        });
        this.addBotText('Hi! I can answer expense policy questions, check the status of one of ' +
                        'your expenses, or draft a new expense from a short description.');
    }

    clear() {
        this.history = [];
        this.log.innerHTML = '';
        this.status.textContent = 'Started a new chat.';
        this.input.focus();
    }

    async send() {
        const message = this.input.value.trim();
        if (!message) {
            return;
        }
        this.addUserText(message);
        this.input.value = '';
        this.count.textContent = '0 / 500';
        this.setBusy(true);

        try {
            const response = await fetch('/api/v1/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message, history: this.history.slice(-this.maxHistory) }),
            });
            const data = await response.json();

            if (response.status === 401) {
                window.location.href = '/login';
                return;
            }
            if (!response.ok) {
                this.addError(data.error || `Request failed (HTTP ${response.status})`);
                return;
            }
            this.history.push({ role: 'user', content: message });
            this.history.push({ role: 'assistant', content: data.reply });
            this.history = this.history.slice(-this.maxHistory);
            this.addBotReply(data);
        } catch (error) {
            this.addError('Network error. Please try again.');
        } finally {
            this.setBusy(false);
            this.input.focus();
        }
    }

    setBusy(busy) {
        this.sendButton.disabled = busy;
        this.input.disabled = busy;
        this.status.textContent = busy ? 'ExpenseBot is thinking...' : '';
    }

    // ---------- rendering (textContent only: replies are never inserted as HTML) ----------
    addBubble(who, color) {
        const bubble = document.createElement('div');
        bubble.className = `chat-message chat-${who}`;
        bubble.style.margin = '6px 0';
        bubble.style.whiteSpace = 'pre-wrap';
        bubble.style.color = color;
        const label = document.createElement('strong');
        label.textContent = who === 'user' ? 'You: ' : 'ExpenseBot: ';
        bubble.appendChild(label);
        this.log.appendChild(bubble);
        return bubble;
    }

    addUserText(text) {
        this.addBubble('user', '#003366').appendChild(document.createTextNode(text));
        this.scroll();
    }

    addBotText(text) {
        this.addBubble('bot', '#222').appendChild(document.createTextNode(text));
        this.scroll();
    }

    addError(text) {
        const bubble = this.addBubble('bot', '#b00020');
        bubble.setAttribute('role', 'alert');
        bubble.appendChild(document.createTextNode(text));
        this.scroll();
    }

    addBotReply(data) {
        const bubble = this.addBubble('bot', '#222');
        bubble.dataset.intent = data.intent;
        bubble.appendChild(document.createTextNode(data.reply));

        if (data.sources && data.sources.length) {
            const sources = document.createElement('div');
            sources.className = 'chat-sources';
            sources.style.fontSize = '0.85em';
            sources.textContent = `Sources: ${data.sources.join(', ')}`;
            bubble.appendChild(sources);
        }
        if (data.draft) {
            const button = document.createElement('button');
            button.type = 'button';
            button.className = 'chat-open-draft';
            button.textContent = 'Open draft in expense form';
            button.style.display = 'block';
            button.style.marginTop = '4px';
            button.addEventListener('click', () => this.openDraft(data.draft));
            bubble.appendChild(button);
        }
        this.scroll();
    }

    scroll() {
        this.log.scrollTop = this.log.scrollHeight;
    }

    // ---------- draft -> the normal Submit New Expense form ----------
    openDraft(draft) {
        // The app's expense form has no category field, so the category stays in the chat.
        document.getElementById('amount').value = draft.amount !== null ? draft.amount : '';
        document.getElementById('description').value = draft.description || '';
        document.getElementById('date').value = draft.date || '';
        expenseManager.showSection('submit-expense-section');
        const firstEmpty = ['amount', 'description', 'date']
            .map((id) => document.getElementById(id))
            .find((field) => !field.value);
        (firstEmpty || document.getElementById('amount')).focus();
        this.status.textContent = 'Draft opened in the Submit New Expense form. Check it, then select Submit Expense.';
    }
}

const expenseBotChat = new ExpenseBotChat();
