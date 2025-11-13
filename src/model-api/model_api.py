from flask import Flask, request, jsonify
import numpy as np
import joblib

app = Flask(__name__)

# ===========================
# 1️⃣ Load Model Assets
# ===========================
# These can be uploaded to the EC2 server or stored in S3.
# For simplicity, we’ll assume they are local in the same directory.
COEFF_PATH = "model_coefficients.npy"
INTERCEPT_PATH = "model_intercept.npy"

coefficients = np.load(COEFF_PATH).flatten()
intercept = float(np.load(INTERCEPT_PATH))

# ===========================
# 2️⃣ Define API Endpoint
# ===========================
@app.route("/predict", methods=["POST"])
def predict():
    """
    Input: JSON payload with `data` (list of floats)
    Output: JSON response with `result` (predicted float)
    """
    try:
        payload = request.get_json()
        data = np.array(payload["data"], dtype=float).flatten()

        # Simple linear model computation (same as server logic)
        dot_product = np.dot(data, coefficients) + intercept

        # Sigmoid approximation (0.5 + 0.197x)
        result = 0.5 + 0.197 * dot_product

        return jsonify({"result": float(result)})

    except Exception as e:
        return jsonify({"error": str(e)}), 400


# ===========================
# 3️⃣ Health Check Endpoint
# ===========================
@app.route("/health", methods=["GET"])
def health_check():
    return jsonify({"status": "Model API running ✅"})


# ===========================
# 4️⃣ Run App
# ===========================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
