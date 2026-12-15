from collections import deque
import logging, math, os, time, threading

rows=deque(maxlen=100)
lock=threading.Lock()
status="Waiting for UART"
raw=""
port=os.getenv("LORA_PORT","/dev/serial0")
labels=["Temperature","Humidity","Water tank","Light","Soil moisture","Rain","Battery","RSSI","SNR"]
units=["°C","%","%","lux","%","","V","dBm","dB"]

def parse(line):
    p=[x.strip() for x in line.strip().split(",")]
    if p[0]=="RX": p=p[1:]
    if len(p)<2 or not p[0].isascii() or not p[0].isdigit():
        raise ValueError("Expected RX,ID,T or a numeric packet ID")
    n=int(p[0])
    if p[1]=="PING": return None
    fields=p[2:] if p[1]=="T" else p[1:]
    if len(fields) not in (4,9):
        raise ValueError(f"Got {len(fields)} values after header, expected 4 or 9 including RSSI and SNR")
    if len(fields)==4: fields=fields[:2]+[None]*5+fields[2:]
    v=[]
    for name,x in zip(labels,fields):
        if x is None:
            v.append(None)
            continue
        try: value=float(x)
        except ValueError: raise ValueError(f"Invalid {name}: {x!r}") from None
        if not math.isfinite(value): raise ValueError(f"Invalid {name}")
        v.append(value)
    for i in (1,2,4):
        if v[i] is not None and not 0<=v[i]<=100: raise ValueError(labels[i]+" outside 0–100%")
    if v[5] not in (0,1,None): raise ValueError("Rain must be 0 or 1")
    return dict(id=n,values=v,stamp=time.time(),clock=time.strftime("%H:%M:%S"))

def report(row):
    print("Packet ID     :",row["id"])
    for name,x,u in zip(labels,row["values"],units):
        if x is None: continue
        value=("Detected" if x else "No rain") if name=="Rain" else f"{x:g} {u}"
        print(f"{name:14}: {value}")
    print("-"*36,flush=True)

def receive(line):
    global status,raw
    if line in ("READY","MASTER READY"): return
    print("Raw Data:",line,flush=True)
    try:
        row=parse(line)
        msg=("Link test only · start the Ground simulator" if row is None else
             "Two-sensor packet · five readings unavailable" if row["values"][2] is None else "Seven sensors received")
    except ValueError as e:
        row=None
        msg="Rejected · "+str(e)
    with lock:
        raw=line
        status=msg
        if row: rows.append(row)
    if row: report(row)
    else: print(msg,flush=True)

def listen():
    import serial
    global status
    while True:
        try:
            with serial.Serial(port,115200,timeout=1) as dev:
                status="UART open · waiting on "+port
                while True:
                    b=dev.readline(512)
                    if b.strip(): receive(b.decode("ascii","replace").strip())
        except OSError as e:
            status=str(e)
            time.sleep(3)

def create_app():
    from flask import Flask,jsonify,render_template
    app=Flask(__name__)
    logging.getLogger("werkzeug").setLevel(logging.WARNING)
    @app.route("/")
    def home(): return render_template("index.html")
    @app.route("/data")
    def data():
        with lock:
            return jsonify(history=list(rows),status=status,raw=raw,
                age=int(time.time()-rows[-1]["stamp"]) if rows else None)
    return app

if __name__=="__main__":
    import serial
    app=create_app()
    threading.Thread(target=listen,daemon=True).start()
    print("Dashboard http://localhost:5000 | UART",port,flush=True)
    app.run(host="0.0.0.0",port=5000,debug=False,use_reloader=False)

