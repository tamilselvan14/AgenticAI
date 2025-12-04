# import time
# from watchdog.observers import Observer
# from watchdog.events import FileSystemEventHandler
# import os
# import sys

# # 📁 Add path so Python can find tool_generator.py
# sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# from tool_generator import generate_tools, write_tools_json

# # 📁 Adjust based on your real backend structure
# WATCH_DIR = "/Users/tamilselvan/Desktop/viben backend/Backend 13/src"  # watches everything (controllers, routes, index.js)

# class Handler(FileSystemEventHandler):
#     def on_modified(self, event):
#         if event.src_path.endswith(".js"):
#             print(f"🔁 Change detected in {event.src_path}")
#             tools = generate_tools()
#             write_tools_json(tools)

# if __name__ == "__main__":
#     observer = Observer()
#     observer.schedule(Handler(), path=WATCH_DIR, recursive=True)
#     observer.start()
#     print(f"👀 Watching for backend changes in {WATCH_DIR} ...")
#     try:
#         while True:
#             time.sleep(1)
#     except KeyboardInterrupt:
#         observer.stop()
#     observer.join()

import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import os
import sys

# Add parent directory to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from tool_generator import generate_tools, write_tools_json

WATCH_DIR = "/Users/tamilselvan/Desktop/viben backend/Backend 13/src"

# Debounce settings
COOLDOWN = 2  # seconds
last_run_time = 0

class Handler(FileSystemEventHandler):
    def on_modified(self, event):
        global last_run_time
        if event.src_path.endswith(".js"):
            current_time = time.time()
            if current_time - last_run_time > COOLDOWN:
                last_run_time = current_time
                print(f"🔁 Change detected in {event.src_path}")
                tools = generate_tools()
                write_tools_json(tools)

if __name__ == "__main__":
    observer = Observer()
    observer.schedule(Handler(), path=WATCH_DIR, recursive=True)
    observer.start()
    print(f"👀 Watching for backend changes in {WATCH_DIR} ...")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()
