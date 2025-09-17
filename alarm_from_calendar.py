import sys
import time
from datetime import datetime, timedelta, date
from tzlocal import get_localzone
import pyttsx3
from gcsa.google_calendar import GoogleCalendar
from gcsa.event import Event
import tempfile
import sounddevice as sd
import soundfile as sf
import numpy as np
import argparse

# ----------------- Config -----------------
CALENDAR_ID = "primary"
LEAD_MINUTES = 90                 # minutes before event to speak (e.g., 90 for 1.5h early)
WAKE_WORD = "Alexa"
REPEAT_COUNT = 2                 # speak twice for reliability
REPEAT_GAP_SEC = 5
FALLBACK_ALARM_HOUR = 11         # 11:00 AM fallback when no events tomorrow
FALLBACK_ALARM_MINUTE = 0
DEVICE_INDEX = 11                # <-- set to your speaker device index
EARLIEST_EVENT_START_HOUR = 0    # ignore events earlier than this hour
IGNORE_ALL_DAY = True            # skip all-day entries

# ------------- Audio helpers --------------
def find_compatible_rate(device_index, candidate_rates=(48000, 44100, 32000, 24000, 22050)):
    """Find a sample rate the device accepts."""
    dev = sd.query_devices(device_index)
    if dev.get("max_output_channels", 0) <= 0:
        raise RuntimeError(f"Device {device_index} is not an output device: {dev}")
    for r in candidate_rates:
        try:
            sd.check_output_settings(device=device_index, samplerate=r, channels=1, dtype="float32")
            return r
        except Exception:
            continue
    raise RuntimeError(f"No compatible rate found for device {device_index}. "
                       f"Try changing the device’s Default Format in Windows Sound settings (44100 or 48000 Hz).")

def resample_audio(data, orig_sr, target_sr):
    if orig_sr == target_sr:
        return data
    duration = data.shape[0] / orig_sr
    t_old = np.linspace(0, duration, data.shape[0], endpoint=False)
    t_new = np.linspace(0, duration, int(round(duration * target_sr)), endpoint=False)
    out = np.zeros((t_new.size, data.shape[1]), dtype=np.float32)
    for ch in range(data.shape[1]):
        out[:, ch] = np.interp(t_new, t_old, data[:, ch])
    return out

def play_wav_on_device_resampled(wav_path, device_index):
    target_sr = find_compatible_rate(device_index)
    data, sr = sf.read(wav_path, always_2d=True, dtype="float32")
    data = resample_audio(data, sr, target_sr)
    sd.play(data, target_sr, device=device_index, blocking=True)

def speak_to_device(text, device_index, rate=150):
    print(f"[TTS] -> device {device_index}: {text}", flush=True)
    engine = pyttsx3.init()
    engine.setProperty("rate", rate)
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    wav_path = tmp.name
    tmp.close()
    engine.save_to_file(text, wav_path)
    engine.runAndWait()
    play_wav_on_device_resampled(wav_path, device_index)

# ------------- Calendar helpers -----------
def get_first_timed_event_for_date(cal: GoogleCalendar, target_date: date):
    tz = get_localzone()
    day_start = datetime.combine(target_date, datetime.min.time()).replace(tzinfo=tz)
    day_end   = datetime.combine(target_date, datetime.max.time()).replace(tzinfo=tz)

    events = list(cal.get_events(time_min=day_start, time_max=day_end, single_events=True))
    print(f"Found {len(events)} events for {target_date}", flush=True)

    timed = []
    for e in events:
        # include only events with datetime starts (not all-day date objects)
        if isinstance(e, Event) and isinstance(getattr(e, "start", None), datetime):
            if IGNORE_ALL_DAY and getattr(e, "all_day", False):
                continue
            if e.start.hour < EARLIEST_EVENT_START_HOUR:
                continue
            timed.append(e)

    if not timed:
        return None
    timed.sort(key=lambda ev: ev.start)
    return timed[0]

def format_time_for_alexa(dt: datetime) -> str:
    local_dt = dt.astimezone(get_localzone())
    hour = local_dt.hour
    minute = local_dt.minute
    ampm = "AM" if hour < 12 else "PM"
    hour12 = hour % 12 or 12
    if minute == 0:
        return f"{hour12} o clock {ampm}"
    if minute < 10:
        return f"{hour12} oh {minute} {ampm}"
    return f"{hour12} {minute} {ampm}"

def set_alexa_alarm_speech(target_dt: datetime):
    phrase_time = format_time_for_alexa(target_dt)
    command = f"{WAKE_WORD}, set an alarm for {phrase_time}."
    for i in range(REPEAT_COUNT):
        speak_to_device(command, device_index=DEVICE_INDEX, rate=150)
        if i < REPEAT_COUNT - 1:
            time.sleep(REPEAT_GAP_SEC)

# ------------------ Main ------------------
def main():
    try:
        print(f"DEVICE {DEVICE_INDEX} -> {sd.query_devices(DEVICE_INDEX).get('name')}", flush=True)

        cal = GoogleCalendar(
            CALENDAR_ID,
            credentials_path='credentials.json',
            token_path='token.pickle',
            read_only=True
        )

        tz = get_localzone()
        today = datetime.now(tz).date()
        target_day = today + timedelta(days=1)   # look at tomorrow
        print(f"Scanning events for {target_day}", flush=True)

        event = get_first_timed_event_for_date(cal, target_day)

        if event:
            start_dt = event.start.astimezone(tz)
            target_dt = start_dt - timedelta(minutes=LEAD_MINUTES)
            label = f"{event.summary} at {start_dt.isoformat()}"
        else:
            base = datetime.combine(target_day, datetime.min.time()).replace(tzinfo=tz)
            target_dt = base.replace(hour=FALLBACK_ALARM_HOUR, minute=FALLBACK_ALARM_MINUTE)
            label = f"fallback alarm at {target_dt.isoformat()}"

        print(f"Next target: {label}", flush=True)
        print(f"Speaking now for {target_dt}", flush=True)
        set_alexa_alarm_speech(target_dt)
    except Exception as e:
        import traceback
        print("!! Unhandled error:", e, flush=True)
        traceback.print_exc()

# --------------- Debug helper -------------
def debug_alarm(seconds_from_now=15):
    tz = get_localzone()
    target = datetime.now(tz) + timedelta(seconds=seconds_from_now)
    print(f"[DEBUG] Speaking test alarm at {target.isoformat()} in {seconds_from_now} sec", flush=True)
    time.sleep(seconds_from_now)
    set_alexa_alarm_speech(target)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--debug", type=int, nargs="?", const=15,
                        help="Speak a test alarm N seconds from now (default 15) and exit")
    args = parser.parse_args()
    if args.debug:
        print(f"DEVICE {DEVICE_INDEX} -> {sd.query_devices(DEVICE_INDEX).get('name')}", flush=True)
        debug_alarm(args.debug)
    else:
        main()
