let conversationHistory = [];

function addMessage(role, content, recommendations = null) {
    const chatMessages = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}`;
    
    let contentHtml = `<div class="message-content">${content}`;
    
    if (recommendations && recommendations.length > 0) {
        contentHtml += '<div class="recommendations"><div class="recommendations-header">Recommended Assessments:</div>';
        
        recommendations.forEach(rec => {
            contentHtml += `
                <div class="recommendation-item">
                    <a href="${rec.url}" target="_blank">${rec.name}</a>
                    <span class="test-type">${rec.test_type}</span>
                    ${rec.description ? `<span class="recommendation-desc">${rec.description.substring(0, 150)}${rec.description.length > 150 ? '...' : ''}</span>` : ''}
                </div>
            `;
        });
        
        contentHtml += '</div>';
    }
    
    contentHtml += '</div>';
    messageDiv.innerHTML = contentHtml;
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function showLoading() {
    document.getElementById('loadingIndicator').style.display = 'flex';
    document.getElementById('sendBtn').disabled = true;
}

function hideLoading() {
    document.getElementById('loadingIndicator').style.display = 'none';
    document.getElementById('sendBtn').disabled = false;
}

async function sendMessage(userMessage) {
    if (!userMessage || userMessage.trim() === '') return;
    
    const errorMessages = document.querySelectorAll('.error');
    errorMessages.forEach(el => el.remove());
    
    addMessage('user', userMessage);
    conversationHistory.push({ role: 'user', content: userMessage });
    document.getElementById('userInput').value = '';
    showLoading();
    
    try {
        const response = await fetch('/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                messages: conversationHistory
            })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || `API error: ${response.status}`);
        }
        
        conversationHistory.push({ 
            role: 'assistant', 
            content: data.reply 
        });
        
        addMessage('assistant', data.reply, data.recommendations);
        
        if (data.end_of_conversation) {
            addMessage('system', 'Conversation complete. You can ask a new question or start over.');
        }
        
    } catch (error) {
        console.error('Error:', error);
        const errorDiv = document.createElement('div');
        errorDiv.className = 'error';
        errorDiv.textContent = `Error: ${error.message}`;
        document.getElementById('chatMessages').appendChild(errorDiv);
    } finally {
        hideLoading();
    }
}

function resetConversation() {
    conversationHistory = [];
    const chatMessages = document.getElementById('chatMessages');
    chatMessages.innerHTML = `
        <div class="message system">
            <div class="message-content">
                Welcome! Tell me what role or skills you're hiring for.
            </div>
        </div>
    `;
    document.getElementById('userInput').value = '';
}

document.addEventListener('DOMContentLoaded', function() {
    document.getElementById('sendBtn').addEventListener('click', function() {
        const input = document.getElementById('userInput');
        sendMessage(input.value);
    });
    
    document.getElementById('userInput').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            sendMessage(this.value);
        }
    });
    
    document.getElementById('resetBtn').addEventListener('click', resetConversation);
    
    document.querySelectorAll('.example-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            sendMessage(this.getAttribute('data-query'));
        });
    });
    
    console.log('SHL Assessment Recommender UI loaded successfully.');
});