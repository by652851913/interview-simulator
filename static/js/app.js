/**
 * AI 面试模拟系统 - 前端交互逻辑
 */
const chatArea = document.getElementById('chat-area');
const userInput = document.getElementById('user-input');
const sendBtn = document.getElementById('send-btn');
const resetBtn = document.getElementById('reset-btn');
const modeSelect = document.getElementById('mode-select');
const typingIndicator = document.getElementById('typing-indicator');

// 添加消息到聊天区
function addMessage(text, role) {
    const div = document.createElement('div');
    div.className = `message ${role}`;
    div.innerHTML = `<div class="label">${role === 'interviewer' ? '面试官' : '你'}</div>${escapeHtml(text)}`;
    chatArea.appendChild(div);
    chatArea.scrollTop = chatArea.scrollHeight;
}

// 移除欢迎提示
function removeWelcomeTip() {
    const tip = chatArea.querySelector('.welcome-tip');
    if (tip) tip.remove();
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// 发送消息
async function sendMessage() {
    const message = userInput.value.trim();
    if (!message) return;

    removeWelcomeTip();
    addMessage(message, 'user');
    userInput.value = '';
    userInput.disabled = true;
    sendBtn.disabled = true;
    typingIndicator.classList.add('show');

    try {
        const res = await fetch('/api/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                message: message,
                mode: modeSelect.value
            })
        });

        const data = await res.json();
        typingIndicator.classList.remove('show');

        if (data.error) {
            addMessage('❌ ' + data.error, 'interviewer');
        } else {
            addMessage(data.reply, 'interviewer');
        }
    } catch (err) {
        typingIndicator.classList.remove('show');
        addMessage('❌ 网络错误，请检查后端服务是否启动', 'interviewer');
    }

    userInput.disabled = false;
    sendBtn.disabled = false;
    userInput.focus();
}

// 重置对话
async function resetChat() {
    try {
        await fetch('/api/reset', { method: 'POST' });
        chatArea.innerHTML = '<div class="welcome-tip">选择一个面试模式，然后发送消息开始面试<br>试试说："你好，我准备好了。"</div>';
    } catch (err) {
        console.error('重置失败', err);
    }
}

// 事件绑定
sendBtn.addEventListener('click', sendMessage);
userInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') sendMessage();
});
resetBtn.addEventListener('click', resetChat);
