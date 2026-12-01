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
    rows={r["doc_id"]:r for r in result.get("private",{}).get("results",[])}
    picks=[rows[c["doc_id"]] for c in result["citations"] if c["doc_id"] in rows]
    if not picks:
        return "Please review the supported recommendations and their sources on screen."
    top=picks[0]
    name=" ".join(top["title"].split()[:8])
    price=_spoken_price(top.get("price"))
    if result.get("intent",{}).get("current_requested"):
        found=f"I found {name} in the 2020 catalog" + (f" at {price}." if price else ".")
        return _fit_words([found,"Current prices and stock still need verification.",
                           "Live leads and sources are on screen."],
                          optional=[2])
    # Every spoken fact comes from the cited catalog row; optional parts are dropped to fit 32 words.
    facts=[]
    if price:
        facts.append(f"{price} in the 2020 catalog")
    lo,hi=top.get("min_players"),top.get("max_players")
    if lo is not None and hi is not None:
        facts.append(f"for {int(lo)} players" if lo==hi else f"for {int(lo)} to {int(hi)} players")
    if top.get("cooperative_supported") is True:
        facts.append("cooperative")
    count=len(picks)
    while True:
        parts=[f"I found {count} {'match' if count==1 else 'matches'}.",
               f"Top pick: {name}" + (", " + ", ".join(facts) if facts else "") + ".",
               "Sources are on screen.",
               "Want the cheapest or the best match?" if count>1 else ""]
        text=_fit_words(parts,optional=[3,0],truncate=not facts)
        if text:
            return text
        facts.pop()

def _spoken_price(value):
    if value is None:
        return None
    return f"${value:.0f}" if float(value).is_integer() else f"${value:.2f}"

def _fit_words(parts,optional,limit=32,truncate=True):
    """Drop optional sentences until the summary fits; None means it still does not fit."""
    parts=list(parts)
    text=lambda: " ".join(p for p in parts if p)
    for index in optional:
        if len(text().split())<=limit:
            break
        parts[index]=""
    words=text().split()
    if len(words)<=limit:
        return text()
    return " ".join(words[:limit]) if truncate else None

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
