"""
THABAT dashboard relay server.

The Unity app on the Meta Quest sends live JSON to   ws://<this laptop>:8003/unity
The HTML dashboard listens on                          ws://localhost:8003/dashboard
Every message from Unity is forwarded to every open dashboard.
"""
import asyncio
import socket

import websockets

PORT = 8003

dashboard_clients = set()


async def send_to_dashboards(message):
    dead_clients = set()

    for client in dashboard_clients:
        try:
            await client.send(message)
        except Exception:
            dead_clients.add(client)

    for client in dead_clients:
        dashboard_clients.discard(client)


async def handler(websocket):
    path = websocket.request.path

    if path == "/dashboard":
        dashboard_clients.add(websocket)
        print("Dashboard connected")

        try:
            while True:
                await asyncio.sleep(1)
        finally:
            dashboard_clients.discard(websocket)
            print("Dashboard disconnected")

    elif path == "/unity":
        print("Unity (Meta Quest) connected from", websocket.remote_address[0])
        try:
            async for message in websocket:
                await send_to_dashboards(message)
        finally:
            print("Unity (Meta Quest) disconnected")


def laptop_ips():
    ips = set()
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ips.add(info[4][0])
    except OSError:
        pass
    return sorted(ip for ip in ips if not ip.startswith("127."))


async def main():
    print("THABAT Dashboard Server started on port", PORT)
    print("HTML dashboard connects to: ws://localhost:%d/dashboard" % PORT)
    for ip in laptop_ips():
        tag = "   <-- ESP32 glove network" if ip.startswith("192.168.4.") else ""
        print("Unity can reach this laptop at: ws://%s:%d/unity%s" % (ip, PORT, tag))
    print("Waiting for Unity and the dashboard... (Ctrl+C to stop)")

    async with websockets.serve(handler, "0.0.0.0", PORT):
        await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
