from servo import Servo
from time import sleep
import machine
from machine import ADC, Pin

servo=Servo(pin=0)
potenciometro = ADC(Pin(27))

while True:
    valor_adc = potenciometro.read_u16()
    valor_rad = valor_adc*180/65535
    print(valor_rad)
    
    servo.move(valor_rad)
    sleep(0.05)
               
