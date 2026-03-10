import os
import tempfile
import logging
import yt_dlp
from faster_whisper import WhisperModel
from backend.services.audit import predict_absa
logger = logging.getLogger(__name__)

# load once — reuse forever
whisper = WhisperModel("tiny", device="cpu", compute_type="int8")


def extract_and_transcribe(url: str) -> list:
    """
    Download audio from YouTube, transcribe it, delete audio immediately.
    Returns transcript text and segments.
    """

    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
        tmp_path = tmp.name

    base_path   = tmp_path.replace(".mp3", "")
    actual_path = base_path + ".mp3"

    try:
        # ── Step 1: Download Audio ─────────────────────
        logger.info(f"Downloading audio: {url}")

        ydl_opts = {
            "format":     "bestaudio/best",
            "outtmpl":    base_path,              # no extension ✅
            "quiet":      True,
            "postprocessors": [{
                "key":            "FFmpegExtractAudio",
                "preferredcodec": "mp3",
            }],
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.extract_info(url, download=True)

        # ── Step 2: Transcribe ─────────────────────────
        logger.info("Transcribing audio...")

        segments, info = whisper.transcribe(
            actual_path,
            vad_filter=True,
            vad_parameters={"min_silence_duration_ms": 500}
        )

        segments = list(segments)                 # consume generator

        # ── Step 3: Build Result ───────────────────────
        result = {
            "full_text": " ".join([s.text.strip() for s in segments]),
            "language":  info.language,
            "segments": [
                {
                    "text":  s.text.strip()
                }
                for s in segments
            ]
        }

        logger.info(f"Transcription done — {len(segments)} segments")
        return result["segments"]

    except Exception as e:
        logger.error(f"Transcription failed: {e}")
        raise

    finally:
        # ── Step 4: Always Delete Audio ────────────────
        if os.path.exists(actual_path):
            os.remove(actual_path)
            logger.info("Audio deleted ✅")

if __name__ == '__main__':
    import asyncio
    res = extract_and_transcribe("https://www.youtube.com/watch?v=Xl6_n0rrozQ")
    text = [t['text'] for t in res]
    print(asyncio.run(predict_absa(text)))
