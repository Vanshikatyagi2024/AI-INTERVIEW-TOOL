import assemblyai as aai
import os

BASE_DIR = os.path.dirname(os.path.dirname(__file__))  # go up one level
print(os.getcwd())

print("Looking for file at:", audio_file)
print("Exists?", os.path.exists(audio_file))

# 🔑 Hardcode your AssemblyAI API key here
aai.settings.api_key = "60aae653d0d848f6a5661d180c3fa64f"


def test_stt_from_file():
    """Test AssemblyAI STT - Convert audio file to text"""
    
    print("=" * 50)
    print("TEST 1: File-based transcription")
    print("=" * 50)

    audio_file = os.path.join(BASE_DIR, "test_output.wav")

    print(f"🎤 Transcribing audio file: {audio_file}")

    try:
        # Create config with required speech model
        config = aai.TranscriptionConfig(
            speech_models=["universal"]
        )

        transcriber = aai.Transcriber()

        transcript = transcriber.transcribe(
            audio_file,
            config=config
        )

        if transcript.status == aai.TranscriptStatus.error:
            print(f"❌ Transcription failed: {transcript.error}")
            return None

        print("✅ STT Success!")
        print(f"Transcribed text: {transcript.text}")

        return transcript.text

    except Exception as e:
        print(f"❌ STT Error: {e}")
        return None


def test_stt_realtime():
    """Test real-time STT from microphone"""

    print("\n" + "=" * 50)
    print("TEST 2: Real-time microphone transcription")
    print("=" * 50)

    print("🎤 Speak into your microphone...")

    def on_data(transcript: aai.RealtimeTranscript):

        if not transcript.text:
            return "Sorry, I didn't catch that. Could you repeat?"

        if isinstance(transcript, aai.RealtimeFinalTranscript):
            print(f"✅ Final: {transcript.text}")
        else:
            print(f"⏳ Partial: {transcript.text}")

    def on_error(error: aai.RealtimeError):
        print(f"❌ Error: {error}")

    try:
        transcriber = aai.RealtimeTranscriber(
            on_data=on_data,
            on_error=on_error,
            sample_rate=16000
        )

        transcriber.connect()

        print("🎙️ Microphone active! Speak now... (Ctrl+C to stop)")

        microphone_stream = aai.extras.MicrophoneStream(
            sample_rate=16000
        )

        transcriber.stream(microphone_stream)

        transcriber.close()

    except KeyboardInterrupt:
        print("\n✅ Microphone test stopped")

    except Exception as e:
        print(f"❌ Real-time STT Error: {e}")


if __name__ == "__main__":

    # Run file transcription test
    test_stt_from_file()

    # Run microphone test
    test_stt_realtime()