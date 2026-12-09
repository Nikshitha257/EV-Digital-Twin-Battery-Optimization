"""Optional local MQTT telemetry logger; no actuator commands are sent."""
import argparse
import json
from pathlib import Path
from src.ev_twin.telemetry import parse_packet, LowPass, driving_pattern

def main():
    import paho.mqtt.client as mqtt
    p=argparse.ArgumentParser(); p.add_argument('--host',default='localhost'); p.add_argument('--port',type=int,default=1883); p.add_argument('--output',default='outputs/sensor.jsonl'); a=p.parse_args()
    path=Path(a.output); path.parent.mkdir(parents=True,exist_ok=True)
    filt=LowPass(); last=None
    def on_connect(client, userdata, flags, reason_code, properties):
        if reason_code == 0: client.subscribe('ev-twin/telemetry')
    def on_message(client, userdata, msg):
        nonlocal last, filt
        try:
            row=parse_packet(msg.payload); now=row['uptime_ms']
            if last is not None and now <= last: filt=LowPass(); last=None
            dt=1 if last is None else (now-last)/1000
            last=now; row['driving_pattern']=driving_pattern(filt.update(row['accel_x'],dt))
            with path.open('a') as f: f.write(json.dumps(row)+'\n')
        except (ValueError, TypeError, UnicodeError) as exc: print('Rejected packet:',exc)
    client=mqtt.Client(mqtt.CallbackAPIVersion.VERSION2); client.on_connect=on_connect; client.on_message=on_message
    client.connect(a.host,a.port); client.loop_forever()
if __name__=='__main__': main()
