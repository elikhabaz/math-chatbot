(() => {
  const state = {
    conversationId: null,
    mode: "learn",
    topic: null,
    sending: false,
  };

  const els = {
    chatWindow: document.getElementById("chatWindow"),
    form: document.getElementById("chatForm"),
    input: document.getElementById("messageInput"),
    sendBtn: document.getElementById("sendBtn"),
    topicList: document.getElementById("topicList"),
    historyList: document.getElementById("historyList"),
    subtitle: document.getElementById("screenSubtitle"),
    newChatBtn: document.getElementById("newChatBtn"),
    clearBtn: document.getElementById("clearBtn"),
    startQuizBtn: document.getElementById("startQuizBtn"),
    menuBtn: document.getElementById("menuBtn"),
    sidebar: document.getElementById("sidebar"),
    backdrop: document.getElementById("sidebarBackdrop"),
  };

  const modeLabels = { learn: "آموزش", practice: "تمرین", quiz: "آزمون" };

  function escapeHtml(text) {
    return text
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;");
  }

  function renderText(text) {
    return escapeHtml(text)
      .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
      .replace(/\n/g, "<br>");
  }

  function typeset(node) {
    if (window.renderMathInElement) {
      window.renderMathInElement(node, {
        delimiters: [
          { left: "$$", right: "$$", display: true },
          { left: "$", right: "$", display: false },
        ],
        throwOnError: false,
      });
    }
  }

  function updateSubtitle() {
    const topicName = document.querySelector(".topic-chip.active")?.dataset.title || "موضوع آزاد";
    els.subtitle.textContent = `حالت ${modeLabels[state.mode]} • ${topicName}`;
    els.startQuizBtn.style.display = state.mode === "quiz" ? "inline-flex" : "none";
  }

  function appendBubble(role, content, id) {
    const row = document.createElement("div");
    row.className = `bubble-row ${role}`;
    const bubble = document.createElement("div");
    bubble.className = `bubble ${role}`;
    if (id) bubble.dataset.id = String(id);
    bubble.innerHTML = `<div class="meta">${role === "user" ? "تو" : "معلم ریاضی"}</div><div class="content">${renderText(content)}</div>`;
    row.appendChild(bubble);
    els.chatWindow.appendChild(row);
    typeset(bubble);
    els.chatWindow.scrollTop = els.chatWindow.scrollHeight;
    return row;
  }

  function showTyping() {
    const row = document.createElement("div");
    row.className = "bubble-row assistant";
    row.id = "typingRow";
    row.innerHTML = '<div class="bubble assistant"><div class="typing"><span></span><span></span><span></span></div></div>';
    els.chatWindow.appendChild(row);
    els.chatWindow.scrollTop = els.chatWindow.scrollHeight;
  }

  function hideTyping() {
    document.getElementById("typingRow")?.remove();
  }

  async function api(url, options = {}) {
    const response = await fetch(url, {
      headers: { "Content-Type": "application/json", ...(options.headers || {}) },
      ...options,
    });
    if (!response.ok) {
      let detail = "درخواست انجام نشد.";
      try {
        const data = await response.json();
        detail = data.detail || detail;
      } catch (_err) {
        /* ignore */
      }
      throw new Error(detail);
    }
    if (response.status === 204) return null;
    return response.json();
  }

  async function loadLessons() {
    const data = await api("/api/lessons");
    els.topicList.innerHTML = "";
    data.lessons.forEach((lesson) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "topic-chip";
      btn.dataset.topic = lesson.id;
      btn.dataset.title = lesson.title;
      btn.innerHTML = `<span>${lesson.icon}</span><span>${lesson.title}</span>`;
      btn.addEventListener("click", () => selectTopic(lesson.id, lesson.title, true));
      els.topicList.appendChild(btn);
    });
  }

  async function loadHistory(selectId = state.conversationId) {
    const data = await api("/api/chat/history");
    els.historyList.innerHTML = "";
    if (!data.conversations.length) {
      els.historyList.innerHTML = '<p class="muted">هنوز گفتگویی نیست.</p>';
      return;
    }
    data.conversations.forEach((item) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = `history-item${item.id === selectId ? " active" : ""}`;
      btn.innerHTML = `${escapeHtml(item.title)}<small>${modeLabels[item.mode] || item.mode}</small>`;
      btn.addEventListener("click", () => openConversation(item.id));
      els.historyList.appendChild(btn);
    });
  }

  async function openConversation(id) {
    const data = await api(`/api/chat/history?conversation_id=${id}`);
    state.conversationId = id;
    els.chatWindow.innerHTML = "";
    data.messages.forEach((msg) => appendBubble(msg.role, msg.content, msg.id));
    await loadHistory(id);
    closeSidebar();
  }

  function selectTopic(topicId, title, notify) {
    state.topic = topicId;
    document.querySelectorAll(".topic-chip").forEach((el) => {
      el.classList.toggle("active", el.dataset.topic === topicId);
    });
    updateSubtitle();
    if (notify) {
      const prompts = {
        learn: `لطفاً موضوع ${title} را از پایه برایم توضیح بده.`,
        practice: `برای موضوع ${title} یک تمرین ساده بده.`,
        quiz: `می‌خواهم در موضوع ${title} آزمون بدهم.`,
      };
      sendMessage(prompts[state.mode]);
    }
  }

  async function sendMessage(text) {
    const message = (text || els.input.value).trim();
    if (!message || state.sending) return;
    state.sending = true;
    els.sendBtn.disabled = true;
    if (!text) {
      appendBubble("user", message);
      els.input.value = "";
      autoSize();
    } else {
      appendBubble("user", message);
    }
    showTyping();
    try {
      const data = await api("/api/chat", {
        method: "POST",
        body: JSON.stringify({
          message,
          conversation_id: state.conversationId,
          mode: state.mode,
          topic: state.topic,
        }),
      });
      hideTyping();
      state.conversationId = data.conversation_id;
      appendBubble("assistant", data.reply);
      await loadHistory(state.conversationId);
    } catch (error) {
      hideTyping();
      appendBubble("assistant", error.message || "الان پاسخ آماده نشد. دوباره تلاش کن.");
    } finally {
      state.sending = false;
      els.sendBtn.disabled = false;
      els.input.focus();
    }
  }

  async function newChat() {
    state.conversationId = null;
    els.chatWindow.innerHTML = "";
    appendBubble(
      "assistant",
      "سلام! 👋\nبه دستیار یادگیری ریاضی خوش اومدی.\nمن اینجا هستم تا ریاضی رو از پایه و به زبان ساده بهت آموزش بدم.\nدوست داری از چه موضوعی شروع کنیم؟"
    );
    document.querySelectorAll(".history-item").forEach((el) => el.classList.remove("active"));
    closeSidebar();
  }

  async function clearChat() {
    await api(`/api/chat/history${state.conversationId ? `?conversation_id=${state.conversationId}` : ""}`, {
      method: "DELETE",
    });
    await newChat();
    await loadHistory();
  }

  function renderQuiz(quiz) {
    const card = document.createElement("div");
    card.className = "quiz-card";
    card.innerHTML = `<h3>آزمون ${escapeHtml(quiz.topic_title)}</h3><p class="muted">جواب‌ها را بنویس و ارسال کن. اگر لازم شد از راهنمایی سؤال کمک بگیر.</p>`;
    quiz.questions.forEach((q) => {
      const wrap = document.createElement("div");
      wrap.className = "quiz-item";
      wrap.innerHTML = `<div>${renderText(q.prompt)}</div><small class="muted">راهنمایی: ${escapeHtml(q.hint)}</small>`;
      const input = document.createElement("input");
      input.dataset.qid = String(q.id);
      input.placeholder = "جواب";
      wrap.appendChild(input);
      card.appendChild(wrap);
    });
    const submit = document.createElement("button");
    submit.type = "button";
    submit.className = "btn btn-primary";
    submit.textContent = "ارسال آزمون";
    submit.addEventListener("click", () => submitQuiz(quiz.quiz_id, card));
    card.appendChild(submit);
    const row = document.createElement("div");
    row.className = "bubble-row assistant";
    row.appendChild(card);
    els.chatWindow.appendChild(row);
    typeset(card);
    els.chatWindow.scrollTop = els.chatWindow.scrollHeight;
  }

  async function startQuiz() {
    if (!state.topic) {
      appendBubble("assistant", "اول از منوی کناری یک موضوع انتخاب کن تا آزمونی متناسب برایت بسازم.");
      return;
    }
    showTyping();
    try {
      const quiz = await api("/api/quiz/generate", {
        method: "POST",
        body: JSON.stringify({ topic: state.topic, count: 5 }),
      });
      hideTyping();
      renderQuiz(quiz);
    } catch (error) {
      hideTyping();
      appendBubble("assistant", error.message);
    }
  }

  async function submitQuiz(quizId, card) {
    const answers = {};
    card.querySelectorAll("input[data-qid]").forEach((input) => {
      answers[Number(input.dataset.qid)] = input.value;
    });
    try {
      const result = await api("/api/quiz/submit", {
        method: "POST",
        body: JSON.stringify({ quiz_id: quizId, answers }),
      });
      const box = document.createElement("div");
      box.className = "quiz-card";
      box.innerHTML = `<h3>نتیجه: ${result.score} از ${result.total} (${result.percent}٪)</h3><p>${escapeHtml(result.feedback)}</p>`;
      result.results.forEach((item) => {
        const line = document.createElement("p");
        line.className = item.is_correct ? "result-ok" : "result-bad";
        line.innerHTML = `${item.is_correct ? "درست" : "نادرست"} — ${renderText(item.prompt)}<br>جواب تو: ${escapeHtml(item.user_answer)} | جواب درست: ${escapeHtml(item.correct_answer)}<br>${renderText(item.explanation)}`;
        box.appendChild(line);
      });
      els.chatWindow.appendChild(box);
      typeset(box);
      els.chatWindow.scrollTop = els.chatWindow.scrollHeight;
    } catch (error) {
      appendBubble("assistant", error.message);
    }
  }

  function autoSize() {
    els.input.style.height = "auto";
    els.input.style.height = `${Math.min(els.input.scrollHeight, 140)}px`;
  }

  function closeSidebar() {
    els.sidebar.classList.remove("open");
    els.backdrop.classList.remove("show");
  }

  document.querySelectorAll(".mode-chip").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.mode = btn.dataset.mode;
      document.querySelectorAll(".mode-chip").forEach((el) => el.classList.toggle("active", el === btn));
      updateSubtitle();
    });
  });

  els.form.addEventListener("submit", (event) => {
    event.preventDefault();
    sendMessage();
  });
  els.input.addEventListener("input", autoSize);
  els.input.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      sendMessage();
    }
  });
  els.newChatBtn.addEventListener("click", newChat);
  els.clearBtn.addEventListener("click", clearChat);
  els.startQuizBtn.addEventListener("click", startQuiz);
  els.menuBtn.addEventListener("click", () => {
    els.sidebar.classList.add("open");
    els.backdrop.classList.add("show");
  });
  els.backdrop.addEventListener("click", closeSidebar);

  async function init() {
    updateSubtitle();
    async function refreshModelStatus() {
      try {
        const status = await api("/api/ai/status");
        const label = status.provider === "ollama"
          ? (status.ready ? `مدل محلی آماده است • ${status.model}` : `مدل محلی آماده نیست • ${status.model}`)
          : status.provider === "openai" ? `مدل آنلاین تنظیم شده • ${status.model}` : "حالت آموزشی داخلی • بدون اتصال به مدل";
        document.getElementById("modelStatus").textContent = label;
      } catch (_) {
        document.getElementById("modelStatus").textContent = "بررسی وضعیت مدل ممکن نشد";
      }
    }
    refreshModelStatus();
    window.setInterval(refreshModelStatus, 30000);
    await loadLessons();
    await loadHistory();
    await newChat();
  }

  init().catch(() => {
    appendBubble("assistant", "بارگذاری برنامه با مشکل روبه‌رو شد. صفحه را تازه کن.");
  });
})();
