from zk import ZK
from datetime import datetime
import time

# =============================
# CONFIG
# =============================
DEVICE_IP = '192.168.105.200'
PORT = 4370
PASSWORD = 0
TIMEOUT = 30
POLL_INTERVAL = 10   # seconds

# =============================
# CONNECT
# =============================
zk = ZK(
    DEVICE_IP,
    port=PORT,
    timeout=TIMEOUT,
    password=PASSWORD,
    force_udp=False,
    ommit_ping=False
)

last_seen_time = None  # to avoid duplicate logs

try:
    conn = zk.connect()
    print("✅ Connected to ESSL MB160")
    print("👂 Listening for punches...\n")

    # Load users
    users = conn.get_users()
    user_dict = {u.user_id: u.name for u in users}
    print(f"👤 Users Loaded: {len(users)}\n")

    while True:
        try:
            logs = conn.get_attendance()

            for log in logs:
                punch_time = log.timestamp

                # Show only NEW punches
                if last_seen_time is None or punch_time > last_seen_time:
                    print(
                        f"🟢 NEW PUNCH | "
                        f"UserID: {log.user_id} | "
                        f"Name: {user_dict.get(log.user_id, 'Unknown')} | "
                        f"Time: {punch_time}"
                    )
                    last_seen_time = punch_time

            time.sleep(POLL_INTERVAL)

        except Exception as e:
            print("⚠️ Error while reading punches:", e)
            time.sleep(5)

except Exception as e:
    print("❌ Connection Failed:", e)

finally:
    try:
        conn.disconnect()
    except:
        pass
