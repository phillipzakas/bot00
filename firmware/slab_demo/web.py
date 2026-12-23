"""The demo's small web server: three pages and a few orders. Plain asyncio, so it runs on the chip and on a computer."""
try:
    import asyncio
except ImportError:                    # older MicroPython
    import uasyncio as asyncio
import json

PAGES = {"/": "drive.html", "/face": "face.html", "/setup": "setup.html"}


def args(q):
    d = {}
    for p in q.split("&"):
        if "=" in p:
            k, v = p.split("=", 1)
            d[k] = v
    return d


class Web:
    def __init__(self, motion, clock, save, folder=""):
        self.m, self.clock, self.save, self.folder = motion, clock, save, folder

    def order(self, path, a):
        """Carries out one order. False if there is no such order."""
        m, t = self.m, self.clock()
        if path == "/go":
            m.drive(float(a.get("f", 0)), float(a.get("r", 0)), float(a.get("w", 0)), t)
        elif path == "/flip":
            m.flip(float(a["a"]))
        elif path == "/stop":
            m.stop()
        elif path == "/play":
            m.play()
        elif path == "/wheel":
            m.one_wheel(a["k"], float(a["v"]), t)
        elif path == "/reverse" and a["k"] in ("fl", "fr", "bl", "br"):
            m.reverse(a["k"]); self.save(m.set_up)
        elif path == "/trim":
            m.trim(int(a["s"]) & 1, float(a["d"])); self.save(m.set_up)
        elif path == "/swap":
            m.swap_servos(); self.save(m.set_up)
        elif path != "/state":
            return False
        return True

    async def _page(self, w, name):
        w.write(b"HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\nCache-Control: no-store\r\nConnection: close\r\n\r\n")
        with open(self.folder + name, "rb") as f:
            while True:
                b = f.read(1024)
                if not b:
                    break
                w.write(b)
                await w.drain()

    async def serve(self, r, w):
        try:
            while True:                                          # one connection carries many orders: quicker than a new one each time
                line = await asyncio.wait_for(r.readline(), 20)
                if not line:
                    break
                n = 0
                while True:
                    h = await asyncio.wait_for(r.readline(), 5)
                    n += 1
                    if h in (b"\r\n", b"\n", b"") or n > 60:
                        break
                parts = line.decode().split(" ")
                if len(parts) < 2:
                    break
                path, _, q = parts[1].partition("?")
                if path in PAGES:
                    await self._page(w, PAGES[path])
                    break
                try:
                    ok = self.order(path, args(q))
                    code = "200 OK" if ok else "404 Not Found"
                except (KeyError, ValueError):
                    code = "400 Bad Request"
                body = json.dumps(self.m.state() if code[0] == "2" else {"error": code}).encode()
                w.write(("HTTP/1.1 %s\r\nContent-Type: application/json\r\nCache-Control: no-store\r\nContent-Length: %d\r\n\r\n" % (code, len(body))).encode() + body)
                await w.drain()
        except Exception as e:                                   # a phone that walks away is not an error
            if not isinstance(e, (OSError, asyncio.TimeoutError)):
                print("web:", repr(e))
        finally:
            try:
                w.close()
                await w.wait_closed()
            except Exception:
                pass
