const chatBox = document.getElementById("chat-box");
const chatForm = document.getElementById("chat-form");
const userInput = document.getElementById("user-input");
const sendBtn = document.getElementById("send-btn");

// Display a message in the chatbot
function addMessage(message, className) {
    const messageDiv = document.createElement("div");
    messageDiv.classList.add("message", className);

    if (className === "bot-message") {
        const label = document.createElement("span");
        label.className = "message-label";
        label.textContent = "College Assistant";

        const text = document.createElement("p");
        text.textContent = message;

        messageDiv.append(label, text);
    } else {
        messageDiv.textContent = message;
    }

    chatBox.appendChild(messageDiv);
    chatBox.scrollTop = chatBox.scrollHeight;
    return messageDiv;
}

// Add a typing indicator in the chatbot
function addTypingIndicator() {
    const indicator = document.createElement("div");
    indicator.className = "message bot-message typing-message";
    indicator.setAttribute("aria-label", "College Assistant is typing");
    indicator.innerHTML = "<span></span><span></span><span></span>";
    chatBox.appendChild(indicator);
    chatBox.scrollTop = chatBox.scrollHeight;
    return indicator;
}

// Send question to Flask backend
async function sendMessage(event) {
    if (event) event.preventDefault();

    if (sendBtn.disabled) return;

    const question = userInput.value.trim();
    if (!question) {
        userInput.focus();
        return;
    }

    addMessage(question, "user-message");
    userInput.value = "";
    sendBtn.disabled = true;
    userInput.disabled = true;

    const typingIndicator = addTypingIndicator();

    try {
        const response = await fetch("/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ message: question })
        });

        const data = await response.json().catch(() => ({}));
        typingIndicator.remove();

        if (!response.ok) {
            throw new Error(data.error || "The assistant could not process your question.");
        }

        addMessage(data.answer || "No answer received. Please try again.", "bot-message");
    } catch (error) {
        typingIndicator.remove();
        addMessage(error.message || "Unable to connect. Please try again.", "bot-message");
    } finally {
        sendBtn.disabled = false;
        userInput.disabled = false;
        userInput.focus();
    }
}

chatForm.addEventListener("submit", sendMessage);

// Allow Enter for desktop and prevent accidental double submissions.
userInput.addEventListener("keydown", function(event) {
    if (event.key === "Enter" && !event.shiftKey && event.isComposing !== true) {
        event.preventDefault();
        chatForm.requestSubmit();
    }
});
