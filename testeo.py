import time
import datetime
import pytz

timestamp_ms = 1739374949938
timestamp_sec = timestamp_ms / 1000
print(f"Timestamp (seconds): {timestamp_sec}")
print(f"time.gmtime() result (UTC): {time.gmtime(timestamp_sec)}")

time_given_str = '2025-2-12 15:42:29'
time_given_str = ' '.join(time_given_str.split())
date_format = '%Y-%m-%d %H:%M:%S'

# Parse the string as a naive datetime object
naive_datetime = datetime.datetime.strptime(time_given_str, date_format)
print(f"Naive datetime object (local interpretation): {naive_datetime}")

# Make the datetime object timezone-aware, explicitly setting it to UTC
utc_timezone = pytz.utc
utc_datetime = utc_timezone.localize(naive_datetime)
print(f"UTC datetime object: {utc_datetime}")

# Now convert this UTC-aware datetime object to a Unix timestamp using .timestamp()
utc_timestamp_from_string = utc_datetime.timestamp()
print(f"Timestamp from UTC datetime object: {utc_timestamp_from_string}")
print(f"Original timestamp (seconds): {timestamp_sec}")