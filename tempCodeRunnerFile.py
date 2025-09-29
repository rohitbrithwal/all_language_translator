import tkinter as tk
from tkinter import ttk
from googletrans import Translator, LANGUAGES
from PIL import Image, ImageTk
import pyttsx3
import speech_recognition as sr

# Path to the background image (update the path as per your file location)
BG_IMAGE_PATH = "/mnt/data/Screenshot 2024-11-22 070117.png"  # Replace with your image path
MIC_ICON_PATH = "/mnt/data/mic_icon.png"  # Replace with your microphone icon path

# Initialize Translator and Text-to-Speech Engine
translator = Translator()
engine = pyttsx3.init()

# Convert LANGUAGES dictionary to display human-readable language names
language_options = {name.capitalize(): code for code, name in LANGUAGES.items()}
language_names = list(language_options.keys())

# Function to set language for pyttsx3
def set_engine_language(lang_code):
    # Attempt to set voice to match the language code
    for voice in engine.getProperty('voices'):
        if lang_code in voice.languages:
            engine.setProperty('voice', voice.id)
            return
    # If no matching voice is found, default to system voice
    engine.setProperty('voice', engine.getProperty('voices')[0].id)

# Function to translate text
def translate_text():
    input_text = text_input.get("1.0", tk.END).strip()
    source_language = language_options.get(source_language_var.get(), "auto")
    target_language = language_options.get(target_language_var.get(), "en")
    
    if input_text:
        try:
            translated = translator.translate(input_text, src=source_language, dest=target_language)
            translated_text.set(translated.text)
            target_language_code.set(target_language)  # Update language for TTS
        except Exception as e:
            translated_text.set(f"Translation error: {e}")

# Function to detect and translate speech
def use_voice():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        translated_text.set("Listening...")
        audio = recognizer.listen(source)
        
        try:
            # Recognize the spoken text
            detected_text = recognizer.recognize_google(audio)
            text_input.delete("1.0", tk.END)
            text_input.insert(tk.END, detected_text)
            
            # Translate detected text
            translate_text()
        except sr.UnknownValueError:
            translated_text.set("Sorry, I could not understand the speech.")
        except sr.RequestError as e:
            translated_text.set(f"Speech recognition error: {e}")

# Function to speak text using pyttsx3
def speak_text(text, lang_code):
    set_engine_language(lang_code)
    engine.say(text)
    engine.runAndWait()

# GUI setup
root = tk.Tk()
root.title("Language Translator")
root.geometry("500x600")  # Set the main window size
root.config(bg="skyblue")  # Outer background color

# Main Frame with blue border
main_frame = tk.Frame(root, bg="skyblue", bd=5)
main_frame.pack(padx=10, pady=10, fill="both", expand=True)

# Inner Frame with pink background
inner_frame = tk.Frame(main_frame)
inner_frame.pack(padx=5, pady=5, fill="both", expand=True)

# Load and set the background image
try:
    bg_image = Image.open(BG_IMAGE_PATH)
    bg_photo = ImageTk.PhotoImage(bg_image)

    # Use a Label widget for the background image and place it first
    bg_label = tk.Label(inner_frame, image=bg_photo)
    bg_label.place(relwidth=1, relheight=1)  # Make the image cover the entire frame
    bg_label.image = bg_photo  # Keep a reference to prevent garbage collection

    # Ensure the background stays behind all other widgets
    bg_label.lower()  # Send the label to the background
except Exception as e:
    print(f"Error loading background image: {e}")

# Custom font settings
label_font = ("Helvetica", 12, "bold")
text_font = ("Arial", 12)

# Text Input Label
tk.Label(inner_frame, text="Enter text (or use voice):", font=label_font, bg="pink").pack(pady=5)
text_input = tk.Text(inner_frame, height=8, width=50, bg="white", font=text_font, wrap="word")
text_input.pack(pady=5)

# Button to listen to the input text
listen_input_button = tk.Button(inner_frame, text="Listen", command=lambda: speak_text(text_input.get("1.0", tk.END).strip(), source_language_var.get().lower()), bg="skyblue")
listen_input_button.pack(pady=5)
 
# Source Language Selection
tk.Label(inner_frame, text="Select language to translate from:", font=("Arial", 10), bg="pink").pack(pady=5)
source_language_var = tk.StringVar(value="Auto")
source_language_menu = ttk.Combobox(inner_frame, textvariable=source_language_var, values=["Auto"] + language_names, state="readonly")
source_language_menu.pack(pady=5)

# Target Language Selection
tk.Label(inner_frame, text="Select language to translate to:", font=("Arial", 10), bg="pink").pack(pady=5)
target_language_var = tk.StringVar(value="English")
target_language_menu = ttk.Combobox(inner_frame, textvariable=target_language_var, values=language_names, state="readonly")
target_language_menu.pack(pady=5)

# Translate Button
translate_button = tk.Button(inner_frame, text="Translate", command=translate_text, bg="skyblue")
translate_button.pack(pady=5)

# Voice Input Button with Mic Icon
try:
    mic_image = Image.open(MIC_ICON_PATH)
    mic_image = mic_image.resize((24, 24), Image.ANTIALIAS)
    mic_icon = ImageTk.PhotoImage(mic_image)
    voice_button = tk.Button(inner_frame, image=mic_icon, command=use_voice, bg="skyblue", bd=0)
    voice_button.pack(pady=5)
except Exception as e:
    print(f"Error loading mic icon: {e}")
    voice_button = tk.Button(inner_frame, text="Use Voice", command=use_voice, bg="skyblue")
    voice_button.pack(pady=5)

# Translation Output Label
tk.Label(inner_frame, text="Translated text:", font=label_font, bg="pink").pack(pady=5)
translated_text = tk.StringVar()
translation_output = tk.Text(inner_frame, height=8, width=50, bg="white", font=text_font, wrap="word", state="disabled")
translation_output.pack(pady=5)

# Target Language Code for Speech
target_language_code = tk.StringVar(value="en")

# Update the translated text in the output box
def update_translation_output():
    translation_output.config(state="normal")
    translation_output.delete("1.0", tk.END)
    translation_output.insert(tk.END, translated_text.get())
    translation_output.config(state="disabled")

# Update the translation after translating text
translated_text.trace("w", lambda *args: update_translation_output())

# Button to listen to the translated text
listen_translated_button = tk.Button(inner_frame, text="Listen to Translation", command=lambda: speak_text(translated_text.get(), target_language_code.get()), bg="skyblue")
listen_translated_button.pack(pady=5)

# Start the main GUI loop
root.mainloop()