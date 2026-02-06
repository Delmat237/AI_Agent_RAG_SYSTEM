const messagesEl = document.getElementById('messages');
const inputEl = document.getElementById('input');
const sendBtn = document.getElementById('send');

function appendMessage(text, cls = ''){
  const m = document.createElement('div');
  m.className = 'message ' + cls;
  m.textContent = text;
  messagesEl.appendChild(m);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

async function sendMessage(){
  const text = inputEl.value.trim();
  if(!text) return;
  appendMessage('You: ' + text, 'out');
  inputEl.value = '';

  try{
    const resp = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: text })
    });
    const j = await resp.json();
    appendMessage('Bot: ' + (j.reply || '[no reply]'), 'in');
  } catch(err){
    appendMessage('Error: ' + err.message, 'err');
  }
}

sendBtn.addEventListener('click', sendMessage);
inputEl.addEventListener('keydown', (e)=>{ if(e.key === 'Enter'){ sendMessage(); } });

// initial welcome
appendMessage('Bot: Bonjour — écrivez un message pour commencer.', 'in');
