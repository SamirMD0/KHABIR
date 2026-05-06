document.addEventListener("DOMContentLoaded", function () {
  // UI Elements
  const startAnalysisBtn = document.getElementById("startAnalysisBtn");
const beginChatBtn = document.getElementById("beginChatBtn");
  const chatContainer = document.getElementById("chatContainer");
  const uploadForm = document.getElementById("uploadForm");
  const imageInput = document.getElementById("imageInput");
  const status = document.getElementById("status");
  const submitBtn = document.getElementById("submitBtn");
  const progressBar = document.getElementById("progressBar");
  const progressBarInner = progressBar.querySelector(".progress-bar");
  const isAppWebView = /MyAppWebView/i.test(navigator.userAgent);



  
  // Auth Elements
  const loginBtn = document.getElementById('loginBtn');
  const dashboardBtn = document.getElementById('dashboardBtn');
  const logoutBtn = document.getElementById('logoutBtn');
  const submitLogin = document.getElementById('submitLogin');
  const loginError = document.getElementById('loginError');
  const loginModal = new bootstrap.Modal(document.getElementById('loginModal'));
  const signupModal = new bootstrap.Modal(document.getElementById('signupModal'));
  const openSignupLink = document.getElementById('openSignupLink');
  const submitSignup = document.getElementById('submitSignup');

  const BASE_URL = "http://192.168.10.105:5000"; // Replace with your local IP



  // State
  const answers = {
    vehicleType: "",
    vehicleColor: "",
    userRole: "",
    damageLocation: "",
    damageDetails: "",
    vehicleCount: "",
    witnessSawAccident: "",
    witnessDescription: "",
    expertAnalysis: ""
  };

  // Question Templates
  const roleQuestions = {
    inside: [
      { type: "button", name: "vehicleType", label: "What type of vehicle were you in?", options: ["Car", "Truck", "Bus", "Motorcycle", "Bicycle"] },
      { type: "button", name: "vehicleColor", label: "What was the color of the vehicle?", options: ["Red", "Blue", "Black", "White", "Silver", "Other"] },
      { type: "button", name: "damageLocation", label: "Where is the vehicle damaged?", options: ["Front", "Rear", "Left Side", "Right Side", "Multiple Areas"] },
      { type: "button", name: "damageDetails", label: "Any more details about conditions?", options: ["Rainy", "Foggy", "Night Time", "Clear Day", "Other"] }
    ],
    witness: [
      { type: "button", name: "vehicleCount", label: "How many vehicles were involved?", options: ["1", "2", "3", "4+"] },
      { type: "button", name: "vehicleColor", label: "What were the colors of the vehicles?", options: ["Same Color", "Different Colors", "Not Sure"] },
      { type: "button", name: "damageLocation", label: "Where were the vehicles damaged?", options: ["Front", "Rear", "Side", "Multiple Areas"] },
      { type: "button", name: "witnessSawAccident", label: "Did you see the accident happen?", options: ["Yes", "No"] },
      { type: "input", name: "witnessDescription", label: "Please describe what you saw:" }
    ],
    expert: [
      { type: "button", name: "vehicleCount", label: "How many vehicles were involved?", options: ["1", "2", "3", "4+"] },
      { type: "button", name: "damageLocation", label: "Where are the vehicles damaged?", options: ["Front", "Rear", "Side", "Multiple Areas"] },
      { type: "button", name: "expertAnalysis", label: "Likely cause of accident?", options: ["Speeding", "Distraction", "Weather", "Mechanical", "Other"] },
      { type: "input", name: "damageDetails", label: "Additional observations:" }
    ]
  };

  // Initialize
  checkLoginState();
  setupEventListeners();

  function checkLoginState() {
    if (localStorage.getItem('isAdmin') !== null) {
      loginBtn.classList.add('d-none');
      logoutBtn.classList.remove('d-none');
      if (localStorage.getItem('isAdmin') === 'true') {
        dashboardBtn.classList.remove('d-none');
      }
    }
  }

  function setupEventListeners() {
    // Auth Event Listeners
    loginBtn.addEventListener('click', () => loginModal.show());
    logoutBtn.addEventListener('click', handleLogout);
    submitLogin.addEventListener('click', handleLogin);
    openSignupLink.addEventListener('click', () => {
      loginModal.hide();
      signupModal.show();
    });
    submitSignup.addEventListener('click', handleSignup);

    // Chat Flow Event Listeners
   [startAnalysisBtn, beginChatBtn].forEach(btn => {
  if (btn) {
    btn.addEventListener("click", startChatFlow);
  }
});
    uploadForm.addEventListener("submit", handleFormSubmission);
  }

  async function handleLogin() {
    const username = document.getElementById('username').value.trim();
    const password = document.getElementById('password').value.trim();

    try {
      const res = await fetch('/api/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password })
      });

      const data = await res.json();

      if (data.success) {
        localStorage.setItem('isAdmin', data.is_admin);
        localStorage.setItem('userId', data.user_id); // ✅ Add this

        loginModal.hide();
        updateAuthUI(data.is_admin);
      } else {
        showLoginError(data.error || 'Login failed.');
      }
    } catch (err) {
      showLoginError('Login failed. Try again.');
    }
  }

  function slowScrollTo(targetY, duration = 1000) {
  const startY = window.scrollY;
  const distance = targetY - startY;
  const startTime = performance.now();

  function scrollStep(currentTime) {
    const elapsed = currentTime - startTime;
    const progress = Math.min(elapsed / duration, 1);
    const ease = 1 - Math.pow(1 - progress, 3); // easeOutCubic

    window.scrollTo(0, startY + distance * ease);

    if (progress < 1) {
      requestAnimationFrame(scrollStep);
    }
  }

  requestAnimationFrame(scrollStep);
}


  function showLoginError(message) {
    loginError.textContent = message;
    loginError.classList.remove('d-none');
  }

  function updateAuthUI(isAdmin) {
    loginBtn.classList.add('d-none');
    logoutBtn.classList.remove('d-none');
    dashboardBtn.classList.toggle('d-none', !isAdmin);
  }

  function handleLogout() {
    localStorage.removeItem('isAdmin');
    loginBtn.classList.remove('d-none');
    dashboardBtn.classList.add('d-none');
    logoutBtn.classList.add('d-none');
  }

  async function handleSignup() {
    const username = document.getElementById('signupUsername').value.trim();
    const password = document.getElementById('signupPassword').value.trim();
    
    const error = document.getElementById('signupError');
    const success = document.getElementById('signupSuccess');

    error.classList.add('d-none');
    success.classList.add('d-none');

    try {
      const res = await fetch('/api/signup', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password })

      });

      const data = await res.json();

      if (data.success) {
        success.classList.remove('d-none');
      } else {
        error.textContent = data.error || 'Signup failed.';
        error.classList.remove('d-none');
      }
    } catch (err) {
      error.textContent = 'Server error. Please try again.';
      error.classList.remove('d-none');
    }
  }

  function startChatFlow() {
  [startAnalysisBtn, beginChatBtn].forEach(btn => {
  if (btn) btn.classList.add("d-none");
});

  chatContainer.classList.remove("d-none");
  askRole();

  // Custom smooth scroll to chat container
  setTimeout(() => {
    const y = chatContainer.getBoundingClientRect().top + window.scrollY - 40;
    slowScrollTo(y, 1500); // slower scroll: 1.5 seconds
  }, 100);
}


 function appendMessage(text, sender = "bot") {
    const message = document.createElement("div");
    message.className = `chat-message ${sender === "bot" ? "chat-bot" : "chat-user"} d-flex ${sender === "bot" ? "" : "justify-content-end"}`;
    
    // Message bubble container
    const bubble = document.createElement("div");
    bubble.className = `message-bubble ${sender === "bot" ? "bot-bubble" : "user-bubble"}`;
    
    // Add avatar for bot messages
    if (sender === "bot") {
        const avatar = document.createElement("div");
        avatar.className = "avatar bot-avatar";
        avatar.innerHTML = '<i class="bi bi-robot"></i>';
        message.appendChild(avatar);
    }
    
    // Message content
    const content = document.createElement("div");
    content.className = "message-content";
    
    // Add sender name for bot messages
    if (sender === "bot") {
        const senderName = document.createElement("div");
        senderName.className = "sender-name";
        senderName.textContent = "Accident Analyst";
        content.appendChild(senderName);
    }
    
    // Process message text (handle line breaks and links)
    const textElement = document.createElement("div");
    textElement.className = "message-text";
    
    // Convert URLs to clickable links
    const withLinks = text.replace(/(https?:\/\/[^\s]+)/g, '<a href="$1" target="_blank">$1</a>');
    // Convert line breaks to <br> tags
    const withBreaks = withLinks.replace(/\n/g, '<br>');
    
    textElement.innerHTML = withBreaks;
    content.appendChild(textElement);
    
    // Add timestamp
    const time = document.createElement("div");
    time.className = "message-time";
    time.textContent = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    content.appendChild(time);
    
    bubble.appendChild(content);
    message.appendChild(bubble);
    
    // Add avatar for user messages (after content)
    if (sender === "user") {
        const avatar = document.createElement("div");
        avatar.className = "avatar user-avatar";
        avatar.innerHTML = '<i class="bi bi-person"></i>';
        message.appendChild(avatar);
    }
    
    chatContainer.appendChild(message);
    
    // Animation
    message.style.opacity = "0";
    message.style.transform = sender === "bot" ? "translateX(-10px)" : "translateX(10px)";
    message.style.transition = "all 0.3s ease";
    
    // Trigger animation
    setTimeout(() => {
        message.style.opacity = "1";
        message.style.transform = "translateX(0)";
    }, 10);
    
    // Auto-scroll
    setTimeout(() => {
        chatContainer.scrollTop = chatContainer.scrollHeight;
    }, 50);
}

