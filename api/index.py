import os
import requests
from flask import Flask, request, jsonify
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

@app.route('/api/route', methods=['GET'])
def get_route():
    try:
        start_lon = request.args.get('start_lon')
        start_lat = request.args.get('start_lat')
        end_lon = request.args.get('end_lon')
        end_lat = request.args.get('end_lat')

        if not all([start_lon, start_lat, end_lon, end_lat]):
            return jsonify({"error": "Missing required query parameters"}), 400
        
        coordinates = [[float(start_lon), float(start_lat)], [float(end_lon), float(end_lat)]]
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid coordinate format"}), 400

    api_key = os.getenv('ORS_API_KEY')
    if not api_key:
        return jsonify({"error": "ORS_API_KEY not found in environment variables"}), 500

    headers = {
        'Authorization': api_key,
        'Content-Type': 'application/json'
    }
    
    body = {
        "coordinates": coordinates
    }
    
    # --- THIS URL IS THE FIX. IT ASKS FOR THE SIMPLE POLYLINE STRING ---
    ors_url = "https://api.openrouteservice.org/v2/directions/driving-car/polyline"

    try:
        response = requests.post(ors_url, json=body, headers=headers)
        response.raise_for_status()
        data = response.json()
        
        # --- THIS LINE IS THE FIX. IT CORRECTLY READS THE NEW RESPONSE ---
        polyline = data.get("routes", [{}])[0].get("geometry")

        if not polyline:
            return jsonify({"error": "Could not extract polyline from ORS response"}), 500

        return jsonify({
            "polyline": polyline,
            "risk_score": 0.3
        })

    except requests.exceptions.RequestException as e:
        return jsonify({"error": str(e)}), 500
    except Exception as e:
        return jsonify({"error": "Could not parse response from ORS"}), 500

if __name__ == '__main__':
    app.run(debug=True)