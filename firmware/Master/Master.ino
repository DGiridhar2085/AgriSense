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

void loop(){
  String s=readRadio();
  if(!s.startsWith("D,")){delay(2);return;}
  int split=s.indexOf(',',2);
  if(split<3 || split>12) return;
  String id=s.substring(2,split);
  for(unsigned i=0;i<id.length();i++) if(!isDigit(id[i])) return;
  int rssi=LoRa.packetRssi();
  float snr=LoRa.packetSnr();
  delay(40);
  transmit("A,"+id);
  Serial.printf("RX,%s,%d,%.2f\n",s.substring(2).c_str(),rssi,snr);
}

