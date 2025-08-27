import contextlib
import io

import numpy as np
import sounddevice as sd
import tempfile
import os
from datetime import datetime
from scipy.io.wavfile import write
from birdnetlib.analyzer import Analyzer
from birdnetlib import Recording
from collections import deque

# ───── Setup ─────
SAMPLE_RATE = 48000
CHANNELS = 1
CHUNK_SECONDS = 1           # Capture every 1 second
WINDOW_SECONDS = 3          # Analyze last 3 seconds
MIN_CONFIDENCE = 0.5
LAT = 55.6761               # Denmark
LON = 12.5683
TMP_DIR = "D:/tmp/"			# temp folder for audio files
os.makedirs(TMP_DIR, exist_ok=True)

# Analyzer
analyzer = Analyzer()

# Audio buffer: rolling window of 3 seconds (split into 1s chunks)
rolling_buffer = deque(maxlen=WINDOW_SECONDS)

# Detection history: store last 10 species
detection_history = deque(maxlen=10)

# ───── Get microphone ─────
print("\nAvailable input devices:\n")
input_devices = []
for i, dev in enumerate(sd.query_devices()):
	if dev['max_input_channels'] > 0:
		input_devices.append(i)
		print(f"[{i}] {dev['name']}")
device_index = int(input("\nEnter the device index to use for microphone input: "))
sd.default.device = (device_index, None)
print(f"\n🎙️  Using input device: {sd.query_devices(device_index)['name']}")

# ───── Analyze 3s rolling buffer ─────
def analyze_buffer():
	if len(rolling_buffer) < WINDOW_SECONDS:
		return  # Not enough data yet

	audio = np.concatenate(rolling_buffer, axis=0)
	with tempfile.NamedTemporaryFile(suffix=".wav", dir=TMP_DIR, delete=False) as tmp:
		write(tmp.name, SAMPLE_RATE, audio)
		tmp_path = tmp.name

	try:
		now = datetime.now()
		iso_like = now.strftime("%Y-%m-%d %H:%M:%S")
		rec = Recording(
			analyzer,
			tmp_path,
			lat=LAT,
			lon=LON,
			date=now.date(),
			min_conf=MIN_CONFIDENCE
		)
		with contextlib.redirect_stdout(io.StringIO()):
			rec.analyze()

		for detection in rec.detections:
			bird_en = detection['common_name']
			conf = detection['confidence']
			sci = detection.get('scientific_name')
			print(f"🔊 Detected ({iso_like}): {bird_en} ({conf:.2f})")

			now = datetime.now()

	except Exception as e:
		print(f"❌ Error during detection: {e}")
	finally:
		os.remove(tmp_path)

# ───── Process audio every 1s ─────
def audio_callback(indata, frames, time, status):
	if status:
		print(f"⚠️ Audio status: {status}")
	indata = (indata * 32767).astype(np.int16)
	rolling_buffer.append(indata)
	analyze_buffer()

# ───── Start stream ─────
print("\n🔎 Starting Merlin-style real-time detection...\nPress Ctrl+C to stop.")

with db.mariadb() as db:
	try:
		with sd.InputStream(callback=audio_callback,
							channels=CHANNELS,
							samplerate=SAMPLE_RATE,
							blocksize=SAMPLE_RATE * CHUNK_SECONDS):
			while True:
				sd.sleep(5000)

	except KeyboardInterrupt:
		print("\n🛑 Stopped by user.")
