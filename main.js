const filters = document.querySelectorAll(".filter");
const eventCards = document.querySelectorAll(".event-card");
filters.forEach(button => button.addEventListener("click", () => {
  filters.forEach(item => item.classList.remove("active"));
  button.classList.add("active");
  const selected = button.dataset.filter;
  eventCards.forEach(card => {
    card.style.display = selected === "All" || card.dataset.category === selected ? "" : "none";
  });
}));

const dialog = document.getElementById("registerDialog");
const registrationForm = document.getElementById("registrationForm");
document.querySelectorAll(".register-button").forEach(button => {
  button.addEventListener("click", () => {
    document.getElementById("eventId").value = button.dataset.id;
    document.getElementById("selectedEvent").textContent = button.dataset.title;
    document.getElementById("formMessage").textContent = "";
    dialog.showModal();
  });
});
document.querySelector(".dialog-close button").addEventListener("click", () => dialog.close());

registrationForm.addEventListener("submit", async event => {
  event.preventDefault();
  const message = document.getElementById("formMessage");
  const payload = {
    event_id: document.getElementById("eventId").value,
    name: document.getElementById("name").value.trim(),
    email: document.getElementById("email").value.trim()
  };
  try {
    const response = await fetch("/api/register", {
      method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(payload)
    });
    const result = await response.json();
    message.textContent = result.message;
    message.className = "form-message " + (result.ok ? "success" : "error");
    if (result.ok) registrationForm.reset();
  } catch {
    message.textContent = "Could not connect. Make sure the Flask app is running.";
    message.className = "form-message error";
  }
});

const menuToggle = document.getElementById("menuToggle");
const navLinks = document.getElementById("navLinks");
menuToggle.addEventListener("click", () => navLinks.classList.toggle("open"));
navLinks.querySelectorAll("a").forEach(link => link.addEventListener("click", () => navLinks.classList.remove("open")));

const chatPanel = document.getElementById("chatPanel");
document.getElementById("chatLauncher").addEventListener("click", () => chatPanel.classList.toggle("hidden"));
document.getElementById("chatClose").addEventListener("click", () => chatPanel.classList.add("hidden"));
const chatForm = document.getElementById("chatForm");
const chatInput = document.getElementById("chatInput");
const chatMessages = document.getElementById("chatMessages");
function addMessage(text, type) {
  const bubble = document.createElement("div");
  bubble.className = "message " + type;
  bubble.textContent = text;
  chatMessages.appendChild(bubble);
  chatMessages.scrollTop = chatMessages.scrollHeight;
}
chatForm.addEventListener("submit", async event => {
  event.preventDefault();
  const message = chatInput.value.trim();
  if (!message) return;
  addMessage(message, "user");
  chatInput.value = "";
  try {
    const response = await fetch("/api/chat", {
      method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({message})
    });
    const result = await response.json();
    addMessage(result.reply, "bot");
  } catch {
    addMessage("I couldn't connect just now. Please try again.", "bot");
  }
});
