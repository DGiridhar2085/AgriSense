import serial,random,time,sys
with serial.Serial(sys.argv[1] if len(sys.argv)>1 else "COM9",115200,timeout=3,write_timeout=5) as esp:
    time.sleep(3)
    esp.reset_input_buffer()
    while True:
        values=[round(random.uniform(20,45),2),round(random.uniform(30,95),2),random.randint(0,100),random.randint(0,100000),random.randint(0,100),random.randint(0,1),round(random.uniform(3,4.2),2)]
        line="T,"+",".join(map(str,values))
        esp.write((line+"\n").encode("ascii"))
        print("Transmitted:",line,flush=True)
        print("Response:",esp.readline().decode(errors="replace").strip() or "No reply",flush=True)
        time.sleep(30)

