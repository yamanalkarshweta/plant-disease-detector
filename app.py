from flask import Flask, request, render_template_string
from PIL import Image
import io
import colorsys
import json
from datetime import datetime
import os

app = Flask(__name__)

# File to store analysis history
history_file = "analysis_history.json"

# Disease database for specific advice
disease_database = {
    "yellow": {
        "name": "Nutrient Deficiency or Nitrogen Lack",
        "treatment": "🌱 Apply balanced fertilizer (NPK 10-10-10) every 2 weeks\n💧 Ensure proper watering schedule\n☀️ Provide adequate sunlight",
        "prevention": "Regular soil testing every 3 months\nFollow proper fertilization schedule\nMaintain consistent watering routine"
    },
    "brown": {
        "name": "Overwatering, Fungal Infection, or Sun Scorch",
        "treatment": "💧 Reduce watering frequency\n🌬️ Improve air circulation\n🍄 Apply organic fungicide if needed\n✂️ Remove affected leaves",
        "prevention": "Water only when top 1-2 inches soil is dry\nEnsure proper drainage in pots\nAvoid watering leaves directly\nProvide afternoon shade if needed"
    },
    "wilting": {
        "name": "Underwatering or Root Issues",
        "treatment": "💧 Water thoroughly until water drains out\n🌿 Check root health\n🏺 Repot if root-bound",
        "prevention": "Establish regular watering schedule\nUse moisture meter for accuracy\nMulch to retain soil moisture"
    },
    "spots": {
        "name": "Bacterial or Fungal Leaf Spot",
        "treatment": "✂️ Remove infected leaves immediately\n🍄 Apply copper-based fungicide\n🚫 Avoid overhead watering",
        "prevention": "Space plants properly for air circulation\nWater at base of plant\nKeep leaves dry"
    }
}

