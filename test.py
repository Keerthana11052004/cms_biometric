from zk import ZK
from datetime import datetime, timedelta

# =============================
# CONFIGURATION
# =============================
DEVICE_IP = '192.168.105.200'   # replace with your MB160 IP
PORT = 4370                     # default port
PASSWORD = 0                    # default device password (change if set)
TIMEOUT = 30                    # seconds

# Fetch punches for the last N days
DAYS_TO_FETCH = 1               # 1 = today, change to 7 for last 7 days

# =============================
# CONNECT TO DEVICE
# =============================
zk = ZK(
    DEVICE_IP,
    port=PORT,
    timeout=TIMEOUT,
    password=PASSWORD,
    force_udp=False,
    ommit_ping=False
)

try:
    conn = zk.connect()
    print("✅ Connected to ESSL MB160\n")

    # =============================
    # FETCH USERS
    # =============================
    users = conn.get_users()
    user_dict = {user.user_id: user.name for user in users}
    print(f"👤 Total Users: {len(users)}\n")

    # =============================
    # FETCH ATTENDANCE LOGS
    # =============================
    attendance_logs = conn.get_attendance()  # fetch all logs

    if not attendance_logs:
        print("⚠️ No punches found in the device.")
    else:
        # Filter logs for last N days
        end_time = datetime.now()
        start_time = end_time - timedelta(days=DAYS_TO_FETCH)
        filtered_logs = [log for log in attendance_logs if start_time <= log.timestamp <= end_time]

        if not filtered_logs:
            print(f"⚠️ No punches found in the last {DAYS_TO_FETCH} day(s).")
        else:
            print(f"🕒 Total punches fetched in last {DAYS_TO_FETCH} day(s): {len(filtered_logs)}\n")

            # Count punches per user
            punch_count = {}

            print("📋 Punch Details:")
            for log in filtered_logs:
                user_id = log.user_id
                timestamp = log.timestamp
                name = user_dict.get(user_id, "Unknown")

                print(f"User ID: {user_id}, Name: {name}, Time: {timestamp}")

                if user_id in punch_count:
                    punch_count[user_id] += 1
                else:
                    punch_count[user_id] = 1

            print("\n📊 Punch Count Per User:")
            for uid, count in punch_count.items():
                print(f"User ID: {uid}, Name: {user_dict.get(uid,'Unknown')}, Total Punches: {count}")

    conn.disconnect()

except Exception as e:
    print("❌ Connection Failed:", e)
