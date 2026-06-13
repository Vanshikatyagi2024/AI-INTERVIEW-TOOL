from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.services.stt_service import stt_service
from app.services.tts_service import tts_service
from app.services.interview_service import interview_service
from app.models.interview import RoleType, ExperienceLevel
from app.utils.enum_parser import parse_enum

import base64
import os
import tempfile
import subprocess

router = APIRouter()


@router.websocket("/voice/{role}/{experience}")
async def voice_interview_endpoint(websocket: WebSocket, role: str, experience: str):
    await websocket.accept()

    print(f"\n{'='*60}")
    print("🎤 NEW CLIENT CONNECTED")
    print(f"Role: {role} | Experience: {experience}")
    print(f"{'='*60}\n")

    session_id = None

    try:
        role_enum = parse_enum(RoleType, role)
        exp_enum = parse_enum(ExperienceLevel, experience)

        session = interview_service.create_session(role_enum, exp_enum)
        session_id = session.session_id

        print(f"✅ Session created: {session_id}")

        await websocket.send_json({
            "type": "session_start",
            "session_id": session_id,
            "role": session.config.role.value,
            "experience": session.config.experience.value
        })

        # Greeting
        greeting = await interview_service.get_initial_greeting(session)
        greeting_audio = tts_service.synthesize(greeting)

        await websocket.send_json({
            "type": "audio",
            "data": base64.b64encode(greeting_audio).decode(),
            "text": greeting
        })

        print("✅ Greeting sent")

        # ================= MAIN LOOP =================
        while True:
            message = await websocket.receive_json()

            if message.get("type") == "audio":

                print(f"\n{'─'*60}")
                print("📥 Received audio")

                # Decode base64
                audio_data = base64.b64decode(message["data"])

                # Save WEBM
                with tempfile.NamedTemporaryFile(suffix=".webm", delete=False) as f:
                    f.write(audio_data)
                    webm_path = f.name

                print("💾 Saved:", webm_path)

                # DEBUG
                print("📂 DEBUG AUDIO")
                print("Size:", os.path.getsize(webm_path))
                with open(webm_path, "rb") as f:
                    print("Header:", f.read(20))

                # ================= CONVERT =================
                wav_path = webm_path + ".wav"

                try:
                    subprocess.run([
                        "ffmpeg",
                        "-y",
                        "-i", webm_path,
                        "-vn",
                        "-acodec", "pcm_s16le",
                        "-ar", "16000",
                        "-ac", "1",
                        "-af", "volume=2.0",
                        wav_path
                    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

                    print("🔄 Converted to WAV:", wav_path)

                    print("WAV size:", os.path.getsize(wav_path))

                except Exception as e:
                    print("❌ FFmpeg conversion failed:", e)
                    continue

                # ================= STT =================
                print("🎤 Transcribing...")
                transcript = stt_service.transcribe_audio(wav_path)

                # Cleanup
                # try:
                #     os.unlink(webm_path)
                #     os.unlink(wav_path)
                # except:
                #     pass

                if not transcript:
                    print("❌ Empty transcription")
                    await websocket.send_json({
                        "type": "error",
                        "message": "Could not hear properly. Try again."
                    })
                    continue

                print("📝 User said:", transcript)

                await websocket.send_json({
                    "type": "transcription",
                    "text": transcript
                })

                # ================= AI RESPONSE =================
                result = await interview_service.process_answer(session_id, transcript)

                response_text = result.get("response", "")

                print("🤖 AI:", response_text[:100])

                audio = tts_service.synthesize(response_text)

                await websocket.send_json({
                    "type": "audio",
                    "data": base64.b64encode(audio).decode(),
                    "text": response_text
                })

                print(f"{'─'*60}\n")

            elif message.get("type") == "end":
                print("👋 Ending session")
                await websocket.close()
                break

    except WebSocketDisconnect:
        print("❌ Client disconnected")

    except Exception as e:
        print("❌ ERROR:", e)