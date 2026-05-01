"""
Voice Activity Detection Module
Has BOTH required functions:
1. detect_voice_activity()
2. record_until_silence()
"""

import numpy as np
import sounddevice as sd

SAMPLE_RATE = 16000


def detect_voice_activity(audio_chunk, threshold=0.02, sample_rate=SAMPLE_RATE):
    """
    Detect if audio contains speech
    Casts to float32 BEFORE squaring (prevents int16 overflow)
    
    Args:
        audio_chunk: Audio data (numpy array)
        threshold: Energy threshold for voice detection (0.02 default)
        sample_rate: Audio sample rate (16000 Hz)
    
    Returns:
        Boolean: True if speech detected, False if silence
    """
    chunk_float = audio_chunk.astype(np.float32)
    rms = np.sqrt(np.mean(chunk_float ** 2))
    normalized_rms = rms / 32768.0
    return normalized_rms > threshold


def record_until_silence(max_duration=10, silence_duration=1.0, sample_rate=SAMPLE_RATE):
    """
    Record audio until silence detected
    Speech gate prevents stopping before user speaks
    
    Args:
        max_duration: Maximum recording time in seconds (10 default)
        silence_duration: How long silence needed to stop (1.0 seconds default)
        sample_rate: Audio sample rate (16000 Hz)
    
    Returns:
        numpy array: Audio data, or None if failed
    """
    print("🎤 Recording (speak now, stops on silence)...")
    
    chunk_size = int(0.1 * sample_rate)  # 100ms chunks
    silence_threshold = int(silence_duration * sample_rate / chunk_size)
    silent_chunks = 0
    audio_chunks = []
    total_chunks = 0
    max_chunks = int(max_duration * sample_rate / chunk_size)
    
    # Speech gate: require minimum speech before allowing stop
    has_detected_speech = False
    min_speech_chunks = 2  # 200ms minimum
    speech_chunk_count = 0
    
    try:
        while total_chunks < max_chunks:
            # Record 100ms chunk
            chunk = sd.rec(
                chunk_size,
                samplerate=sample_rate,
                channels=1,
                dtype=np.int16
            )
            sd.wait()
            
            audio_chunks.append(chunk)
            total_chunks += 1
            
            # Check for voice activity
            is_voice = detect_voice_activity(chunk, threshold=0.02)
            
            if is_voice:
                # User is speaking
                speech_chunk_count += 1
                silent_chunks = 0
                
                # Update speech gate once threshold crossed
                if speech_chunk_count >= min_speech_chunks:
                    has_detected_speech = True
            else:
                # Silence detected
                if has_detected_speech:  # Only count silence AFTER speech started
                    silent_chunks += 1
                    
                    # If enough silence, stop recording
                    if silent_chunks >= silence_threshold:
                        print(f"✓ Recording complete ({total_chunks * 0.1:.1f}s)")
                        break
                else:
                    # Haven't started speaking yet, reset counter
                    speech_chunk_count = 0
        
        # Combine all chunks
        if audio_chunks:
            audio_data = np.concatenate(audio_chunks)
            return audio_data
        else:
            print("❌ No audio recorded")
            return None
        
    except Exception as e:
        print(f"❌ Recording error: {e}")
        return None