"""Line 1 simulator for the Fuuz MES Developer course.

Runs an OPC UA server and an MQTT publisher that behave like the course's three-machine packaging line:

  Machine 1 (m1)  golden standard, OPC UA                   demo.plant1.line1.m1.*  (+ Mes.AndonLight)
  Machine 2 (m2)  golden standard, OPC UA, line constraint  demo.plant1.line1.m2.*  (+ order context and handshake)
                  vision station on MQTT for rejects        demo/plant1/line1/m2/Count/Reject

Line 2 (line2.filler, line2.capper) is a second line wired by hand on the Line Setup page: its PLC speaks in
numbers, not the line standard (State 0 stopped, 1 running, 2 idle, 3 starved, 4 blocked, 5 faulted; FaultCode is the
plant's fault table; GoodCount and RejectCount are DINT totals). --no-line2 leaves it out.

Machine 3 (m3) is not simulated here. In the course it runs on the Fuuz ControlLogix simulator (EtherNet/IP),
see README.md. --legacy-m3 adds an older OPC UA stand-in for M3 (PLC3_* tags and an MQTT checkweigher) for a
laptop that can't run Docker; the reference Edge 02 mapper targets the ControlLogix tags, not these.

Usage:
  pip install asyncua paho-mqtt
  python line_sim.py --mqtt-host localhost --opcua-port 4840 [--speed 2] [--fault-rate 0.02]

The OPC UA endpoint is opc.tcp://<this machine>:4840/fuuz-course/ with anonymous access (training only).
"""
import argparse, asyncio, json, random
from datetime import datetime, timezone

from asyncua import Server, ua
import paho.mqtt.client as mqtt

STATES = ["STOPPED", "IDLE", "EXECUTE", "HELD", "SUSPENDED", "ABORTED", "CHANGEOVER"]


def now():
    return datetime.now(timezone.utc).isoformat()


def log(message):
    """One line on the console (docker compose logs line-sim) for what the MES wrote to the line."""
    print(f"{datetime.now().strftime('%H:%M:%S')}  {message}", flush=True)


