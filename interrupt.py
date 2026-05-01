import threading
import whisper
import sounddevice as sd
import numpy as np
import time
import torch

# Force GPU mode
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

print(f"Loading interrupt detector on {DEVICE.upper()}...")
whisper_model = None

try:
    whisper_model = whisper.load_model("tiny", device=DEVICE)
    print(f"✓ Interrupt detector loaded on {DEVICE.upper()}")
except Exception as e:
    print(f"❌ Interrupt load error: {e}")

class InterruptHandler:
    def __init__(self):
        self.interrupted = False
        self.lock = threading.Lock()
    
    def listen_for_interrupt(self, timeout=30, device=None):
        """Listen for stop intent on GPU"""
        if whisper_model is None:
            return
        
        start_time = time.time()
        interrupt_keywords = [
            "stop", "wait", "never", "hold", "okay", 
            "i get it", "enough", "never mind", "cancel"
        ]
        
        try:
            if device is not None:
                try:
                    sd.default.device = (device, None)
                except:
                    pass
        except:
            pass
        
        while time.time() - start_time < timeout:
            if self.interrupted:
                break
            
            try:
                audio = sd.rec(
                    int(0.3 * 16000),
                    samplerate=16000,
                    channels=1
                )
                sd.wait()
                
                try:
                    result = whisper_model.transcribe(
                        audio,
                        fp16=True if DEVICE == "cuda" else False
                    )
                    text = result["text"].lower()
                    
                    if any(word in text for word in interrupt_keywords):
                        with self.lock:
                            self.interrupted = True
                        print("⏹️  Interrupt detected")
                        return
                except:
                    continue
                    
            except Exception as e:
                continue
    
    def is_interrupted(self):
        """Thread-safe interrupt check"""
        with self.lock:
            return self.interrupted
    
    def reset(self):
        """Reset state"""
        with self.lock:
            self.interrupted = False