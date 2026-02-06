#!python3

import io
import sounddevice as sd
from pydub import AudioSegment
from elevenlabs.client import ElevenLabs
import os
import numpy as np

# Create the ElevenLabs client
client = ElevenLabs(
    api_key=os.getenv("ELEVENLABS_API_KEY")
)

class TTS:
    def __init__(self, voice_id="jqcCZkN6Knx8BJ5TBdYR"):
        """
        voice_id: Optional ElevenLabs voice ID or name.
        If not provided, ElevenLabs will use a default.

        Voice IDs:
            Jessica: cgSgspJ2msm6clMCkdW9
            Zara: jqcCZkN6Knx8BJ5TBdYR
            Veda Sky: 0fbdXLXuDBZXm2IHek4L
            Saphire: zmcVlqmyk3Jpn5AVYcAL
            Emma: pPdl9cQBQq4p6mRkZy2Z
        """
        self.client = ElevenLabs(api_key=os.getenv("ELEVENLABS_API_KEY"))
        self.voice_id = voice_id

    def play_text(self, text: str):
        """Convert text to speech and play it."""
        mp3_bytes = self.text_to_audio_bytes(text)
        self.play_audio_bytes(mp3_bytes)

    def text_to_audio_bytes(self, text: str) -> bytes:
        """Generate MP3 bytes from ElevenLabs text-to-speech."""
        result = client.text_to_speech.convert(
            text=text,
            voice_id=self.voice_id,
            model_id="eleven_turbo_v2_5",  # Use an appropriate model
            output_format="mp3_44100_128"
        )
        mp3_bytes = b''.join(result)  # Collect all chunks into one bytes-like object

        return mp3_bytes

    def play_audio_bytes(self, mp3_bytes: bytes):
        """Play MP3 bytes directly from memory."""
        audio = AudioSegment.from_file(io.BytesIO(mp3_bytes), format="mp3")

        samples = audio.get_array_of_samples()
        samplerate = audio.frame_rate
        channels = audio.channels

        # sounddevice expects 2D float32
        audio_array = np.array(samples).reshape(-1, channels).astype("float32") / 32768.0

        print(f"Playing at {samplerate} Hz, {channels} channels")
        sd.play(audio_array, samplerate)
        sd.wait()
