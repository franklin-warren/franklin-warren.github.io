lead: An 18-servo, six-legged walking robot that I started the summer before Waterloo.
lead: It runs on a Raspberry Pi Zero and an ESP32-S3 with a custom 2-board PCB stack, and its foot paths use a cycloidal profile borrowed from cam design.
status: Mechanical and electrical assembly complete. Walking software in progress.

## Why a hexapod

I wanted a summer project before starting at Waterloo, and I wanted it to be mostly software. I have built wheeled robots many times, so wheels were out. A quadruped is not statically stable, so it needs active balancing before it can do anything useful. A hexapod can keep three feet on the ground at all times (a tripod gait), so it stays stable while it walks. Additionally, each leg has only 3 degrees of freedom, which keeps the inverse kinematics (IK) within first-year math. Also, it is a robot spider.

## Mapping the reach: 870 000 points

Rather than guess where steps could go, I wrote a Python script that swept the joint angles of a leg and exported every valid foot position to a CSV, about 870 000 points in all. Section views of that cloud showed where the leg had a wide base at a given height and where it had the most vertical room. I used it to place the step region far enough from the body to look natural, close enough to keep servo torque reasonable and large enough to fit steps of different sizes for obstacles. It also set the stride that the servos were sized for.

## Picking the servos

With the stride set, I sized the servos for the worst case, where three legs carry the whole robot (a few kg, battery included):

$$\tau = \frac{m \, r \, n}{3}$$

Here $m$ is the robot mass in kg, $r$ is the horizontal reach of the foot in cm and $n$ is a factor of safety, which gives $\tau$ in kg·cm (the unit hobby servos are rated in). My first pass had an error, and the corrected numbers pushed me up to 40 kg·cm servos.

## Electronics: splitting the work

I started with only an ESP32-S3. It ran, but only with the foot paths precomputed for testing, not solved live. Rather than optimize that, I moved the high-level work to a Raspberry Pi Zero, which I needed anyway for the LiDAR or camera. The Pi now handles gait planning and IK. The ESP32-S3 handles everything that has to be real-time: servo control, sensor input and lights. The two will talk over UART, which I have not tested yet.

## Brownouts

On the first version, the ESP32 reset every time the legs started moving. The servos pulled the supply voltage below what the ESP32 needed. The chassis also had very little room for electronics, so I moved to a 2-board stack. The top board carries all the logic and the bottom board carries all the power. Keeping power on its own board left room for wide traces and more power inputs, and I upgraded the buck converter at the same time. There have been no resets since. To be fair, the original build also used thin perfboard connections and jumper wires, so part of the fix was likely just better connections.

After that, I removed the buck converter entirely, as it ran hot enough to soften the PETG around it. The robot now uses a LiFePO4 battery instead. Its voltage sits within the servos' rated range, so they run straight off the battery with no converter in between. LiFePO4 also has a very flat discharge curve, so the servos see a steady voltage for most of the charge. Additionally, it is a much safer chemistry than LiPo.

## A noisy I2C bus

The I2C bus was picking up noise. I only had one ground wire to pair with, so I twisted it with SDA (the data line). Additionally, I strung on a ferrite that I took off an old monitor cable. Together, they reduced the noise.

With only one ground to spare, SCL (the clock line) would have been the better pick. A glitch on SDA usually only matters while the clock is high, but a glitch on SCL can be read as an extra clock pulse, which shifts every bit after it. Next time, both lines get their own ground.

## Gait: a cycloidal step

A straight-line step throws the foot from point to point. It looks unnatural, and the sudden change in velocity at each end causes large current spikes. Instead, I used a cycloidal profile from cam design. It starts and ends each step at zero velocity and zero acceleration, with a sinusoidal acceleration in between. Integrating that twice gives the foot position as a function of time:

$$s(t) = L\left(\frac{t}{T} - \frac{1}{2\pi}\sin\frac{2\pi t}{T}\right)$$

Here $L$ is the step length and $T$ is the step period.

To compare the two paths, I ran both on a 3-leg test bench and read current from the bench supply, scaled by the buck converter's voltage ratio. Mid-step, the difference was negligible. At the ends of each step, the cycloidal path drew about 1.6 A less across the 3 legs. That is roughly 500 mA per leg, or about 25–30% of the 1.5–2 A each leg pulls at peak. This is a rough number. It ignores converter efficiency, and the supply's display averages the readings.

