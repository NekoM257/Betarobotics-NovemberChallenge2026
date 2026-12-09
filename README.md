# Betarobotics-NovemberChallenge2026
Embedded robotics challenge (BetaLab Build Series – Month 2: Wire It) built in MicroPython on a simulated Raspberry Pi Pico (Wokwi). Over four weeks, this project progresses from basic GPIO control and ultrasonic sensing to PWM actuation and a closed-loop autonomous sonar robot.

## Wokwi Simulations

* **Week 1 – Hello Hardware (GPIO & Toggle Button):** [Open in Wokwi](https://wokwi.com/projects/479972096187121665)  
  Digital I/O fundamentals on the Raspberry Pi Pico. Implements LED blinking with adjustable timing and a push-button toggle switch with stable logic states.Digital and analog input/output fundamentals on the Raspberry Pi Pico. Adjusts one LED with a potentiometer while a single push button drives two LEDs with distinct behaviors: one toggles on and off per press, and the other stays lit only while the button is held down.
  
  <img src="gifs/nov26-week1.gif" width="60%"/>

* **Week 2 – Sense the World (HC-SR04 Ultrasonic Sensor):** [Open in Wokwi](https://wokwi.com/projects/480606476414458881)  
  Real-time distance measurement using an HC-SR04 ultrasonic sensor. Triggers acoustic pulses, measures echo time-of-flight to compute distance in centimeters, and activates a warning LED when an object is closer than 20 cm.
  
  <img src="gifs/nov26-week2.gif" width="60%"/>

* **Week 3 – Make It Move (PWM Servo Control):** [Open in Wokwi](https://wokwi.com/projects/481077059596756993)  
  Pulse-Width Modulation (PWM) servo control at 50 Hz using angle-mapping code from Random Nerd Tutorials, extended with my own potentiometer control across 0°–180°.

  <img src="gifs/nov26-week3.gif" width="60%"/>
  
* **Week 4 – Build a Robot Brain (Closed-Loop Sonar Robot):** [Open in Wokwi](https://wokwi.com/projects/482340254617722881)  
  Full autonomous obstacle-avoidance system combining a servo-mounted HC-SR04 radar sweep, live SSD1306 OLED telemetry display, steering servo control, proximity LED alert, and an A4988-driven stepper motor inside a continuous *Sense → Decide → Act* loop.
  
  <img src="gifs/nov26-week4.gif" width="60%"/>
---

## What I Built

For the final Week 4 build, I designed an autonomous obstacle-avoiding robot brain featuring a sweeping ultrasonic radar, visual telemetry, and multi-actuator navigation:

* **Microcontroller:** Raspberry Pi Pico (MicroPython)
* **Sensing & Display:** HC-SR04 ultrasonic distance sensor mounted on a sweeping servo, paired with an **SSD1306 OLED display** rendering a live sonar radar arc.
* **Actuation & Signaling:**
  * **Sonar Servo:** Sweeps the HC-SR04 sensor across an arc to scan for obstacles.
  * **Steering Servo:** Adjusts turning direction dynamically based on obstacle position.
  * **Drive System:** Stepper motor controlled via an **A4988** driver (`STEP=10`, `DIR=11`, `EN=12`), advancing in step bursts at higher or lower pulse rates (`delay_us`) or reversing (`35` steps) based on ultrasonic distance thresholds, paired with a separate steering servo (`servo_dir`).
  
---

## How It Works

The robot runs a continuous **Sense → Decide → Act** control loop:

```text
  ┌──────────────────────────────────────────────────────────┐
  │                                                          ▼
[SENSE] Sweep sonar servo, measure HC-SR04 echo, update OLED radar
  │
  ▼
[DECIDE] Compare distance against clear / caution / critical thresholds
  │
  ▼
[ACT] Drive stepper (A4988), angle steering servo, & toggle warning LED
```

## Explain-It Checkpoints

* **Week 1:** Why does a button need a pull-up (or pull-down) resistor? What happens without one?
  A button needs a pull-up or pull-down resistor to maintain a known, stable logic state (either HIGH or LOW) on a microcontroller input pin. Without one, the pin is left "floating" when   the button is open, acting like an antenna that picks up electrical noise from the environment and causes random, false triggers.

* **Week 2:** Why do you divide the echo time by 2 when calculating distance?
  The distance calculation is divided by 2 because the ultrasonic sensor measures the total round-trip time it takes for the sound pulse to travel to the object and bounce back. Since we only want the one-way distance between the sensor and the object, the travel time is half of the measured echo duration.

* **Week 3:** What is a PWM duty cycle, and how does it tell a servo which angle to go to?
  A PWM duty cycle is the percentage of one complete signal cycle that a digital signal spends in the HIGH (ON) state versus the LOW (OFF) state. For a standard hobby servo operating at 50 Hz (a 20 ms period), the target angle is determined by the duration of each HIGH pulse (pulse width, typically between 1 ms and 2 ms), which corresponds to a specific duty cycle percentage within that 20 ms window.

* **Week 4:** Draw or describe your sense, decide, act loop. What would break if the sensor gave a wrong reading?
  I combined sensing, deciding, and acting into a closed loop using an HC-SR04 sensor, two servos (one sweeping the ultrasonic sensor in an arc and another acting as steering), an SSD1306 OLED display visualizing the sonar sweep, and a stepper motor with an A4988 driver to advance, steer around obstacles, or reverse and turn when something is too close.

  * Sense: The HC-SR04 sweeps in an arc via the sonar servo, measures echo time, converts it to distance in cm, and updates the OLED radar view.

  * Decide: Thresholds evaluate whether the path is clear, has an obstacle in range (steering opposite/around), or has an obstacle too close (reversing with the steering servo turned opposite to the detected side).

  * Act: The stepper motor (A4988) advances or reverses, the steering servo sets the turn angle, and the warning LED signals proximity.

  What would break on a wrong sensor reading:

  * False low reading (phantom obstacle): The robot would trigger unnecessary steering maneuvers or abruptly reverse on a completely clear path.

  * False high reading (missed obstacle): The robot would treat a blocked path as clear, failing to steer away or back up in time and colliding with the obstacle.
  
