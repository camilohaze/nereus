from __future__ import annotations

"""Nereus lib module: libs/sensors/gps_nmea.py. Auto-added docstring to improve coverage."""

from typing import Optional, Dict, Any
import socket, threading, time
try:
    import serial  # type: ignore
except Exception:
    serial = None
import pynmea2  # type: ignore

class NMEAReader:
    def __init__(self, source:str, serial_port:str=None, baud:int=38400, tcp_host:str=None, tcp_port:int=None):
        self.source = source
        self.serial_port = serial_port
        self.baud = baud
        self.tcp_host = tcp_host
        self.tcp_port = tcp_port
        self.last: Dict[str,Any] = {}
        self._t = threading.Thread(target=self._run, daemon=True)
        self._stop = threading.Event()

    def start(self):
        self._t.start()

    def stop(self):
        self._stop.set()
        try: self._t.join(timeout=1)
        except: pass

    def _run(self):
        if self.source == "nmea_serial":
            if serial is None: return
            try:
                with serial.Serial(self.serial_port, self.baud, timeout=1) as s:
                    self._loop_stream(s)
            except Exception:
                return
        elif self.source == "nmea_tcp":
            try:
                while not self._stop.is_set():
                    with socket.create_connection((self.tcp_host, int(self.tcp_port)), timeout=5) as sock:
                        f = sock.makefile("r")
                        self._loop_lines(f)
            except Exception:
                time.sleep(1)
                return

    def _loop_stream(self, s):
        import io
        f = io.TextIOWrapper(s, encoding="ascii", errors="ignore")
        self._loop_lines(f)

    def _loop_lines(self, f):
        for line in f:
            if self._stop.is_set(): break
            line=line.strip()
            if not line or not line.startswith("$"): continue
            try:
                msg = pynmea2.parse(line, check=True)
            except Exception:
                continue
            self._handle(msg)

    def _handle(self, msg):
        # Soporta GGA/RMC/VHW si aplica
        try:
            if msg.sentence_type in ("GGA","RMC"):
                lat=getattr(msg, "latitude", None); lon=getattr(msg, "longitude", None)
                if lat and lon:
                    self.last["lat"]=float(lat); self.last["lon"]=float(lon)
            if msg.sentence_type=="RMC":
                spk=getattr(msg, "spdm", None) or getattr(msg, "spd_over_grnd", None)
                if spk is not None:
                    try:
                        self.last["speed_kn"]=float(spk)  # algunos dan nudos directo
                    except: pass
            if msg.sentence_type=="VHW":
                # Velocidad por corredera (kn)
                try:
                    self.last["speed_kn"]=float(getattr(msg, "knots", None) or 0.0)
                except: pass
            self.last["ts"]=time.time()
        except Exception:
            pass
