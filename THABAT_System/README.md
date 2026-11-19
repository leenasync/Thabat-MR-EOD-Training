# THABAT: Full System Guide (Glove + Meta Quest 3 + Dashboard)

This folder has the dashboard server and dashboard THABAT needs to run, plus a step-by-step guide. The glove must already be programmed (its firmware is not part of this repository).

```
THABAT_System/
├── server/dashboard_server.py                                Python relay server (port 8003)
├── server/requirements.txt                                   Python package list
├── server/start_server.bat                                   Double-click: starts server + opens dashboard
└── dashboard/thabat_dashboard.html                           Live dashboard (open in a browser)
```

The Unity project itself is the rest of this repository. Main scene: `Assets/Scenes/defensTHONE3rd`. Unity version: **6000.1.14f1**.

---

## 1. How the system works

```
 ┌──────────────┐  Wi-Fi "SmartGlove_AP"   ┌──────────────────┐   ws://<laptop>:8003/unity   ┌──────────────┐  ws://localhost:8003/dashboard  ┌────────────┐
 │ ESP32 glove  │ ───────────────────────▶ │ Meta Quest 3 app │ ───────────────────────────▶ │ Python server│ ─────────────────────────────▶  │ Dashboard  │
 │ 192.168.4.1  │  ws://192.168.4.1:81     │  (Unity build)   │                              │  on laptop   │                                 │ (browser)  │
 └──────────────┘  vibration/speed/move    └──────────────────┘   + score/warnings/level     └──────────────┘                                 └────────────┘
```

1. The **glove** (ESP32 + BNO055 motion sensor + small OLED screen) creates its own Wi-Fi network called **`SmartGlove_AP`**. It sends `vibration`, `speed` and `movement` about 10 times per second on `ws://192.168.4.1:81`.
2. The **Meta Quest 3** joins `SmartGlove_AP`. The Unity app reads the glove (`SmartGloveToHybridAI`), runs the training and AI scoring, then sends the full data to the laptop (`UnityDashboardSender`).
3. The **laptop** also joins `SmartGlove_AP` and runs the **Python server**. The server forwards everything to the **dashboard** in the browser.

All three devices must be on the **same Wi-Fi: `SmartGlove_AP`**.

### Data sent to the dashboard

| Field | From | Meaning |
|---|---|---|
| `vibration` | Glove | Hand tremor (filtered linear acceleration) |
| `speed` | Glove | Hand rotation speed (gyroscope) |
| `movement` | Glove | `Stable` / `Moving` / `Shaking` |
| `score` | Unity AI | Performance score (100 = perfect) |
| `warnings` | Unity AI | Number of warnings |
| `dangerCount` | Unity AI | Number of dangerous moments |
| `level` | Unity | Current level (1, 2, 3); starts the dashboard timer |
| `unityStatus` | Unity AI | AI result text (not shown on the dashboard) |

---

## 2. What you need

**Hardware**
- The smart glove (already programmed), powered by USB or battery
- Meta Quest 3 with a USB-C cable
- Windows laptop with Wi-Fi

**Software on the laptop**
- Unity Hub + **Unity 6000.1.14f1** with **Android Build Support** (includes OpenJDK, Android SDK and NDK)
- **Python 3.10+** from python.org. During install, tick **"Add python.exe to PATH"**.
- **Meta Horizon** app on a phone (only needed once, to enable Developer Mode)

---

## 3. One-time setup

### 3.1 Enable Developer Mode on the Quest 3
1. In the **Meta Horizon** phone app: Menu → Devices → your Quest 3 → Headset settings → **Developer Mode → ON**.
2. Restart the headset.
3. Plug the Quest into the laptop with USB-C. In the headset, accept **"Allow USB debugging"** and tick **"Always allow from this computer"**.

### 3.2 Install the Python package
In a terminal:
```
python -m pip install websockets
```
(`start_server.bat` also does this automatically.)

### 3.3 Open the Unity project
1. Unity Hub → Add → choose this repository folder, using Unity **6000.1.14f1**.
2. Wait for the first import (5 to 20 minutes). If a Safe Mode popup appears, click **Ignore**.
3. Open `Assets/Scenes/defensTHONE3rd`.
4. File → Build Profiles → **Android** must be the active platform, and `defensTHONE3rd` must be the only ticked scene.

---

## 4. Running a session (every time)

Follow this order.

### Step 1: Turn on the glove
- Power the glove and **keep your hand completely still for about 3 seconds**. The OLED shows "Calibration… Keep hand still", then "Calibration Done".
- The OLED then shows live `Vib`, `Speed` and `Status`.
- If the OLED says **"BNO055 ERROR – Check wiring"**, the sensor is not connected properly.

