import os
import time

try:
    print("Loading HuggingFace Pipeline...")
    start_time = time.time()
    from transformers import pipeline
    print("Transformers imported.")
    
    pipe = pipeline("automatic-speech-recognition", model="Oriserve/Whisper-Hindi2Hinglish-Prime")
    end_time = time.time()
    print(f"Pipeline successfully initialized in {end_time - start_time:.2f} seconds.")
except Exception as e:
    print(f"Error occurred: {e}")
