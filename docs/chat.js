const API_URL = location.hostname === "localhost"
    ? "http://127.0.0.1:8080"
    : "https://resume-chatbot-612795367728.us-central1.run.app";
// Wake the server while the visitor reads, so the first question isn't slowed by a cold start.
fetch(API_URL, { mode: "no-cors" }).catch(function () {});
const sessionId = crypto.randomUUID();
const messages = document.getElementById("messages");
const form = document.getElementById("chat-form");
const input = document.getElementById("chat-input");
const sendButton = document.getElementById("send");

function addBubble(role, text){
    const bubble = document.createElement("div");
    bubble.className = `bubble ${role}`;
    bubble.textContent = text;
    messages.appendChild(bubble);
    messages.scrollTop = messages.scrollHeight;
    return bubble;
};

addBubble("bot", "Hi, ask me anything about my experience");

form.addEventListener("submit", async function (event) {
    event.preventDefault();

    const question = input.value.trim();
    if (question === "") {
        return;
    }

    addBubble("user", question);
    input.value = "";
    input.disabled = true;
    sendButton.disabled = true;

    const bubble = addBubble("bot", "");
    bubble.innerHTML = '<span class="typing" role="status" aria-label="Thinking"><i></i><i></i><i></i></span>';
    messages.scrollTop = messages.scrollHeight;

    try {
        const response = await fetch(`${API_URL}/chat/stream`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ session_id: sessionId, question: question }),
        });

        if (response.status === 429) {
            throw new Error("rate limited");
        }
        if (!response.ok) {
            throw new Error(`Server replied ${response.status}`);
        }
        const sources = (response.headers.get("X-Sources") || "").split("|").filter(Boolean);
        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let answer = "";

        while (true) {
            const { done, value } = await reader.read();
            if (done) {
                break;
            }
            answer += decoder.decode(value, { stream: true });
            if (answer) {
                bubble.textContent = answer;
            }
            messages.scrollTop = messages.scrollHeight;
        }
        if (!answer) {
            throw new Error("empty answer");
        }
        if (sources.length && !bubble.textContent.includes("I don't have that information")) {
            const box = document.createElement("div");
            box.className = "sources";
            for (const s of sources) {
                const tag = document.createElement("span");
                tag.className = "source-tag";
                tag.textContent = s;
                box.appendChild(tag);
          }
          bubble.appendChild(box);
        }
    } catch (error) {
        if (error.message === "rate limited") {
            bubble.textContent = "You're asking quickly. Please wait a minute and try again.";
        } else {
            bubble.textContent = "The assistant is offline right now. Email me at moluwashina@gmail.com and I'll answer.";
        }
    } finally {
        input.disabled = false;
        sendButton.disabled = false;
        input.focus();
    }
});