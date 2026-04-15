// Historia konwersacji: [{role: "user"|"assistant", text: "..."}]
let history = [];
let isWaiting = false;

marked.setOptions({
    breaks: true,
    gfm: true
});

// ---- START ----
function startChat() {
    document.getElementById("welcomeScreen").style.display = "none";
    document.getElementById("inputArea").style.display = "block";
    document.getElementById("userInput").focus();
    sendAutoGreeting();
}

async function sendAutoGreeting() {
    showTyping();
    try {
        const res = await fetch("/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message: "Cześć! Jestem gotowy do pracy.", history: [] })
        });
        const data = await res.json();
        removeTyping();
        if (data.error) {
            appendMessage("assistant", `<div class="error-msg">⚠️ ${data.error}</div>`, true);
        } else {
            appendMessage("assistant", data.response);
            history.push({ role: "assistant", text: data.response });
        }
    } catch (e) {
        removeTyping();
        appendMessage("assistant", `<div class="error-msg">⚠️ Błąd połączenia z serwerem: ${e.message}</div>`, true);
    }
}

// ---- SEND ----
async function sendMessage() {
    if (isWaiting) return;
    const input = document.getElementById("userInput");
    const text = input.value.trim();
    if (!text) return;

    input.value = "";
    input.style.height = "auto";

    appendMessage("user", text);
    history.push({ role: "user", text });

    isWaiting = true;
    document.getElementById("sendBtn").disabled = true;

    showTyping();

    try {
        const res = await fetch("/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message: text, history: history.slice(0, -1) })
        });
        const data = await res.json();
        removeTyping();

        if (data.error) {
            appendMessage("assistant", `<div class="error-msg">⚠️ ${data.error}</div>`, true);
            history.pop();
        } else {
            appendMessage("assistant", data.response);
            history.push({ role: "assistant", text: data.response });
        }
    } catch (e) {
        removeTyping();
        appendMessage("assistant", `<div class="error-msg">⚠️ Błąd połączenia: ${e.message}</div>`, true);
        history.pop();
    } finally {
        isWaiting = false;
        document.getElementById("sendBtn").disabled = false;
        document.getElementById("userInput").focus();
    }
}

// ---- RESET ----
function resetChat() {
    history = [];
    document.getElementById("messages").innerHTML = "";
    document.getElementById("welcomeScreen").style.display = "flex";
    document.getElementById("inputArea").style.display = "none";
    document.getElementById("userInput").value = "";
}

// ---- RENDER MESSAGE ----
function appendMessage(role, text, isRawHtml = false) {
    const messages = document.getElementById("messages");

    const msg = document.createElement("div");
    msg.className = `message ${role}`;

    const avatar = document.createElement("div");
    avatar.className = "avatar";
    avatar.textContent = role === "user" ? "👤" : "🎨";

    const bubble = document.createElement("div");
    bubble.className = "bubble";

    if (isRawHtml) {
        bubble.innerHTML = text;
    } else {
        if (role === "assistant") {
            bubble.innerHTML = renderMarkdown(text);
            attachCopyButtons(bubble);
        } else {
            bubble.textContent = text;
        }
    }

    msg.appendChild(avatar);
    msg.appendChild(bubble);
    messages.appendChild(msg);
    scrollToBottom();
}

// ---- MARKDOWN RENDER ----
function renderMarkdown(text) {
    // Przetwarzamy przez marked
    let html = marked.parse(text);

    // Zawijamy bloki <pre><code> w nasze własne wrappery z nagłówkiem i przyciskiem
    html = html.replace(
        /<pre><code([^>]*)>([\s\S]*?)<\/code><\/pre>/g,
        (match, attrs, code) => {
            const lang = (attrs.match(/class="language-([^"]+)"/) || [])[1] || "prompt";
            const decoded = code
                .replace(/&amp;/g, "&")
                .replace(/&lt;/g, "<")
                .replace(/&gt;/g, ">")
                .replace(/&quot;/g, '"')
                .replace(/&#39;/g, "'");
            return `
<div class="code-block-wrapper">
    <div class="code-block-header">
        <span>${lang}</span>
        <button class="btn-copy" onclick="copyCode(this)" data-code="${encodeURIComponent(decoded)}">
            📋 Kopiuj
        </button>
    </div>
    <pre><code${attrs}>${code}</code></pre>
</div>`;
        }
    );
    return html;
}

function attachCopyButtons(bubble) {
    // Już obsłużone przez renderMarkdown
}

// ---- COPY ----
function copyCode(btn) {
    const code = decodeURIComponent(btn.getAttribute("data-code"));
    navigator.clipboard.writeText(code).then(() => {
        btn.textContent = "✓ Skopiowano";
        btn.classList.add("copied");
        showToast();
        setTimeout(() => {
            btn.textContent = "📋 Kopiuj";
            btn.classList.remove("copied");
        }, 2000);
    });
}

function showToast() {
    const toast = document.getElementById("toast");
    toast.classList.add("show");
    setTimeout(() => toast.classList.remove("show"), 2000);
}

// ---- TYPING INDICATOR ----
function showTyping() {
    const messages = document.getElementById("messages");
    const typing = document.createElement("div");
    typing.className = "message assistant";
    typing.id = "typingIndicator";
    typing.innerHTML = `
        <div class="avatar">🎨</div>
        <div class="bubble">
            <div class="typing-indicator">
                <span></span><span></span><span></span>
            </div>
        </div>`;
    messages.appendChild(typing);
    scrollToBottom();
}

function removeTyping() {
    const el = document.getElementById("typingIndicator");
    if (el) el.remove();
}

// ---- UTILS ----
function scrollToBottom() {
    const chatArea = document.getElementById("chatArea");
    chatArea.scrollTop = chatArea.scrollHeight;
}

function handleKey(e) {
    if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
}

function autoResize(el) {
    el.style.height = "auto";
    el.style.height = Math.min(el.scrollHeight, 160) + "px";
}
