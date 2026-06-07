import os
import json
import shutil
import subprocess
import threading
import queue
import requests
from flask import Flask, render_template, request, Response

app = Flask(__name__)

def get_tool_path(name):
    if name == "findomain":
        fallback = r"C:\Tools\findomain.exe"
        if os.path.exists(fallback):
            return fallback
    return shutil.which(name)

def verify_and_stream(subdomain, stream_queue, processed_set):
    """Verifies if a domain is live via HTTP/HTTPS and streams it if active."""
    subdomain = subdomain.strip().lower()
    
    # 1. Global Deduplication Guard
    if not subdomain or subdomain in processed_set:
        return
    processed_set.add(subdomain)

    # 2. Live Host Verification Check (HTTP & HTTPS)
    # Using a tight timeout so dead hosts don't stall your pipeline
    is_live = False
    for protocol in ["https://", "http://"]:
        try:
            response = requests.get(
                f"{protocol}{subdomain}", 
                timeout=2.0, 
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"},
                allow_redirects=True
            )
            if response.status_code:
                is_live = True
                break # It's alive, no need to check the next protocol
        except requests.RequestException:
            continue

    # 3. Only stream to UI if the domain responded successfully
    if is_live:
        stream_queue.put(f"SUBDOMAIN:{subdomain}")

def run_streaming_command(cmd_list, domain, stream_queue, processed_set):
    """Executes a tool and verifies lines concurrently."""
    try:
        process = subprocess.Popen(cmd_list, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        threads = []
        for line in process.stdout:
            cleaned = line.strip()
            if cleaned and domain in cleaned:
                # Use lightweight threads to check targets concurrently so the scan stays fast
                t = threading.Thread(target=verify_and_stream, args=(cleaned, stream_queue, processed_set))
                t.start()
                threads.append(t)
                
        process.wait()
        for t in threads: t.join()
    except Exception:
        pass

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/start')
def start_scan():
    domain = request.args.get('domain', '').strip()
    scan_mode = request.args.get('mode', 'light').strip()
    
    if not domain:
        return "Error: No target domain provided", 400

    def event_stream():
        stream_queue = queue.Queue()
        processed_set = set() # Thread-safe tracking set for this scan session
        
        def generator_worker():
            # ---- TOOL 1: SUBFINDER ----
            stream_queue.put("STATUS:Extracting & Verifying Subfinder Targets...")
            path = get_tool_path("subfinder")
            if path:
                try:
                    proc = subprocess.Popen([path, "-d", domain, "-silent", "-oJ"], stdout=subprocess.PIPE, text=True)
                    threads = []
                    for line in proc.stdout:
                        if line.strip():
                            try:
                                host = json.loads(line).get("host")
                                if host:
                                    t = threading.Thread(target=verify_and_stream, args=(host, stream_queue, processed_set))
                                    t.start()
                                    threads.append(t)
                            except: pass
                    proc.wait()
                    for t in threads: t.join()
                except: pass
            stream_queue.put("PROGRESS:25" if scan_mode == "light" else "PROGRESS:10")

            # ---- TOOL 2: ASSETFINDER ----
            stream_queue.put("STATUS:Extracting & Verifying Assetfinder Targets...")
            path = get_tool_path("assetfinder")
            if path:
                run_streaming_command([path, "--subs-only", domain], domain, stream_queue, processed_set)
            
            if scan_mode == "light":
                stream_queue.put("PROGRESS:100")
                stream_queue.put("COMPLETE:Light Verification Complete!")
                return

            stream_queue.put("PROGRESS:30")

            # ---- TOOL 3: FINDOMAIN ----
            stream_queue.put("STATUS:Extracting & Verifying Findomain Targets...")
            path = get_tool_path("findomain")
            if path:
                run_streaming_command([path, "-t", domain, "-u"], domain, stream_queue, processed_set)
            stream_queue.put("PROGRESS:55")

            # ---- TOOL 4: CHAOS ----
            stream_queue.put("STATUS:Extracting & Verifying Chaos Dataset...")
            path = get_tool_path("chaos")
            if path:
                run_streaming_command([path, "-d", domain, "-silent"], domain, stream_queue, processed_set)
            stream_queue.put("PROGRESS:75")

            # ---- TOOL 5: AMASS ----
            stream_queue.put("STATUS:Extracting & Verifying OWASP Amass Infrastructure...")
            path = get_tool_path("amass")
            if path:
                run_streaming_command([path, "enum", "-d", domain, "-passive"], domain, stream_queue, processed_set)
            
            stream_queue.put("PROGRESS:100")
            stream_queue.put("COMPLETE:Deep Verification Complete!")

        # Spin up engine pipeline
        threading.Thread(target=generator_worker, daemon=True).start()

        while True:
            item = stream_queue.get()
            yield f"data: {item}\n\n"
            if item.startswith("COMPLETE:"):
                break

    return Response(event_stream(), mimetype="text/event-stream")

if __name__ == '__main__':
    app.run(debug=True, port=5000)