function askRole() {
    appendMessage("Who are you in this accident?");
    
    const buttonContainer = document.createElement("div");
    buttonContainer.className = "d-flex flex-column gap-3 mt-3"; // Vertical layout
    
    const roles = [
        { value: "inside", label: "Driver / Passenger", icon: "bi-person" },
        { value: "witness", label: "Witness", icon: "bi-eye" },
        { value: "expert", label: "Traffic Expert", icon: "bi-clipboard-data" }
    ];
    
    roles.forEach(role => {
        const btn = document.createElement("button");
        btn.className = "btn btn-danger text-white text-start p-3 d-flex align-items-center gap-2";
        btn.innerHTML = `
            <i class="bi ${role.icon} fs-4"></i>
            <span>${role.label}</span>
        `;
        
        btn.addEventListener("click", () => {
            answers.userRole = role.value;
            buttonContainer.remove();
            appendMessage(role.label, "user");
            
            // Add slight delay before next question for better flow
            setTimeout(() => askNextQuestion(roleQuestions[role.value]), 300);
        });
        
        buttonContainer.appendChild(btn);
    });
    
    chatContainer.appendChild(buttonContainer);
}


  function askNextQuestion(questions, index = 0) {
    if (index >= questions.length) {
      showUploadForm();
      return;
    }

    const q = questions[index];
    appendMessage(q.label);

    if (q.type === "button") {
      createButtonOptions(q, questions, index);
    } else {
      createTextInput(q, questions, index);
    }
  }

 function createButtonOptions(q, questions, index) {
    const buttonContainer = document.createElement("div");
    buttonContainer.className = "d-flex flex-column gap-3 mt-3"; // Changed to vertical layout
    
    // Get appropriate icons based on question type
    const getIconForOption = (questionName, option) => {
        const iconMap = {
            vehicleType: {
                "Car": "bi-car-front",
                "Truck": "bi-truck",
                "Bus": "bi-bus-front",
                "Motorcycle": "bi-bicycle",
                "Bicycle": "bi-bicycle"
            },
            vehicleColor: {
                "Red": "bi-palette",
                "Blue": "bi-palette",
                "Black": "bi-palette",
                "White": "bi-palette",
                "Silver": "bi-palette",
                "Other": "bi-palette"
            },
            damageLocation: {
                "Front": "bi-arrow-up",
                "Rear": "bi-arrow-down",
                "Left Side": "bi-arrow-left",
                "Right Side": "bi-arrow-right",
                "Multiple Areas": "bi-arrows-angle-expand"
            },
            default: {
                "Yes": "bi-check-circle",
                "No": "bi-x-circle",
                "1": "bi-1-circle",
                "2": "bi-2-circle",
                "3": "bi-3-circle",
                "4+": "bi-4-circle",
                "Speeding": "bi-speedometer2",
                "Distraction": "bi-phone",
                "Weather": "bi-cloud-rain",
                "Mechanical": "bi-gear",
                "Other": "bi-question-circle"
            }
        };

        return iconMap[questionName]?.[option] || 
               iconMap.default[option] || 
               "bi-question-circle";
    };

     if (q.name === "damageDetails") {
        const container = document.createElement("div");
        container.className = "d-flex flex-column gap-3 mt-3";

        // Create standard buttons for predefined options
        const buttonGroup = document.createElement("div");
        buttonGroup.className = "d-flex flex-column gap-3";
        
        q.options.filter(opt => opt !== "Other").forEach(option => {
            const btn = document.createElement("button");
            btn.className = "btn btn-danger text-white text-start p-3 d-flex align-items-center gap-3";
            btn.innerHTML = `
                <i class="bi ${getConditionIcon(option)} fs-4"></i>
                <span>${option}</span>
            `;
            
            btn.addEventListener("click", () => {
                answers[q.name] = option;
                container.remove();
                appendMessage(option, "user");
                setTimeout(() => askNextQuestion(questions, index + 1), 300);
            });
            
            buttonGroup.appendChild(btn);
        });

        // Add "Add details" option
        const addDetailsBtn = document.createElement("button");
        addDetailsBtn.className = "btn btn-danger text-white text-start p-3 d-flex align-items-center gap-3";
        addDetailsBtn.innerHTML = `
            <i class="bi bi-pencil fs-4"></i>
            <span>Do you want to add details?</span>
        `;
        
        // Text input container (initially hidden)
        const inputContainer = document.createElement("div");
        inputContainer.className = "mt-3 d-none";
        inputContainer.innerHTML = `
            <div class="input-group">
                <input type="text" id="additionalDetailsInput" class="form-control" placeholder="Enter additional details...">
                <button class="btn btn-danger" id="submitDetailsBtn">
                    <i class="bi bi-check-lg"></i>
                </button>
            </div>
        `;

        addDetailsBtn.addEventListener("click", () => {
            // Hide the button and show input field
            addDetailsBtn.classList.add("d-none");
            inputContainer.classList.remove("d-none");
            document.getElementById("additionalDetailsInput").focus();
        });

        // Handle details submission
        inputContainer.querySelector("#submitDetailsBtn").addEventListener("click", () => {
            const input = document.getElementById("additionalDetailsInput");
            if (input.value.trim()) {
                answers[q.name] = input.value.trim();
                container.remove();
                appendMessage(input.value.trim(), "user");
                setTimeout(() => askNextQuestion(questions, index + 1), 300);
            }
        });

        // Also allow Enter key submission
        inputContainer.querySelector("input").addEventListener("keypress", (e) => {
            if (e.key === "Enter") {
                inputContainer.querySelector("#submitDetailsBtn").click();
            }
        });

        container.appendChild(buttonGroup);
        container.appendChild(addDetailsBtn);
        container.appendChild(inputContainer);
        chatContainer.appendChild(container);
        return;
    }

    q.options.forEach(option => {
        const btn = document.createElement("button");
        btn.className = "btn btn-danger text-white text-start p-3 d-flex align-items-center gap-3";
        
        // Add icon and text
        btn.innerHTML = `
            <i class="bi ${getIconForOption(q.name, option)} fs-4"></i>
            <span>${option}</span>
        `;
        
        btn.addEventListener("click", () => {
            // Visual feedback
            btn.classList.add("active");
            
            // Update answers
            answers[q.name] = option;
            const targetInput = document.getElementById(q.name);
            if (targetInput) targetInput.value = option;
            
            // Animate out
            buttonContainer.style.opacity = "0";
            buttonContainer.style.transform = "translateY(-10px)";
            buttonContainer.style.transition = "all 0.3s ease";
            
            setTimeout(() => {
                buttonContainer.remove();
                appendMessage(option, "user");
                setTimeout(() => askNextQuestion(questions, index + 1), 300);
            }, 300);
        });
        
        buttonContainer.appendChild(btn);
    });
    
    chatContainer.appendChild(buttonContainer);
}

