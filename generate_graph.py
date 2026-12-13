
import requests
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta, timezone

STATION = "8761305"
BASE = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"

today = datetime.now(timezone.utc).date()
yesterday = today - timedelta(days=1)

dates = {
    "begin_date": yesterday.strftime("%Y%m%d"),
    "end_date": today.strftime("%Y%m%d"),
    "station": STATION,
    "time_zone": "lst_ldt",
    "units": "english",
    "datum": "MLLW",
    "format": "json"
}

def get_data(product):
    params = dates.copy()
    params["product"] = product
    response = requests.get(BASE, params=params, timeout=30)
    response.raise_for_status()
    result = response.json()

    if "error" in result:
        raise RuntimeError(result["error"])

    return result.get("data", result.get("predictions", []))

observed = get_data("water_level")
predicted = get_data("predictions")

if not observed:
    raise RuntimeError("NOAA returned no observed water-level data.")

def parse_points(data, value_key):
    times = []
    values = []

    for item in data:
        try:
            times.append(datetime.strptime(
                item["t"], "%Y-%m-%d %H:%M"
            ))
            values.append(float(item[value_key]))
        except (KeyError, ValueError):
            continue

    return times, values

obs_times, obs_values = parse_points(observed, "v")
pred_times, pred_values = parse_points(predicted, "v")

plt.figure(figsize=(14, 7))
plt.plot(pred_times, pred_values, color="blue",
         linewidth=1.8, label="Tide Predictions")
plt.plot(obs_times, obs_values, color="red",
         linewidth=2, label="Observed Water Level")

plt.title("SHELL BEACH, LOUISIANA - WATER LEVEL",
          fontsize=17, fontweight="bold")
plt.xlabel("Local Date and Time")
plt.ylabel("Water Level (feet, MLLW)")
plt.grid(True, alpha=0.3)
plt.legend(loc="upper left")

plt.gca().xaxis.set_major_formatter(
    mdates.DateFormatter("%b %d\n%I %p")
)
plt.gcf().autofmt_xdate()
plt.tight_layout()

plt.savefig("waterlevel.jpg", dpi=180,
            bbox_inches="tight", facecolor="white")
plt.close()

print("Water-level JPG successfully created.")
