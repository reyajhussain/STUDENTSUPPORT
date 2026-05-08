/* ============================================
   DOM ELEMENTS
   ============================================ */
const chatMessages = document.getElementById("chatMessages");
const messageInput = document.getElementById("messageInput");
const sendBtn = document.getElementById("sendBtn");
const newChatBtn = document.getElementById("newChatBtn");
const hamburgerBtn = document.getElementById("hamburgerBtn");
const sidebarBackdrop = document.getElementById("sidebarBackdrop");
const sidebar = document.querySelector(".sidebar");

/* ============================================
   STATE
   ============================================ */
let sessionId = crypto.randomUUID();
let isFirstMessage = true;
const MAX_RECENT_CHATS = 5;
let recentChats = [];

/* ============================================
   INITIALIZATION
   ============================================ */
function initializeApp() {
    showWelcomeCard();
    loadRecentChats();
    setupEventListeners();
    scrollToBottom();
}

/* ============================================
   WELCOME CARD
   ============================================ */
function showWelcomeCard() {
    const welcome = document.createElement("div");
    welcome.className = "welcome-card";
    welcome.id = "welcomeCard";
    welcome.innerHTML = `
        <div class="welcome-emoji">🎓</div>
        <h2 class="welcome-title">Welcome to EduAssist</h2>
        <p class="welcome-subtitle">Your AI-powered university support assistant. Ask me anything about deadlines, courses, policies, or student services.</p>
        <div class="suggestion-chips">
            <button class="chip" data-prompt="📅 When is the dissertation due?">📅 When is the dissertation due?</button>
            <button class="chip" data-prompt="📋 What are the submission rules?">📋 What are the submission rules?</button>
            <button class="chip" data-prompt="🆘 How do I get student support?">🆘 How do I get student support?</button>
        </div>
    `;

    chatMessages.appendChild(welcome);

    // Add click handlers to suggestion chips
    welcome.querySelectorAll(".chip").forEach((chip) => {
        chip.addEventListener("click", (e) => {
            const prompt = e.target.dataset.prompt;
            messageInput.value = prompt;
            messageInput.focus();
            sendMessage(prompt);
        });
    });

    scrollToBottom();
}

function hideWelcomeCard() {
    const welcome = document.getElementById("welcomeCard");
    if (welcome) {
        welcome.style.animation = "fadeOut 0.3s ease-out forwards";
        setTimeout(() => welcome.remove(), 300);
    }
}

/* ============================================
   MESSAGE RENDERING
   ============================================ */
function createBotMessage(text) {
    const group = document.createElement("div");
    group.className = "message-group bot-group";

    const wrapper = document.createElement("div");
    wrapper.className = "message-wrapper";

    const avatar = document.createElement("div");
    avatar.className = "bot-avatar-small";
    avatar.textContent = "🎓";

    const message = document.createElement("div");
    message.className = "message bot-message";
    message.textContent = text;

    wrapper.append(avatar, message);
    group.appendChild(wrapper);

    // Bot label
    const label = document.createElement("div");
    label.className = "bot-label";
    label.textContent = "EduAssist";
    group.insertBefore(label, group.firstChild);

    // Timestamp
    const meta = document.createElement("div");
    meta.className = "message-meta";
    meta.textContent = "just now";
    group.appendChild(meta);

    // Feedback container
    const feedbackContainer = document.createElement("div");
    feedbackContainer.className = "feedback-container";

    const likeBtn = document.createElement("button");
    likeBtn.className = "feedback-button";
    likeBtn.textContent = "👍";
    likeBtn.type = "button";
    likeBtn.dataset.rating = "5";

    const dislikeBtn = document.createElement("button");
    dislikeBtn.className = "feedback-button";
    dislikeBtn.textContent = "👎";
    dislikeBtn.type = "button";
    dislikeBtn.dataset.rating = "1";

    feedbackContainer.append(likeBtn, dislikeBtn);
    group.appendChild(feedbackContainer);

    chatMessages.appendChild(group);
    setupFeedbackListeners(feedbackContainer);
    scrollToBottom();
}

function createUserMessage(text) {
    const group = document.createElement("div");
    group.className = "message-group user-group";

    const wrapper = document.createElement("div");
    wrapper.className = "message-wrapper";

    const message = document.createElement("div");
    message.className = "message user-message";
    message.textContent = text;

    wrapper.appendChild(message);
    group.appendChild(wrapper);

    chatMessages.appendChild(group);
    scrollToBottom();
}

function createTypingIndicator() {
    const group = document.createElement("div");
    group.className = "message-group bot-group typing-group";

    const wrapper = document.createElement("div");
    wrapper.className = "message-wrapper";

    const avatar = document.createElement("div");
    avatar.className = "bot-avatar-small";
    avatar.textContent = "🎓";

    const indicator = document.createElement("div");
    indicator.className = "typing-indicator";
    indicator.innerHTML = '<div class="typing-dot"></div><div class="typing-dot"></div><div class="typing-dot"></div>';

    wrapper.append(avatar, indicator);
    group.appendChild(wrapper);
    chatMessages.appendChild(group);
    scrollToBottom();

    return group;
}