class StandardMachine:
    """A machine that follows the line standard (G3 to G9)."""

    def __init__(self, server, ns, parent, name, cycle_s, constraint=False):
        self.server, self.ns, self.name, self.cycle_s, self.constraint = server, ns, name, cycle_s, constraint
        self.parent = parent
        self.good = 0
        self.reject = 0
        self.state = "IDLE"
        self.fault = 0
        self.heartbeat = 0
        self.nodes = {}
        self.vtypes = {}
        self.light = "OFF"

    async def build(self):
        base = f"demo.plant1.line1.{self.name}"
        obj = await self.parent.add_object(ua.NodeId(base, self.ns), f"{self.name}")

        async def var(path, value, vtype, writable=False):
            node = await obj.add_variable(ua.NodeId(f"{base}.{path}", self.ns), path, value, vtype)
            if writable:
                await node.set_writable()
            self.nodes[path] = node
            self.vtypes[path] = vtype

        await var("State", self.state, ua.VariantType.String)
        await var("Mode", "PRODUCTION", ua.VariantType.String)
        await var("Count.Good", 0, ua.VariantType.UInt32)
        await var("Count.Reject", 0, ua.VariantType.UInt32)
        await var("Fault.Code", 0, ua.VariantType.Int32)
        await var("Rate.IdealCycleTime", float(self.cycle_s), ua.VariantType.Double)
        await var("Health.Heartbeat", 0, ua.VariantType.Int32)
        await var("Mes.AndonLight", "OFF", ua.VariantType.String, True)
        if self.constraint:
            await var("Order.Number", "", ua.VariantType.String, True)
            await var("Order.Product", "", ua.VariantType.String, True)
            await var("Order.IdealCycleTime", 0.0, ua.VariantType.Double, True)
            await var("Mes.OrderReq", False, ua.VariantType.Boolean, True)
            await var("Mes.OrderAck", False, ua.VariantType.Boolean)

    async def set(self, path, value):
        await self.nodes[path].write_value(ua.Variant(value, self.vtypes[path]))

    async def step(self, dt, fault_rate, mqtt_client):
        self.heartbeat += 1
        await self.set("Health.Heartbeat", self.heartbeat)
        if self.constraint:
            req = await self.nodes["Mes.OrderReq"].read_value()
            ack = await self.nodes["Mes.OrderAck"].read_value()
            if req and not ack:
                await self.set("Mes.OrderAck", True)
                self.state = "EXECUTE"
                order = await self.nodes["Order.Number"].read_value()
                product = await self.nodes["Order.Product"].read_value()
                log(f"{self.name}: order request for {order or '(no number)'}, product {product or '(none)'}: "
                    "acknowledged on Mes.OrderAck")
            elif not req and ack:
                await self.set("Mes.OrderAck", False)
                log(f"{self.name}: order request cleared, Mes.OrderAck reset")
        light = await self.nodes["Mes.AndonLight"].read_value()
        if light != self.light:
            log(f"{self.name}: andon light {self.light} -> {light}")
            self.light = light
        if self.state == "EXECUTE":
            if random.random() < fault_rate * dt:
                self.state, self.fault = "HELD", random.choice([1, 2, 3, 5, 8])
            else:
                made = int(dt / self.cycle_s + random.random())
                self.good += made
                if made and random.random() < 0.03:
                    self.reject += 1
                    if self.constraint and mqtt_client:  # vision station publishes rejects over MQTT
                        mqtt_client.publish("demo/plant1/line1/m2/Count/Reject",
                                            json.dumps({"value": self.reject, "timestamp": now()}), qos=1)
                    else:
                        await self.set("Count.Reject", self.reject)
                await self.set("Count.Good", self.good)
        elif self.state == "HELD" and random.random() < 0.2 * dt:
            self.state, self.fault = "EXECUTE", 0
        elif self.state == "IDLE" and random.random() < 0.3 * dt:
            self.state = "EXECUTE"
        await self.set("Fault.Code", self.fault)
        await self.set("State", self.state)


class Line2Machine:
    """A Line 2 machine whose PLC was programmed before any MES: integer states, its own tag names."""
    CODES = {"STOPPED": 0, "RUNNING": 1, "IDLE": 2, "STARVED": 3, "BLOCKED": 4, "FAULTED": 5}

    def __init__(self, ns, parent, name, cycle_s):
        self.ns, self.parent, self.name, self.cycle_s = ns, parent, name, cycle_s
        self.state, self.fault, self.good, self.reject = "IDLE", 0, 0, 0
        self.nodes = {}

    async def build(self):
        base = f"line2.{self.name}"
        obj = await self.parent.add_object(ua.NodeId(base, self.ns), self.name)
        for tag, value, vtype in [("State", 2, ua.VariantType.Int32), ("FaultCode", 0, ua.VariantType.Int32),
                                  ("GoodCount", 0, ua.VariantType.Int32), ("RejectCount", 0, ua.VariantType.Int32)]:
            self.nodes[tag] = (await obj.add_variable(ua.NodeId(f"{base}.{tag}", self.ns), tag, value, vtype), vtype)

    async def set(self, tag, value):
        node, vtype = self.nodes[tag]
        await node.write_value(ua.Variant(value, vtype))

    async def step(self, dt, fault_rate):
        r = random.random()
        if self.state == "RUNNING":
            if r < fault_rate * dt:
                self.state, self.fault = "FAULTED", random.choice([1, 2, 4, 5, 8])
            elif r < fault_rate * 2 * dt:
                self.state = random.choice(["STARVED", "BLOCKED"])
            else:
                made = int(dt / self.cycle_s + random.random())
                self.good += made
                if made and random.random() < 0.03:
                    self.reject += 1
        elif self.state == "FAULTED" and r < 0.15 * dt:
            self.state, self.fault = "RUNNING", 0
        elif self.state in ("STARVED", "BLOCKED") and r < 0.25 * dt:
            self.state = "RUNNING"
        elif self.state in ("IDLE", "STOPPED") and r < 0.3 * dt:
            self.state = "RUNNING"
        await self.set("GoodCount", self.good)
        await self.set("RejectCount", self.reject)
        await self.set("FaultCode", self.fault)
        await self.set("State", self.CODES[self.state])


