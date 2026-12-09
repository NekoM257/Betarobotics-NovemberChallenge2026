from hcsr04 import HCSR04
from machine import Pin
import time

# Configuración de pines

sensor = HCSR04(trigger_pin=1, echo_pin=0, echo_timeout_us=30000)
led_alert = Pin(2, Pin.OUT)


while True:

    try:
        # Measure distance in centimeters
        distance_cm = sensor.distance_cm()
        print('Distance: {:.2f} cm'.format(distance_cm))
        
        # Turn on LED is under 20cm
        if distance_cm < 20:
            led_alert.value(1)
        else:
            led_alert.value(0)
        
    except OSError as e:
        print("Outside range")
        led_alert.value(0)

    # measure time
    time.sleep(0.5)