# HTML Template with enhanced design
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🌿 AI Plant Disease Detector</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 700px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
            animation: slideIn 0.5s ease-out;
        }
        
        @keyframes slideIn {
            from {
                opacity: 0;
                transform: translateY(-20px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
        
        .header {
            background: linear-gradient(135deg, #4CAF50 0%, #45a049 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }
        
        .header h1 {
            font-size: 2em;
            margin-bottom: 10px;
        }
        
        .header p {
            font-size: 1em;
            opacity: 0.9;
        }
        
        .content {
            padding: 30px;
        }
        
        .upload-area {
            border: 2px dashed #4CAF50;
            border-radius: 15px;
            padding: 40px;
            text-align: center;
            background: #f9f9f9;
            margin-bottom: 20px;
            transition: all 0.3s;
        }
        
        .upload-area:hover {
            border-color: #45a049;
            background: #f0f8ff;
        }
        
        .file-input {
            display: none;
        }
        
        .file-label {
            background: #4CAF50;
            color: white;
            padding: 12px 30px;
            border-radius: 50px;
            cursor: pointer;
            display: inline-block;
            margin: 10px 0;
            transition: transform 0.2s;
            font-size: 16px;
        }
        
        .file-label:hover {
            background: #45a049;
            transform: scale(1.05);
        }
        
        button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 12px 40px;
            border: none;
            border-radius: 50px;
            cursor: pointer;
            font-size: 16px;
            font-weight: bold;
            margin-top: 15px;
            transition: all 0.3s;
        }
        
        button:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(0,0,0,0.2);
        }
        
        button:active {
            transform: translateY(0);
        }
        
        .result {
            margin-top: 30px;
            padding: 20px;
            border-radius: 15px;
            animation: fadeIn 0.5s;
        }
        
        @keyframes fadeIn {
            from {
                opacity: 0;
                transform: translateY(20px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
        
        .healthy {
            background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%);
            color: #155724;
            border-left: 5px solid #28a745;
        }
        
        .moderate {
            background: linear-gradient(135deg, #fff3cd 0%, #ffeaa7 100%);
            color: #856404;
            border-left: 5px solid #ffc107;
        }
        
        .attention {
            background: linear-gradient(135deg, #f8d7da 0%, #f5c6cb 100%);
            color: #721c24;
            border-left: 5px solid #dc3545;
        }
        
        .result h2 {
            margin-bottom: 15px;
            font-size: 1.5em;
        }
        
        .result p {
            line-height: 1.6;
            margin-bottom: 10px;
        }
        
        .advice-box {
            background: rgba(255,255,255,0.8);
            padding: 15px;
            border-radius: 10px;
            margin-top: 15px;
        }
        
        .advice-box strong {
            display: block;
            margin-bottom: 8px;
            font-size: 1.1em;
        }
        
        .history-section {
            margin-top: 30px;
            padding-top: 20px;
            border-top: 2px solid #eee;
        }
        
        .history-section h3 {
            color: #333;
            margin-bottom: 15px;
        }
        
        .history-item {
            background: #f8f9fa;
            padding: 10px;
            margin: 10px 0;
            border-radius: 8px;
            font-size: 0.9em;
        }
        
        .footer {
            background: #f8f9fa;
            padding: 20px;
            text-align: center;
            color: #666;
            font-size: 0.85em;
        }
        
        .loading {
            display: none;
            text-align: center;
            margin-top: 20px;
        }
        
        .spinner {
            border: 3px solid #f3f3f3;
            border-top: 3px solid #4CAF50;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 0 auto;
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        
        @media (max-width: 600px) {
            .container {
                margin: 10px;
            }
            
            .header h1 {
                font-size: 1.5em;
            }
            
            .content {
                padding: 20px;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🌿 AI Plant Disease Detector</h1>
            <p>Upload a leaf photo to check plant health instantly</p>
        </div>
        
        <div class="content">
            <div class="upload-area">
                <form action="/predict" method="post" enctype="multipart/form-data" id="uploadForm">
                    <input type="file" name="file" id="fileInput" accept="image/*" class="file-input" required>
                    <label for="fileInput" class="file-label">📸 Choose Leaf Photo</label>
                    <br>
                    <div id="fileName" style="margin: 10px 0; color: #666; font-size: 0.9em;"></div>
                    <button type="submit">🔍 Analyze Plant Health</button>
                </form>
            </div>
            
            <div class="loading" id="loading">
                <div class="spinner"></div>
                <p style="margin-top: 10px;">Analyzing your plant...</p>
            </div>
            
            {% if prediction %}
            <div class="result {{ result_class }}">
                <h2>{{ prediction }}</h2>
                <p>{{ advice }}</p>
                {% if detailed_advice %}
                <div class="advice-box">
                    <strong>📋 Detailed Treatment Plan:</strong>
                    <p>{{ detailed_advice.treatment }}</p>
                    <strong>🛡️ Prevention Tips:</strong>
                    <p>{{ detailed_advice.prevention }}</p>
                </div>
                {% endif %}
            </div>
            {% endif %}
            
            {% if history %}
            <div class="history-section">
                <h3>📊 Recent Analyses</h3>
                {% for item in history %}
                <div class="history-item">
                    <strong>{{ item.timestamp }}</strong><br>
                    📷 {{ item.filename }}<br>
                    🌿 Result: {{ item.result }}
                </div>
                {% endfor %}
            </div>
            {% endif %}
        </div>
        
        <div class="footer">
            💡 Tip: Take a clear, well-lit photo of a leaf for best results<br>
            🔬 Uses AI color analysis to detect plant health issues
        </div>
    </div>
    
    <script>
        // Show filename when selected
        document.getElementById('fileInput').addEventListener('change', function(e) {
            const fileName = e.target.files[0]?.name || 'No file selected';
            document.getElementById('fileName').textContent = fileName;
        });
        
        // Show loading animation on form submit
        document.getElementById('uploadForm').addEventListener('submit', function() {
            document.getElementById('loading').style.display = 'block';
        });
    </script>
</body>
</html>
'''

def save_to_history(filename, result, status):
    """Save analysis results to history file"""
    history = []
    try:
        if os.path.exists(history_file):
            with open(history_file, 'r') as f:
                history = json.load(f)
    except:
        pass
    
    history.append({
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "filename": filename,
        "result": result,
        "status": status
    })
    
    # Keep only last 10 records
    history = history[-10:]
    
    try:
        with open(history_file, 'w') as f:
            json.dump(history, f, indent=2)
    except:
        pass

def load_history():
    """Load analysis history"""
    try:
        if os.path.exists(history_file):
            with open(history_file, 'r') as f:
                return json.load(f)
    except:
        pass
    return []

def get_detailed_advice(avg_r, avg_g, avg_b, is_green, is_vibrant):
    """Provide specific advice based on color analysis"""
    
    # Calculate color ratios
    total = avg_r + avg_g + avg_b
    if total == 0:
        return None
    
    green_ratio = avg_g / total
    red_ratio = avg_r / total
    
    # Check for specific conditions
    if not is_green:
        if red_ratio > 0.5:
            return disease_database["brown"]
        elif avg_g < 100 and avg_r > 100:
            return disease_database["yellow"]
        elif avg_b > avg_g and avg_b > avg_r:
            return disease_database["spots"]
    
    if is_green and not is_vibrant:
        return disease_database["wilting"]
    
    return None

def analyze_plant(image_data, filename):
    """Advanced plant health analysis"""
    try:
        # Open and process image
        img = Image.open(io.BytesIO(image_data))
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Resize for faster processing
        img.thumbnail((200, 200))
        pixels = list(img.getdata())
        
        # Calculate average RGB values
        avg_r = sum(p[0] for p in pixels) / len(pixels)
        avg_g = sum(p[1] for p in pixels) / len(pixels)
        avg_b = sum(p[2] for p in pixels) / len(pixels)
        
        # Convert to HSV
        r_norm, g_norm, b_norm = avg_r/255, avg_g/255, avg_b/255
        h, s, v = colorsys.rgb_to_hsv(r_norm, g_norm, b_norm)
        
        # Health indicators
        is_green = 0.25 < h < 0.45
        is_vibrant = s > 0.4
        is_bright = v > 0.5
        
        # Calculate health score (0-100)
        health_score = 0
        if is_green:
            health_score += 40
        if is_vibrant:
            health_score += 30
        if is_bright:
            health_score += 20
        if avg_g > avg_r and avg_g > avg_b:
            health_score += 10
        
        # Determine health status
        if health_score >= 80:
            status = "healthy"
            prediction = "✅ EXCELLENT HEALTH"
            advice = "Your plant looks very healthy! Vibrant green leaves indicate good nutrition and care. Keep up the great work!"
        elif health_score >= 60:
            status = "moderate"
            prediction = "⚠️ GOOD BUT NEEDS ATTENTION"
            advice = "Your plant is generally healthy but could use some optimization. Small adjustments in care can make it thrive."
        elif health_score >= 40:
            status = "moderate"
            prediction = "⚠️ MODERATE HEALTH CONCERNS"
            advice = "Your plant shows signs of stress. Review watering, lighting, and nutrition to improve its health."
        else:
            status = "attention"
            prediction = "🔴 URGENT CARE NEEDED"
            advice = "Your plant is showing significant health issues. Immediate action is recommended to save it."
        
        # Get detailed advice
        detailed_advice = get_detailed_advice(avg_r, avg_g, avg_b, is_green, is_vibrant)
        
        # Save to history
        save_to_history(filename, prediction, status)
        
        # Add color analysis details
        color_details = f"\n\n🔬 Analysis Details:\n• Green level: {'Good' if is_green else 'Low'}\n• Color vibrancy: {'High' if is_vibrant else 'Low'}\n• Health score: {health_score}/100"
        advice += color_details
        
        return prediction, status, advice, detailed_advice
        
    except Exception as e:
        return "❌ ANALYSIS ERROR", "attention", f"Could not process image. Please try another clear photo. Error: {str(e)}", None

@app.route('/')
def home():
    history = load_history()
    return render_template_string(HTML_TEMPLATE, 
                                 prediction=None, 
                                 result_class=None, 
                                 advice=None,
                                 detailed_advice=None,
                                 history=history)

@app.route('/predict', methods=['POST'])
def predict():
    if 'file' not in request.files:
        history = load_history()
        return render_template_string(HTML_TEMPLATE, 
                                     prediction="No file uploaded", 
                                     result_class="attention", 
                                     advice="Please select an image to analyze",
                                     detailed_advice=None,
                                     history=history)
    
    file = request.files['file']
    
    if file.filename == '':
        history = load_history()
        return render_template_string(HTML_TEMPLATE, 
                                     prediction="No file selected", 
                                     result_class="attention", 
                                     advice="Please select an image to analyze",
                                     detailed_advice=None,
                                     history=history)
    
    if file:
        try:
            image_data = file.read()
            filename = file.filename
            status, result_class, advice, detailed_advice = analyze_plant(image_data, filename)
            history = load_history()
            return render_template_string(HTML_TEMPLATE, 
                                         prediction=status, 
                                         result_class=result_class, 
                                         advice=advice,
                                         detailed_advice=detailed_advice,
                                         history=history)
        except Exception as e:
            history = load_history()
            return render_template_string(HTML_TEMPLATE, 
                                         prediction="Error analyzing image", 
                                         result_class="attention", 
                                         advice=f"Please try another photo. Error: {str(e)}",
                                         detailed_advice=None,
                                         history=history)

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🌿 AI PLANT DISEASE DETECTOR - ENHANCED VERSION 🌿")
    print("="*60)
    print("✅ Server is starting...")
    print("📱 Open your browser to: http://127.0.0.1:5000")
    print("🔍 Features:")
    print("   • Real-time plant health analysis")
    print("   • Detailed treatment recommendations")
    print("   • Analysis history tracking")
    print("   • Mobile responsive design")
    print("🔄 Press CTRL+C to stop the server")
    print("="*60 + "\n")
    app.run(debug=True, host='127.0.0.1', port=5000)