class LegacyMachine:
    """Machine 3: a PLC that was never set up for MES."""

    def __init__(self, ns, parent, cycle_s):
        self.ns, self.parent, self.cycle_s = ns, parent, cycle_s
        self.cnt = 32000          # starts near rollover so learners see it wrap
        self.run = False
        self.fault_word = 0
        self.door = False
        self.estop = False
        self.rej = 0
        self.nodes = {}

    async def build(self):
        obj = await self.parent.add_object(ua.NodeId("PLC3", self.ns), "PLC3")
        for name, value, vtype in [("PLC3_MTR_RUN", False, ua.VariantType.Boolean),
                                   ("PLC3_FLT_WORD", 0, ua.VariantType.Int16),
                                   ("PLC3_DOOR_OPEN", False, ua.VariantType.Boolean),
                                   ("PLC3_ESTOP", False, ua.VariantType.Boolean),
                                   ("PLC3_CNT", 0, ua.VariantType.Int16)]:
            self.nodes[name] = await obj.add_variable(ua.NodeId(name, self.ns), name, value, vtype)

    async def step(self, dt, fault_rate, mqtt_client, shift_reset=False):
        if shift_reset:
            self.cnt, self.rej = 0, 0
        r = random.random()
        if self.fault_word:
            if r < 0.25 * dt:
                self.fault_word = 0
        elif self.door:
            if r < 0.3 * dt:
                self.door = False
        elif r < fault_rate * dt:
            self.fault_word = 1 << random.choice([0, 1, 4, 6])
            self.run = False
        elif r < fault_rate * 1.5 * dt:
            self.door, self.run = True, False
        else:
            self.run = True
        if self.run:
            self.cnt += int(dt / self.cycle_s + random.random())
            if self.cnt > 32767:
                self.cnt -= 32768
            if random.random() < 0.02 and mqtt_client:
                self.rej += 1
                mqtt_client.publish("legacy/checkweigher3", json.dumps({"rej": self.rej, "st": "ok"}), qos=0)
        await self.nodes["PLC3_MTR_RUN"].write_value(self.run)
        await self.nodes["PLC3_FLT_WORD"].write_value(ua.Variant(self.fault_word, ua.VariantType.Int16))
        await self.nodes["PLC3_DOOR_OPEN"].write_value(self.door)
        await self.nodes["PLC3_ESTOP"].write_value(self.estop)
        await self.nodes["PLC3_CNT"].write_value(ua.Variant(self.cnt, ua.VariantType.Int16))


