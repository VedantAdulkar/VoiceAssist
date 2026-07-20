# Professional Desk Assist

A Python-based, object-oriented desktop voice assistant that can answer queries, open web pages, play music, and check the time. It leverages OpenAI's GPT models (v1.0+) for generating intelligent responses and `pyttsx3` for text-to-speech.

## Features
- **Object-Oriented Architecture**: Clean and modular codebase.
- **Configuration Management**: Easily add new website commands or change settings via `config.json` without modifying code.
- **Voice Commands**: Uses speech recognition to understand your queries.
- **Web Browsing**: Automatically opens configured websites.
- **Music Player**: Plays local music configured in `config.json`.
- **AI Integration**: Ask anything by saying "using AI [your prompt]". Securely loads API keys from `.env`.
- **Robust Logging**: Outputs detailed timestamped logs to the console for easy debugging.

## Prerequisites
- Python 3.x
- Windows OS (for the camera functionality)

## Installation

1. Install the required Python packages:
```bash
pip install -r requirements.txt
```

2. Create a `.env` file in the root directory and add your OpenAI API Key:
```
OPENAI_API_KEY=your_actual_api_key_here
```

3. Update the `config.json` file to customize your assistant's voice, websites, and music path.

## Usage

Run the script:
```bash
python deskassist.py
```
Start speaking! 

### Sample Commands
- "Open YouTube"
- "Open GitHub"
- "The time"
- "Open Music" 
- "Open Camera"
- "Using AI write an essay on artificial intelligence"
- "Quit" / "Exit"
