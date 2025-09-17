import tempfile
import time
import pyttsx3
import sounddevice as sd
import soundfile as sf

def list_output_devices():
    devices = sd.query_devices()
    outs = []
    for idx, d in enumerate(devices):
        if d.get("max_output_channels", 0) > 0:
            outs.append((idx, d["name"]))
    return outs

def tts_to_wav(text, rate=150):
    engine = pyttsx3.init()
    engine.setProperty("rate", rate)
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    tmp_name = tmp.name
    tmp.close()
    engine.save_to_file(text, tmp_name)
    engine.runAndWait()
    return tmp_name

def play_wav_on_device(wav_path, device_query=None):
    """
    device_query can be:
      • an integer device index from sounddevice
      • a substring of the device name, e.g. "USB", "Realtek", "Echo"
      • None to use the current system default
    """
    # Resolve device
    device_index = None
    devices = sd.query_devices()

    if isinstance(device_query, int):
        device_index = device_query
    elif isinstance(device_query, str) and device_query.strip():
        q = device_query.lower()
        candidates = []
        for idx, d in enumerate(devices):
            if d.get("max_output_channels", 0) > 0:
                if q in d["name"].lower():
                    candidates.append((idx, d["name"]))
        if not candidates:
            raise RuntimeError(f"No output device name matches '{device_query}'.")
        # Pick the first match, or add your own tie breaker
        device_index = candidates[0][0]

    # Load and play
    data, sr = sf.read(wav_path, always_2d=True)
    sd.play(data, sr, device=device_index)
    sd.wait()  # block until done

def speak_to_specific_device(text, device_query, rate=150, repeat=1, gap_sec=0.7):
    wav = tts_to_wav(text, rate=rate)
    for i in range(repeat):
        play_wav_on_device(wav, device_query=device_query)
        if i < repeat - 1:
            time.sleep(gap_sec)

if __name__ == "__main__":
    # 1) See your output devices and pick a stable identifier
    print("Output devices:")
    for idx, name in list_output_devices():
        print(f"[{idx}] {name}")

    # 2) Example: target by partial name so it works even if indexes change
    # Replace "USB" with a unique piece of your speaker name
    target_device = "USB"   # e.g. "Realtek", "Scarlett", "HDMI", "Echo"

    # 3) Speak your Alexa command on that device
    phrase = "Alexa, set an alarm for seven fifteen A M."
    speak_to_specific_device(phrase, target_device, rate=150, repeat=2, gap_sec=0.5)