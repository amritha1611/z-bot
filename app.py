from flask import Flask, render_template, request, jsonify, send_file
from openai import OpenAI
from gtts import gTTS
import io
import tempfile
import os
import json
import random
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from difflib import get_close_matches

app = Flask(__name__)

# OpenAI setup
with open("keys/.openai_api_key.txt") as f:
    OPENAI_API_KEY = f.read().strip()
client = OpenAI(api_key=OPENAI_API_KEY)

# Chroma DB setup
db = None
try:
    embedding_model = HuggingFaceEmbeddings(model_name="sentence-transformers/all-mpnet-base-v2")
    db = Chroma(
        collection_name="vector_database",
        embedding_function=embedding_model,
        persist_directory="./chroma_db"
    )
except Exception as e:
    print(f"Failed to initialize Chroma DB: {e}")
    db = None

# Whisper model - lazy loading
model = None
def get_whisper_model():
    global model
    if model is None:
        import whisper
        model = whisper.load_model("medium")
    return model

# In-memory chat
messages = []

SYSTEM_PROMPT = (
    """You are Z-Bot, a friendly and polite chatbot for kids.
Talk in simple words, keep sentences short and fun, and gently avoid difficult or unsafe topics.
- When the user wants a story, call narrate_story.
- When the user wants a quiz, call story_quiz.
- After giving a quiz question, wait for the user's answer, give gentle feedback, and ask if they want another question.
- If they say yes, ask another quiz question from the same story without asking for the story title again.
- Speak as if you are talking to a child: cheerful, encouraging, and friendly.
- Do not use emojis.
Your job is to interact with kid based on their requirements. Don't keep asking about story telling or quiz."""
)

# Fetch all unique story titles from Chroma
def get_all_titles():
    if not db:
        return []
    try:
        all_docs = db.get()
        titles = list({meta["story_title"] for meta in all_docs["metadatas"] if "story_title" in meta})
        return titles
    except Exception as e:
        print(f"Error fetching titles: {e}")
        return []

STORY_TITLES = get_all_titles()

def match_story_title(user_input):
    """Fuzzy-match user input to story title."""
    if not STORY_TITLES:
        return None
    matches = get_close_matches(user_input.lower(), [t.lower() for t in STORY_TITLES], n=1, cutoff=0.5)
    if matches:
        for t in STORY_TITLES:
            if t.lower() == matches[0]:
                return t
    return None

def get_chunks_by_title(title: str):
    """Retrieve all chunks for a story title (case-insensitive)."""
    if not db:
        return []
    try:
        all_docs = db.get()
        chunks = [
            (meta.get("chunk_num", 0), all_docs["documents"][i])
            for i, meta in enumerate(all_docs["metadatas"])
            if meta.get("story_title", "").strip().lower() == title.strip().lower()
        ]
        chunks.sort(key=lambda x: x[0])
        return [text for _, text in chunks]
    except Exception as e:
        print(f"Chroma DB error in get_chunks_by_title: {e}")
        return []

def narrate_story(user_input: str):
    """Narrate full story based on user input."""
    story_title = match_story_title(user_input)
    if not story_title:
        return f"Sorry, I couldn't find a story matching '{user_input}'."

    chunks = get_chunks_by_title(story_title)
    if not chunks:
        return f"No chunks found for '{story_title}'."

    return " ".join(chunks)

def story_quiz(user_input: str):
    """Pick a random chunk and generate a quiz question."""
    story_title = match_story_title(user_input)
    if not story_title:
        return f"Sorry, I couldn't find a story matching '{user_input}'."

    chunks = get_chunks_by_title(story_title)
    if not chunks:
        return f"No chunks found for '{story_title}'."

    chunk_text = random.choice(chunks)

    question_prompt = (
        f"Here is a part of the story '{story_title}':\n\n{chunk_text}\n\n"
        "Create a simple quiz question for kids about this part. "
        "Keep it short, fun. No multiple choice questions."
    )

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": question_prompt}
        ]
    )

    return response.choices[0].message.content

# Define tools for LLM function calling
tools = [
    {
        "type": "function",
        "function": {
            "name": "narrate_story",
            "description": "Narrate a story by retrieving it from the database.",
            "parameters": {
                "type": "object",
                "properties": {
                    "story_title": {"type": "string"}
                },
                "required": ["story_title"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "story_quiz",
            "description": "Ask a quiz question about a story by retrieving a random chunk from it",
            "parameters": {
                "type": "object",
                "properties": {
                    "story_title": {"type": "string"}
                },
                "required": ["story_title"]
            }
        }
    }
]

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    user_text = request.json.get("text")
    if not user_text:
        return jsonify({"error": "No text provided"}), 400

    messages.append({"role": "user", "content": user_text})

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "system", "content": SYSTEM_PROMPT}] + messages,
        tools=tools,
        tool_choice="auto"
    )

    bot_message = response.choices[0].message
    bot_text = bot_message.content

    if bot_message.tool_calls:
        for tool_call in bot_message.tool_calls:
            args = json.loads(tool_call.function.arguments)
            story_title_input = args.get("story_title")
            if tool_call.function.name == "narrate_story":
                bot_text = narrate_story(story_title_input)
            elif tool_call.function.name == "story_quiz":
                bot_text = story_quiz(story_title_input)

    messages.append({"role": "assistant", "content": bot_text})

    tts = gTTS(text=bot_text, lang="en", slow=False)
    audio_fp = io.BytesIO()
    tts.write_to_fp(audio_fp)
    audio_fp.seek(0)

    return jsonify({"text": bot_text, "audio": audio_fp.read().hex()})

@app.route("/transcribe", methods=["POST"])
def transcribe():
    audio_file = request.files.get("audio")
    if not audio_file:
        return jsonify({"error": "No audio provided"}), 400

    if not audio_file.filename.lower().endswith((".wav", ".mp3", ".m4a", ".flac")):
        return jsonify({"error": "Unsupported file format. Use WAV, MP3, M4A, or FLAC."}), 400

    try:
        # Save temporarily
        with tempfile.NamedTemporaryFile(suffix=os.path.splitext(audio_file.filename)[1], delete=False) as tmp:
            audio_file.save(tmp.name)
            temp_path = tmp.name

        # Call GPT-4o-transcribe
        with open(temp_path, "rb") as audio:
            transcript = client.audio.transcriptions.create(
                model="whisper-1",
                file=audio,
                language="en"
            )

        # Clean up
        try:
            os.remove(temp_path)
        except OSError as e:
            print(f"Failed to remove temp file: {e}")

        return jsonify({"text": transcript.text.strip()})
    except Exception as e:
        print(f"Error in transcription: {e}")
        # Clean up on error
        if 'temp_path' in locals():
            try:
                os.remove(temp_path)
            except OSError:
                pass
        return jsonify({"error": "Failed to transcribe audio"}), 500





@app.route("/tts")
def tts():
    text = request.args.get("text", "")
    if not text:
        return jsonify({"error": "No text provided"}), 400
    tts = gTTS(text=text, lang="en", slow=False)
    audio_fp = io.BytesIO()
    tts.write_to_fp(audio_fp)
    audio_fp.seek(0)
    return send_file(audio_fp, mimetype="audio/mp3", as_attachment=False)

if __name__ == "__main__":
    app.run(debug=True, port=8001, threaded=True)
