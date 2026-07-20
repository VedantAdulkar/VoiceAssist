import os
import json
import logging
import datetime
import random
import webbrowser
import pyttsx3
import speech_recognition as sr
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("DeskAssist")

class DeskAssist:
    def __init__(self, config_path="config.json"):
        self.config = self._load_config(config_path)
        self.engine = pyttsx3.init()
        self._configure_voice()
        self.recognizer = sr.Recognizer()
        
        # Initialize OpenAI client
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key and api_key != "your_openai_api_key_here":
            self.openai_client = OpenAI(api_key=api_key)
        else:
            logger.warning("OPENAI_API_KEY not found or default in .env file. AI features will be disabled.")
            self.openai_client = None

    def _load_config(self, path):
        try:
            with open(path, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load config file {path}: {e}")
            # Return fallback config
            return {"voice": {}, "speech_recognition": {"pause_threshold": 0.8, "language": "en-US"}, "sites": {}, "paths": {}}

    def _configure_voice(self):
        voice_cfg = self.config.get("voice", {})
        
        # Set rate
        rate = voice_cfg.get("rate", 200)
        self.engine.setProperty('rate', rate)
        
        # Set volume
        volume = voice_cfg.get("volume", 1.0)
        self.engine.setProperty('volume', volume)
        
        # Set gender
        voices = self.engine.getProperty('voices')
        gender = voice_cfg.get("gender", "female").lower()
        if gender == "male" and len(voices) > 0:
            self.engine.setProperty('voice', voices[0].id)
        elif len(voices) > 1:
            self.engine.setProperty('voice', voices[1].id)

    def speak(self, text):
        logger.info(f"Assistant says: {text}")
        self.engine.say(text)
        self.engine.runAndWait()

    def take_command(self):
        with sr.Microphone() as source:
            sr_cfg = self.config.get("speech_recognition", {})
            self.recognizer.pause_threshold = sr_cfg.get("pause_threshold", 0.8)
            lang = sr_cfg.get("language", "en-US")
            
            logger.info("Listening...")
            audio = self.recognizer.listen(source)
            
            try:
                query = self.recognizer.recognize_google(audio, language=lang)
                logger.info(f"User said: {query}")
                return query.lower()
            except sr.UnknownValueError:
                logger.debug("Speech not recognized.")
                return ""
            except Exception as e:
                logger.error(f"Error recognizing speech: {e}")
                return ""

    def handle_ai_query(self, prompt):
        if not self.openai_client:
            self.speak("AI features are not configured. Please set your API key.")
            return

        self.speak("Searching...")
        try:
            # Using the modern OpenAI >1.0.0 syntax
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful desktop voice assistant."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=150,
                temperature=0.7
            )
            reply = response.choices[0].message.content.strip()
            
            filename = f"Task_Automation_{random.randint(1, 100000)}.txt"
            with open(filename, 'w') as f:
                f.write(reply)
                
            self.speak(reply)
            os.system(f"notepad.exe {filename}")
        except Exception as e:
            logger.error(f"OpenAI API Error: {e}")
            self.speak("I encountered an error while connecting to the AI.")

    def run(self):
        self.speak("Hello, I am Siri. How can I help you?")
        
        sites = self.config.get("sites", {})
        music_path = self.config.get("paths", {}).get("music", "")

        while True:
            command = self.take_command()
            if not command:
                continue

            # Check websites
            opened_site = False
            for site_name, site_url in sites.items():
                if f"open {site_name}" in command:
                    self.speak(f"Opening {site_name} right away.")
                    webbrowser.open(site_url)
                    opened_site = True
                    break
                    
            if opened_site:
                continue
                
            # Specific Commands
            if "open music" in command:
                self.speak("Opening music.")
                try:
                    if os.path.exists(music_path):
                        os.startfile(music_path)
                    else:
                        self.speak("I couldn't find the music file at the configured path.")
                        logger.warning(f"Music file not found: {music_path}")
                except Exception as e:
                    logger.error(f"Error opening music: {e}")

            elif "the time" in command:
                current_time = datetime.datetime.now().strftime("%I:%M %p")
                self.speak(f"The time is {current_time}")

            elif "camera" in command:
                self.speak("Opening camera.")
                os.system("start microsoft.windows.camera:")

            elif "using ai" in command:
                self.handle_ai_query(command)

            elif "quit" in command or "exit" in command:
                self.speak("Are you sure you want to quit?")
                confirm = self.take_command()
                if "yes" in confirm:
                    self.speak("Goodbye!")
                    break

if __name__ == "__main__":
    assistant = DeskAssist()
    try:
        assistant.run()
    except KeyboardInterrupt:
        logger.info("Program terminated by user.")
