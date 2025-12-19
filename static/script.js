document.getElementById("sendBtn").addEventListener("click", sendMessage);

async function sendMessage() {
    const inputBox = document.getElementById("input");
    const text = inputBox.value;
    if (!text) return;

    const chatDiv = document.getElementById("chat");
    chatDiv.innerHTML += `<div class="user"><b>You:</b> ${text}</div>`;
    inputBox.value = "";

    try {
        const res = await fetch("/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text })
        });

        const data = await res.json();
        chatDiv.innerHTML += `<div class="bot"><b>Z-Bot:</b> ${data.text}</div>`;
        chatDiv.scrollTop = chatDiv.scrollHeight;
    } catch (err) {
        console.error("Error:", err);
        chatDiv.innerHTML += `<div class="bot"><b>Z-Bot:</b> Sorry, something went wrong.</div>`;
    }
}

const micBtn = document.getElementById("micBtn");

let mediaRecorder;
let isRecording = false;
let chunks = [];

micBtn.addEventListener("mousedown", async () => {
    if (isRecording || !navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        return;
    }

    try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        mediaRecorder = new MediaRecorder(stream);
        chunks = [];

        mediaRecorder.ondataavailable = e => chunks.push(e.data);
        mediaRecorder.onstop = async () => {
            const blob = new Blob(chunks, { type: 'audio/wav' });
            const formData = new FormData();
            formData.append('audio', blob, 'voice.wav');

            // Send to /transcribe
            const res = await fetch("/transcribe", { method: "POST", body: formData });
            const data = await res.json();
            const userText = data.text;

            const chatDiv = document.getElementById("chat");

            if (!userText.trim()) {
                chatDiv.innerHTML += `<div class="bot"><b>Z-Bot:</b> I'm sorry, could you repeat that?</div>`;
                chatDiv.scrollTop = chatDiv.scrollHeight;
                // Play sorry audio
                const audioRes = await fetch("/tts?text=I'm sorry, could you repeat that?");
                const audioBlob = await audioRes.blob();
                const audioUrl = URL.createObjectURL(audioBlob);
                const audio = new Audio(audioUrl);
                audio.play();
                return;
            }

            // Show user text in chat
            chatDiv.innerHTML += `<div class="user"><b>You:</b> ${userText}</div>`;
            chatDiv.innerHTML += `<div class="bot"><b>Z-Bot:</b> Thinking...</div>`;
            chatDiv.scrollTop = chatDiv.scrollHeight;

            // Send text to /chat
            const chatRes = await fetch("/chat", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ text: userText })
            });

            const chatData = await chatRes.json();

            // Remove thinking message
            const lastBot2 = chatDiv.lastElementChild;
            if (lastBot2 && lastBot2.textContent.includes("Thinking")) {
                chatDiv.removeChild(lastBot2);
            }

            chatDiv.innerHTML += `<div class="bot"><b>Z-Bot:</b> ${chatData.text}</div>`;
            chatDiv.scrollTop = chatDiv.scrollHeight;

            // Play bot audio
            const audioBytes = new Uint8Array(chatData.audio.match(/.{1,2}/g).map(h => parseInt(h, 16)));
            const audioBlob = new Blob([audioBytes], { type: "audio/mp3" });
            const audioUrl = URL.createObjectURL(audioBlob);
            const audio = new Audio(audioUrl);
            audio.play();
        };

        mediaRecorder.start();
        isRecording = true;
        micBtn.textContent = "🎤 Recording...";
        document.getElementById("status").textContent = "🔴 Recording... Release when done";
    } catch (err) {
        console.error("Recording error:", err);
        const chatDiv = document.getElementById("chat");
        chatDiv.innerHTML += `<div class="bot"><b>Z-Bot:</b> Recording failed. Please allow microphone permissions and try again.</div>`;
        chatDiv.scrollTop = chatDiv.scrollHeight;
    }
});

micBtn.addEventListener("mouseup", () => {
    if (isRecording) {
        mediaRecorder.stop();
        isRecording = false;
        micBtn.textContent = "🎤 Speak";
        document.getElementById("status").textContent = "";
    }
});

micBtn.addEventListener("mouseleave", () => {
    if (isRecording) {
        mediaRecorder.stop();
        isRecording = false;
        micBtn.textContent = "🎤 Speak";
        document.getElementById("status").textContent = "";
    }
});
