import assemblyai as aai
from app.config import settings

class STTService:
    def __init__(self):
        aai.settings.api_key = "32aba877d42244709f975aed000e40ef"
    
    def transcribe_audio(self, audio_file_path: str) -> str:
        try:
            config = aai.TranscriptionConfig(
    speech_models=[aai.SpeechModel.universal]  
)

            transcriber = aai.Transcriber()

            transcript = transcriber.transcribe(
                audio_file_path,
                config=config
            )

            if transcript.status == aai.TranscriptStatus.error:
                print(f"Transcription error: {transcript.error}")
                return None

            return transcript.text

        except Exception as e:
            print(f"STT Error: {e}")
            return None


stt_service = STTService()