/* ============================================
   MESSAGE SENDING
   ============================================ */
async function sendMessage(text) {
    const message = (text || messageInput.value).trim();

    if (!message) {
        return;
    }

    // Hide welcome card on first message
    if (isFirstMessage) {
        hideWelcomeCard();
        isFirstMessage = false;
    }

    messageInput.value = "";
    createUserMessage(message);

    const typingIndicator = createTypingIndicator();

    try {
        const response = await fetch("/api/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({
                message,
                session_id: sessionId,
            }),
        });

        const data = await response.json();

        if (data.session_id) {
            sessionId = data.session_id;
        }

        if (!response.ok) {
            createBotMessage(data.error || "Something went wrong. Please try again.");
            typingIndicator.remove();
            return;
        }

        typingIndicator.remove();
        createBotMessage(data.response);

        // Save to recent chats
        saveToRecentChats(message);
    } catch (error) {
        typingIndicator.remove();
        createBotMessage("Sorry, I'm having trouble connecting right now. Please try again in a moment.");
    }
}

/* ============================================
   FEEDBACK SYSTEM
   ============================================ */
function setupFeedbackListeners(feedbackContainer) {
    const buttons = feedbackContainer.querySelectorAll(".feedback-button");

    buttons.forEach((btn) => {
        btn.addEventListener("click", async (e) => {
            e.preventDefault();
            const rating = Number(btn.dataset.rating);

            // Disable both buttons
            buttons.forEach((b) => (b.disabled = true));

            try {
                const response = await fetch("/api/feedback", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                    },
                    body: JSON.stringify({
                        session_id: sessionId,
                        rating,
                    }),
                });

                if (response.ok) {
                    // Remove buttons and show thanks message
                    feedbackContainer.innerHTML = '<span class="feedback-thanks">Thanks for your feedback! ✨</span>';
                } else {
                    buttons.forEach((b) => (b.disabled = false));
                }
            } catch (error) {
                buttons.forEach((b) => (b.disabled = false));
            }
        });
    });
}

/* ============================================
   RECENT CHATS
   ============================================ */
function saveToRecentChats(message) {
    const recentList = document.getElementById("recentChatsList");

    // Add to beginning of array
    recentChats.unshift(message.substring(0, 40) + (message.length > 40 ? "..." : ""));

    // Keep only last MAX_RECENT_CHATS
    recentChats = recentChats.slice(0, MAX_RECENT_CHATS);

    // Save to localStorage
    localStorage.setItem("recentChats", JSON.stringify(recentChats));

    // Update UI
    renderRecentChats();
}

function loadRecentChats() {
    const stored = localStorage.getItem("recentChats");
    if (stored) {
        try {
            recentChats = JSON.parse(stored);
            renderRecentChats();
        } catch (e) {
            recentChats = [];
        }
    }
}

function renderRecentChats() {
    const recentList = document.getElementById("recentChatsList");
    recentList.innerHTML = "";

    if (recentChats.length === 0) {
        recentList.innerHTML = '<p style="color: rgba(255,255,255,0.5); font-size: 12px; margin: 12px 0;">No recent chats yet</p>';
        return;
    }

    recentChats.forEach((chat) => {
        const item = document.createElement("div");
        item.className = "chat-item";
        item.textContent = chat;
        item.addEventListener("click", () => {
            messageInput.value = chat.replace("...", "");
            messageInput.focus();
            sendMessage();
        });
        recentList.appendChild(item);
    });
}

/* ============================================
   NEW CHAT
   ============================================ */
function startNewChat() {
    // Clear messages
    chatMessages.innerHTML = "";
    sessionId = crypto.randomUUID();
    isFirstMessage = true;

    // Show welcome card
    showWelcomeCard();

    // Close sidebar on mobile
    closeSidebar();
}

/* ============================================
   MOBILE SIDEBAR
   ============================================ */
function toggleSidebar() {
    sidebar.classList.toggle("active");
    sidebarBackdrop.classList.toggle("active");
}

function closeSidebar() {
    sidebar.classList.remove("active");
    sidebarBackdrop.classList.remove("active");
}

function scrollToBottom() {
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

/* ============================================
   EVENT LISTENERS SETUP
   ============================================ */
function setupEventListeners() {
    // Send message
    sendBtn.addEventListener("click", () => {
        sendMessage();
    });

    messageInput.addEventListener("keypress", (e) => {
        if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    // New chat
    newChatBtn.addEventListener("click", startNewChat);

    // Mobile menu
    hamburgerBtn.addEventListener("click", toggleSidebar);
    sidebarBackdrop.addEventListener("click", closeSidebar);

    // Focus input on load
    messageInput.focus();
}

/* ============================================
   START APP
   ============================================ */
initializeApp();
