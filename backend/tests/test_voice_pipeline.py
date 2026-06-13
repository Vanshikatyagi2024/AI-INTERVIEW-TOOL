import asyncio
import os
from cartesia import Cartesia
import assemblyai as aai


async def test_full_pipeline():
    """Test complete voice pipeline: Text → Speech → Text"""

    print("🔄 Testing Full Voice Pipeline...")

    # 🔑 HARDCODE KEYS (for testing only)
    CARTESIA_API_KEY = "sk_car_GH9nrcm1EQzWm1e4ZD8KrP"
    ASSEMBLYAI_API_KEY = "32aba877d42244709f975aed000e40ef"

    # Set API keys
    client = Cartesia(api_key=CARTESIA_API_KEY)
    aai.settings.api_key = ASSEMBLYAI_API_KEY

    # Input text
    original_text = "FastAPI is a modern web framework for building APIs with Python."
    print(f"\n📝 Original text: '{original_text}'")

    # -----------------------------
    # 🔊 Step 1: Text → Speech
    # -----------------------------
    print("\n🔊 Step 1: Converting to speech...")

    try:
        output = client.tts.bytes(
            model_id="sonic-english",
            transcript=original_text,
            voice_id="a0e99841-438c-4a64-b679-ae501e7d6091",
            output_format={
                "container": "wav",
                "encoding": "pcm_s16le",
                "sample_rate": 16000
            }
        )

        # Save audio file
        BASE_DIR = os.path.dirname(__file__)
        audio_file = os.path.join(BASE_DIR, "pipeline_test.wav")

        with open(audio_file, "wb") as f:
            f.write(output["audio"])

        print(f"✅ Audio generated: {audio_file}")

    except Exception as e:
        print(f"❌ TTS Error: {e}")
        return

    # -----------------------------
    # 🎤 Step 2: Speech → Text
    # -----------------------------
    print("\n🎤 Step 2: Transcribing speech back to text...")

    try:
        transcriber = aai.Transcriber()

        transcript = transcriber.transcribe(audio_file)

        if transcript.status == aai.TranscriptStatus.error:
            print(f"❌ Transcription failed: {transcript.error}")
            return

        transcribed_text = transcript.text
        print(f"✅ Transcribed text: '{transcribed_text}'")

    except Exception as e:
        print(f"❌ STT Error: {e}")
        return

    # -----------------------------
    # 📊 Comparison
    # -----------------------------
    print("\n📊 Comparison:")
    print(f"Original:    {original_text}")
    print(f"Transcribed: {transcribed_text}")

    # -----------------------------
    # ✅ Accuracy Check
    # -----------------------------
    if not transcribed_text:
        print("⚠️ No transcription returned")
        return

    if (
        original_text.lower() in transcribed_text.lower()
        or transcribed_text.lower() in original_text.lower()
    ):
        print("\n🎉 Texts match (approximately)!")
    else:
        print("\n⚠️ Texts differ — normal for TTS → STT round trip")

    print("\n✅ Pipeline test complete!")


if __name__ == "__main__":
    asyncio.run(test_full_pipeline())