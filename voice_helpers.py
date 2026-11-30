"""Fragment-based ASR/TTS helpers. Audio stays in memory unless the user downloads it."""
import io,os,re,wave
from pathlib import Path
from urllib.parse import urlencode, urlparse
from openai import OpenAI

class VoiceServiceError(RuntimeError):
    pass

def wav_duration(data):
    with wave.open(io.BytesIO(data),"rb") as audio:
        frame_size = audio.getnchannels() * audio.getsampwidth()
        frames = audio.readframes(audio.getnframes())
        return (len(frames) // frame_size) / audio.getframerate()

def normalize_pcm_wav(data):
    # Streamed WAV headers can advertise placeholder lengths.
    with wave.open(io.BytesIO(data), "rb") as source:
        channels, width, rate, _, compression, name = source.getparams()
        frames = source.readframes(source.getnframes())
    frame_size = channels * width
    frame_count, remainder = divmod(len(frames), frame_size)
    if not frame_count or remainder:
        raise ValueError("Incomplete PCM audio.")
    result = io.BytesIO()
    with wave.open(result, "wb") as target:
        target.setparams((channels, width, rate, frame_count, compression, name))
        target.writeframes(frames)
    return result.getvalue()

def validate_audio(data,filename):
    if not data or len(data)>20*1024*1024:
        raise ValueError("Use a nonempty audio file up to 20 MB, or type your request.")
    suffix=Path(filename).suffix.lower()
    if suffix not in {".wav",".mp3",".m4a",".mp4",".ogg",".webm",".flac",".mpeg",".mpga"}:
        raise ValueError("Try a WAV or MP3 recording, or type your request.")
    if suffix==".wav":
        try:
            duration=wav_duration(data)
        except Exception:
            raise ValueError("The WAV recording could not be read. Record again or type your request.") from None
        if not 0<duration<=90:
            raise ValueError("Try a shorter recording of up to 90 seconds, or type your request.")
    return suffix

def transcribe(data,filename="recording.wav",client=None):
    validate_audio(data,filename)
    api=client or OpenAI(timeout=60,max_retries=1)
    model=os.getenv("ASR_MODEL","whisper-1")
    args={"model":model,"file":(Path(filename).name,data),
          "response_format":"verbose_json" if model=="whisper-1" else "json"}
    if model=="whisper-1":
        args["timestamp_granularities"]=["segment"]
    try:
        response=api.audio.transcriptions.create(**args)
        payload=response.model_dump(exclude_none=True)
    except Exception:
        raise VoiceServiceError("Transcription failed. Check the recording and audio API configuration.") from None
    text=str(payload.get("text","")).strip()
    if not text:
        raise VoiceServiceError("No speech was detected. Try another recording or type your request.")
    return {"text":text,"segments":payload.get("segments",[]),"model":model}

def spoken_summary(result):
    if result.get("title_suggestions"):
        return "I found close catalog titles. Please confirm the game on screen to continue."
    if result.get("needs_clarification"):
        return result["answer"]
    if not result.get("critique",{}).get("passed") or not result.get("citations"):
        return "I could not verify a match. Please review the explanation on screen or refine your request."
    if result.get("intent",{}).get("current_requested"):
        return ("Here are provisional catalog candidates. Current prices and stock still need verification. "
                "Details and sources are on screen.")
    doc_id=result["citations"][0]["doc_id"]
    row=next((r for r in result.get("private",{}).get("results",[]) if r["doc_id"]==doc_id),None)
    if row is None:
        return "Please review the supported recommendations and their sources on screen."
    name=" ".join(row["title"].split()[:8])
    return f"My catalog pick is {name}. Prices are historical. Check the screen for evidence and sources."

def synthesize(text,client=None):
    if not isinstance(text,str) or not text.strip() or len(text.split())>32:
        raise ValueError("Use a short spoken summary of at most 32 words.")
    api=client or OpenAI(timeout=60,max_retries=1)
    try:
        response=api.audio.speech.create(model=os.getenv("TTS_MODEL","tts-1"),
            voice=os.getenv("TTS_VOICE","alloy"),input=text,response_format="wav",speed=1.1)
        audio=normalize_pcm_wav(response.content)
        duration=wav_duration(audio)
    except Exception:
        raise VoiceServiceError("Speech generation failed. The text answer is still available.") from None
    if duration>15:
        raise VoiceServiceError("The spoken output exceeded 15 seconds. Use the text answer or retry with a shorter summary.")
    return {"audio":audio,"duration":duration,"text":text}

def safe_url(value):
    if not isinstance(value, str) or "[" in value or "]" in value:
        return None
    try:
        parsed = urlparse(value)
        if parsed.scheme == "https" and parsed.hostname and not parsed.username and not parsed.password:
            return value
    except ValueError:
        pass
    return None


def retailer_link(lead, catalog_title):
    from web_search import RETAILERS

    if url := safe_url(lead.get("url")):
        return lead.get("title") or "Open retailer listing", url
    retailer = lead.get("retailer")
    if not isinstance(retailer, str) or retailer not in RETAILERS or not catalog_title:
        return None
    domain = RETAILERS[retailer]
    title = catalog_title.replace('"', "")
    query = urlencode({"q": f'site:{domain} "{title}"'})
    return f"Search {retailer}", f"https://search.brave.com/search?{query}"

def comparison_rows(result):
    selected={c["doc_id"] for c in result.get("citations",[])}
    rows=[]
    for r in result.get("private",{}).get("results",[]):
        lo,hi=r.get("min_players"),r.get("max_players")
        players="Unknown" if lo is None or hi is None else (str(int(lo)) if lo==hi else f"{int(lo)}–{int(hi)}")
        rows.append({"Selected":r["doc_id"] in selected,"Game":r["title"],
            "Catalog price (Jan 2020, USD)":r.get("price"),"Players":players,
            "Cooperative":"Supported" if r.get("cooperative_supported") is True else "Unknown",
            "Standalone":r.get("standalone_status","unverified"),"Document ID":r["doc_id"]})
    return rows
