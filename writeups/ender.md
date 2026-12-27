lead: I converted my Ender 3 into a small CNC mill for PCBs, then reused its gantry to anodize titanium.
lead: The mill was a weekend project built around a 3D-printed Dremel mount and hand-edited G-code.

## Why convert a printer

I wanted to cut wood and make PCBs without waiting 4 weeks for boards to come in from a manufacturer. I already had an Ender 3, so converting it was faster and cheaper than buying a CNC.

## Spindle mount

This was a weekend project, so rigidity and runout were not really addressed. The Dremel sits in a 3D-printed adaptor, and elastic bands keep its weight from twisting the belts.

## PCB milling

I used V-carve bits and end mills. Board flatness was the biggest problem. A V-carve bit cuts wider the deeper it goes, so any unevenness in the copper board changed the trace width. I levelled the board manually before every job.

## Toolpaths

I generated the toolpaths in Fusion CAM, then edited the G-code in Notepad. I added pauses so I could turn the Dremel on and change bits. Additionally, I split each job into toolpaths under 30 minutes, since the cordless Dremel's battery needed charging in between.

## Titanium anodizing

Anodizing titanium grows an oxide layer, and the voltage sets its thickness, which sets the colour. I used a boost converter to run from about 9 to 120 V, with a baking soda electrolyte since it is cheap and easy to work with.

I used the printer's gantry to lower the part into the electrolyte. Running 120 V DC through an electrolyte on my garage floor is dangerous enough without having to hold the part as well.

## Results and what I would change

The anodizing worked very well, and the milled PCB worked. Next time, I would add a more robust levelling system and make the whole setup more rigid.
