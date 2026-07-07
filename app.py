from flask import Flask, render_template, request, jsonify, send_from_directory, abort
import json
import os
from urllib.request import urlopen, Request
from urllib.error import URLError

try:
    import requests  # Optional; we'll fallback to urllib if unavailable
except ImportError:
    requests = None
from datetime import datetime, timedelta

app = Flask(__name__, template_folder='.', static_folder='.', static_url_path='')

# Basic security configuration
app.config['SECRET_KEY'] = 'smartcrop-secret-key-2024'  # Change this in production
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Chatbot Endpoint
@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    message = data.get('message', '').lower()
    
    if 'yield' in message or 'predict' in message:
        response = "To predict crop yield, go to the <a href='predict.html'>Predict</a> page. You'll need to enter details like soil type, pH, and rainfall."
    elif 'contact' in message or 'support' in message:
        response = "You can reach our support team on the <a href='contact.html'>Contact</a> page."
    elif 'weather' in message or 'season' in message:
        response = "We use real-time weather data for predictions. Navigate to the Predict page to see how weather affects your crop."
    elif 'hello' in message or 'hi' in message:
        response = "Hello! I'm the SmartCrop assistant. How can I help you today?"
    else:
        response = "I'm not sure about that. Try asking about 'yield prediction', 'weather', or 'contacting support'."
    
    return jsonify({"response": response})


# Input validation functions
def validate_crop_input(data):
    """Validate crop prediction input data"""
    errors = []
    
    crop_type = (data.get('crop_type') or data.get('crop-type') or '').strip().lower()
    if not crop_type:
        errors.append("Crop type is required")
    
    try:
        soil_ph = float(data.get('soil_ph') or data.get('soil-ph') or 7)
        if not (0 <= soil_ph <= 14):
            errors.append("Soil pH must be between 0 and 14")
    except (TypeError, ValueError):
        errors.append("Invalid soil pH value")
    
    try:
        fertilizer = float(data.get('fertilizer') or 0)
        if fertilizer < 0:
            errors.append("Fertilizer amount cannot be negative")
    except (TypeError, ValueError):
        errors.append("Invalid fertilizer value")
    
    try:
        rainfall = float(data.get('rainfall') or 0)
        if rainfall < 0:
            errors.append("Rainfall cannot be negative")
    except (TypeError, ValueError):
        errors.append("Invalid rainfall value")
    
    try:
        temperature = float(data.get('temperature') or 25)
        if not (-50 <= temperature <= 60):
            errors.append("Temperature must be between -50°C and 60°C")
    except (TypeError, ValueError):
        errors.append("Invalid temperature value")
    
    return errors

def validate_weather_input(data):
    """Validate weather API input data"""
    errors = []
    
    try:
        lat = float(data.get('latitude', 0))
        if not (-90 <= lat <= 90):
            errors.append("Latitude must be between -90 and 90")
    except (TypeError, ValueError):
        errors.append("Invalid latitude format")
    
    try:
        lon = float(data.get('longitude', 0))
        if not (-180 <= lon <= 180):
            errors.append("Longitude must be between -180 and 180")
    except (TypeError, ValueError):
        errors.append("Invalid longitude format")
    
    return errors

# Home route
@app.route('/')
def home():
    return render_template('index.html')

# Features page route
@app.route('/features')
def features():
    return render_template('features.html')

# Predict page (form)
@app.route('/predict')
def predict_page():
    return render_template('predict.html')



# Insights page route
@app.route('/insights')
def insights():
    return render_template('insights.html')

# Contact page route
@app.route('/contact')
def contact():
    return render_template('contact.html')

# Prediction API (dummy for weather)
@app.route('/predict_api', methods=['POST'])
def predict_api():
    data = request.form or request.get_json(silent=True) or {}
    
    try:
        humidity = float(data.get('humidity', 0))
        if not (0 <= humidity <= 100):
            return jsonify({"error": "Humidity must be between 0 and 100"}), 400
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid humidity value"}), 400

    # Simple dummy logic (replace with ML model later)
    predicted_temp = 20 + (humidity * 0.1)

    return jsonify({
        "humidity": humidity,
        "predicted_temperature": round(predicted_temp, 2),
        "status": "success"
    })

