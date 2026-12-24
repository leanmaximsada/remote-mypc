import secrets
import subprocess

import pyautogui
from fastapi import FastAPI, Header, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi import WebSocket, WebSocketDisconnect
from pynput.keyboard import Controller

typist = Controller()

PASSWORD = "27102006"  # use your own

pyautogui.FAILSAFE = False  # keeps buttons working if the mouse is in a corner

app = FastAPI()

@app.middleware("http")
async def no_cache(request, call_next):
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    return response

KEYS = {
    "playpause": "space",
    "back": "left",
    "forward": "right",
    "volup": "volumeup",
    "voldown": "volumedown",
    "mute": "volumemute",
}


@app.post("/action/{name}")
def action(name: str, x_password: str = Header("")):
    if not secrets.compare_digest(x_password.encode(), PASSWORD.encode()):
        raise HTTPException(401, "Wrong password")

    if name in KEYS:
        pyautogui.press(KEYS[name])
    elif name == "shutdown":
        subprocess.run(["shutdown", "/s", "/t", "30"])
    elif name == "cancel":
        subprocess.run(["shutdown", "/a"])
    else:
        raise HTTPException(404, "Unknown action")

    return {"ok": True}

pyautogui.PAUSE = 0  # no delay between mouse moves


@app.websocket("/ws")
async def touchpad(ws: WebSocket):
    await ws.accept()
    try:
        password = await ws.receive_text()
        if not secrets.compare_digest(password.encode(), PASSWORD.encode()):
            await ws.close(code=4001)
            return
        while True:
            m = await ws.receive_json()
            if m["type"] == "move":
                pyautogui.moveRel(m["dx"], m["dy"])
            elif m["type"] == "scroll":
                pyautogui.scroll(m["dy"] * 3)
            elif m["type"] == "key":
                pyautogui.press(m["key"])
            elif m["type"] == "down":
                pyautogui.mouseDown()
            elif m["type"] == "up":
                pyautogui.mouseUp()
            elif m["type"] == "hotkey":
                pyautogui.hotkey(*m["keys"])
            elif m["type"] == "text":
                typist.type(m["text"])
            elif m["type"] == "click":
                pyautogui.click(button=m["button"])
            
    except WebSocketDisconnect:
        pass


app.mount("/", StaticFiles(directory="static", html=True), name="static")