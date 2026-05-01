import sounddevice as sd
import soundfile as sf
from vad import record_until_silence

SAMPLE_RATE = 16000

def debug_audio_devices():
    print(sd.query_devices())

def record_audio(device=None):
    if device is not None:
        sd.default.device = (device, None)

    audio = record_until_silence()

    if len(audio) < SAMPLE_RATE:
        return None

    return audio

def save_audio(audio, filename="temp.wav"):
    sf.write(filename, audio, SAMPLE_RATE)
    return filename

def cleanup_audio(filename):
    import os
    if filename and os.path.exists(filename):
        os.remove(filename)