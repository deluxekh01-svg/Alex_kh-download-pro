import os
import uuid
import threading
import requests
from flask import Flask, render_template_string, request, jsonify, send_file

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
            align-items: center;
            justify-content: flex-start;
            padding: 12px 14px 40px 14px;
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
            background: rgba(5, 8, 18, 0.35);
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
            border: 3px solid transparent;
            background: linear-gradient(90deg, #ff0055, #00ffff, #00ff66, #8b5cf6, #ff0055) border-box;
            -webkit-mask: linear-gradient(#fff 0 0) padding-box, linear-gradient(#fff 0 0);
            -webkit-mask-composite: xor;
            mask-composite: exclude;
            box-shadow: inset 0 0 15px rgba(0, 255, 255, 0.6);
            animation: rgbHue 4s linear infinite;
        }

        .settings-bar {
            position: fixed;
            top: 10px;
            right: 14px;
            display: flex;
            gap: 6px;
            z-index: 50;
        }

        .setting-btn {
            background: rgba(15, 23, 42, 0.75);
            backdrop-filter: blur(6px);
            color: white;
            border: 1.5px solid #00ffff;
            box-shadow: 0 0 8px rgba(0, 255, 255, 0.4);
            animation: rgbHue 5s linear infinite;
            padding: 6px 10px;
            border-radius: 8px;
            font-size: 11px;
            font-weight: 600;
            cursor: pointer;
            display: flex;
            align-items: center;
            gap: 4px;
        }

        .reset-btn {
            border-color: #ff0055;
            box-shadow: 0 0 8px rgba(255, 0, 85, 0.4);
        }

        .header {
            text-align: center;
            margin: 10px 0 12px 0;
            z-index: 10;
        }

        .header h1 {
            font-size: 24px;
            font-weight: 700;
            text-shadow: 0 3px 10px rgba(0, 0, 0, 0.9);
            margin-bottom: 4px;
        }

        .header p {
            font-size: 12px;
            color: #cbd5e1;
            background: rgba(0, 0, 0, 0.5);
            padding: 4px 12px;
            border-radius: 12px;
            display: inline-block;
            border: 1px solid rgba(255, 255, 255, 0.2);
        }

        .cards-grid {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 16px;
            width: 100%;
            max-width: 1150px;
            z-index: 10;
        }

        @media (max-width: 900px) {
            .cards-grid {
                grid-template-columns: 1fr;
                max-width: 440px;
                gap: 12px;
            }
        }

        .glass-card {
            position: relative;
            background: rgba(15, 23, 42, 0.45);
            backdrop-filter: blur(8px);
            -webkit-backdrop-filter: blur(8px);
            border-radius: 16px;
            padding: 16px 14px;
            display: flex;
            flex-direction: column;
            align-items: center;
            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.5);
        }

        .glass-card::before {
            content: "";
            position: absolute;
            inset: 0;
            border-radius: 16px;
            padding: 2px;
            background: linear-gradient(135deg, #00ffff, #ff0055, #00ff66, #3b82f6, #00ffff);
            -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
            -webkit-mask-composite: xor;
            mask-composite: exclude;
            pointer-events: none;
            animation: rgbHue 4s linear infinite;
        }

        .platform-title {
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
            font-size: 17px;
            font-weight: 700;
            margin-bottom: 12px;
            text-shadow: 0 2px 6px rgba(0, 0, 0, 0.9);
        }

        .icon-badge {
            width: 26px;
            height: 26px;
            border-radius: 50%;
            display: flex;
            justify-content: center;
            align-items: center;
            font-size: 13px;
            font-weight: bold;
            flex-shrink: 0;
        }

        .tt-icon { background: #000; border: 1.5px solid #00ffff; color: #00ffff; }
        .fb-icon { background: #1877f2; color: white; }
        .yt-icon { background: #ff0000; color: white; }

        .input-group {
            display: flex;
            width: 100%;
            gap: 6px;
            margin-bottom: 10px;
        }

        .input-group input {
            flex: 1;
            min-width: 0;
            padding: 10px 12px;
            border-radius: 8px;
            background: rgba(0, 0, 0, 0.6);
            border: 1px solid rgba(255, 255, 255, 0.35);
            color: white;
            font-size: 13px;
            outline: none;
        }

        .paste-btn {
            padding: 0 12px;
            border-radius: 8px;
            background: rgba(255, 255, 255, 0.2);
            border: 1px solid rgba(255, 255, 255, 0.45);
            color: white;
            font-size: 12px;
            font-weight: 600;
            cursor: pointer;
            white-space: nowrap;
        }

        .dl-btn {
            width: 100%;
            padding: 10px;
            border-radius: 8px;
            border: none;
            color: white;
            font-size: 14px;
            font-weight: 700;
            cursor: pointer;
            margin-bottom: 8px;
        }

        .btn-tiktok { background: linear-gradient(135deg, #06b6d4, #8b5cf6); }
        .btn-facebook { background: linear-gradient(135deg, #2563eb, #3b82f6); }
        .btn-youtube { background: linear-gradient(135deg, #dc2626, #f43f5e); }
        .dl-btn:disabled { opacity: 0.5; cursor: not-allowed; }

        .progress-container {
            width: 100%;
            background: rgba(0, 0, 0, 0.4);
            border-radius: 4px;
            overflow: hidden;
            height: 6px;
            margin-bottom: 6px;
            display: none;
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
            margin-bottom: 6px;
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
            padding: 8px;
            border-radius: 6px;
            background: rgba(16, 185, 129, 0.55);
            border: 1px solid #10b981;
            color: white;
            text-decoration: none;
            font-size: 12px;
            font-weight: 600;
            text-align: center;
        }
    </style>
</head>
<body>

    <img id="bgImage" class="bg-media" src="https://images.unsplash.com/photo-1518709268805-4e9042af9f23?q=80&w=1920&auto=format&fit=crop" alt="Background">
    <video id="bgVideo" class="bg-media" autoplay loop muted playsinline webkit-playsinline style="display: none;"></video>
    <div class="bg-overlay"></div>
    <div class="rgb-screen-frame"></div>

    <div class="settings-bar">
        <button class="setting-btn" onclick="document.getElementById('bgInput').click()">⚙️ BG</button>
        <button class="setting-btn reset-btn" id="resetBgBtn" onclick="resetBackground()" style="display: none;">🔄 ដើម</button>
        <input type="file" id="bgInput" accept="image/*, video/*" onchange="handleBgUpload(event)">
    </div>

    <div class="header">
        <h1>Alex_KH Download pro</h1>
        <p>TikTok • Facebook • YouTube</p>
    </div>

    <div class="cards-grid">
        <!-- TikTok -->
        <div class="glass-card">
            <div class="platform-title"><span class="icon-badge tt-icon">♪</span><span>TikTok</span></div>
            <div class="input-group">
                <input type="text" id="url-tiktok" placeholder="បិទភ្ជាប់ Link TikTok...">
                <button class="paste-btn" onclick="pasteLink('url-tiktok')">Past</button>
            </div>
            <button class="dl-btn btn-tiktok" id="btn-tiktok" onclick="downloadMedia('tiktok')">ទាញយក TikTok</button>
            <div class="progress-container" id="prog-container-tiktok"><div class="progress-bar" id="prog-bar-tiktok"></div></div>
            <div class="status-row"><span id="status-tiktok">រង់ចាំ</span><span id="stats-tiktok">0%</span></div>
            <div class="result-box" id="result-tiktok"></div>
        </div>

        <!-- Facebook -->
        <div class="glass-card">
            <div class="platform-title"><span class="icon-badge fb-icon">f</span><span>Facebook</span></div>
            <div class="input-group">
                <input type="text" id="url-facebook" placeholder="បិទភ្ជាប់ Link Facebook...">
                <button class="paste-btn" onclick="pasteLink('url-facebook')">Past</button>
            </div>
            <button class="dl-btn btn-facebook" id="btn-facebook" onclick="downloadMedia('facebook')">ទាញយក Facebook</button>
            <div class="progress-container" id="prog-container-facebook"><div class="progress-bar" id="prog-bar-facebook"></div></div>
            <div class="status-row"><span id="status-facebook">រង់ចាំ</span><span id="stats-facebook">0%</span></div>
            <div class="result-box" id="result-facebook"></div>
        </div>

        <!-- YouTube -->
        <div class="glass-card">
            <div class="platform-title"><span class="icon-badge yt-icon">▶</span><span>YouTube</span></div>
            <div class="input-group">
                <input type="text" id="url-youtube" placeholder="Link YouTube...">
                <button class="paste-btn" onclick="pasteLink('url-youtube')">Past</button>
            </div>
            <button class="dl-btn btn-youtube" id="btn-youtube" onclick="downloadMedia('youtube')">ទាញយក YouTube</button>
            <div class="progress-container" id="prog-container-youtube"><div class="progress-bar" id="prog-bar-youtube"></div></div>
            <div class="status-row"><span id="status-youtube">រង់ចាំ</span><span id="stats-youtube">0%</span></div>
            <div class="result-box" id="result-youtube"></div>
        </div>
    </div>

    <script>
        async function pasteLink(id) {
            try { document.getElementById(id).value = await navigator.clipboard.readText(); } catch (e) { alert("សូមចុចសង្កົດប្រអប់ Paste ដោយដៃ"); }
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

            if (!url) { alert("សូមបញ្ចូល Link ជាមុនសិន!"); return; }

            btnEl.disabled = true;
            resultEl.innerHTML = '';
            progContainer.style.display = "block";
            progBar.style.width = "25%";
            statusEl.innerText = "កំពុងទាញយក...";
            statsEl.innerText = "25%";

            fetch('/start_download', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ url: url, platform: platform })
            })
            .then(res => res.json())
            .then(data => {
                if (!data.task_id) throw new Error();
                const timer = setInterval(() => {
                    fetch(`/status/${data.task_id}`)
                    .then(res => res.json())
                    .then(st => {
                        statusEl.innerText = st.message;
                        if (st.status === 'done') {
                            clearInterval(timer);
                            progBar.style.width = "100%";
                            statsEl.innerText = "100%";
                            btnEl.disabled = false;
                            inputEl.value = '';
                            let html = '';
                            st.files.forEach((f, i) => {
                                html += `<a class="save-file-link" href="/get_file/${data.task_id}/${i}" download>📥 រក្សាទុកវីដេអូ</a>`;
                            });
                            resultEl.innerHTML = html;
                        } else if (st.status === 'error') {
                            clearInterval(timer);
                            progContainer.style.display = "none";
                            statsEl.innerText = "0%";
                            btnEl.disabled = false;
                            statusEl.innerText = "បរាជ័យ (ពិនិត្យ Link)";
                        }
                    });
                }, 1000);
            }).catch(() => {
                btnEl.disabled = false;
                progContainer.style.display = "none";
                statusEl.innerText = "បរាជ័យ";
                statsEl.innerText = "0%";
            });
        }

        const DB_NAME = "AlexBG";
        async function openDB() {
            return new Promise(res => {
                const r = indexedDB.open(DB_NAME, 1);
                r.onupgradeneeded = e => e.target.result.createObjectStore("store");
                r.onsuccess = e => res(e.target.result);
            });
        }
        async function handleBgUpload(e) {
            const file = e.target.files[0];
            if (!file) return;
            applyBg(file);
            const db = await openDB();
            db.transaction("store", "readwrite").objectStore("store").put(file, "bg");
        }
        function applyBg(file) {
            const url = URL.createObjectURL(file);
            const img = document.getElementById("bgImage"), vid = document.getElementById("bgVideo");
            if (file.type.startsWith("video")) {
                img.style.display = "none"; 
                vid.src = url; 
                vid.style.display = "block"; 
                vid.play().catch(() => {});
            } else {
                vid.pause(); 
                vid.style.display = "none"; 
                img.src = url; 
                img.style.display = "block";
            }
            document.getElementById("resetBgBtn").style.display = "flex";
        }
        window.addEventListener("DOMContentLoaded", async () => {
            try {
                const db = await openDB();
                const req = db.transaction("store").objectStore("store").get("bg");
                req.onsuccess = () => { if (req.result) applyBg(req.result); };
            } catch(e){}
        });
        async function resetBackground() {
            const vid = document.getElementById("bgVideo");
            vid.pause();
            vid.style.display = "none";
            vid.src = "";
            document.getElementById("bgImage").src = "https://images.unsplash.com/photo-1518709268805-4e9042af9f23?q=80&w=1920&auto=format&fit=crop";
            document.getElementById("bgImage").style.display = "block";
            document.getElementById("resetBgBtn").style.display = "none";
            const db = await openDB();
            db.transaction("store", "readwrite").objectStore("store").delete("bg");
        }
    </script>
</body>
</html>
"""

def download_worker(task_id, url, platform):
    try:
        tasks[task_id]["message"] = "កំពុងទាញយក..."
        tasks[task_id]["status"] = "downloading"
        file_list = []

        if platform == "tiktok":
            api = f"https://www.tikwm.com/api/?url={url}"
            res = requests.get(api, headers={'User-Agent': 'Mozilla/5.0'}, timeout=15).json()
            if res.get("code") == 0:
                data = res.get("data", {})
                if "images" in data and data["images"]:
                    for idx, img_url in enumerate(data["images"]):
                        img_bytes = requests.get(img_url, timeout=15).content
                        fpath = os.path.join(DOWNLOAD_FOLDER, f"{task_id}_img_{idx}.jpg")
                        with open(fpath, "wb") as f: f.write(img_bytes)
                        file_list.append({"filepath": fpath})
                else:
                    v_url = data.get("play") or data.get("wmplay")
                    if v_url:
                        v_bytes = requests.get(v_url, timeout=20).content
                        fpath = os.path.join(DOWNLOAD_FOLDER, f"{task_id}_tiktok.mp4")
                        with open(fpath, "wb") as f: f.write(v_bytes)
                        file_list.append({"filepath": fpath})
        
        elif platform == "facebook":
            # ใช้ API สาธารณะสำหรับดึงวิดีโอ Facebook
            api = f"https://tikwm.com/api/?url={url}" # หรือใช้ API ดึง FB
            # ใช้ Cobalt API ឬ API ជំនួសផ្សេងទៀតដែលមានស្ថិរភាពខ្ពស់
            res = requests.post("https://co.wuk.sh/api/json", json={"url": url}, headers={"Accept": "application/json", "User-Agent": "Mozilla/5.0"}, timeout=20).json()
            if res.get("status") == "stream" or res.get("status") == "redirect":
                v_url = res.get("url")
                if v_url:
                    v_bytes = requests.get(v_url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=30).content
                    fpath = os.path.join(DOWNLOAD_FOLDER, f"{task_id}_facebook.mp4")
                    with open(fpath, "wb") as f: f.write(v_bytes)
                    file_list.append({"filepath": fpath})

        elif platform == "youtube":
            # ใช้ Cobalt API សម្រាប់ទាញយក YouTube យ៉ាងមានស្ថិរភាព
            res = requests.post("https://co.wuk.sh/api/json", json={"url": url}, headers={"Accept": "application/json", "User-Agent": "Mozilla/5.0"}, timeout=20).json()
            if res.get("status") == "stream" or res.get("status") == "redirect":
                v_url = res.get("url")
                if v_url:
                    v_bytes = requests.get(v_url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=30).content
                    fpath = os.path.join(DOWNLOAD_FOLDER, f"{task_id}_youtube.mp4")
                    with open(fpath, "wb") as f: f.write(v_bytes)
                    file_list.append({"filepath": fpath})

        if file_list:
            tasks[task_id]["files"] = file_list
            tasks[task_id]["status"] = "done"
            tasks[task_id]["message"] = "ទាញយកជោគជ័យ!"
        else:
            raise Exception("No files")
    except Exception as e:
        tasks[task_id]["status"] = "error"
        tasks[task_id]["message"] = "បរាជ័យ"

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/start_download', methods=['POST'])
def start_download():
    d = request.get_json()
    url = d.get('url')
    platform = d.get('platform')
    if not url: return jsonify({"error": "No URL"}), 400
    task_id = str(uuid.uuid4())
    tasks[task_id] = {"status": "downloading", "message": "ចាប់ផ្តើម...", "files": []}
    threading.Thread(target=download_worker, args=(task_id, url, platform), daemon=True).start()
    return jsonify({"task_id": task_id})

@app.route('/status/<task_id>')
def status(task_id):
    return jsonify(tasks.get(task_id, {"status": "error"}))

@app.route('/get_file/<task_id>/<int:idx>')
def get_file(task_id, idx):
    t = tasks.get(task_id)
    if t and len(t["files"]) > idx:
        fp = t["files"][idx]["filepath"]
        if os.path.exists(fp):
            return send_file(fp, as_attachment=True, download_name=f"Alex_KH_Download{os.path.splitext(fp)[1]}")
    return "Not found", 404

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 5000)))