function getConditionIcon(condition) {
    const icons = {
        "Rainy": "bi-cloud-rain-heavy",
        "Foggy": "bi-cloud-fog",
        "Night Time": "bi-moon",
        "Clear Day": "bi-sun"
    };
    return icons[condition] || "bi-question-circle";
}

  function createTextInput(q, questions, index) {
    const inputGroup = document.createElement("div");
    inputGroup.className = "input-group mt-3";
    
    const input = document.createElement("input");
    input.type = "text";
    input.className = "form-control form-control-modern";
    input.placeholder = "Type your answer...";
    
    const button = document.createElement("button");
    button.className = "btn btn-danger";
    button.innerHTML = '<i class="bi bi-send"></i>';
    
    button.addEventListener("click", () => {
      if (input.value.trim()) {
        answers[q.name] = input.value.trim();
        const targetInput = document.getElementById(q.name);
        if (targetInput) targetInput.value = input.value.trim();
        appendMessage(input.value.trim(), "user");
        inputGroup.remove();
        askNextQuestion(questions, index + 1);
      }
    });
    
    inputGroup.appendChild(input);
    inputGroup.appendChild(button);
    chatContainer.appendChild(inputGroup);
    
    // Also allow Enter key submission
    input.addEventListener("keypress", (e) => {
      if (e.key === "Enter") {
        button.click();
      }
    });
  }

  function showUploadForm() {
  appendMessage("Please upload images of the accident for analysis.");
  uploadForm.classList.remove("d-none");

  setTimeout(() => {
    const y = uploadForm.getBoundingClientRect().top + window.scrollY - 40;
    slowScrollTo(y, 1500);
  }, 100);
}



 async function handleFormSubmission(e) {
  e.preventDefault();

  console.log("📝 Submitting form...");

  if (!imageInput.files.length) {
    console.warn("⚠️ No image selected.");
    showStatus('Please select at least one image.', 'warning');
    return;
  }

  const formData = new FormData();
  formData.append("vehicle_type", answers.vehicleType);
  formData.append("vehicle_color", answers.vehicleColor);
  formData.append("user_role", answers.userRole);
  formData.append("damage_location", answers.damageLocation);
  formData.append("damage_details", answers.damageDetails || answers.witnessDescription || answers.expertAnalysis);
  formData.append("image", imageInput.files[0]);
  formData.append("user_id", localStorage.getItem("userId"));

  console.log("📦 FormData ready:", {
    vehicle_type: answers.vehicleType,
    vehicle_color: answers.vehicleColor,
    user_role: answers.userRole,
    damage_location: answers.damageLocation,
    damage_details: answers.damageDetails || answers.witnessDescription || answers.expertAnalysis,
    user_id: localStorage.getItem("userId"),
    image_file: imageInput.files[0]?.name || "No image"
  });

  setSubmissionState(true);

  try {
    updateProgress(30);
    console.log("🚀 Uploading data to /api/upload...");

    const uploadRes = await fetch("/api/upload", { method: "POST", body: formData });

    if (!uploadRes.ok) {
      console.error("❌ Upload request failed:", uploadRes.status);
      throw new Error("Upload failed");
    }

    updateProgress(60);
    const uploadData = await uploadRes.json();

    console.log("✅ Upload success response:", uploadData);

    if (!uploadData.success) {
      throw new Error(uploadData.error || "Upload failed");
    }

    showStatus("Image uploaded. Analyzing scenario...", "info");
    updateProgress(80);

    console.log("🔍 Sending request to analyze:", `/api/analyze/${uploadData.case_id}`);
    const analyzeRes = await fetch(`/api/analyze/${uploadData.case_id}`, { method: "POST" });

    updateProgress(100);

    const analyzeData = await analyzeRes.json();
    console.log("🧠 Analysis response:", analyzeData);

    const isAppWebView = /MyAppWebView/i.test(navigator.userAgent);
    console.log("📱 Is App WebView:", isAppWebView);
    console.log("🌐 User Agent:", navigator.userAgent);

    if (analyzeData.success) {
      showAnalysisSuccess(uploadData.case_id);
      
      if (!isAppWebView) {
        console.log("🔔 Showing web toast for successful analysis...");
         
        setTimeout(() => {
          const toastEl = document.getElementById('webToast');
          const toast = new bootstrap.Toast(toastEl);
          toast.show();
        }, 300);
      }
    } else {
      if (!isAppWebView) {
        console.error("❌ Analysis failed on web:", analyzeData.error);
        throw new Error(analyzeData.error || "Analysis failed");
      } else {
        console.warn("⚠️ Analysis failed silently in app:", analyzeData.error);
        // You could optionally show feedback to app users here
      }
    }

  } catch (err) {
    console.error("🚨 Caught error during submission:", err);
    showStatus(err.message || "Unexpected error", "danger");
  } finally {
    console.log("✅ Submission flow completed.");
    setSubmissionState(false);
  }
}




  function setSubmissionState(isSubmitting) {
    submitBtn.disabled = isSubmitting;
    submitBtn.innerHTML = isSubmitting 
      ? '<span class="spinner-border spinner-border-sm"></span> Processing...' 
      : '<i class="bi bi-upload"></i> Upload & Analyze';
    progressBar.classList.toggle("d-none", !isSubmitting);
  }

  function updateProgress(percent) {
    progressBarInner.style.width = `${percent}%`;
  }

  function showStatus(message, type) {
    status.innerHTML = `<div class="alert alert-${type}">${message}</div>`;
    status.classList.remove("d-none");
  }

  function showAnalysisSuccess(caseId) {
    status.innerHTML = `
      <div class="alert alert-success">
        <h4 class="alert-heading">Analysis Complete!</h4>
        <p>Our AI has processed your accident scenario.</p>
        <hr>
        <div class="d-flex flex-wrap gap-2">
          <a href="/api/result/${caseId}" class="btn btn-success">
            <i class="bi bi-eye"></i> View Detailed Results
          </a>
          <button class="btn btn-outline-success" id="newAnalysisBtn">
            <i class="bi bi-arrow-repeat"></i> Start New Analysis
          </button>
        </div>
      </div>`;
    
    // Add event listener for new analysis button
    document.getElementById("newAnalysisBtn")?.addEventListener("click", resetChat);
  }

  let lastCaseId = null;

