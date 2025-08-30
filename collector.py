import time, signal, sqlite3, os
import Adafruit_DHT

SENSOR = Adafruit_DHT.DHT22
PIN = 4
DB_PATH = os.path.join(os.path.dirname(__file__), 'data.db')
SAMPLE_PERIOD = 2.0

running = True

def _stop(sig, frame):
	global running
	running = false
for s in (signal.SIGINT, signal.SIGTERM):
	signal.signal(s, _stop)

def ensure_db():
	conn = sqlite3.connect(DB_PATH)
	conn.execute('''
	CREATE TABLE IF NOT EXISTS READINGS(
		ts INTEGER PRIMARY KEY,
		temp REAL,
		hum REAL
		)
	''')
	conn.commit()
	return conn

def ema(x, prev, alpha = 0.2):
	return x if prev is None else alpha*x + (1 - alpha)*prev

def main():
	conn = ensure_db()
	cur = conn.cursor()
	et,eh = None, None
	next_tick = time.perf_counter()


	while running:
		hum, temp = Adafruit_DHT.read_retry(SENSOR, PIN)
		if hum is not None and temp is not None:
			et,eh = ema(temp, et), ema(hum, eh)
			cur.execute("INSERT INTO readings(ts, temp, hum) VALUES(?,?,?)",
			   	(int(time.time()), et, eh))
			conn.commit()
			print(f"Logged: {et:.1f}* C {eh:.1f}%")
		else:
			print("Sensor Read Error")


		next_tick += SAMPLE_PERIOD
		time.sleep(max(0.0, next_tick - time.perf_counter()))
	conn.close()


if __name__ == "__main__":
	main()
