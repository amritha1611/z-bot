# Z-Bot: Kids' Story Quiz Chatbot

Z-Bot is a friendly AI chatbot designed for children, built with Flask and powered by OpenAI's GPT-4o. It can tell stories and quiz kids on random chunks from those stories using Retrieval-Augmented Generation (RAG) with ChromaDB.

## Features

- **Interactive Chat**: Conversational interface for kids with simple, fun language
- **Story Narration**: Retrieves and narrates full stories from a database
- **Quiz Mode**: Generates questions based on random chunks from chosen stories
- **Voice Input**: Supports speech-to-text using OpenAI Whisper
- **Text-to-Speech**: Converts bot responses to audio using Google Text-to-Speech
- **Story Selection**: Fuzzy matching for story titles
- **RAG Implementation**: Uses ChromaDB for efficient retrieval of story chunks

## Technologies Used

- **Backend**: Flask (Python)
- **AI Models**: OpenAI GPT-4o (chat), OpenAI Whisper (transcription)
- **Vector Database**: ChromaDB with HuggingFace embeddings
- **Text-to-Speech**: gTTS (Google Text-to-Speech)
- **Frontend**: HTML, CSS, JavaScript
- **Embeddings**: Sentence Transformers (all-mpnet-base-v2)

## Prerequisites

- Python 3.8+
- OpenAI API key with access to GPT-4o and Whisper
- Virtual environment (recommended)

## Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/amritha1611/z-bot.git
   cd z-bot
   ```

2. **Create and activate virtual environment**:
   ```bash
   python -m venv .zbot
   .zbot\Scripts\activate  # On Windows
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up API key**:
   - Create `keys/.openai_api_key.txt` with your OpenAI API key

5. **Populate the vector database** (optional, if not already done):
   - Run the `stories.ipynb` notebook to chunk stories and store in ChromaDB
   - Or ensure `chroma_db` folder exists with populated data

## Running the Application

1. **Activate virtual environment**:
   ```bash
   .zbot\Scripts\activate
   ```

2. **Run the Flask app**:
   ```bash
   python app.py
   ```

3. **Open in browser**:
   - Navigate to `http://localhost:8001`
   - The web interface will load with a chat area, input field, and microphone button

## Usage

### Web Interface
- **Text Input**: Type messages in the input field and click "Send"
- **Voice Input**: Click the microphone button, speak, and release to transcribe
- **Chat Display**: Messages appear in the chat area with user/bot distinction

### Bot Commands
- **Quiz Request**: Say "quiz me" or "quiz me on [story title]" to start a quiz
- **Story Request**: Say "tell me a story" or "tell me [story title]" to hear a full story
- **Available Stories**:
  - The Tortoise And The Hare
  - Snow White
  - Little Red Riding Hood

### How It Works
1. **Story Selection**: Bot uses fuzzy matching to identify requested stories
2. **Chunk Retrieval**: For quizzes, retrieves random chunks from ChromaDB
3. **Question Generation**: GPT-4o creates simple questions based on chunks
4. **Audio Processing**: Voice input is transcribed to text, responses converted to speech

## Project Structure

```
Z-bot/
├── app.py                 # Main Flask application
├── basic_app.py           # Basic version (backup)
├── app copy.py           # Copy of app.py
├── stories.csv           # Story data (title, text)
├── stories.ipynb         # Notebook for DB population
├── requirements.txt      # Python dependencies
├── chroma_db/            # Vector database (auto-generated)
├── keys/                 # API keys (create .openai_api_key.txt)
├── static/
│   └── script.js         # Frontend JavaScript
├── templates/
│   └── index.html        # Web interface
└── README.md             # This file
```

## Configuration

### API Keys
- Place your OpenAI API key in `keys/.openai_api_key.txt`
- Ensure the key has access to GPT-4o and Whisper APIs

### Database
- Stories are stored in `stories.csv`
- Chunks are created and stored in ChromaDB during setup
- If ChromaDB fails to load, the app falls back to CSV for basic functionality

### Audio Settings
- Transcription language: English (configurable in `app.py`)
- TTS language: English
- Audio format: WAV (temporary files)

## Troubleshooting

### Common Issues
1. **ChromaDB Error**: If `_type` error occurs, delete `chroma_db` folder and repopulate using the notebook
2. **API Key Issues**: Verify OpenAI API key and permissions
3. **Audio Problems**: Check microphone permissions and browser support
4. **Model Access**: Ensure your OpenAI account has GPT-4o access

### Logs
- Check console output for error messages
- Flask runs on port 8001 by default

## Development

### Adding New Stories
1. Add entries to `stories.csv` (format: story_id,story_title,story_text)
2. Run `stories.ipynb` to update the vector database

### Modifying Prompts
- Edit `SYSTEM_PROMPT` in `app.py` to change bot behavior
- Update tool definitions for new functionalities

### Extending Features
- Add more tools to the `tools` list for additional bot capabilities
- Modify frontend in `templates/index.html` and `static/script.js`

## License

This project is for educational purposes. Ensure compliance with OpenAI's terms of service and API usage policies.

## Contributing

Feel free to fork and improve the project. Pull requests are welcome!

---

**Note**: This is a kids' educational tool. Always supervise children using AI applications and ensure content appropriateness.
