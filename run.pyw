import os
import sys

import uvicorn

os.chdir(os.path.dirname(os.path.abspath(__file__)))

log = open("server.log", "a", buffering=1, encoding="utf-8")
sys.stdout = log
sys.stderr = log

uvicorn.run("server:app", host="0.0.0.0", port=8000, use_colors=False)