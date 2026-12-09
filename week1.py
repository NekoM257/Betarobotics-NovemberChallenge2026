import machine
from machine import ADC, Pin
import time

#Left LED (red)
led1 = machine.Pin(0, machine.Pin.OUT)
potenciometro = ADC(Pin(27))

#middle LED
led2 = machine.Pin(2, machine.Pin.OUT)
button = machine.Pin(4, machine.Pin.IN, machine.Pin.PULL_UP)

#Right LED
led3 = machine.Pin(3, machine.Pin.OUT)

# Minimum and maximum blink times (in seconds)
TIEMPO_MIN = 0.05
TIEMPO_MAX = 1.0

def button_function(pin):
    led2.value(not led2.value())  # Toggle LED state

button.irq(trigger=machine.Pin.IRQ_FALLING, handler=button_function)

while True:
    # --PARTE POTENCIOMETRO Y FREQUENCIA DE PARPADEO--
    # Read potenciómetro's value (0 a 65535 | 16bits)
    valor_adc = potenciometro.read_u16()    
    # Map/scale the ADC value to the desired time range
    tiempo_espera = TIEMPO_MIN + (valor_adc / 65535.0) * (TIEMPO_MAX - TIEMPO_MIN)
    #print(tiempo_espera) #equation print 
    # Turn the LED on and off
    led1.toggle()  
    # Wait for the calculated time
    time.sleep(tiempo_espera)

    if button.value() == 0:
        led3.value(1)  # Turn on LED3
    else:
        led3.value(0)  # Turn off LED3
    