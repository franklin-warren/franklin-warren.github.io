lead: I competed in Skills Canada Mobile Robotics for two years, mixing VEX parts with salvaged 3D printer hardware and my own electronics.
lead: The robots used lead-screw lifts on salvaged stepper motors, an ESP32 with a custom controller and a claw driven by an Archimedean spiral.

## The competition

The task changed each year. In the first year, it was a snowball fight: robots picked up and threw foam balls. In the second, it was a rescue: robots lifted and cleared debris and replaced parts. The rules on parts were loose (no explosives, basically). Every other team built with VEX, and I did not want to limit myself to it.

## Why not all VEX

VEX does not make lead screws, and I wanted lead-screw lifts. Building the same motion out of VEX parts would have been much more awkward. Therefore, I salvaged lead screws and stepper motors from old 3D printers and ran them from an ESP32, alongside the VEX system.

## Stepper drivers

The drivers were A4988 clones. They were wired backwards from the usual layout, so I worked out the pinout with a multimeter (and a small amount of magic smoke). The most annoying part to tune was the current limit.

## Making the PCBs

I made the boards myself with toner transfer and an ammonium persulphate etch. I had done this before, so nothing failed. The reason was timing: I did not have time to wait for a manufacturer, and I did not want to pay for a rush order.

## A custom controller

The VEX controller did not have enough buttons, so I built a macropad-style controller that talks to the ESP32 over ESP-NOW. One button homes the lift using a limit switch. A few move it to preset positions, and manual up and down buttons allow fine tuning. Commands take effect with no noticeable delay.

## Linking VEX and the ESP32

The VEX system can output a simple on/off signal at 5 V, but the ESP32 runs at 3.3 V. A two-resistor voltage divider brings it down to about 3.2 V:

$$V_\text{out} = V_\text{in} \frac{R_2}{R_1 + R_2}$$

The ESP32 reads it as a normal button press. As such, the VEX controller could also trigger the ESP32 side of the robot. It is only on/off because that is all the VEX output gives.

## The lead-screw lift

The lift carried 3 plywood plates, roughly 1–2 kg, with their centre of gravity well out in front. That offset load puts a torque on the lift, so I used two lead screws instead of one. I chained the two together at the top to keep them in sync, since a skipped step on one side would lock up the lift and end the match.

## The spiral claw

The claw had to grab cylinders from both the inside and the outside. I based it on an Archimedean spiral, an idea from 507 Mechanical Movements. A VEX motor, used like a servo, turns the spiral, and the spiral moves the jaws in and out together, like a lathe chuck. A metal insert keeps the plastic from stripping, and sandpaper on the claw tips adds grip.

## Results

We qualified for provincials both years and placed 4th in the first. The second year did not go nearly as well.

## What I would change

Strategy. We started out planning to do every task on the field and ran out of time. Next time, I would focus on the highest-point tasks first and add more only once those worked reliably.
