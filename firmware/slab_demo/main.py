"""Slab demo: drive four mecanum wheels and flip the phone, from a web page the chip serves on its own Wi-Fi.
Runs on MicroPython on a Pico 2 W or an ESP32-S3. Pins are in demo_config.py; build steps in hardware/print/slab/README.md."""
import asyncio
import json
import sys
import time

import machine
import network
from machine import PWM, Pin

import demo_config as cfg
from motion import WHEELS, Motion
from web import Web

ESP = sys.platform == "esp32"


class Motor:
    """Two pins: one pulses, the other stays low. Only the pulsing pin owns a PWM channel (an ESP32-S3 has eight, a C5 six)."""

    def __init__(self, pins):
        self.pins, self.pwm, self.on, self.duty = pins, None, None, 0
        for p in pins:
            Pin(p, Pin.OUT, value=0)

    def __call__(self, v):
        side = None if v == 0 else 0 if v > 0 else 1
        if side != self.on:
            if self.pwm:
                self.pwm.duty_u16(0)
                self.pwm.deinit()
                self.pwm = None
            for p in self.pins:
                Pin(p, Pin.OUT, value=0)
            self.on, self.duty = side, 0
            if side is not None:
                self.pwm = PWM(Pin(self.pins[side]), freq=cfg.MOTOR_HZ, duty_u16=0)
        d = int(min(1.0, abs(v)) * 65535)
        if self.pwm and d != self.duty:
            self.duty = d
            self.pwm.duty_u16(d)


class Servo:
    def __init__(self, pin):
        self.pin, self.pwm, self.us = pin, None, None
        Pin(pin, Pin.OUT, value=0)

    def __call__(self, us):
        if us == self.us:
            return
        self.us = us
        if us is None:
            self.pwm.duty_u16(0)
        elif self.pwm is None:
            self.pwm = PWM(Pin(self.pin), freq=50, duty_u16=int(us * 65535 // 20000))
        else:
            self.pwm.duty_u16(int(us * 65535 // 20000))


def load():
    try:
        with open("slab_setup.json") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def save(d):
    with open("slab_setup.json", "w") as f:
        json.dump(d, f)


motors = {k: Motor(cfg.MOTORS[k]) for k in WHEELS}
servos = (Servo(cfg.SERVO_LEFT), Servo(cfg.SERVO_RIGHT))
clock = lambda: time.ticks_ms() / 1000
motion = Motion(cfg, lambda k, v: motors[k](v), lambda s, us: servos[s](us), load())
beat = [time.ticks_ms()]


def all_off():
    for k in WHEELS:
        try:
            motors[k](0)
        except Exception as e:
            print("motor off:", e)


def guard(_):
    """From a timer, outside the main loop: if the loop hangs while the wheels turn, stop them."""
    if time.ticks_diff(time.ticks_ms(), beat[0]) > 400 and any(m.on is not None for m in motors.values()):
        all_off()
        print("guard: wheels stopped")


def hotspot():
    ap = network.WLAN(network.AP_IF)
    if ESP:
        ap.active(True)
        ap.config(essid=cfg.WIFI_NAME, password=cfg.WIFI_PASSWORD, authmode=network.AUTH_WPA2_PSK)
    else:
        ap.config(essid=cfg.WIFI_NAME, password=cfg.WIFI_PASSWORD)
        ap.active(True)
        ap.config(pm=0xA11140)            # no radio naps: quicker answers
    for _ in range(100):
        if ap.active():
            break
        time.sleep_ms(50)
    return ap.ifconfig()[0]


async def run():
    ip = hotspot()
    await asyncio.start_server(Web(motion, clock, save).serve, "0.0.0.0", 80)
    print("slab demo ready: Wi-Fi", cfg.WIFI_NAME, " http://%s" % ip)
    last = time.ticks_ms()
    while True:
        now = time.ticks_ms()
        motion.tick(now / 1000, time.ticks_diff(now, last) / 1000)
        last = beat[0] = now
        await asyncio.sleep_ms(20)


timer = machine.Timer(0) if ESP else machine.Timer()
timer.init(period=100, mode=machine.Timer.PERIODIC, callback=guard)
try:
    asyncio.run(run())
finally:
    all_off()
    timer.deinit()