function pollForNewCases() {
  fetch(`${BASE_URL}/api/poll_latest_case`)
    .then(res => {
      if (!res.ok) throw new Error(res.status === 204 ? "No content" : `HTTP error! status: ${res.status}`);
      return res.json();
    })
    .then(data => {
      const currentUserId = Number(localStorage.getItem("userId"));
      const isApp = /MyAppWebView/i.test(navigator.userAgent);
      
      console.log("📡 Poll received:", data);
      console.log("🧑‍💻 Current user:", currentUserId, "| UA:", navigator.userAgent);
      console.log("🧪 UA test result:", isApp);

      // Initialize lastCaseId if not set
      if (!lastCaseId) {
        lastCaseId = data.id;
        return;
      }

      const isNewCase = data.id !== lastCaseId;
      const isFromOtherUser = data.user_id && data.user_id !== currentUserId;

      // For web browsers only (not in app)
      if (!isApp) {
        if (isNewCase) {
          if (isFromOtherUser) {
            // Case from another user
            showToast(`New case uploaded by "${data.username}"`);
          } else {
            // Case from current user
            showToast("Your new case was received!");
          }
          lastCaseId = data.id;
        }
      } else {
        // In-app handling could go here
        console.log("📱 App detected - custom handling could be implemented");
      }
    })
    .catch(err => {
      if (err.message !== "No content") {
        console.warn("❌ Polling error:", err);
      }
    });
}