# Crop Recommendation page
@app.route('/crop')
def crop_page():
    # Note: crop.html doesn't exist yet, redirect to predict page for now
    return render_template('predict.html')

# Crop Recommendation API
@app.route('/crop_recommend', methods=['POST'])
def crop_recommend():
    data = request.form or request.get_json(silent=True) or {}
    
    soil_type = data.get('soil_type', '').strip().lower()
    if not soil_type:
        return jsonify({"error": "Soil type is required"}), 400
    
    try:
        area = float(data.get('area', 0))
        if area <= 0:
            return jsonify({"error": "Area must be greater than 0"}), 400
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid area value"}), 400

    # Sample dataset (expand later)
    crop_data = {
        "clay": [
            {"crop": "Wheat", "days": 120},
            {"crop": "Rice", "days": 150}
        ],
        "sandy": [
            {"crop": "Groundnut", "days": 110},
            {"crop": "Millets", "days": 90}
        ],
        "loamy": [
            {"crop": "Sugarcane", "days": 300},
            {"crop": "Vegetables", "days": 80}
        ],
        "black": [
            {"crop": "Cotton", "days": 160},
            {"crop": "Soybean", "days": 130}
        ]
    }

    # Get crops for soil type
    crops = crop_data.get(soil_type.lower(), [])

    if not crops:
        return jsonify({"error": "Soil type not found, try clay/sandy/loamy/black"})

    # Attach area info (dummy yield calc: area * 100 units per crop cycle)
    for crop in crops:
        crop["estimated_yield"] = f"{area * 100} kg (approx)"

    return jsonify({
        "soil_type": soil_type,
        "area": area,
        "recommended_crops": crops
    })


# API to serve location data
@app.route('/api/locations')
def get_locations():
    try:
        # Use absolute path or relative to app root
        file_path = os.path.join(os.path.dirname(__file__), 'locations.json')
        if not os.path.exists(file_path):
            return jsonify({"error": "Locations data not found"}), 404
            
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return jsonify(data)
    except Exception as e:
        print(f"Error loading locations: {e}")
        return jsonify({"error": "Failed to load location data"}), 500

# Serve static files (CSS/JS/images) from project root for normal website-like URLs

@app.route('/<path:filename>')
def serve_static(filename: str):
    allowed_exts = (
        '.css', '.js', '.png', '.jpg', '.jpeg', '.svg', '.ico', '.webp', '.map'
    )
    file_l = filename.lower()
    if any(file_l.endswith(ext) for ext in allowed_exts):
        full_path = os.path.join(app.static_folder, filename)
        if os.path.isfile(full_path):
            # Serve directly from the project folder
            directory = os.path.dirname(full_path) or '.'
            basename = os.path.basename(full_path)
            return send_from_directory(directory, basename)
    return abort(404)


