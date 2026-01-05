from zk import ZK
from datetime import datetime
import time
import sys

# =========================
# CONFIGURATION
# =========================
DEVICE_IP = '192.168.105.200'
PORT = 4370
PASSWORD = 0
TIMEOUT = 60
POLL_INTERVAL = 10   # seconds

# =========================
# CONNECT TO DEVICE
# =========================
zk = ZK(
    DEVICE_IP,
    port=PORT,
    timeout=TIMEOUT,
    password=PASSWORD,
    force_udp=False,
    ommit_ping=False
)

last_punch_time = None   # used to avoid duplicate logs

try:
    conn = zk.connect()
    print("✅ Connected to ESSL MB160")
    print("🔄 Polling started (waiting for punches)...\n")

    # -------------------------
    # Load users
    # -------------------------
    users = conn.get_users()
    user_map = {u.user_id: u.name for u in users}

    print(f"👤 Users Loaded: {len(users)}")
    print("-----------------------------------")

    while True:
        try:
            logs = conn.get_attendance()

            for log in logs:
                punch_time = log.timestamp

                # show only NEW punches
                if last_punch_time is None or punch_time > last_punch_time:
                    user_id = log.user_id
                    name = user_map.get(user_id, "Unknown")

                    print(
                        f"🟢 PUNCH DETECTED | "
                        f"UserID: {user_id} | "
                        f"Name: {name} | "
                        f"Time: {punch_time}"
                    )

                    last_punch_time = punch_time

            time.sleep(POLL_INTERVAL)

        except Exception as e:
            print("⚠️ Polling error:", e)
            time.sleep(5)

except KeyboardInterrupt:
    print("\n🛑 Polling stopped by user")

except Exception as e:
    print("❌ Connection failed:", e)

finally:
    try:
        conn.disconnect()
    except:
        pass
    sys.exit()
