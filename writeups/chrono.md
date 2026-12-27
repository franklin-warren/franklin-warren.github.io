lead: My high school physics department had no way to measure projectile speed, so I designed and built a class set of 6 chronographs.
lead: Each one times objects between two break-beam sensors 10 cm apart, and each cost \$21 in parts.
status: Finished. 6 units built for Highland Secondary's physics department.
quote: His innovation, technical skills, and persistence resulted in professional-quality equipment that saved our small department more than \$200 while significantly enhancing the learning experience for future physics students.
quote_by: Becky Sulek, Math and Physics Teacher, Highland Secondary School
letter: Franklin made an exceptional contribution to our physics department by designing, building, and donating custom chronographs for use in our classroom. After recognizing the need for an affordable way to measure the muzzle velocity of Nerf projectiles during physics experiments, he took the initiative to create a genius and clever solution. Using line-break sensors and a 3D printed custom case, he engineered durable, accurate, and user-friendly devices that have become a valuable part of our lab equipment. Throughout the project, he embraced the engineering design process by building multiple prototypes, testing their performance, and continually refining his designs until they met his high standards. His innovation, technical skills, and persistence resulted in professional-quality equipment that saved our small department more than \$200 while significantly enhancing the learning experience for future physics students. Franklin’s generous contribution will continue to benefit our school for years to come and reflects both his exceptional engineering ability and his commitment to giving back to his school community.

## Why I built it

My school's physics department had no chronographs at all. My teacher mentioned that the class had no standard to check against when calculating error in the ballistic pendulum lab, so I offered to build some. The design work was volunteer, so the only cost was parts.

## How it measures

Two Adafruit break-beam sensors sit 10 cm apart. The controller records when the object breaks the first beam and when it breaks the second, then divides the distance by the time:

$$v = \frac{d}{t}$$

Using two sensors means any size of object works. Cheaper single-sensor chronographs time how long one beam stays broken, so they need to know the projectile's length.

## Adaptors

Nerf darts are the main use. A custom adaptor holds the blaster straight and lined up with the tube. The adaptors slide on with a dovetail, so different openings can be swapped in, including a blank one. Additionally, it handles marbles and other small objects.

## Electronics and code

The firmware polls the sensors and uses millis() for timing, so nothing blocks while it waits. Every button is debounced in software and with capacitors. The LEDs only turn on once you press the ready button, which saves battery.

The LCD scrambled whenever a button was pressed. Adding a 100 nF decoupling capacitor across the LCD's VIN and GND, with the leads trimmed short, fixed it.

False triggers do happen. Since it is a high school lab, the fix is simply to redo the shot.

## From breadboard to PCB

I designed the PCB myself and had it made by JLCPCB. It was a clean-up of the breadboard rather than a redesign: same circuit, cleaner layout. I did not want to wire 6 units on perfboard, a custom board looked more professional, and it was very cheap.

## Enclosure

The case is a 3D-printed PETG shell with a drop-in PCB. The top cover goes on, and the 9 V battery sits in a spring-loaded bay so it comes out easily while the units are in storage. The LCD window is laser-cut acrylic held in with M2 screws.

## Cost

Each unit cost \$21 in parts. Commercial equivalents cost between \$30 and \$80. I also made an Excel budget comparing several configurations and their costs before settling on the final build.

## Results

The teachers loved them, and the project helped me earn the Osler Shield, my school's most prestigious award. They have held up and are still used in classes now. My teacher has designed a lab around them for Physics 11, as well.

## What I would change

The timing. millis() only counts whole milliseconds, which gives an error of around 10% at Nerf-dart speeds. Switching to micros() (or, better, pin-change interrupts) would fix it. For a high school lab, the current version was good enough. Additionally, I never formally checked the accuracy against a reference, which I would do next time.
