import os
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import ollama
import asyncio

app = FastAPI()

# Get Ollama host from environment variable
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
client = ollama.Client(host=OLLAMA_HOST)

async def check_model_ready():
    print(f"Connecting to Ollama at {OLLAMA_HOST}...", flush=True)
    try:
        # Check if llama3 is already pulled
        # We run this in a thread to avoid blocking the event loop
        models = await asyncio.to_thread(client.list)
        if not any(m['name'].startswith('llama3') for m in models.get('models', [])):
            print("Model 'llama3' not found. Pulling it now... (this may take several minutes)", flush=True)
            await asyncio.to_thread(client.pull, 'llama3')
            print("Model 'llama3' pulled successfully!", flush=True)
        else:
            print("Model 'llama3' is already available.", flush=True)
    except Exception as e:
        print(f"Warning: Could not check/pull model on startup: {e}", flush=True)

@app.on_event("startup")
async def startup_event():
    # Run model check in background
    asyncio.create_task(check_model_ready())

@app.get("/", response_class=HTMLResponse)
async def read_item():
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>GenAI Explorer</title>
        <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600&display=swap" rel="stylesheet">
        <style>
            :root {
                --primary: #6366f1;
                --bg: #0f172a;
                --card-bg: rgba(30, 41, 59, 0.7);
                --text: #f8fafc;
            }
            body {
                font-family: 'Outfit', sans-serif;
                background: radial-gradient(circle at top left, #1e1b4b, #0f172a);
                color: var(--text);
                margin: 0;
                display: flex;
                justify-content: center;
                align-items: center;
                min-height: 100vh;
                overflow: hidden;
            }
            .container {
                background: var(--card-bg);
                backdrop-filter: blur(12px);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 24px;
                padding: 40px;
                width: 100%;
                max-width: 600px;
                box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
                animation: fadeIn 0.8s ease-out;
            }
            @keyframes fadeIn {
                from { opacity: 0; transform: translateY(20px); }
                to { opacity: 1; transform: translateY(0); }
            }
            h1 {
                font-weight: 600;
                font-size: 2.5rem;
                margin-bottom: 8px;
                background: linear-gradient(to right, #818cf8, #c084fc);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
            }
            p {
                color: #94a3b8;
                margin-bottom: 32px;
            }
            .chat-box {
                background: rgba(15, 23, 42, 0.5);
                border-radius: 16px;
                padding: 20px;
                height: 300px;
                overflow-y: auto;
                margin-bottom: 24px;
                border: 1px solid rgba(255, 255, 255, 0.05);
            }
            .input-group {
                display: flex;
                gap: 12px;
            }
            input {
                flex: 1;
                background: rgba(255, 255, 255, 0.05);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 12px;
                padding: 12px 20px;
                color: white;
                font-family: inherit;
                transition: all 0.3s;
            }
            input:focus {
                outline: none;
                border-color: var(--primary);
                box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.2);
            }
            button {
                background: var(--primary);
                color: white;
                border: none;
                border-radius: 12px;
                padding: 12px 24px;
                font-weight: 600;
                cursor: pointer;
                transition: all 0.3s;
            }
            button:hover {
                transform: translateY(-2px);
                box-shadow: 0 4px 12px rgba(99, 102, 241, 0.4);
            }
            .message {
                margin-bottom: 16px;
                line-height: 1.5;
            }
            .user-msg { color: #818cf8; font-weight: 600; }
            .ai-msg { color: #e2e8f0; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>GenAI Course</h1>
            <p>Interactive Ollama Interface</p>
            <div class="chat-box" id="chat">
                <div class="message ai-msg">Welcome! I'm connected to the Ollama service. Ask me anything. (Make sure you've pulled a model like 'llama3' first!)</div>
            </div>
            <form id="chat-form" class="input-group">
                <input type="text" id="prompt" placeholder="Type your message..." required>
                <button type="submit">Send</button>
            </form>
        </div>

        <script>
            const form = document.getElementById('chat-form');
            const chat = document.getElementById('chat');
            const input = document.getElementById('prompt');

            form.onsubmit = async (e) => {
                e.preventDefault();
                const prompt = input.value;
                if (!prompt) return;

                // Add user message
                const userDiv = document.createElement('div');
                userDiv.className = 'message user-msg';
                userDiv.textContent = 'You: ' + prompt;
                chat.appendChild(userDiv);
                
                input.value = '';
                chat.scrollTop = chat.scrollHeight;

                try {
                    const response = await fetch('/ask', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/x-www-form-urlencoded'},
                        body: 'prompt=' + encodeURIComponent(prompt)
                    });
                    const data = await response.json();
                    
                    const aiDiv = document.createElement('div');
                    aiDiv.className = 'message ai-msg';
                    aiDiv.textContent = 'Ollama: ' + data.response;
                    chat.appendChild(aiDiv);
                } catch (err) {
                    const errorDiv = document.createElement('div');
                    errorDiv.className = 'message ai-msg';
                    errorDiv.style.color = '#ef4444';
                    errorDiv.textContent = 'Error: ' + err.message;
                    chat.appendChild(errorDiv);
                }
                chat.scrollTop = chat.scrollHeight;
            };
        </script>
    </body>
    </html>
    """

@app.post("/ask")
async def ask_ollama(prompt: str = Form(...)):
    try:
        # We use a default model like llama3. 
        # Note: In a real scenario, we'd need to ensure the model is pulled.
        response = client.generate(model='llama2:latest', prompt=prompt)
        return {"response": response['response']}
    except Exception as e:
        return {"response": f"Failed to connect to Ollama or model not found. Error: {str(e)}"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
