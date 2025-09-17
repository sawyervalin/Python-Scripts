# Alexa Calendar Alarm (Display Repo)

> Demo code that sets an Alexa alarm **N minutes before** the first Google Calendar event **tomorrow** by speaking a voice command from your computer’s speaker to a nearby Echo.  
> **This repo is for demonstration/learning only — not a supported product.**

## How it works
- Python uses `google-calendar-simple-api (gCSA)` to read events.
- Text is synthesized with `pyttsx3` → saved to WAV → played out a **specific audio device** (e.g., a USB speaker near your Echo).
- The Echo hears: “Alexa, set an alarm for six thirty A M.”

## Features
- Lead time configurable via `LEAD_MINUTES` (e.g., 90 = 1.5 hours early)
- Fallback alarm (default 11:00 AM) if no events tomorrow
- Auto-resampling to match your speaker’s sample rate
- `--debug N` flag to speak a test alarm in N seconds (no calendar needed)

Notes:

Designed for a personal Google account with OAuth Desktop app credentials.

Add yourself as a Test user on the OAuth consent screen and use calendar.readonly scope.

Works best when the PC is logged in and the speaker is ~6–12 inches from the Echo.

Disclaimer

This is a demonstration repo. No warranty. Not affiliated with Amazon or Google.

MIT License

Copyright (c) 2025 Sawyer Valin

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