def allow_parallel_sessions():
    """Let one connection carry several OPC UA sessions.

    A gateway can open a short status session on the connection it already uses for data, then close it.
    asyncua's server keeps only one session per connection, so the new session replaced the data session
    and closing it left every later data request failing (BadSessionNotActivated): tag values stopped.
    This keeps each connection's sessions by authentication token and runs each request in its own session."""
    from asyncua.server.uaprocessor import UaProcessor
    if getattr(UaProcessor, "_fuuz_parallel_sessions", False):
        return
    original = UaProcessor._process_message
    CREATE = ua.ObjectIds.CreateSessionRequest_Encoding_DefaultBinary
    CLOSE = ua.ObjectIds.CloseSessionRequest_Encoding_DefaultBinary

    def token(session):
        return getattr(session, "auth_token", None) if session is not None else None

    async def process(self, typeid, requesthdr, seqhdr, body):
        sessions = self.__dict__.setdefault("_fuuz_sessions", {})
        rid = typeid.Identifier if typeid.NamespaceIndex == 0 else None
        if rid != CREATE:
            mine = sessions.get(getattr(requesthdr, "AuthenticationToken", None))
            if mine is not None and mine is not self.session:
                self.session = mine
        result = await original(self, typeid, requesthdr, seqhdr, body)
        if rid == CREATE and token(self.session) is not None:
            sessions[token(self.session)] = self.session
        elif rid == CLOSE:
            sessions.pop(token(self.session), None)
            if sessions:  # another session on this connection is still open: carry on with it
                self.session = next(reversed(sessions.values()))
                self._closing = False
                task = getattr(self, "_session_watchdog_task", None)
                if task is not None and task.done() and hasattr(self, "_session_watchdog_loop"):
                    self._session_watchdog_task = asyncio.create_task(self._session_watchdog_loop())
        return result

    UaProcessor._process_message = process
    UaProcessor._fuuz_parallel_sessions = True


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--opcua-port", type=int, default=4840)
    ap.add_argument("--mqtt-host", default="localhost")
    ap.add_argument("--mqtt-port", type=int, default=1883)
    ap.add_argument("--speed", type=float, default=1.0, help="simulation seconds per real second")
    ap.add_argument("--fault-rate", type=float, default=0.01, help="faults per running second")
    ap.add_argument("--legacy-m3", action="store_true",
                    help="also simulate an OPC UA stand-in for Machine 3 (use the ControlLogix simulator when you can)")
    ap.add_argument("--no-line2", action="store_true", help="leave out Line 2 (the Line Setup page's line)")
    ap.add_argument("--shift-reset-minutes", type=float, default=60,
                    help="Machine 3 resets its counters this often (simulated shift change)")
    a = ap.parse_args()

    allow_parallel_sessions()
    server = Server()
    await server.init()
    server.set_endpoint(f"opc.tcp://0.0.0.0:{a.opcua_port}/fuuz-course/")
    server.set_server_name("Fuuz MES Course Line 1 Simulator")
    server.set_security_policy([ua.SecurityPolicyType.NoSecurity])
    ns = await server.register_namespace("urn:fuuz-course:line1")
    root = await server.nodes.objects.add_folder(ua.NodeId("Line1", ns), "Line1")

    m1 = StandardMachine(server, ns, root, "m1", cycle_s=1.2)
    m2 = StandardMachine(server, ns, root, "m2", cycle_s=1.5, constraint=True)
    m3 = LegacyMachine(ns, root, cycle_s=1.4) if a.legacy_m3 else None
    for m in (m1, m2, m3) if m3 else (m1, m2):
        await m.build()
    line2 = []
    if not a.no_line2:
        root2 = await server.nodes.objects.add_folder(ua.NodeId("Line2", ns), "Line2")
        line2 = [Line2Machine(ns, root2, "filler", 1.0), Line2Machine(ns, root2, "capper", 1.1)]
        for m in line2:
            await m.build()

    client = None
    try:
        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="fuuz-course-line1-sim")
        client.connect(a.mqtt_host, a.mqtt_port)
        client.loop_start()
        client.publish("demo/plant1/line1/m2/State", json.dumps({"value": "IDLE", "timestamp": now()}), qos=1,
                       retain=True)
    except Exception as e:  # MQTT is optional for the OPC UA labs
        print(f"MQTT not connected ({e}); continuing with OPC UA only")
        client = None

    print(f"OPC UA: opc.tcp://localhost:{a.opcua_port}/fuuz-course/   MQTT: {a.mqtt_host}:{a.mqtt_port}")
    tick, dt = 0, 1.0 * a.speed
    async with server:
        while True:
            tick += 1
            reset = (tick * dt) % (a.shift_reset_minutes * 60) < dt
            await m1.step(dt, a.fault_rate, None)
            await m2.step(dt, a.fault_rate, client)
            if m3:
                await m3.step(dt, a.fault_rate, client, shift_reset=reset)
            for m in line2:
                await m.step(dt, a.fault_rate)
            await asyncio.sleep(1.0)


if __name__ == "__main__":
    asyncio.run(main())
