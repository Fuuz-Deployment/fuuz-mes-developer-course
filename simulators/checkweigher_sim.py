"""Vendor checkweigher (Machine 4) for the Fuuz MES Developer course, Lab 6b.

A skid bought with its own controller: it weighs every case leaving Line 1 and publishes its own JSON over MQTT.
It follows none of the line standard. Every message is a vendor payload with no timestamp:

  vendor/cw01/result   one message per case
                       {"seq": 1842, "wt": 12.43, "res": "OK", "cnt_ok": 1790, "cnt_rej": 52, "st": "RUN"}
                       res is OK, UW (underweight, rejected) or OW (overweight, rejected)
  vendor/cw01/status   every 5 seconds, and whenever the belt starts or stops
                       {"st": "RUN", "aw": 0} or {"st": "STOP", "aw": 5}
                       aw is the alarm word, one bit per alarm: 0 belt jam, 1 load cell fault,
                       2 reject flap air low, 3 skid e-stop (several can be set at once)

cnt_ok and cnt_rej start from zero whenever the checkweigher restarts.

Usage:
  pip install paho-mqtt
  python checkweigher_sim.py --mqtt-host localhost [--mqtt-port 1883] [--cycle 1.4] [--stop-rate 0.005]
"""
import argparse, json, random, time

import paho.mqtt.client as mqtt

TARGET_G, TOL_G = 12400.0, 150.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mqtt-host", default="localhost")
    ap.add_argument("--mqtt-port", type=int, default=1883)
    ap.add_argument("--cycle", type=float, default=1.4, help="seconds per case")
    ap.add_argument("--stop-rate", type=float, default=0.005, help="belt stops per running second")
    a = ap.parse_args()

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="fuuz-course-checkweigher")
    client.connect(a.mqtt_host, a.mqtt_port)
    client.loop_start()
    print(f"Checkweigher publishing to {a.mqtt_host}:{a.mqtt_port} vendor/cw01/#")

    seq = ok = rej = 0
    running, stopped_until, aw = True, 0.0, 0
    last_status = next_case = 0.0

    def status():
        msg = {"st": "RUN" if running else "STOP", "aw": aw}
        client.publish("vendor/cw01/status", json.dumps(msg), qos=0)

    status()
    while True:
        t = time.monotonic()
        if running and random.random() < a.stop_rate:
            running = False
            aw = random.choice([1, 2, 4, 8, 1 | 4, 2 | 8])  # one alarm, or two at once
            stopped_until = t + random.uniform(15, 60)
            status()
        elif not running and t >= stopped_until:
            running, aw = True, 0
            status()
        if running and t >= next_case:
            seq += 1
            wt = round(random.gauss(TARGET_G, 70) / 1000, 3)
            res = "UW" if wt * 1000 < TARGET_G - TOL_G else "OW" if wt * 1000 > TARGET_G + TOL_G else "OK"
            ok, rej = (ok + 1, rej) if res == "OK" else (ok, rej + 1)
            client.publish("vendor/cw01/result", json.dumps(
                {"seq": seq, "wt": wt, "res": res, "cnt_ok": ok, "cnt_rej": rej, "st": "RUN"}), qos=0)
            next_case = t + a.cycle
        if t - last_status >= 5:
            status()
            last_status = t
        time.sleep(0.1)


if __name__ == "__main__":
    main()