# Yield Prediction API (mirrors front-end logic)
@app.route('/yield_predict', methods=['POST'])
def yield_predict():
    # Accept both form-encoded and JSON
    if request.is_json:
        data = request.get_json(silent=True) or {}
    else:
        data = request.form or {}
    
    # Validate input data
    validation_errors = validate_crop_input(data)
    if validation_errors:
        return jsonify({"error": "Validation failed", "details": validation_errors}), 400

    def clamp(value, min_v, max_v, fallback):
        try:
            v = float(value)
        except (TypeError, ValueError):
            return fallback
        return max(min_v, min(max_v, v))

    crop_type = (data.get('crop_type') or data.get('crop-type') or '').strip().lower()
    soil_ph = clamp(data.get('soil_ph') or data.get('soil-ph'), 0, 14, 7)
    fertilizer = clamp(data.get('fertilizer'), 0, 10000, 0)
    rainfall = clamp(data.get('rainfall'), 0, 5000, 0)
    temperature = clamp(data.get('temperature'), -50, 60, 25)

    base_by_crop = {
        "wheat": 3.5,
        "rice": 4.2,
        "corn": 5.8,
        "soybean": 2.8,
        "potato": 20,
        "tomato": 35,
        "cotton": 2.2
    }
    avg_by_crop = {
        "wheat": 3.2,
        "rice": 4.0,
        "corn": 5.5,
        "soybean": 2.5,
        "potato": 18,
        "tomato": 32,
        "cotton": 2.0
    }

    base = base_by_crop.get(crop_type, 3)

    ph_factor = max(0.6, 1 - ((soil_ph - 6.5) / 2.2) ** 2)
    fert_factor_raw = 0.7 + 0.55 * (1 - (2.718281828 ** (-fertilizer / 180)))
    fert_factor = min(1.25, max(0.6, fert_factor_raw))
    rain_factor = max(0.6, 1 - abs(rainfall - 900) / 2200)

    if temperature < 15:
        temp_factor = 0.85
    elif temperature > 35:
        temp_factor = 0.8
    elif temperature < 18 or temperature > 30:
        temp_factor = 0.93
    else:
        temp_factor = 1

    predicted_yield = round(base * ph_factor * fert_factor * rain_factor * temp_factor, 2)

    # comparison text
    avg = avg_by_crop.get(crop_type, 3)
    if predicted_yield > avg * 1.1:
        comparison = 'above average'
    elif predicted_yield < avg * 0.9:
        comparison = 'below average'
    else:
        comparison = 'average'

    # suitability score (0-100)
    suitability_score = int(max(0, min(100, ph_factor * fert_factor * rain_factor * temp_factor * 100)))

    factors = {
        "ph": round(ph_factor, 3),
        "fert": round(fert_factor, 3),
        "rain": round(rain_factor, 3),
        "temp": round(temp_factor, 3)
    }

    # Recommendations
    recommendations = []
    if ph_factor < 0.85:
        recommendations.append('Soil pH may be suboptimal; consider liming or sulfur based on test results.')
    if fert_factor < 1.0:
        recommendations.append('Fertilizer rate may be low; tune dose and timing for the crop.')
    else:
        recommendations.append('Fertilizer usage looks appropriate; maintain current practice.')
    if rain_factor < 0.9:
        recommendations.append('Rainfall may be limiting; consider irrigation or moisture conservation.')
    if temp_factor < 0.9:
        recommendations.append('Temperature may be suboptimal; adjust planting window if possible.')
    if not recommendations:
        recommendations.append('Conditions look favorable; focus on pest, weed, and disease management.')

    return jsonify({
        "predicted_yield": predicted_yield,
        "baseline": round(base, 2),
        "comparison": comparison,
        "suitability_score": suitability_score,
        "factors": factors,
        "recommendations": recommendations
    })


