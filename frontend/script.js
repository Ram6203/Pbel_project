const API = "http://127.0.0.1:8000";

// ================= PROFILE OBJECT =================
function getProfile() {
  return {
    name: document.getElementById("name").value,
    role: document.getElementById("role").value,
    education: document.getElementById("education").value,
    experience: document.getElementById("experience").value,
    location: document.getElementById("location").value,
    skills: document.getElementById("skills").value.split(",")
  };
}

async function streamToElement(url, body, elementId) {
  const element = document.getElementById(elementId);
  element.innerText = "";

  const response = await fetch(url, {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(body)
  });

  const reader = response.body.getReader();
  const decoder = new TextDecoder();

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    element.innerText += decoder.decode(value);
  }
}

// ================= RESUME =================
function generateResume() {
  const profile = getProfile();

  streamToElement(
    `${API}/generate-resume`,
    profile,
    "resumeResult"
  );
}

// ================= INTERVIEW =================
function generateInterview() {
  const profile = getProfile();

  streamToElement(
    `${API}/interview-questions`,
    {
      job: {
        title: profile.role,
        company: "Target Company"
      }
    },
    "interviewResult"
  );
}

// ================= JOB SEARCH =================

async function searchJobs() {
  const profile = getProfile();

  const res = await fetch(`${API}/search-jobs`, {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(profile)
  });

  const data = await res.json();
  const container = document.getElementById("jobsResult");
  container.innerHTML = "";

  data.jobs.forEach(job => {
    container.innerHTML += `
      <div class="job-card">
        <h4>${job.title}</h4>
        <p><strong>Company:</strong> ${job.company}</p>
        <p><strong>Location:</strong> ${job.location}</p>
        <p>${job.description.substring(0, 200)}...</p>
        ${job.link ? `<a href="${job.link}" target="_blank">Apply Now</a>` : ""}
      </div>
    `;
  });
}

// ================= CHAT =================
function toggleChat() {
  document.getElementById("chatWindow").classList.toggle("hidden");
}

async function sendMessage() {
  const input = document.getElementById("chatInput");
  const chatBox = document.getElementById("chatBox");

  const userText = input.value;
  if (!userText) return;

  chatBox.innerHTML += `<div class="user">${userText}</div>`;
  input.value = "";

  const response = await fetch(`${API}/job-chat`, {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({ message: userText })
  });

  const reader = response.body.getReader();
  const decoder = new TextDecoder();

  let botDiv = document.createElement("div");
  botDiv.className = "bot";
  chatBox.appendChild(botDiv);

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    botDiv.innerText += decoder.decode(value);
    chatBox.scrollTop = chatBox.scrollHeight;
  }
}