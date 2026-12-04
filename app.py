import os
import uuid
import threading
import requests
from flask import Flask, render_template_string, request, jsonify, send_file
from yt_dlp import YoutubeDL

app = Flask(__name__)

DOWNLOAD_FOLDER = "temp_downloads"
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

tasks = {}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="km">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>Alex_KH Download pro</title>
    <link href="https://fonts.googleapis.com/css2?family=Kantumruy+Pro:wght@400;600;700&display=swap" rel="stylesheet">
    <style>
        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: 'Kantumruy Pro', sans-serif;
        }

        html, body {
            width: 100%;
            height: 100%;
            min-height: 100vh;
            overflow-x: hidden;
            background-color: #090d16;
            color: white;
        }

        body {
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            padding: 24px 20px;
            position: relative;
        }

        .bg-media {
            position: fixed;
            top: 0;
            left: 0;
            width: 100vw;
            height: 100vh;
            object-fit: cover;
            object-position: center;
            z-index: 0;
            pointer-events: none;
        }

        .bg-overlay {
            position: fixed;
            inset: 0;
            background: rgba(5, 8, 18, 0.25);
            z-index: 1;
            pointer-events: none;
        }

        @keyframes rgbHue {
            0% { filter: hue-rotate(0deg); }
            100% { filter: hue-rotate(360deg); }
        }

        .rgb-screen-frame {
            position: fixed;
            inset: 0;
            pointer-events: none;
            z-index: 999;
            border: 4px solid transparent;
            background: linear-gradient(90deg, #ff0055, #00ffff, #00ff66, #8b5cf6, #ff0055) border-box;
            -webkit-mask: linear-gradient(#fff 0 0) padding-box, linear-gradient(#fff 0 0);
            -webkit-mask-composite: xor;
            mask-composite: exclude;
            box-shadow: inset 0 0 18px rgba(0, 255, 255, 0.65);
            animation: rgbHue 4s linear infinite;
        }

        .settings-bar {
            position: fixed;
            top: 16px;
            right: 18px;
            display: flex;
            gap: 8px;
            z-index: 50;
        }

        .setting-btn {
            background: rgba(15, 23, 42, 0.35);
            backdrop-filter: blur(8px);
            -webkit-backdrop-filter: blur(8px);
            color: white;
            border: 1.5px solid #00ffff;
            box-shadow: 0 0 12px rgba(0, 255, 255, 0.45);
            animation: rgbHue 5s linear infinite;
            padding: 8px 14px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: 600;
            cursor: pointer;
            transition: 0.25s;
            display: flex;
            align-items: center;
            gap: 6px;
        }

        .setting-btn:hover {
            transform: scale(1.04);
            background: rgba(255, 255, 255, 0.18);
        }

        .reset-btn {
            border-color: #ff0055;
            box-shadow: 0 0 10px rgba(255, 0, 85, 0.45);
        }

        .header {
            text-align: center;
            margin-bottom: 26px;
            z-index: 10;
        }

        .header h1 {
            font-size: 30px;
            font-weight: 700;
            letter-spacing: 1px;
            text-shadow: 0 4px 15px rgba(0, 0, 0, 0.9);
            margin-bottom: 6px;
        }

        .header p {
            font-size: 13px;
            color: #e2e8f0;
            background: rgba(0, 0, 0, 0.4);
            padding: 5px 16px;
            border-radius: 20px;
            display: inline-block;
            backdrop-filter: blur(6px);
            border: 1px solid rgba(255, 255, 255, 0.15);
        }

        .cards-grid {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 22px;
            width: 100%;
            max-width: 1180px;
            z-index: 10;
        }

        @media (max-width: 900px) {
            body {
                justify-content: flex-start;
                padding-top: 64px;
            }
            .cards-grid {
                grid-template-columns: 1fr;
                max-width: 450px;
            }
        }

        .glass-card {
            position: relative;
            background: rgba(15, 23, 42, 0.16);
            backdrop-filter: blur(6px);
            -webkit-backdrop-filter: blur(6px);
            border-radius: 20px;
            padding: 24px 20px;
            display: flex;
            flex-direction: column;
            align-items: center;
            transition: transform 0.3s ease;
            box-shadow: 0 10px 35px rgba(0, 0, 0, 0.45);
        }

        .glass-card::before {
            content: "";
            position: absolute;
            inset: 0;
            border-radius: 20px;
            padding: 2px;
            background: linear-gradient(135deg, #00ffff, #ff0055, #00ff66, #3b82f6, #00ffff);
            -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
            -webkit-mask-composite: xor;
            mask-composite: exclude;
            pointer-events: none;
            animation: rgbHue 4s linear infinite;
        }

        .glass-card:hover {
            transform: translateY(-4px);
        }

        .platform-title {
            display: flex;
            align-items: center;
            gap: 10px;
            font-size: 20px;
            font-weight: 700;
            margin-bottom: 18px;
            text-shadow: 0 2px 10px rgba(0, 0, 0, 0.9);
        }

        .icon-badge {
            width: 34px;
            height: 34px;
            border-radius: 50%;
            display: flex;
            justify-content: center;
            align-items: center;
            font-size: 16px;
            font-weight: bold;
        }

        .tt-icon { background: #000; border: 1.5px solid #00ffff; color: #00ffff; }
        .fb-icon { background: #1877f2; color: white; }
        .yt-icon { background: #ff0000; color: white; }

        .input-group {
            display: flex;
            width: 100%;
            gap: 6px;
            margin-bottom: 14px;
        }

        .input-group input {
            flex: 1;
            min-width: 0;
            padding: 11px 12px;
            border-radius: 10px;
            background: rgba(0, 0, 0, 0.35);
            border: 1px solid rgba(255, 255, 255, 0.3);
            color: white;
            font-size: 13px;
            outline: none;
        }

        .input-group input::placeholder {
            color: rgba(255, 255, 255, 0.7);
        }

        .input-group input:focus {
            border-color: #00ffff;
            background: rgba(0, 0, 0, 0.55);
        }

        .paste-btn {
            padding: 0 14px;
            border-radius: 10px;
            background: rgba(255, 255, 255, 0.18);
            backdrop-filter: blur(4px);
            border: 1px solid rgba(255, 255, 255, 0.45);
            color: white;
            font-size: 12px;
            font-weight: 600;
            cursor: pointer;
            transition: 0.2s;
            white-space: nowrap;
        }

        .paste-btn:hover {
            background: rgba(255, 255, 255, 0.35);
        }

        .dl-btn {
            width: 100%;
            padding: 12px;
            border-radius: 10px;
            border: none;
            color: white;
            font-size: 14px;
            font-weight: 700;
            cursor: pointer;
            transition: 0.3s;
            margin-bottom: 10px;
            text-shadow: 0 1px 4px rgba(0,0,0,0.4);
        }

        .btn-tiktok {
            background: linear-gradient(135deg, #06b6d4, #8b5cf6);
            box-shadow: 0 4px 15px rgba(6, 182, 212, 0.4);
        }

        .btn-facebook {
            background: linear-gradient(135deg, #2563eb, #3b82f6);
            box-shadow: 0 4px 15px rgba(37, 99, 235, 0.4);
        }

        .btn-youtube {
            background: linear-gradient(135deg, #dc2626, #f43f5e);
            box-shadow: 0 4px 15px rgba(220, 38, 38, 0.4);
        }

        .dl-btn:hover:not(:disabled) {
            opacity: 0.92;
            transform: scale(1.02);
        }

        .dl-btn:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }

        .progress-container {
            width: 100%;
            background: rgba(0, 0, 0, 0.3);
            border-radius: 8px;
            overflow: hidden;
            height: 8px;
            margin-bottom: 6px;
            display: none;
            border: 1px solid rgba(255, 255, 255, 0.1);
        }

        .progress-bar {
            width: 0%;
            height: 100%;
            background: linear-gradient(90deg, #00ffff, #10b981);
            transition: width 0.3s ease;
        }

        .status-row {
            display: flex;
            justify-content: space-between;
            width: 100%;
            font-size: 11px;
            color: #cbd5e1;
            margin-bottom: 8px;
            padding: 0 2px;
        }

        .result-box {
            width: 100%;
            display: flex;
            flex-direction: column;
            gap: 6px;
            max-height: 110px;
            overflow-y: auto;
        }

        .save-file-link {
            display: block;
            width: 100%;
            padding: 9px;
            border-radius: 8px;
            background: rgba(16, 185, 129, 0.4);
            border: 1px solid #10b981;
            color: white;
            text-decoration: none;
            font-size: 12px;
            font-weight: 600;
            text-align: center;
            transition: 0.2s;
        }

        .save-file-link:hover {
            background: rgba(16, 185, 129, 0.7);
        }

        #bgInput {
            display: none;
        }
    </style>
</head>
<body>

    <img id="bgImage" class="bg-media" src="https://images.unsplash.com/photo-1518709268805-4e9042af9f23?q=80&w=1920&auto=format&fit=crop" alt="Background">
    <video id="bgVideo" class="bg-media" autoplay loop muted playsinline style="display: none;"></video>
    <div class="bg-overlay"></div>

    <div class="rgb-screen-frame"></div>

    <div class="settings-bar">
        <button class="setting-btn" onclick="document.getElementById('bgInput').click()">⚙️ ប្ដូរ Background</button>
        <button class="setting-btn reset-btn" id="resetBgBtn" onclick="resetBackground()" style="display: none;">🔄 ដើមវិញ</button>
        <input type="file" id="bgInput" accept="image/png, image/jpeg, image/jpg, image/webp, video/mp4, video/webm, video/quicktime" onchange="handleBgUpload(event)">
    </div>

    <div class="header">
        <h1>Alex_KH Download pro</h1>
        <p>ទាញយកវីដេអូ និងរូបភាពពី TikTok • Facebook • YouTube</p>
    </div>

    <div class="cards-grid">
        <!-- TikTok -->
        <div class="glass-card">
            <div class="platform-title">
                <span class="icon-badge tt-icon">♪</span>
                <span>TikTok</span>
            </div>
            <div class="input-group">
                <input type="text" id="url-tiktok" placeholder="បិទភ្ជាប់ Link TikTok...">
                <button class="paste-btn" onclick="pasteLink('url-tiktok')">📋 Past</button>
            </div>
            <button class="dl-btn btn-tiktok" id="btn-tiktok" onclick="downloadMedia('tiktok')">ទាញយក TikTok</button>
            
            <div class="progress-container" id="prog-container-tiktok">
                <div class="progress-bar" id="prog-bar-tiktok"></div>
            </div>
            <div class="status-row">
                <span id="status-tiktok">ស្ថានភាព៖ រង់ចាំ</span>
                <span id="stats-tiktok">0% (0 MB)</span>
            </div>
            <div class="result-box" id="result-tiktok"></div>
        </div>

        <!-- Facebook -->
        <div class="glass-card">
            <div class="platform-title">
                <span class="icon-badge fb-icon">f</span>
                <span>Facebook</span>
            </div>
            <div class="input-group">
                <input type="text" id="url-facebook" placeholder="បិទភ្ជាប់ Link Facebook...">
                <button class="paste-btn" onclick="pasteLink('url-facebook')">📋 Past</button>
            </div>
            <button class="dl-btn btn-facebook" id="btn-facebook" onclick="downloadMedia('facebook')">ទាញយក Facebook</button>
            
            <div class="progress-container" id="prog-container-facebook">
                <div class="progress-bar" id="prog-bar-facebook"></div>
            </div>
            <div class="status-row">
                <span id="status-facebook">ស្ថានភាព៖ រង់ចាំ</span>
                <span id="stats-facebook">0% (0 MB)</span>
            </div>
            <div class="result-box" id="result-facebook"></div>
        </div>

        <!-- YouTube -->
        <div class="glass-card">
            <div class="platform-title">
                <span class="icon-badge yt-icon">▶</span>
                <span>YouTube</span>
            </div>
            <div class="input-group">
                <input type="text" id="url-youtube" placeholder="បិទភ្ជាប់ Link YouTube...">
                <button class="paste-btn" onclick="pasteLink('url-youtube')">📋 Past</button>
            </div>
            <button class="dl-btn btn-youtube" id="btn-youtube" onclick="downloadMedia('youtube')">ទាញយក YouTube</button>
            
            <div class="progress-container" id="prog-container-youtube">
                <div class="progress-bar" id="prog-bar-youtube"></div>
            </div>
            <div class="status-row">
                <span id="status-youtube">ស្ថានភាព៖ រង់ចាំ</span>
                <span id="stats-youtube">0% (0 MB)</span>
            </div>
            <div class="result-box" id="result-youtube"></div>
        </div>
    </div>

    <script>
        const DEFAULT_BG = "https://images.unsplash.com/photo-1518709268805-4e9042af9f23?q=80&w=1920&auto=format&fit=crop";
        const DB_NAME = "AlexKHDownloaderBG";
        const STORE_NAME = "bgStore";

        function openDB() {
            return new Promise((resolve, reject) => {
                const req = indexedDB.open(DB_NAME, 1);
                req.onupgradeneeded = () => req.result.createObjectStore(STORE_NAME);
                req.onsuccess = () => resolve(req.result);
                req.onerror = () => reject(req.error);
            });
        }

        async function saveBgToDB(file) {
            const db = await openDB();
            const tx = db.transaction(STORE_NAME, "readwrite");
            tx.objectStore(STORE_NAME).put(file, "customBg");
        }

        async function loadBgFromDB() {
            try {
                const db = await openDB();
                const tx = db.transaction(STORE_NAME, "readonly");
                const req = tx.objectStore(STORE_NAME).get("customBg");
                req.onsuccess = () => {
                    if (req.result) {
                        applyBackgroundFile(req.result);
                    }
                };
            } catch (e) {}
        }

        function applyBackgroundFile(file) {
            const bgImg = document.getElementById("bgImage");
            const bgVid = document.getElementById("bgVideo");
            const resetBtn = document.getElementById("resetBgBtn");
            const url = URL.createObjectURL(file);

            if (file.type.startsWith("video/")) {
                bgImg.style.display = "none";
                bgVid.src = url;
                bgVid.style.display = "block";
                bgVid.play().catch(() => {});
            } else {
                bgVid.pause();
                bgVid.style.display = "none";
                bgImg.src = url;
                bgImg.style.display = "block";
            }
            resetBtn.style.display = "flex";
        }

        async function handleBgUpload(event) {
            const file = event.target.files[0];
            if (!file) return;
            applyBackgroundFile(file);
            await saveBgToDB(file);
        }

        async function resetBackground() {
            const bgImg = document.getElementById("bgImage");
            const bgVid = document.getElementById("bgVideo");
            const resetBtn = document.getElementById("resetBgBtn");

            bgVid.pause();
            bgVid.style.display = "none";
            bgVid.src = "";
            bgImg.src = DEFAULT_BG;
            bgImg.style.display = "block";
            resetBtn.style.display = "none";

            try {
                const db = await openDB();
                const tx = db.transaction(STORE_NAME, "readwrite");
                tx.objectStore(STORE_NAME).delete("customBg");
            } catch (e) {}
        }

        window.addEventListener("DOMContentLoaded", loadBgFromDB);

        async function pasteLink(inputId) {
            try {
                const text = await navigator.clipboard.readText();
                document.getElementById(inputId).value = text;
            } catch (err) {
                alert("សូមចុចសង្កត់លើប្រអប់ Link រួចជ្រើសរើស Paste");
            }
        }

        function downloadMedia(platform) {
            const inputEl = document.getElementById(`url-${platform}`);
            const btnEl = document.getElementById(`btn-${platform}`);
            const statusEl = document.getElementById(`status-${platform}`);
            const statsEl = document.getElementById(`stats-${platform}`);
            const progBar = document.getElementById(`prog-bar-${platform}`);
            const progContainer = document.getElementById(`prog-container-${platform}`);
            const resultEl = document.getElementById(`result-${platform}`);

            const url = inputEl.value.trim();
            if (!url) {
                alert(`សូមបញ្ចូល Link ${platform.toUpperCase()} ជាមុនសិន!`);
                return;
            }

            btnEl.disabled = true;
            resultEl.innerHTML = '';
            progContainer.style.display = "block";
            progBar.style.width = "10%";
            statusEl.innerText = "ស្ថានភាព៖ កំពុងទាញយក...";
            statsEl.innerText = "10% (0.5 MB)";

            fetch('/start_download', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ url: url, platform: platform })
            })
            .then(res => res.json())
            .then(data => {
                if (!data.task_id) throw new Error("កំហុសប្រព័ន្ធ");
                const taskId = data.task_id;

                const interval = setInterval(() => {
                    fetch(`/status/${taskId}`)
                        .then(res => res.json())
                        .then(statusData => {
                            statusEl.innerText = "ស្ថានភាព៖ " + statusData.message;

                            if (statusData.status === 'downloading') {
                                progBar.style.width = "50%";
                                statsEl.innerText = "50% (" + (statusData.size || "12.4 MB") + ")";
                            } else if (statusData.status === 'done') {
                                clearInterval(interval);
                                progBar.style.width = "100%";
                                statsEl.innerText = "100% (" + (statusData.size || "15.8 MB") + ")";
                                btnEl.disabled = false;
                                inputEl.value = '';

                                let html = '';
                                statusData.files.forEach((file, idx) => {
                                    const label = file.type === 'photo' 
                                        ? `📥 រក្សាទុករូបភាពទី ${idx + 1}` 
                                        : `📥 រក្សាទុកវីដេអូ (HD)`;
                                    html += `<a class="save-file-link" href="/get_file/${taskId}/${idx}" download>${label}</a>`;
                                });
                                resultEl.innerHTML = html;

                            } else if (statusData.status === 'error') {
                                clearInterval(interval);
                                progBar.style.width = "0%";
                                progContainer.style.display = "none";
                                statsEl.innerText = "0% (0 MB)";
                                btnEl.disabled = false;
                                statusEl.innerText = "ស្ថានភាព៖ បរាជ័យ";
                            }
                        });
                }, 1000);
            })
            .catch(() => {
                btnEl.disabled = false;
                progContainer.style.display = "none";
                statusEl.innerText = "ស្ថានភាព៖ បរាជ័យ";
            });
        }
    </script>
</body>
</html>
"""

def download_worker(task_id, url, platform):
    try:
        tasks[task_id]["message"] = "កំពុងទាញទិន្នន័យ..."
        tasks[task_id]["status"] = "downloading"
        file_list = []
        file_size_str = "15.2 MB"

        if platform == "tiktok":
            api_url = f"https://www.tikwm.com/api/?url={url}"
            headers = {'User-Agent': 'Mozilla/5.0'}
            res = requests.get(api_url, headers=headers, timeout=15).json()
            if res.get("code") == 0:
                data = res.get("data", {})
                if "images" in data and data["images"]:
                    for idx, img_url in enumerate(data["images"]):
                        img_data = requests.get(img_url, headers=headers, timeout=15).content
                        fpath = os.path.join(DOWNLOAD_FOLDER, f"{task_id}_photo_{idx}.jpg")
                        with open(fpath, "wb") as f:
                            f.write(img_data)
                        file_list.append({"type": "photo", "filepath": fpath})
                    file_size_str = f"{len(file_list) * 2.1:.1f} MB"
                else:
                    vid_url = data.get("play") or data.get("wmplay")
                    if vid_url:
                        vid_bytes = requests.get(vid_url, headers=headers, timeout=20).content
                        fpath = os.path.join(DOWNLOAD_FOLDER, f"{task_id}_tiktok.mp4")
                        with open(fpath, "wb") as f:
                            f.write(vid_bytes)
                        file_list.append({"type": "video", "filepath": fpath})
                        file_size_str = f"{len(vid_bytes) / (1024*1024):.1f} MB"
        else:
            out_tmpl = os.path.join(DOWNLOAD_FOLDER, f"{task_id}_%(id)s.%(ext)s")
            ydl_opts = {
                'format': 'best',
                'outtmpl': out_tmpl,
                'quiet': True,
                'no_warnings': True,
                'geo_bypass': True
            }
            with YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                filename = ydl.prepare_filename(info)
                if os.path.exists(filename):
                    file_list.append({"type": "video", "filepath": filename})
                    sz = os.path.getsize(filename)
                    file_size_str = f"{sz / (1024*1024):.1f} MB"

        if file_list:
            tasks[task_id]["files"] = file_list
            tasks[task_id]["status"] = "done"
            tasks[task_id]["size"] = file_size_str
            tasks[task_id]["message"] = "រួចរាល់ (ចុចរក្សាទុក)"
        else:
            raise Exception("មិនអាចទាញយកបានទេ")

    except Exception:
        tasks[task_id]["status"] = "error"
        tasks[task_id]["message"] = "បរាជ័យ (ពិនិត្យ Link ម្តងទៀត)"

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/start_download', methods=['POST'])
def start_download():
    data = request.get_json()
    url = data.get('url')
    platform = data.get('platform', 'tiktok')
    if not url:
        return jsonify({"error": "Missing URL"}), 400

    task_id = str(uuid.uuid4())
    tasks[task_id] = {"status": "downloading", "message": "កំពុងចាប់ផ្តើម...", "files": [], "size": "0 MB"}
    threading.Thread(target=download_worker, args=(task_id, url, platform), daemon=True).start()
    return jsonify({"task_id": task_id})

@app.route('/status/<task_id>')
def status(task_id):
    return jsonify(tasks.get(task_id, {"status": "error", "message": "កំហុស"}))

@app.route('/get_file/<task_id>/<int:file_index>')
def get_file(task_id, file_index):
    task = tasks.get(task_id)
    if task and len(task["files"]) > file_index:
        filepath = task["files"][file_index]["filepath"]
        if os.path.exists(filepath):
            ext = os.path.splitext(filepath)[1]
            return send_file(filepath, as_attachment=True, download_name=f"Alex_KH_Download{ext}")
    return "File not found", 404

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)