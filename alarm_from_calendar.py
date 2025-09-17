import time
from datetime import datetime, timedelta
from dateutil import tz
from tzlocal import get_localzone
import pyttsx3
from speaker_utils import speak_to_specific_device
from gcsa.google_calendar import GoogleCalendar
from gcsa.event import Event

# Config
CALENDAR_ID = "primary"  # or a specific calendar email
LEAD_MINUTES = 1       # speak to Alexa this many minutes before start
WAKE_WORD = "Alexa"
REPEAT_COUNT = 2         # speak twice for safety
REPEAT_GAP_SEC = 5

# Optional filters
EARLIEST_EVENT_START_HOUR = 5   # ignore events that start before this hour
IGNORE_ALL_DAY = True

def local_now():
    return datetime.now(tz=get_localzone())

def get_first_timed_event_today(cal: GoogleCalendar):
    today = local_now().date()
    start = datetime.combine(today, datetime.min.time()).replace(tzinfo=get_localzone())
    end = datetime.combine(today, datetime.max.time()).replace(tzinfo=get_localzone())
    events = list(cal.get_events(time_min=start, time_max=end, single_events=True))
    # Keep only timed events
    timed = []
    for e in events:
        if isinstance(e, Event):
            # gCSA sets e.start or e.start.date; we only want datetime starts
            if hasattr(e, "start") and isinstance(e.start, datetime):
                if IGNORE_ALL_DAY and hasattr(e, "all_day") and e.all_day:
                    continue
                if e.start.hour < EARLIEST_EVENT_START_HOUR:
                    continue
                timed.append(e)
    if not timed:
        return None
    timed.sort(key=lambda e: e.start)
    return timed[0]

def format_time_for_alexa(dt: datetime) -> str:
    # Convert to local time and build a natural phrase
    local_dt = dt.astimezone(get_localzone())
    hour = local_dt.hour
    minute = local_dt.minute
    ampm = "AM" if hour < 12 else "PM"
    hour12 = hour % 12
    if hour12 == 0:
        hour12 = 12
    if minute == 0:
        minute_phrase = "o clock"
        # Alexa accepts both “seven o clock” and “seven A M”
        return f"{hour12} {minute_phrase} {ampm}"
    if minute < 10:
        minute_phrase = f"oh {minute}"
    else:
        minute_phrase = f"{minute}"
    return f"{hour12} {minute_phrase} {ampm}"

def speak(engine: pyttsx3.Engine, text: str):
    engine.say(text)
    engine.runAndWait()

def set_alexa_alarm_speech(target_dt: datetime):
    phrase_time = format_time_for_alexa(target_dt)
    # Example: “Alexa, set an alarm for seven fifteen A M.”
    command = f"{WAKE_WORD}, set an alarm for {phrase_time}."
    engine = pyttsx3.init()
    # Tune voice for clarity
    engine.setProperty("rate", 150)     # try 140 to 170 based on your Echo
    engine.setProperty("volume", 1.0)
    # Small priming utterance can improve wake reliability
    for i in range(REPEAT_COUNT):
        speak(engine, command)
        if i < REPEAT_COUNT - 1:
            time.sleep(REPEAT_GAP_SEC)

def main():
    cal = GoogleCalendar(CALENDAR_ID, credentials_path="credentials.json", token_path="token.pickle")
    event = get_first_timed_event_today(cal)
    if not event:
        print("No suitable event found for today.")
        return

    start_dt = event.start.astimezone(get_localzone())
    target_dt = start_dt - timedelta(minutes=LEAD_MINUTES)
    now = local_now()

    # If the target time is already past, you can choose to speak now or skip
    if target_dt <= now:
        print(f"Target time {target_dt} is in the past. Speaking now.")
        set_alexa_alarm_speech(start_dt - timedelta(minutes=LEAD_MINUTES // 2))
        return

    wait_seconds = (target_dt - now).total_seconds()
    print(f"Next event: {event.summary} at {start_dt.isoformat()}")
    print(f"Speaking at {target_dt.isoformat()} after waiting {int(wait_seconds)} seconds.")
    try:
        time.sleep(wait_seconds)
    except KeyboardInterrupt:
        print("Canceled.")
        return

    set_alexa_alarm_speech(target_dt)

if __name__ == "__main__":
    main()