## Inverse kinematics

I wrote the IK in two reference frames. The leg-centric version came first: the law of cosines and a few triangles, with each leg treated as a separate object, which made it easy to test one leg at a time. Walking needs a body-centric frame, though. To walk in a straight line, every foot has to move the same way relative to the body, and each leg is mounted at a different angle.

![My notebook derivation of the leg IK](img/hexapod/ik-derivation.jpg)

I derived the IK of each leg by myself. While solvers exist, the problem looked fun and I think it was an important learning experience.

This will take a target (x,y,z) and return joint angles of the Coxa (C), Femur (F), and Tibia (T) ($\theta_C$, $\theta_F$, and $\theta_T$). It does this by subdividing into the TOP face and the FRONT face. $\theta_C$ controls the heading (yaw) of the leg. It rotates an imaginary, infinitely long straight leg until it intersects the target (P, T in rough sketch). This angle becomes $\theta_C$.

Next, $\theta_T$ is calculated. These calculations are done on the FRONT face. F and T become a triangle with the straight line distance, d. Using the law of cosines, an intermediary angle, B, can be derived. Next, it is important to note that at $\theta_T=0$, it makes a straight ($\pi$ rad) line. As such, $\theta_T$ can easily be derived as equaling $\pi-B$.

Then, $\theta_F$ is calculated. Using the triangle from before, intermediary angle A can be calculated using the law of cosines. Next, it is important to note that C has a length. This will always protrude straight out of the leg mounting point (L). This means that the effective x value is truly $R-C$. From this, one more triangle can be used. This triangle is made of sides $R-C$, Z (the two of which are perpendicular), and d. Intermediary angle $\alpha$ can then be calculated using the inverse tangent. Finally, one can note that angle A consists of both $\alpha$ and $\theta_F$. This means that $\theta_F$ can be derived as $A-\alpha$, and, for any P(x,y,z), joint angles can be found.

The body-centric version had a rotation bug. Each leg's rotation offset should have cancelled its mount angle, but straight-line commands came out at seemingly random angles. To see what was going on, I drilled a hole in a foot, put a whiteboard marker in it and let the leg draw its path at constant height. I have not tested a fix yet, so finding the root cause is next.

## Mechanical

The frame and legs are printed in PETG. Early parts used 6–8 walls and heavy infill, which made the long legs heavy enough to cause torque problems. To tune this, I printed long flat test plates, hung a weight off the end and looked for where extra walls and infill stopped adding much stiffness. That point was 4 walls with 30% gyroid. Gyroid is strong in all directions, which matters because the legs take shock from many angles. I then built a full leg and loaded it with the robot's weight plus extra, and it held. The feet are TPU, and I tuned them the same way, settling on 3 walls and 20% gyroid so they squish under the robot's weight without falling apart.

Threads cut straight into plastic stripped on past competition robots, so I used heat-set inserts. Herringbone-knurled ones, because straight-knurled inserts pulled out too easily. Additionally, I designed around PETG's flex on purpose: several parts snap together into submodules, which cuts part count and assembly time. The tradeoff is that the bottom of the frame has started to flex. If testing shows it is a problem, the fix is a thin aluminum sheet underneath.

## Sensors (in progress)

- Force-sensitive resistors in flexible TPU foot tips tell the controller when each foot touches down.
- 3 time-of-flight sensors, facing forward, backward and down. Forward and back flag obstacles. Down gives height above the ground.
- Step and cliff detection combines the two. Each step has a window of about 50 mm where the foot expects to land. If it lands early, there is a step up. If it gets through the whole window without contact, there is likely a cliff, so the robot pulls the leg back instead of falling.
- IMU keeps the body level (pitch and roll).
- LiDAR is computationally heavy, so I am considering replacing it with an AI camera for basic computer vision.

## Where it is now

The mechanical build is done. The PCBs are made, a couple of faults were found and fixed in the next revision, and I am debugging one remaining board issue. In software, the leg-centric IK works, and the body-centric IK and gait planning are partly done. The goal is walking before my first co-op term.

## What I would change

No more jumper wires. They popped out, twisted, snapped and broke inside the insulation, and more than once I spent 30 minutes chasing a wire that looked fine. Next time, I will use locking connectors (JST or IDC ribbon) and crimp every wire to length.
