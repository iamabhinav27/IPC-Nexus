"""Start the local website on an available port and open its actual URL."""
import multiprocessing
import socket
import threading
import time
import urllib.request
import webbrowser

def main():
    import uvicorn
    from web_api import app
    # Reserve the socket until Uvicorn takes over. Avoid another app on 8000/8001.
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    for port in range(8001, 8021):
        try:
            sock.bind(("127.0.0.1", port))
            break
        except OSError:
            continue
    else:
        sock.close()
        raise RuntimeError("No free local port in 8001–8020.")
    sock.listen(128)
    url = f"http://127.0.0.1:{port}"
    print(f"IPC Nexus: {url}\nKeep this window open. Ctrl+C stops the server.", flush=True)
    def open_when_ready():
        for _ in range(100):
            try:
                with urllib.request.urlopen(url + "/api/health", timeout=0.5) as response:
                    if response.status == 200:
                        webbrowser.open(url)
                        return
            except OSError:
                time.sleep(0.2)
    threading.Thread(target=open_when_ready, daemon=True).start()
    try:
        uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port)).run(sockets=[sock])
    finally:
        sock.close()

if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()