### Step 2: Connect the laptop to the glove Wi-Fi
- Windows Wi-Fi → connect to **`SmartGlove_AP`**, password **`12345678`**.
- Windows will say **"No internet"**. That's normal. Stay connected.

### Step 3: Start the server and dashboard
- Double-click **`THABAT_System/server/start_server.bat`**.
  - It checks the Python package, opens the dashboard in the browser and starts the server.
  - Or do it by hand: `python dashboard_server.py` in the `server` folder, then open `dashboard/thabat_dashboard.html`.
- The server window prints a line such as `Unity can reach this laptop at: ws://192.168.4.X:8003/unity   <-- ESP32 glove network`.
- **The first time only:** if Windows Firewall asks about Python, tick **both Private and Public** networks and click **Allow**.
- The dashboard should show **"Waiting for Glove"** (yellow). That means the dashboard is connected to the server.

### Step 4: Connect the Quest 3 to the glove Wi-Fi
- In the headset: Settings → Wi-Fi → **`SmartGlove_AP`**, password **`12345678`**.
- If the Quest warns "no internet", choose to **stay connected**.

### Step 5: Build and install the app (only after Unity changes)
- Plug in the Quest → Unity → File → Build Profiles → **Build And Run**.
- After the first install, you can start the app from the headset: App Library → **Unknown Sources** → **VRgroupFinal**.

### Step 6: Play
1. Start the app in the headset.
2. Within a few seconds the dashboard turns **"Connected"** (green), and vibration, speed and status move live.
3. Press **Start** in the app. The level instructions show, then the bomb appears. The dashboard timer starts at **LEVEL 1**.
4. Cut the safe wire with the wire cutters. Levels 2 and 3 follow, and the dashboard timer resets for each level.

---

## 5. Notes on the networking

- The laptop gets its address from the glove (`192.168.4.2`, `.3`, `.4`, …), and it can change every time.
  **You don't need to change anything:** the Unity app tries `192.168.4.3` first, then automatically tries `192.168.4.2` to `192.168.4.10` on port 8003 until it finds the server, and it reconnects on its own if the connection drops.
  (These settings are on the `DashboardSender` object → `UnityDashboardSender` component in the scene.)
- The glove address **`ws://192.168.4.1:81`** is fixed. It's set on the `SmartGloveReceiver` object (`SmartGloveToHybridAI` → `esp32Url`). Don't change it.
- The ESP32 hotspot supports only a few devices at a time. Keep only the **Quest and the laptop** connected to it.

---

## 6. Troubleshooting

| Problem | What to check |
|---|---|
| Dashboard says **"Disconnected"** (red) | The server isn't running. Start `start_server.bat` and refresh the browser page. |
| Dashboard stuck on **"Waiting for Glove"** | 1) Laptop **and** Quest are both on `SmartGlove_AP`. 2) The server window shows a `192.168.4.x` address. 3) Windows Firewall allowed Python on **Public** networks. 4) The app is actually running in the headset. 5) The server window prints `Unity (Meta Quest) connected` when it works. |
| Glove values don't move in the app | The Quest is not on `SmartGlove_AP`, or the glove was restarted. Restart the glove, wait for calibration, then restart the app. |
| Glove OLED shows **BNO055 ERROR** | The motion sensor isn't connected properly. Check the glove's wiring and power. |
| Readings are noisy when the hand is still | Restart the glove and keep the hand **completely still** during the 3-second calibration. |
| Unity shows **red errors** after opening | Close Unity, delete the `Library` folder, reopen, and wait for the full import. |
| **Build And Run** can't find the Quest | Re-plug USB, accept "Allow USB debugging" inside the headset, and check that Developer Mode is ON. |

**Seeing the app's logs from the headset** (Quest plugged in by USB; `adb` comes with Unity's Android tools):
```
adb logcat -s Unity | findstr /i "Dashboard ESP32"
```
- `Connected to Dashboard Server: ws://192.168.4.X:8003/unity` means the dashboard link works.
- `Connecting to ESP32: ws://192.168.4.1:81` means the app is trying to reach the glove.

---

## 7. Quick checklist

- [ ] Glove on, calibrated (hand still for 3 s), OLED shows live values
- [ ] Laptop on `SmartGlove_AP` (password `12345678`)
- [ ] `start_server.bat` running, dashboard says "Waiting for Glove"
- [ ] Quest on `SmartGlove_AP`
- [ ] App started in the headset, dashboard says "Connected"
- [ ] Press Start in the app, play the levels
