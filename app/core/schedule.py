from datetime import datetime,timedelta
import os
from dotenv import load_dotenv

load_dotenv()

def within_checkin_time():
    now = datetime.now()

    office_start_time = os.getenv("OFFICE_START","09:30")
    grace_time = os.getenv("GRACE_MINUTES",10)

    hour ,minute = map(int,office_start_time.split(":"))
    office_start = now.replace(hour = hour, minute = minute, second = 0, microsecond = 0)

    grace_end = office_start + timedelta(minutes=int(grace_time))
  

    return now <= grace_end


def within_checkout_time():
    now = datetime.now()

    office_end_time = os.getenv("OFFICE_END", "18:30")
    grace_time = int(os.getenv("CHECKOUT_GRACE", 15))  # ✅ FIXED

    hour, minute = map(int, office_end_time.split(":"))

    office_end = now.replace(hour=hour, minute=minute, second=0, microsecond=0)

    grace_end = office_end + timedelta(minutes=int(grace_time))

    print("Now:", now)
    print("Office End:", office_end)
    print("Grace End:", grace_end)

    return now <= grace_end