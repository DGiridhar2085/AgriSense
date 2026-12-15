#include <SPI.h>
#include <LoRa.h>
const long RADIO_HZ = 433000000L; // 433 MHz on both boards
void setup(){
  Serial.begin(115200);
  Serial.setTimeout(150);
  if(!RADIO_HZ){
    while(true){ Serial.println("Set RADIO_HZ in both sketches"); delay(3000); }
  }
  SPI.begin(18,19,23,5);
  LoRa.setPins(5,14,26);
  LoRa.setSPIFrequency(4000000);
  if(!LoRa.begin(RADIO_HZ)){
    while(true){Serial.println("Radio init failed"); delay(3000);}
  }
  LoRa.setTxPower(5);
  LoRa.setSpreadingFactor(7);
  LoRa.setSignalBandwidth(125000);
  LoRa.setCodingRate4(5);
  LoRa.setSyncWord(0x21);
  LoRa.enableCrc();
  Serial.println("READY");
}
String readRadio(){
  int n=LoRa.parsePacket();
  String s;
  while(n-- > 0) s+=(char)LoRa.read();
  return s;
}
void transmit(const String &s){
  LoRa.beginPacket();
  LoRa.print(s);
  LoRa.endPacket();
}

uint32_t seq=0, nextPing=3000;
bool streaming=false;
void loop(){
  String data="PING";
  if(Serial.available()){
    data=Serial.readStringUntil('\n');
    data.trim();
    if(!data.startsWith("T,") || data.length()>60) return;
    streaming=true;
  } else if(streaming || (int32_t)(millis()-nextPing)<0){delay(2); return;}
  nextPing=millis()+30000;
  String id=String(++seq);
  transmit("D,"+id+","+data);
  uint32_t start=millis();
  while(millis()-start<1200){
    if(readRadio()=="A,"+id){Serial.println("ACK "+id);return;}
    delay(2);
  }
  Serial.println("TIMEOUT "+id);
}

