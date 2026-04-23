(() => {
  const csrfToken = () => document.querySelector('meta[name="csrf-token"]')?.getAttribute('content') || '';

  async function api(method, path, body) {
    const opts = {
      method,
      headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrfToken() },
      credentials: 'same-origin',
    };
    if (body !== undefined) opts.body = JSON.stringify(body);
    const res = await fetch(path, opts);
    const json = await res.json();
    if (!res.ok) throw { status: res.status, ...json.error };
    return json.data;
  }

  // --- State ---
  let activeSessionId = null;
  let sending = false;

  // --- DOM refs ---
  const sessionList    = document.getElementById('session-list');
  const sessionsLoading = document.getElementById('sessions-loading');
  const sessionsError  = document.getElementById('sessions-error');
  const sessionsEmpty  = document.getElementById('sessions-empty');

  const chatWelcome    = document.getElementById('chat-welcome');
  const chatWindow     = document.getElementById('chat-window');
  const messagesArea   = document.getElementById('messages-area');
  const messageList    = document.getElementById('message-list');
  const messagesLoading = document.getElementById('messages-loading');
  const messagesError  = document.getElementById('messages-error');
  const messagesEmpty  = document.getElementById('messages-empty');

  const messageForm    = document.getElementById('message-form');
  const messageInput   = document.getElementById('message-input');
  const btnSend        = document.getElementById('btn-send');
  const sendError      = document.getElementById('send-error');

  // --- Session list rendering ---
  function renderSessionItem(session) {
    const btn = document.createElement('button');
    btn.dataset.sessionId = session.id;
    btn.className = [
      'session-item w-full text-left px-3 py-2 rounded-lg text-sm truncate transition-colors',
      'hover:bg-slate-700 text-slate-300 hover:text-white',
    ].join(' ');
    btn.textContent = session.title || 'New Chat';
    btn.addEventListener('click', () => selectSession(session.id));
    return btn;
  }

  function setActiveSessionUI(sessionId) {
    document.querySelectorAll('.session-item').forEach(el => {
      const isActive = el.dataset.sessionId === sessionId;
      el.classList.toggle('bg-slate-700', isActive);
      el.classList.toggle('text-white', isActive);
      el.classList.toggle('text-slate-300', !isActive);
    });
  }

  async function loadSessions(autoSelectFirst = false) {
    sessionsLoading.classList.remove('hidden');
    sessionsError.classList.add('hidden');
    sessionsEmpty.classList.add('hidden');

    try {
      const { sessions } = await api('GET', '/api/sessions');

      // Remove previous session items (keep loading/error/empty nodes)
      document.querySelectorAll('.session-item').forEach(el => el.remove());
      sessionsLoading.classList.add('hidden');

      if (sessions.length === 0) {
        sessionsEmpty.classList.remove('hidden');
        showWelcome();
        return;
      }

      sessions.forEach(s => sessionList.appendChild(renderSessionItem(s)));

      if (autoSelectFirst) {
        await selectSession(sessions[0].id);
      } else if (activeSessionId) {
        setActiveSessionUI(activeSessionId);
      }
    } catch {
      sessionsLoading.classList.add('hidden');
      sessionsError.classList.remove('hidden');
    }
  }

  // --- Message rendering ---
  function renderMessage(msg) {
    const isUser = msg.role === 'user';
    const wrapper = document.createElement('div');
    wrapper.className = `flex ${isUser ? 'justify-end' : 'justify-start'}`;

    const bubble = document.createElement('div');
    bubble.className = [
      'max-w-[70%] px-4 py-2.5 rounded-2xl text-sm whitespace-pre-wrap break-words',
      isUser
        ? 'bg-blue-600 text-white rounded-br-sm'
        : 'bg-slate-700 text-slate-100 rounded-bl-sm',
    ].join(' ');
    bubble.textContent = msg.content;

    wrapper.appendChild(bubble);
    return wrapper;
  }

  function scrollToBottom() {
    messagesArea.scrollTop = messagesArea.scrollHeight;
  }

  // --- Select session ---
  async function selectSession(sessionId) {
    activeSessionId = sessionId;
    setActiveSessionUI(sessionId);
    chatWelcome.classList.add('hidden');
    chatWindow.classList.remove('hidden');

    messageList.innerHTML = '';
    messagesLoading.classList.remove('hidden');
    messagesError.classList.add('hidden');
    messagesEmpty.classList.add('hidden');

    try {
      const { messages } = await api('GET', `/api/sessions/${sessionId}/messages`);
      messagesLoading.classList.add('hidden');

      if (messages.length === 0) {
        messagesEmpty.classList.remove('hidden');
      } else {
        messages.forEach(m => messageList.appendChild(renderMessage(m)));
        scrollToBottom();
      }
    } catch {
      messagesLoading.classList.add('hidden');
      messagesError.classList.remove('hidden');
    }

    messageInput.focus();
  }

  function showWelcome() {
    activeSessionId = null;
    chatWindow.classList.add('hidden');
    chatWelcome.classList.remove('hidden');
  }

  // --- New session ---
  async function createNewSession() {
    try {
      const { session } = await api('POST', '/api/sessions', { title: 'New Chat' });
      await loadSessions();
      await selectSession(session.id);
    } catch {
      // silently ignore — UI stays as-is
    }
  }

  // --- Send message ---
  async function sendMessage(content) {
    if (sending) return;
    sending = true;
    btnSend.disabled = true;
    sendError.classList.add('hidden');

    // Optimistically render user bubble
    messagesEmpty.classList.add('hidden');
    const tempUser = renderMessage({ role: 'user', content });
    messageList.appendChild(tempUser);
    scrollToBottom();
    messageInput.value = '';

    // Placeholder for assistant
    const tempAssistant = renderMessage({ role: 'assistant', content: '…' });
    messageList.appendChild(tempAssistant);
    scrollToBottom();

    try {
      const { messages } = await api('POST', `/api/sessions/${activeSessionId}/messages`, { content });

      // Replace temp bubbles with real ones
      tempUser.remove();
      tempAssistant.remove();
      messages.forEach(m => messageList.appendChild(renderMessage(m)));
      scrollToBottom();

      // Update sidebar title if it changed
      const sessionBtn = document.querySelector(`[data-session-id="${activeSessionId}"]`);
      if (sessionBtn && messages[0]) {
        const title = content.length <= 50 ? content : content.slice(0, 50);
        if (sessionBtn.textContent === 'New Chat') sessionBtn.textContent = title;
      }
    } catch (err) {
      tempAssistant.remove();
      if (err?.status === 401) {
        sendError.textContent = 'Your session expired. Please log in again.';
      } else {
        sendError.textContent = 'Unable to send message';
      }
      sendError.classList.remove('hidden');
    } finally {
      sending = false;
      btnSend.disabled = false;
      messageInput.focus();
    }
  }

  // --- Event listeners ---
  document.getElementById('btn-new-session').addEventListener('click', createNewSession);
  document.getElementById('btn-start-first')?.addEventListener('click', createNewSession);

  messageForm.addEventListener('submit', async e => {
    e.preventDefault();
    const content = messageInput.value.trim();
    if (!content || !activeSessionId) return;

    if (!activeSessionId) {
      // Auto-create session if none selected
      try {
        const { session } = await api('POST', '/api/sessions', { title: 'New Chat' });
        await loadSessions();
        activeSessionId = session.id;
        setActiveSessionUI(session.id);
        chatWelcome.classList.add('hidden');
        chatWindow.classList.remove('hidden');
      } catch {
        return;
      }
    }

    await sendMessage(content);
  });

  // --- Boot ---
  loadSessions(true);
})();