# Weather API proxy: gets simple rainfall/temperature using Open-Meteo
@app.route('/weather_api', methods=['POST'])
def weather_api():
    data = request.get_json(silent=True) or request.form or {}
    
    # Validate input data
    validation_errors = validate_weather_input(data)
    if validation_errors:
        return jsonify({"error": "Validation failed", "details": validation_errors}), 400
    
    lat = float(data.get('latitude', 0))
    lon = float(data.get('longitude', 0))

    # Determine the request source to tailor the response
    # The 'predict' page sends a 'source' field, the 'weather' page does not.
    request_source = data.get('source', 'weather_page')

    try:
        if request_source == 'predict_page':
            # Use Historical Data (last ~1 year) for accurate annual stats
            today = datetime.now()
            end_date = (today - timedelta(days=7)).strftime('%Y-%m-%d')
            start_date = (today - timedelta(days=372)).strftime('%Y-%m-%d')
            
            url = (
                "https://archive-api.open-meteo.com/v1/archive"
                f"?latitude={lat}&longitude={lon}"
                f"&start_date={start_date}&end_date={end_date}"
                "&daily=temperature_2m_mean,precipitation_sum"
                "&timezone=auto"
            )
        else:
            # Detailed request for the weather page
            url = (
                "https://api.open-meteo.com/v1/forecast"
                f"?latitude={lat}&longitude={lon}"
                "&current=temperature_2m,relative_humidity_2m,weather_code,pressure_msl,wind_speed_10m,uv_index"
                "&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum"
                "&timezone=auto&forecast_days=7"
            )

        headers = {
            'User-Agent': 'SmartCrop/1.0 (Educational Project; contact: smartcrop@example.com)'
        }

        if requests is not None:
            resp = requests.get(url, headers=headers, timeout=15)
            resp.raise_for_status()
            j = resp.json()
        else:
            req = Request(url, headers=headers)
            with urlopen(req, timeout=15) as r:
                j = json.loads(r.read().decode('utf-8'))

        if request_source == 'predict_page':
            daily = j.get('daily', {})
            rain_list = daily.get('precipitation_sum') or []
            temp_list = daily.get('temperature_2m_mean') or []
            
            valid_rain = [r for r in rain_list if r is not None]
            valid_temp = [t for t in temp_list if t is not None]
            
            # Annual sum and Average temp
            rainfall_annual = sum(valid_rain) if valid_rain else 900
            avg_temp = sum(valid_temp) / len(valid_temp) if valid_temp else 25

            return jsonify({
                "rainfall_mm_year": round(rainfall_annual, 0),
                "temperature_c": round(avg_temp, 1),
                "source": "open-meteo-historical-1year"
            })
        else:
            # Return the full, detailed data for the weather page
            if not j.get('current') or not j.get('daily'):
                raise ValueError("Incomplete data from weather API for weather page")
            return jsonify(j)

    except (Exception, URLError) as e:
        # Fallback heuristic if API fails
        print(f"Weather API error: {e}")  # Log error for debugging
        return jsonify({
            "error": str(e),
            "source": "error_debug"
        }), 500


# API to save a prediction result to a user's profile (simulated with a JSON file)
@app.route('/save_prediction', methods=['POST'])
def save_prediction():
    data = request.get_json(silent=True)
    if not data or 'user_email' not in data or 'prediction_data' not in data:
        return jsonify({"status": "error", "message": "Invalid data provided"}), 400

    user_email = data['user_email']
    prediction_data = data['prediction_data']
    
    # Use a simple JSON file as a mock database
    db_file = 'user_predictions.json'
    
    try:
        # Read existing data
        if os.path.exists(db_file):
            with open(db_file, 'r') as f:
                all_predictions = json.load(f)
        else:
            all_predictions = {}

        # Append new prediction for the user
        if user_email not in all_predictions:
            all_predictions[user_email] = []
        
        all_predictions[user_email].append(prediction_data)

        # Write back to the file
        with open(db_file, 'w') as f:
            json.dump(all_predictions, f, indent=2)
            
        return jsonify({"status": "success", "message": "Prediction saved successfully"})
    except Exception as e:
        print(f"Error saving prediction: {e}")
        return jsonify({"status": "error", "message": "Could not save prediction due to a server error"}), 500

# Add missing route for login page
@app.route('/login')
def login():
    return render_template('login.html')

# Add missing route for home page (alternative to root)
@app.route('/home')
def home_page():
    return render_template('home.html')

# Health check endpoint
@app.route('/health')
def health_check():
    return jsonify({
        "status": "healthy",
        "service": "SmartCrop API",
        "version": "1.0.0",
        "timestamp": "2024-09-20T20:47:00Z"
    })

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500

@app.errorhandler(413)
def too_large(error):
    return jsonify({"error": "File too large"}), 413

if __name__ == "__main__":
    # Run with better configuration
    app.run(debug=True, host='127.0.0.1', port=5000, threaded=True)
