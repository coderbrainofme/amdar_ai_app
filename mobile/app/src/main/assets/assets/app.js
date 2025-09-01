const chat = document.getElementById('chat');
const form = document.getElementById('form');
const input = document.getElementById('input');

function addMsg(role, text, sources = [], followups = []) {
  const wrap = document.createElement('div');
  const bubble = document.createElement('div');
  bubble.className = `msg ${role}`;
  bubble.textContent = text;
  wrap.appendChild(bubble);

  if (role === 'bot' && sources && sources.length) {
    const src = document.createElement('div');
    src.className = 'sources';
    const ul = document.createElement('ul');
    for (const s of sources) {
      const li = document.createElement('li');
      li.textContent = s.title;
      ul.appendChild(li);
    }
    src.innerHTML = '<strong>Sources:</strong>';
    src.appendChild(ul);
    wrap.appendChild(src);
  }

  chat.appendChild(wrap);
  chat.scrollTop = chat.scrollHeight;
}

async function sendViaServer(text) {
  const res = await fetch('/api/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message: text, history: [] })
  });
  if (!res.ok) throw new Error('Failed');
  return await res.json();
}

async function sendOffline(text) {
  // Bridge to Kotlin
  const payload = { message: text, history: [] };
  const raw = window.NativeChat.send(JSON.stringify(payload));
  return JSON.parse(raw);
}

async function sendMessage(text) {
  addMsg('user', text);
  input.value = '';
  try {
    const data = window.NativeChat ? await sendOffline(text) : await sendViaServer(text);
    addMsg('bot', data.reply, data.sources, data.followups);
  } catch (e) {
    addMsg('bot', 'Sorry, I could not process your request.');
  }
}

form.addEventListener('submit', (e) => {
  e.preventDefault();
  const text = input.value.trim();
  if (!text) return;
  sendMessage(text);
});

// Warm greeting
addMsg('bot', 'Namaskar! Ask me about any government scheme, eligibility, documents, or how to apply.');

