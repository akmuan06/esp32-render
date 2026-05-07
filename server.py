from flask import Flask, request, send_from_directory, abort
import os, time

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_DIR = os.path.join(BASE_DIR, "images")
os.makedirs(IMAGE_DIR, exist_ok=True)

MAX_IMAGES = 6  

@app.route("/upload", methods=["POST"])
def upload():
    if not request.data:
        abort(400)

    filename = f"capture_{int(time.time())}.jpg"
    path = os.path.join(IMAGE_DIR, filename)


    with open(path, "wb") as f:
        f.write(request.data)

   
    files = sorted(
        [f for f in os.listdir(IMAGE_DIR) if f.endswith(".jpg")],
        key=lambda x: os.path.getctime(os.path.join(IMAGE_DIR, x))
    )

    # ลบไฟล์เก่าจนเหลือไม่เกิน MAX_IMAGES
    while len(files) > MAX_IMAGES:
        oldest = files[0]
        oldest_path = os.path.join(IMAGE_DIR, oldest)
        try:
            os.remove(oldest_path)
            print("Deleted oldest image:", oldest_path)
        except Exception as e:
            print("Error deleting file:", oldest_path, e)
        files.pop(0)

    return "OK", 200

@app.route("/")
def index():
    # เรียงไฟล์ตามเวลาเก่าสุด → ใหม่สุด
    files = sorted(
        [f for f in os.listdir(IMAGE_DIR) if f.endswith(".jpg")],
        key=lambda x: os.path.getctime(os.path.join(IMAGE_DIR, x))
    )
    files = files[:MAX_IMAGES]

    html = """
    <html>
    <head>
        <title>ESP32-CAM Gallery</title>
        <meta http-equiv="refresh" content="10">
        <style>
            body { font-family: Arial; background: #f9f9f9; }
            h1 { text-align: center; }
            .gallery {
                display: flex;
                flex-direction: column;
                align-items: center;
                margin: 20px;
            }
            .row {
                display: flex;
                justify-content: center;
                margin-bottom: 20px;
            }
            .slot {
                width: 240px;
                border: 2px solid #ccc;
                border-radius: 4px;
                margin: 0 10px;
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                background: #eee;
                font-size: 14px;
                color: #333;
                padding: 10px;
            }
            .slot img {
                max-width: 220px;
                max-height: 160px;
                margin-bottom: 5px;
            }
        </style>
    </head>
    <body>
        <h1>ESP32-CAM Images (Max 6)</h1>
        <div class="gallery">
    """

    # แถวแรก: ช่อง 1–3
    html += '<div class="row">'
    for i in range(3):
        if i < len(files):
            html += f'<div class="slot"><img src="/images/{files[i]}"><span>ช่อง {i+1}</span></div>'
        else:
            html += f'<div class="slot"><span>ช่อง {i+1} (Empty)</span></div>'
    html += '</div>'

    # แถวสอง: ช่อง 4–6
    html += '<div class="row">'
    for i in range(3, 6):
        if i < len(files):
            html += f'<div class="slot"><img src="/images/{files[i]}"><span>ช่อง {i+1}</span></div>'
        else:
            html += f'<div class="slot"><span>ช่อง {i+1} (Empty)</span></div>'
    html += '</div>'

    html += "</div></body></html>"
    return html

@app.route("/images/<filename>")
def images(filename):
    return send_from_directory(IMAGE_DIR, filename)

if __name__ == "__main__":
    print("Base directory:", BASE_DIR)
    print("Image directory:", IMAGE_DIR)
    print("Writable?", os.access(IMAGE_DIR, os.W_OK))
    app.run(host="0.0.0.0", port=5000)