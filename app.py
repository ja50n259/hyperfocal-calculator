from flask import Flask, render_template, request
import math

app = Flask(__name__)

# Circle of confusion values (in mm)
COC_VALUES = {
    "aps_c": 0.019,   # Nikon APS-C (D7100, D7200, etc.)
    "full_frame": 0.030,  # Nikon Z7 II, Z6, D850, etc.
}

def hyperfocal_distance(f, N, coc):
    # f in mm, N is f-number, coc in mm
    H = (f * f) / (N * coc) + f
    return H / 1000  # convert mm → meters

def near_limit(H, s, f):
    # H, s, f in meters
    return (H * s) / (H + (s - f))

def far_limit(H, s, f):
    # H, s, f in meters
    if s >= H:
        return float("inf")
    return (H * s) / (H - (s - f))

@app.route("/", methods=["GET", "POST"])
def home():
    result = None

    if request.method == "POST":
        focal_length = float(request.form["focal_length"])  # mm
        aperture = float(request.form["aperture"])
        sensor = request.form["sensor"]

        # Read focus distance safely
        focus_distance_str = request.form.get("focus_distance", "").strip()

        coc = COC_VALUES[sensor]
        f_m = focal_length / 1000

        # Always calculate hyperfocal
        H = hyperfocal_distance(focal_length, aperture, coc)

        near = None
        far = None

        # Only calculate near/far if user entered a focus distance
        if focus_distance_str:
            focus_distance = float(focus_distance_str)
            near = near_limit(H, focus_distance, f_m)
            far = far_limit(H, focus_distance, f_m)

        # Build result dictionary safely
        result = {
            "H": round(H, 3),
            "near": round(near, 3) if near is not None else None,
            "far": (
                "Infinity"
                if far == float("inf")
                else (round(far, 3) if far is not None else None)
            )
        }

    return render_template("index.html", result=result)

if __name__ == "__main__":
    app.run(debug=True)
