import os
import sys
import time
import threading
from datetime import datetime
from pynput import keyboard
from dotenv import load_dotenv
import torch

from state import StateStore
from audio import record_audio, save_audio, cleanup_audio
from transcribe import transcribe_audio
from ollama_client import generate_response
from tts import speak
from interrupt import InterruptHandler

load_dotenv()

# GPU Check
print("="*80)
print("JARVIS PHASE 0")
print("="*80)
print(f"\n🔧 GPU Status:")
print(f"   CUDA Available: {torch.cuda.is_available()}")
if torch.cuda.is_available():
    print(f"   GPU Device: {torch.cuda.get_device_name(0)}")
else:
    print("   ⚠️  Running on CPU (this is fine for Phase 0)")
print()

state_store = StateStore()
interrupt_handler = InterruptHandler()

AUDIO_DEVICE = None

print("""
================================================================================
🚀 JARVIS PHASE 0
================================================================================

Hotkey: Ctrl + Alt + H

Before running:
1. Start Ollama: ollama serve

Press Ctrl+C to stop
================================================================================
""")


def build_system_prompt():
    return """You are Jarvis, an AI assistant on the user's laptop.
Be brief, natural, and helpful."""


def on_hotkey_pressed():
    interaction_start = time.time()
    audio_file = None

    print("\n" + "="*60)
    print("⚡ INTERACTION STARTED")
    print("="*60)

    try:
        # 1. Record
        print("🎤 Recording...")
        audio_data = record_audio(device=AUDIO_DEVICE)

        if audio_data is None:
            speak("I couldn't hear anything")
            return

        audio_file = save_audio(audio_data)

        # 2. Transcribe
        print("📝 Transcribing...")
        user_text = transcribe_audio(audio_file)

        if user_text is None:
            speak("I didn't catch that")
            return

        print(f"You said: {user_text}")

        # 3. Generate response
        print("🤔 Thinking...")
        system_prompt = build_system_prompt()
        ai_response = generate_response(system_prompt, user_text)

        if ai_response is None:
            speak("Something went wrong")
            return

        print(f"Jarvis: {ai_response}")

        # 4. Speak
        print("🔊 Speaking...")
        speak(ai_response)

        # 5. Save state
        state_store.add(user_text, ai_response)

        total_time = time.time() - interaction_start
        print(f"\n⏱️ Total time: {total_time:.2f}s")
        print("="*60 + "\n")

    except Exception as e:
        print(f"❌ Error: {e}")
        speak("Something went wrong")

    finally:
        if audio_file:
            cleanup_audio(audio_file)


def start_hotkey_listener():
    print("🎧 Hotkey active (Ctrl + Alt + H)")
    print("Press Ctrl+C to stop\n")

    try:
        hotkey = keyboard.GlobalHotKeys({
            '<ctrl>+<alt>+h': on_hotkey_pressed
        })

        with hotkey:
            hotkey.join()

    except PermissionError:
        print("❌ Run PowerShell as Administrator")
    except Exception as e:
        print(f"❌ Hotkey error: {e}")


if __name__ == "__main__":
    try:
        start_hotkey_listener()
    except KeyboardInterrupt:
        print("\n✓ Shutting down...")
        state_store.save()
        sys.exit(0)