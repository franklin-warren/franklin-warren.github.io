lead: I am designing an IMU breakout and sensor junction board for the Waterloo Underwater Technology Team's sub.
lead: It uses an ICM-42670-P, protects every connector from static and costs less in parts than one off-the-shelf breakout.
status: Schematic done. Layout in progress.

## What the board does

I am on the electrical subteam of the Waterloo Underwater Technology Team (WUTT). My board is an IMU breakout, but it also works as a junction box: other sensors plug into it, and it routes their signals and power to the main computer (a Raspberry Pi CM5). It is designed in Altium Designer, and every part is sourced from Mouser with its stock and lifecycle checked.

The main constraint is size. I am aiming to fit it within about one square inch. Cost is the other one: I want it on 2 layers, although it may need 4. Even so, the whole board costs less in parts than one off-the-shelf IMU breakout.

## Picking the IMU

I compared several TDK ICM-series IMUs and went with the ICM-42670-P. It had the FSYNC input I needed, fairly low noise and, most importantly, it was in stock. Finding one in stock was honestly the hardest part.

FSYNC matters because the sub runs 2 RealSense cameras and fuses their data with the IMU. One camera is set as the master in software, and the other camera and the IMU follow its sync signal. As such, every reading shares one clock. Without it, software would have to line up the timestamps after the fact, which is a much more annoying job.

The IMU is a secondary sensor, so noise was not the top concern. That being said, a lot of normal sensing does not work underwater, so the sub relies more on its onboard sensors and is slightly more 'blind' than a land robot. I took the noise specs from the datasheet, worked out how far the readings would drift over a match and confirmed with the software team that it was manageable.

## Layout and protection

The noise comes from the IMU itself, the thrusters and the power lines. With I2C, SPI and UART all on one board, a solid ground plane is a must. Additionally, I placed the decoupling capacitors as close to the IMU's pins as possible, so it does not reset halfway through a match when thruster load pulls the voltage down.

Many people on the team will plug sensors in and out of this board. Therefore, every connector has ESD protection (series resistors and diodes). It is cheap protection compared to replacing a board after a static discharge.

## Connecting to the CM5

The board connects to the CM5 through right-angle surface-mount JST GH connectors. Power and signals all go through one connector rail, with ground lines between the sensitive signals. The board sits close to the CM5, so voltage drop in the wires is not a major concern.

## Design review

This is my first professional board, and the design review gave me a lot of feedback. The main change was switching from individual diodes to integrated diode packages, which saves board space and cost. I was also warned that one diode had too much parasitic capacitance, so I am switching to a lower-capacitance part.

## Testing and what I would change

I will test it with a scope, a multimeter and the LEDs and test points on the board. Every power rail has an LED, and the whole board is laid out for easy testing and debugging, mostly because I will be the one fixing it.

So far I have not found anything major I would change. It is also my first time designing with surface-mount parts, which has been a good learning step.
