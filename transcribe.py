import whisper
import torch

# Force GPU mode
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

print(f"Loading Whisper on {DEVICE.upper()}...")

if DEVICE == "cpu":
    print("⚠️  WARNING: GPU not available, falling back to CPU")

whisper_model = None

try:
    whisper_model = whisper.load_model("base", device=DEVICE)
    print(f"✓ Whisper loaded on {DEVICE.upper()}")
except Exception as e:
    print(f"❌ Failed to load: {e}")

def transcribe_audio(audio_file):
    """GPU-accelerated transcription"""
    if audio_file is None or whisper_model is None:
        return None
    
    print("📝 Transcribing (GPU)...")
    
    try:
        result = whisper_model.transcribe(
            audio_file,
            fp16=True if DEVICE == "cuda" else False,
            language="en"
        )
        
        text = result["text"].strip()
        
        if not text:
            return None
        
        print(f"You said: {text}")
        return text
        
    except Exception as e:
        print(f"❌ Transcription error: {e}")
        return None