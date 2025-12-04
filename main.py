import os
import json
import requests
from flask import Flask, jsonify
from dotenv import load_dotenv
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import valkey  

load_dotenv()
API_KEY = os.getenv("WEATHER_API_KEY")

app = Flask(__name__)
cache = valkey.Valkey(host='localhost', port=6379, db=0)

# Rate limiter: 10 requests per minute per IP
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["5 per minute"]
)

@app.route('/weather/<city>', methods=['GET'])
def get_weather(city):
    
    cached_data = cache.get(city)
    
    if cached_data:
        print(f" Fetching {city} from Valkey Cache")
        return jsonify(json.loads(cached_data))

    # Visual Crossing
    print(f"☁️ Fetching {city} from Real API")
    base_url = "https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services/timeline"
    url = f"{base_url}/{city}?unitGroup=metric&key={API_KEY}&contentType=json"
    
    try:
        response = requests.get(url)
        response.raise_for_status()#
        data = response.json()
        
       
        cache.setex(city, 43200, json.dumps(data))
        
        return jsonify(data)
        
    except requests.exceptions.HTTPError as e:
        return jsonify({"error": str(e)}), response.status_code
    except Exception as e:
        return jsonify({"error": "Internal Server Error"}), 500

if __name__ == '__main__':
    app.run(debug=True)