function showToast(message) {
  console.log("💬 Showing toast:", message);
  
  // Try Bootstrap toast first
  const toastEl = document.getElementById('webToast');
  if (toastEl) {
    toastEl.querySelector('.toast-body').textContent = `✅ ${message}`;
    const toast = new bootstrap.Toast(toastEl);
    toast.show();
    return;
  }
  
  // Fallback to alert if toast not available
  console.warn("⚠️ Toast element not found, falling back to alert");
  alert(message);
}

// Start polling
const POLL_INTERVAL = 5000; // 5 seconds
setInterval(pollForNewCases, POLL_INTERVAL);





   window.addEventListener("scroll", function () {
    const navbar = document.querySelector('.navbar');
    if (window.scrollY > 1000) {
      navbar.style.backgroundColor = '#060913';
    } else {
      navbar.style.backgroundColor = 'transparent';
    }
  }, false);

  function resetChat() {
    // Clear chat container
    chatContainer.innerHTML = '';
    chatContainer.classList.add("d-none");
    
    // Reset form
    uploadForm.classList.add("d-none");
    uploadForm.reset();
    status.classList.add("d-none");
    
    // Reset answers
    Object.keys(answers).forEach(key => answers[key] = "");
    
  
    [startAnalysisBtn, beginChatBtn].forEach(btn => {
  if (btn) btn.classList.remove("d-none");
});
  }
});