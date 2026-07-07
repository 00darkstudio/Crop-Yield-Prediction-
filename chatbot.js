document.addEventListener("DOMContentLoaded", () => {
  // --- Personalization: Get User Name ---
  const getUserName = () => {
    try {
      const user = JSON.parse(localStorage.getItem('sc_user') || 'null');
      return user ? (user.name || 'Farmer') : null;
    } catch {
      return null;
    }
  };

  const userName = getUserName();
  const greetingName = userName ? ` ${userName}` : " there";

  // --- Inject Chatbot HTML ---
  const chatbotHTML = `
  <button class="chatbot-toggler">
    <span class="material-symbols-outlined">mode_comment</span>
    <span class="material-symbols-outlined">close</span>
  </button>
  <div class="chatbot">
    <header>
      <h2>SmartCrop Assistant</h2>
      <span class="close-btn material-symbols-outlined">close</span>
    </header>
    <ul class="chatbox">
      <li class="chat incoming">
        <span class="material-symbols-outlined">smart_toy</span>
        <p>Hi${greetingName} 👋<br>How can I help you today?</p>
      </li>
    </ul>
    <div class="chat-input">
      <textarea placeholder="Enter a message..." spellcheck="false" required></textarea>
      <span id="send-btn" class="material-symbols-outlined">send</span>
    </div>
  </div>
  <!-- Google Fonts for Icons -->
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@48,400,0,0" />
`;

  const div = document.createElement('div');
  div.innerHTML = chatbotHTML;
  document.body.appendChild(div);

  const chatbotToggler = document.querySelector(".chatbot-toggler");
  const closeBtn = document.querySelector(".close-btn");
  const chatbox = document.querySelector(".chatbox");
  const chatInput = document.querySelector(".chat-input textarea");
  const sendChatBtn = document.querySelector(".chat-input span");

  let userMessage = null;
  const inputInitHeight = chatInput.scrollHeight;

  // --- Helper: Create Chat Message LI ---
  const createChatLi = (message, className) => {
    const chatLi = document.createElement("li");
    chatLi.classList.add("chat", className);
    let chatContent = className === "outgoing" ? `<p></p>` : `<span class="material-symbols-outlined">smart_toy</span><p></p>`;
    chatLi.innerHTML = chatContent;
    chatLi.querySelector("p").innerHTML = message; // Use innerHTML to allow links
    return chatLi;
  }

  // --- Helper: Show Suggestion Chips ---
  const showSuggestions = () => {
    const suggestions = [
      { text: "📈 Predict Yield", cmd: "Predict Yield" },
      { text: "☁️ Check Weather", cmd: "Weather" },
      { text: "🌽 Best Crops", cmd: "Best Crops" },
      { text: "📞 Support", cmd: "Contact Support" }
    ];

    const optionsDiv = document.createElement("div");
    optionsDiv.classList.add("chat-options");

    suggestions.forEach(opt => {
      const btn = document.createElement("button");
      btn.classList.add("chat-btn");
      btn.textContent = opt.text;
      btn.onclick = () => {
        chatInput.value = opt.cmd;
        handleChat();
      };
      optionsDiv.appendChild(btn);
    });

    chatbox.appendChild(optionsDiv);
    chatbox.scrollTo(0, chatbox.scrollHeight);
  };

  // --- Logic: Generate Response ---
  const generateResponse = (chatElement) => {
    const messageElement = chatElement.querySelector("p");
    const message = userMessage.toLowerCase();
    let response = "";

    // 1. Page Awareness
    const onPredictPage = window.location.pathname.includes("predict.html");

    // 2. Response Logic
    if (message.includes("yield") || message.includes("predict")) {
      if (onPredictPage) {
        response = "You are already on the Predict page! Fill out the form on the left to get started.";
      } else {
        response = "To predict crop yield, go to the <a href='predict.html'>Predict</a> page. You'll need soil pH, rainfall, and fertilizer info.";
      }
    } else if (message.includes("contact") || message.includes("support") || message.includes("help")) {
      response = "You can reach our support team on the <a href='contact.html'>Contact</a> page. Or call us at 1800-SMART-CROP.";
    } else if (message.includes("weather") || message.includes("season")) {
      response = "We use real-time weather data (Open-Meteo) for accuracy. Check the <a href='predict.html'>Predict</a> page for forecasts.";
    } else if (message.includes("wheat")) {
      response = "Wheat thrives in loamy soil with moderate water. Best planted in winter (Rabi season).";
    } else if (message.includes("rice") || message.includes("paddy")) {
      response = "Rice needs clayey/loamy soil and plenty of water. Nitrogen-rich fertilizer is key.";
    } else if (message.includes("corn") || message.includes("maize")) {
      response = "Corn prefers well-drained loamy soil. Sensitive to frost and needs consistent moisture.";
    } else if (message.includes("best crops") || message.includes("recommend")) {
      response = "It depends on your soil! Standard recommendations:<br>• Clay: Rice, Wheat<br>• Sandy: Groundnut, Millets<br>• Loam: Cotton, Sugarcane";
    } else if (message.includes("hello") || message.includes("hi")) {
      response = `Hello${greetingName}! How can I help you today?`;
    } else {
      response = "I'm not sure about that. Try asking about 'yield', 'weather', or specific crops like 'wheat' or 'rice'.";
    }

    // Simulate delay
    setTimeout(() => {
      messageElement.innerHTML = response;
      chatbox.scrollTo(0, chatbox.scrollHeight);

      // Re-show suggestions if the user seems stuck or just greeted
      if (message.includes("hello") || message.includes("hi") || message.includes("help") || response.includes("not sure")) {
        setTimeout(showSuggestions, 500);
      }

    }, 600);
  }

  // --- Handle Chat Action ---
  const handleChat = () => {
    userMessage = chatInput.value.trim();
    if (!userMessage) return;

    chatInput.value = "";
    chatInput.style.height = `${inputInitHeight}px`;

    // Remove old options to keep chat clean (optional, but good for UI)
    const oldOptions = chatbox.querySelectorAll(".chat-options");
    oldOptions.forEach(opt => opt.remove());

    chatbox.appendChild(createChatLi(userMessage, "outgoing"));
    chatbox.scrollTo(0, chatbox.scrollHeight);

    setTimeout(() => {
      const incomingChatLi = createChatLi("Thinking...", "incoming");
      chatbox.appendChild(incomingChatLi);
      chatbox.scrollTo(0, chatbox.scrollHeight);
      generateResponse(incomingChatLi);
    }, 600);
  }

  // --- Events ---
  chatInput.addEventListener("input", () => {
    chatInput.style.height = `${inputInitHeight}px`;
    chatInput.style.height = `${chatInput.scrollHeight}px`;
  });

  chatInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey && window.innerWidth > 800) {
      e.preventDefault();
      handleChat();
    }
  });

  sendChatBtn.addEventListener("click", handleChat);
  closeBtn.addEventListener("click", () => document.body.classList.remove("show-chatbot"));
  chatbotToggler.addEventListener("click", () => {
    document.body.classList.toggle("show-chatbot");
    // Show suggestions on first open if empty
    if (chatbox.querySelectorAll(".chat").length <= 1) { // 1 is the greeting
      setTimeout(showSuggestions, 500);
    }
  });
});
