from machine import Pin, PWM, I2C
from hcsr04 import HCSR04
from ssd1306 import SSD1306_I2C
import time, math

# --- SENSORES Y ACTUADORES ---
sensor = HCSR04(trigger_pin=3, echo_pin=2)

servo_sonar = PWM(Pin(16))
servo_sonar.freq(50)

servo_dir = PWM(Pin(17))
servo_dir.freq(50)

step_pin = Pin(10, Pin.OUT)
dir_pin = Pin(11, Pin.OUT)
en_pin = Pin(12, Pin.OUT)
en_pin.value(0)  # 0 = habilitado en A4988

i2c = I2C(0, scl=Pin(5), sda=Pin(4), freq=400000)
oled = SSD1306_I2C(128, 64, i2c)

def set_angulo(servo, angulo):
    angulo = max(0, min(180, angulo))
    duty = int(1638 + (angulo / 180) * (8192 - 1638))
    servo.duty_u16(duty)

def mover_stepper(modo, pasos=15, delay_us=1500):
    # modo: "FORWARD", "BACK", "STOP"
    if modo == "STOP":
        return
    dir_pin.value(1 if modo == "FORWARD" else 0)
    for _ in range(pasos):
        step_pin.value(1)
        time.sleep_us(delay_us)
        step_pin.value(0)
        time.sleep_us(delay_us)

def dibujar_semicirculo(cx, cy, radio):
    for deg in range(0, 181, 3):
        rad = math.radians(deg)
        x = int(cx - math.cos(rad) * radio)
        y = int(cy - math.sin(rad) * radio)
        if 0 <= x < 128 and 0 <= y < 64:
            oled.pixel(x, y, 1)

def dibujar_linea(x0, y0, x1, y1):
    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy

    while True:
        if 0 <= x0 < 128 and 0 <= y0 < 64:
            oled.pixel(x0, y0, 1)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy

def dibujar_marcador(cx, cy, tam=2):
    for dy in range(-tam, tam + 1):
        for dx in range(-tam, tam + 1):
            px, py = cx + dx, cy + dy
            if 0 <= px < 128 and 0 <= py < 64:
                oled.pixel(px, py, 1)

def dibujar_semicirculo(cx, cy, radio):
    for deg in range(0, 181, 3):
        rad = math.radians(deg)
        x = int(cx - math.cos(rad) * radio)
        y = int(cy - math.sin(rad) * radio)
        if 0 <= x < 128 and 0 <= y < 64:
            oled.pixel(x, y, 1)

def dibujar_sonar(angulo, dist_cm):
    oled.fill(0)
    cx, cy, radio_max = 64, 62, 52

    # Semicírculos de alcance y línea base
    dibujar_semicirculo(cx, cy, radio_max)
    dibujar_semicirculo(cx, cy, radio_max // 3)
    dibujar_semicirculo(cx, cy, radio_max // 6)
    dibujar_linea(cx - radio_max, cy, cx + radio_max, cy)

    rad = math.radians(angulo)
    # Rayo de barrido actual
    rx = int(cx - math.cos(rad) * radio_max)
    ry = int(cy - math.sin(rad) * radio_max)
    dibujar_linea(cx, cy, rx, ry)

    # Punto de obstáculo escalado (0 a 100 cm -> 0 a radio_max)
    d_vis = min(dist_cm, 100.0)
    r_pt = int((d_vis / 100.0) * radio_max)
    px = int(cx - math.cos(rad) * r_pt)
    py = int(cy - math.sin(rad) * r_pt)
    if dist_cm < 100.0:
        dibujar_marcador(px, py, 2)

    oled.text(f"A:{angulo:3d} D:{int(dist_cm):3d}cm", 0, 0)
    oled.show()

def leer_cm():
    try:
        return sensor.distance_cm()
    except OSError:
        return 120.0

paso_ang = 15
angulo = 30
set_angulo(servo_dir, 90)

while True:
    set_angulo(servo_sonar, angulo)
    time.sleep_ms(80)
    dist = leer_cm()
    dibujar_sonar(angulo, dist)

    if dist < 15:
        # Obstáculo muy cerca: retroceder orientando el timón al lado contrario
        angulo_reversa = 150 if angulo > 90 else 30
        set_angulo(servo_dir, angulo_reversa)
        mover_stepper("BACK", pasos=35, delay_us=1800)
    elif dist < 35:
        # Obstáculo cercano: avanzar despacio y orientar dirección
        if angulo > 95:
            set_angulo(servo_dir, 45)
        elif angulo < 85:
            set_angulo(servo_dir, 135)
        else:
            set_angulo(servo_dir, 40)
        mover_stepper("FORWARD", pasos=10, delay_us=2200)
    else:
        # Camino despejado: centrar dirección y avanzar más rápido
        set_angulo(servo_dir, 90)
        mover_stepper("FORWARD", pasos=20, delay_us=1200)

    angulo += paso_ang
    if angulo >= 150 or angulo <= 30:
        paso_ang = -paso_ang
