import requests
from flask import Flask, render_template, request

app = Flask(__name__)

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
AIR_QUALITY_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"


@app.route("/", methods=["GET", "POST"])
def index():
	city = request.values.get("city", "Pune").strip() or "Pune"
	weather = None
	error = None

	try:
		location_response = requests.get(
			GEOCODING_URL,
			params={"name": city, "count": 1, "language": "en", "format": "json"},
			timeout=10,
		)
		location_response.raise_for_status()
		locations = location_response.json().get("results", [])
		if not locations:
			raise ValueError(f"Could not find a location for {city}.")

		location = locations[0]
		latitude = location["latitude"]
		longitude = location["longitude"]

		weather_response = requests.get(
			WEATHER_URL,
			params={
				"latitude": latitude,
				"longitude": longitude,
				"current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
				"timezone": "auto",
			},
			timeout=10,
		)
		weather_response.raise_for_status()
		current = weather_response.json().get("current", {})

		air_response = requests.get(
			AIR_QUALITY_URL,
			params={
				"latitude": latitude,
				"longitude": longitude,
				"current": "european_aqi,pm2_5",
				"timezone": "auto",
			},
			timeout=10,
		)
		air_response.raise_for_status()
		air_current = air_response.json().get("current", {})

		weather = {
			"temperature": current.get("temperature_2m"),
			"humidity": current.get("relative_humidity_2m"),
			"wind_speed": current.get("wind_speed_10m"),
			"european_aqi": air_current.get("european_aqi"),
			"pm2_5": air_current.get("pm2_5"),
		}
		city = location.get("name", city)
	except (requests.RequestException, ValueError, KeyError) as exc:
		error = str(exc) or "Unable to retrieve weather and air-quality data."

	return render_template("index.html", weather=weather, city=city, error=error)


if __name__ == "__main__":
	app.run(debug=True)
