# Prosthetic Hand Sizing

[![tests](https://github.com/Rody144/prosthetic-hand-sizing/actions/workflows/tests.yml/badge.svg)](https://github.com/Rody144/prosthetic-hand-sizing/actions/workflows/tests.yml)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)
[![Try it online](https://img.shields.io/badge/%F0%9F%A4%97%20Try%20it-online-yellow)](https://huggingface.co/spaces/Rody144/prosthetic-hand-sizing)

Measure a child's hand from one phone photo and get the numbers needed to scale a 3D-printed e-NABLE prosthetic hand. No tape measure or clinic visit is needed, only a phone and a bank/ID card.

**Try it in your browser:** [huggingface.co/spaces/Rody144/prosthetic-hand-sizing](https://huggingface.co/spaces/Rody144/prosthetic-hand-sizing). Upload a photo of a hand next to a card and get the measurements, in English or Arabic. The web demo code is in `space/`.

![Example result](docs/images/example_1.jpg)

## Why I built this

I'm a physiotherapist and 3D designer. 3D-printed upper-limb devices like e-NABLE hands are scaled from the size of the child's sound hand. Getting those measurements usually means a family travels to a clinic, or someone measures by hand and sends the numbers. Both are slow, and that's hard for children in places like Gaza.

The idea: a parent takes one photo of the child's hand next to any standard card, and the team gets the hand length and width in millimetres, plus a suggested print scale.

## How it works

1. **Find the reference object.** A bank/ID card is 85.6 × 54 mm everywhere in the world (ISO ID-1), and A4 paper also works. The tool looks for four straight sides with the right shape, and uses the hand to know how big the card should look. Cards have rounded corners, so it fits a line to each side and takes the points where the lines cross.
2. **Convert pixels to millimetres.** A homography maps the card's corners to their real size, so any point on the table can be measured in mm, even if the phone was a bit tilted.
3. **Find the hand.** MediaPipe Hands gives 21 landmarks (wrist, knuckles, finger joints, fingertips).
4. **Measure.**
   - Hand length: wrist to the end of the middle finger. MediaPipe's fingertip point sits on the nail, so the tool goes 4.1% further (measured on the same photos).
   - Knuckle width: index knuckle to little-finger knuckle (joint centres).
   - Palm width (skin): knuckle width × 1.38. The factor comes from 220 hand photos with known widths (see below).
5. **Suggest a print scale.** Palm width ÷ the width the design fits at 100%. For two Phoenix hands this is built in (see below).
6. **Protect privacy.** Anything printed on the card (names, schools, numbers) is blurred in the output image automatically.

Output: an annotated image and a row in `results/measurements.csv`.

## The photo at its real size

e-NABLE says the most reliable way to size a hand is to lay the design over a photo of the limb in a 3D program. So the tool can also save the photo as if it was taken straight from above, with exactly 10 pixels per mm, a ruler at the bottom and the card blurred. Put it in Blender or Fusion with the width written on it, or print it at 100% (check the ruler after printing).

The demo also does this when it can't find a whole hand, because the hand that needs the device may not have all its fingers. It only needs a clear card. The flat view is right for things lying on the table. The hand is a little higher, so it can look a few percent bigger.

In the demo you can add up to 5 photos of the same hand, and it uses the middle value, so one bad photo doesn't change the size. If the photos are more than 8% apart it asks for another one. Two photos of the same hand were usually closer than that (9 times in 10, 86 people from 11k Hands, comparing width to length). The result can also be downloaded as one A4 page, for the person who prints the hand.

In the demo you can also click on two points of this photo to get the distance between them (wrist, palm, forearm). I tried guessing the forearm from the hand instead, using the ANSUR II body measurements of about 6,000 adults, but it was about 12 mm off on average, so it's better to measure it. The distance around the arm still needs a tape measure.

## Which design fits?

A size is no use if the design can't work for the person. The demo starts with 4 short questions about the arm that needs the device: age, how much of the hand is there, and if the wrist and the elbow bend. The answers follow [e-NABLE's page](https://enablingthefuture.org/which-design/) and its [safety guidelines](https://enablingthefuture.org/safety-guidelines):

| What is there | Answer |
|---|---|
| Most of the palm, and a wrist that bends about 30 degrees both ways | A Phoenix hand |
| Not enough palm or wrist, but some forearm and an elbow that bends | UnLimbited Arm |
| No wrist or elbow that bends easily | None of these, ask a prosthetist |
| An arm that ends at the elbow or above | None of these, but there is a page to measure it for a prosthetist |
| A child under 3 | Not yet |

If only one or two fingers are missing, it says to ask a specialist before printing a whole hand. That one is my own advice, e-NABLE's page doesn't cover it. It's a first check, not a medical decision.

## An arm that ends above the elbow

The designs here are moved by the wrist or the elbow, so making one in the right size doesn't help someone who has neither on that side. For them the demo has a different page: up to 5 tape measurements, a check that the numbers make sense, and one A4 page to take to a prosthetist.

- **Lengths** go from the top of the shoulder to the bottom of the elbow, bent 90 degrees, and from the outer side of the elbow to the tip of the thumb, like in [this paper on amputation levels](https://www.mdpi.com/2306-5354/12/7/765).
- **Room for an elbow** is what is left under the arm, next to the 14 cm that paper gives for an average prosthetic elbow. A tape on a shoulder is easily 1 cm off, so between 13 and 15 cm it says it can't tell.
- **A short arm** is under 30% of the upper arm. The same paper says to keep at least 25-30%.
- **No other arm to measure:** for adults it guesses the upper arm as 0.206 of the height. On the 6,068 people in ANSUR II, 95% were within about 2 cm.

There is also a list of questions to ask the prosthetist, and the skin signs that mean the device should come off. They are on the page and on the back of the PDF, and most of them come from [Norway's national guideline](https://files.magicapp.org/guideline/e910b12f-5921-4e26-ba8e-a7a18df60d0b/published_guideline_3491-2_1.pdf) for arm amputations and the Amputee Coalition's pages on [questions](https://amputee-coalition.org/resources/upper-limb-loss-questions/) and [skin care](https://amputee-coalition.org/resources/skin-care-101/).

The last part is about doing daily things with one hand and looking after the other arm, from hospital guides by [Guy's and St Thomas'](https://guysandstthomas.nhs.uk/health-information/daily-tasks-using-one-hand), [NHS Lanarkshire](https://www.nhslanarkshire.scot.nhs.uk/patient-information-leaflets/occupational-therapy/pil-onehnd-21-23275-l/) and [Cambridge University Hospitals](https://cuh.nhs.uk/patient-information/one-handed-living-tips). They are written for people with an injured hand, so I only kept what works with one hand for good.

I also looked for open designs. The only full set I found is e-NABLE's [NIOP](https://hub.e-nable.org/s/e-nable-devices/wiki/156/niop-modules-no-insurance-optimized-prosthetics): an elbow, a part for the upper arm and straps for the shoulder. The elbow and the cuff have an open licence, but I found nothing about how many people wore it, how much it can lift or how to size it, so the demo shows it with those gaps and says not to print and wear it alone.

Before the last print, another box checks the length of the whole device next to the other arm. It says how much shorter or longer to make the forearm, and if the elbow is level. The rule (the forearm with a hook is 1 to 2 cm shorter) is from a [Red Cross guide](https://www.icrc.org/sites/default/files/external/doc/en/assets/files/other/eng-trans-humeral.pdf). I haven't tried it on a real device yet.

It doesn't choose a device and it doesn't size the socket, a prosthetist has to do that. Nobody with an above-elbow amputation has tried this page yet, and no prosthetist has checked it.

### Before the first visit to a clinic

For some families the clinic is hours away, and it may not speak their language. They tick answers in Arabic or English, and get a PDF in English to send first (Arabic families also get the same page in Arabic). It has the side and the level, the skin and the pain, what the person wants to do, and any measurements taken in the demo. No name is asked for, and the tool doesn't send it. The questions are my choice, based on [a US guideline](https://www.healthquality.va.gov/HEALTHQUALITY/guidelines/Rehab/ULA/VADODULACPG_ProviderSummary_Final_508.pdf) and [what a clinic says it asks](https://hangerclinic.com/wp-content/uploads/what-happens-at-the-first-appointment.pdf). No clinic has used it yet.

### Several people at once

For a clinic or a group of makers with a waiting list: paste one person per line (code, age, palm width, hand length) and get a print size for each one, how many people need each size, and a CSV file. Lines with something odd in them say what to look at, and for children there's a guess for the size in a year.

It doesn't want names. A code without a digit in it is replaced by the line number in the result. The sizes are for the Phoenix hands and use the same rule as for one person. No clinic has tried it yet.

## Sizing a Phoenix hand

The tool knows two hands from e-NABLE's [list of recommended designs](https://hub.e-nable.org/s/e-nable-devices/wiki/311/hand-designs-currently-recommended). Both need a wrist that can bend and enough palm to push with:

- [UnLimbited Phoenix](https://www.thingiverse.com/thing:1674320): its Customizer page makes the files in the size you ask for (100 to 160%). By Team UnLimbited, CC BY-NC 4.0.
- [Phoenix v3](https://www.thingiverse.com/thing:4056253): you resize the files yourself in the slicer. By e-NABLE, CC BY.

In [e-NABLE's sizing sheet](https://docs.google.com/spreadsheets/d/1hTFhkZDKcz4XKO2ZNeZNMyDohE3qjVQdz4fSu-yYQyk), a Phoenix at 100% fits a hand 65 mm wide and 135 mm long. I measured the v3 design file to check: its palm is about 65 mm wide from outside, but only 51 to 55 mm inside. v3 is built from the UnLimbited one, so I use the same numbers for both (I didn't measure the UnLimbited files). The tool compares the width and the length with the photo and suggests a scale:

- The width decides, rounded up to the next 5%. e-NABLE says extra length isn't a problem, but a device that's too narrow is.
- If the width and the length ask for very different sizes, the demo says so.
- If the measurement looks wrong, it doesn't suggest a scale.
- It also says how much space there will be inside, so you can check that the palm going into it fits, with padding. If it doesn't, print a bigger size.

Photograph the **unaffected** hand (that's what e-NABLE measures too), and print the design for the other side.

e-NABLE also says that sizing from two measurements is less reliable than their visual method, so treat the number as a starting point and have someone experienced check it. I haven't printed or fitted a hand with it yet.

The design files aren't included here. I left out the Raptor Reloaded on purpose: its own page says it's no longer recommended, because its grip is weaker than newer designs.

## Sizing an UnLimbited Arm

If the wrist can't move a hand but the elbow bends, there is the [UnLimbited Arm v2.1](https://www.thingiverse.com/thing:1672381) (by Team UnLimbited, CC BY-NC-SA 4.0). It has no print scale. Its Customizer page makes the files from three measurements:

| Measurement | Which arm | How |
|---|---|---|
| Wrist to fingertip | the healthy one | from the photo |
| Wrist to the fold of the elbow | the healthy one | tape measure, or two clicks on a photo with A4 paper |
| Around the middle of the upper arm | the one that needs the device | tape measure |

A bank card is too small for the forearm. I simulated small mistakes in finding the corners (half a pixel to 2 pixels): a 250 mm forearm came out 1 to 4% wrong on average with a card, and 0.2% or less with A4 paper. This is only a simulation, I haven't compared it with a real arm yet.

The page doesn't make hands shorter than 135 mm, because small parts are a choking risk and the pins get weak. The tool says so when the hand is smaller.

## Test on 220 photos

I ran the tool on a public set of hand photos from the Universities of Kent, Southampton and Dundee ([Miguel-Hurtado et al., 2016](https://zenodo.org/records/17487), CC BY-NC 4.0). It has both hands of 112 adults, with lengths and widths that the researchers measured by hand on the same photos. The rulers in the photos gave me the scale. I couldn't read them in 4 photos, which leaves 220 photos of 110 people.

**What this shows, and what it doesn't:** these numbers are from before the [height correction](#how-far-away-to-hold-the-phone), because both sides were measured on the same photo. The tool agrees with a person measuring the same photo. I first described this as the error on a real hand, and that was wrong: nobody put a ruler on these hands. The hand is higher than the ruler on the table, so it looks bigger in the photo, and both the tool and the researchers measured it that way.

| Measurement | Average difference | Bias |
|---|---|---|
| Palm width, old method (skin colour) | 8.7% | 8% short |
| **Palm width, now (knuckles × 1.38)** | **3.0%** | about 0% |
| Hand length, before | 5.9% | 6% short |
| **Hand length, now (to the real fingertip)** | **2.9%** | 2% short |

- **Width:** to check that 1.38 isn't just fitted to these people, I set the factor on half of them and tested on the other half, 200 times. The average error stayed at 3.0%, and 91% of the photos were within 5%.
- **Length:** most of the missing 6% was the end of the finger, about 7 mm past MediaPipe's point. Now 84% of the photos are within 5%. The 2% that's left probably comes from the wrist, where the researchers seem to have used a slightly different point.
- **One photo failed badly** (length 30% short): the tool measured the hand's reflection in a mirror. It now warns about this, see below.
- **Children:** the 1.38 came from adults, so I checked it on [children's hand X-rays](https://www.kaggle.com/datasets/vaillant/rsna-pediatric-bone-age-challenge-n1200) (a sample from the RSNA bone age challenge), where both the joints and the edge of the skin can be seen. I tinted them so MediaPipe sees a hand. On 793 of the 1,200 it found the joints and the skin edge was clear. The skin was 1.39 times as wide as the joints, and 1.40 under a bone age of 10, so 1.38 is at most about 1% short for them. 95% were within 5% of it. An X-ray has no size on it, so this only checks the factor, not the millimetres. The warnings about odd proportions and covered fingertips came up on 25 of the 987 X-rays where it found a hand, so children's proportions don't set them off much.
- **What this doesn't test:** finding the card (there isn't one in these photos), children's hands, and palm-up photos (these show the back of the hand).

## Test on drawn cards

The photos above don't have a card, so I drew cards with rounded corners on them and on table backgrounds, turned and tilted, where I know the exact size. Some are plain, some have a chip and numbers, and some look like an ID card with a portrait and a white band. Then I measured a line next to each card.

The old version looked for one clean shape, and that broke on printed cards: it often took the portrait for the whole card, so the hand came out more than twice too big. These are the results on 240 new pictures that I didn't use while fixing it:

| | Right (within 3%) | Wrong (over 10% off) | Not found |
|---|---|---|---|
| Tables, before | 69 of 120 | 15 | 34 |
| **Tables, now** | **119 of 120** | **0** | **1** |
| White card on a white table, before | 6 of 60 | 17 | 33 |
| **White card on a white table, now** | **57 of 60** | **0** | **3** |
| Busy background with rulers and mirrors, before | 1 of 60 | 10 | 49 |
| **Busy background, now** | **59 of 60** | **0** | **0** |

The rest were 3 to 10% off. In 60 photos with no card at all, it didn't "find" one. A4 paper was found in 100 of 100 drawn pictures (91 before).

A white card on a white table is still the hardest. A table with a different colour works better.

## Test on photos of real cards

Drawings are too easy, so I also used [MIDV-2020](https://arxiv.org/abs/2107.00396): phone photos of printed sample ID cards with made-up names and faces, where the four corners are marked. Many are hard on purpose: dark, shiny, held in the air, or taken from the side.

This showed a real problem. When the phone is tilted the card looks squashed, and the tool threw it away because the shape was wrong. Now it works out what the card would look like from above. I fixed this with 54 photos of one card, then tested on 296 photos of three other cards:

| | Right (within 3%) | Wrong (over 10% off) | Not found |
|---|---|---|---|
| Before | 149 of 296 | 25 | 111 |
| **Now** | **253 of 296** | **7** | **30** |

- The rest were 3 to 10% off.
- With the card on a plain table it was right in all 30 photos. Most of what's left is cards held at a steep angle, or lying on printed paper or next to another card.
- It takes about 3 seconds a photo, twice as long as before.
- There's no hand to measure in these photos, so I gave the tool a rough hand size. This tests finding the card, not the hand measurement.

So always check that the green outline sits on the card. If it doesn't, or the card isn't found, the demo lets you click on its 4 corners. A finger on a phone screen isn't exact, so the tool then looks for the real edges close to the clicks.

I tried this on the 43 photos that weren't right, 3 times each, with clicks moved randomly away from the real corners:

| Clicks off by about | Right (within 3%), clicks as they are | Right, after looking for the edges | More than 10% off, after |
|---|---|---|---|
| 2 mm | 74 of 129 | **97 of 129** | 6 |
| 3.5 mm | 33 of 129 | **94 of 129** | 5 |

On 128 photos where it was already right, it stayed right in at least 127. These clicks are simulated, I haven't tried it with real fingers on a phone yet. The ones that are still off are mostly cards held in the hand or lying on printed paper, so look at the green outline here too.

Photos: MIDV-2020 by Bulatov et al., CC BY-SA 2.5, faces from [Generated Photos](https://generated.photos). They aren't included in this repo.

## When not to trust a result

The tool now says "retake the photo" when:

- it finds the hand again in a mirrored and an upside-down copy, and the results differ by more than 10%
- the width doesn't fit the length of a normal hand
- it isn't clear which shape is the card, because the edges are weak or something else in the photo fits almost as well, or the colour doesn't change the same way all along a side (that happens with lines of text and checked cloth, not with a card)
- part of the hand is outside the photo
- the last part of the middle finger looks too short next to the rest of it, or the whole finger is hardly longer than the two next to it. That happens when something covers the fingertip, because MediaPipe squeezes its point back to the part it can see

| Checked on | Warned |
|---|---|
| The 223 photos where it found the right hand | 0 (no false alarms) |
| The photo where it measured the reflection | 1 of 1 |
| 5 tilted copies where it made the same mistake | 5 of 5 |
| 111 photos I cropped so the fingertips were missing | 111 of 111 |
| 14 photos of real cards where it took the wrong shape | 12 (8 before I compared the colours along the sides) |
| 385 other photos of real cards where it was right | 36 (false alarms, 34 before) |
| 215 results more than 6% wrong, from photos where I covered the fingertips (back of the hand) | 210 (38 without the fingertip checks) |
| 335 of the same photos with nothing covered | 7 (false alarms) |
| New people, back of the hand: 192 covered results more than 6% wrong | 153 |
| New people, palm up: 211 covered results more than 6% wrong | 168 (54 before I compared the fingers) |
| The new people with nothing covered, 251 photos of the back and 282 with the palm up | 7 and 0 (false alarms from the fingertip checks) |

The covers were drawn on the photos, over the middle finger or all of them, in different colours. The first two rows are the 110 adults from above. The new people are from [11k Hands](https://sites.google.com/view/11khands) (Afifi, 2019), which has both sides of the hand: I picked the limit for comparing the fingers on 95 people and counted on the other 95. When only the middle finger is covered it nearly always notices (185 of 188). When all the fingertips are covered it misses about 4 in 10, because the fingers next to it look shorter too. Those photos aren't included in this repo.

I picked the limits for the colours on the same real card photos, so 12 of 14 may be a bit optimistic. On 54 photos of another card and 300 drawn pictures it found the same cards as before, with 4 more false alarms. In the 2 photos it still misses there is a white card next to the ID card, and it took the white one. So keep other cards out of the photo.

So no warning doesn't mean the result is right. All the fingers have to be visible, and it's worth looking at the lines drawn on the photo.

### Does it fit the person's height?

Sometimes the tool finds the wrong rectangle and is sure about it, and then the hand comes out much too big (it was up to more than double in the photos below). So in the demo you can also write the person's height (optional, it isn't saved). A hand is about 10.9% of the height, and that hardly changes with age: 11.2% at 3 to 5 years, 10.9% at 7 to 15, 11.0% in adults (3,700 children from Snyder 1977 and 6,000 adults from ANSUR II). If the length is more than 15% away from that, the demo says so and doesn't make the page to pass on.

I put the card mistakes from 442 photos of real cards on the hands of those children, with 5% random error added:

| | Result |
|---|---|
| Wrong by over 10% with no warning about the card | 2 photos (6 before I compared the colours along the sides) |
| The height would catch | both (about 5 of the 6) |
| Warning when the size is right | 2.6% of children |

- It's for big mistakes. A hand that comes out 10% too long is only noticed about 1 time in 4.
- It's a simulation: the cards and the children's hands come from different places.
- Some people have a longer or shorter hand than usual for their height, and some conditions change the height or the hand. The warning means "check it", not "it's wrong".
- The height is never used to change the size.

## How far away to hold the phone

The back of the hand is 2 to 3 cm higher than the card, so it's closer to the phone and looks too big. How much depends on the distance. This is geometry, not a measurement:

| Phone to table | Top of the hand 18 mm up | 25 mm up |
|---|---|---|
| 30 cm | +6.4% | +9.1% |
| 40 cm | +4.7% | +6.7% |
| 50 cm | +3.7% | +5.3% |
| 70 cm | +2.6% | +3.7% |

The tool works out the distance from the size of the card in the photo, and warns under 40 cm. It assumes a normal phone camera, so a zoomed or cropped photo looks closer than it was.

Studies that measured real hands and also photos of them found the same thing, by very different amounts:

| Study | Photos | Photo compared with the real hand |
|---|---|---|
| [BHaM](https://doi.org/10.1038/s41597-026-06939-4) | palm up, distance not given | length +9 ± 10 mm, width +3 ± 7 mm |
| [HandAnthro](https://arxiv.org/abs/2609.37855) | palm up, 45 people, phone 25 to 29 cm up | palm width +7.7 mm |
| [Habibi et al. 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC3967428/) | 204 people, camera at a fixed distance (not given) | length +1.2 mm |

BHaM also published the numbers for each person, so I could check the reason. For 716 adults, the photo was 5.4% longer and 4.5% wider than the ruler, and the difference grew as the camera got closer: 3.4% in the furthest fifth of the photos (28 cm and more), 7.5% in the closest (under 23 cm). That fits the edges of the hand being about 12 mm above the table (13 for the length, 11 for the width), less than the top of the hand in the table above.

**So the tool now corrects for it.** It makes the hand smaller by 12 mm / distance: 2.4% from 50 cm, 4% from 30 cm.

I then ran the tool on 39 of their photos (picked at random from all the distances, half women and half men) and compared it with the ruler:

| Tool compared with the ruler | Before | With the correction |
|---|---|---|
| Hand length, average error | 5.5% | **4.0%** |
| Hand length, bias | 3.9% long | 1.0% short |
| Palm width, average error | 6.7% | **5.1%** |
| Palm width, bias | 3.9% wide | 1.0% narrow |

What this doesn't show:

- The 39 people are also part of the 716 that gave the 12 mm.
- All the photos are palm up and taken from close (21 to 38 cm), and all the people are adults.
- The scale came from the points their team marked on the ruler in the photo, so finding the card wasn't part of this test.
- Many of the ruler values are rounded to half a centimetre, so part of the error is the ruler's.
- On the child below, the correction helps the length but makes the width worse.

### So measure the palm with a ruler before printing

An average error of 5% hides the bad cases. For 31 of the 39 people the ruler was within 7% of the tool for the length and 9% for the palm. The rest were further off, up to 12% and 17%.

That changes the print size, because the palm width decides it. With the ruler width and the tool's width put through the same rule (rounded up to the next 5%):

| Print size from the photo, compared with the ruler | People |
|---|---|
| The same | 11 of 39 |
| One step (5%) off | 16 |
| More than that | 12 |
| Smaller than the ruler says | 14 |

A device that's too narrow is the real problem, so the photo alone isn't enough to print from. The demo now shows the likely range next to each number and the print sizes that fit it. If you write the palm width from a ruler in "Do you have a ruler?", the size comes from the ruler instead, on the PDF page too. If the ruler and the photo are more than 20% apart, it asks you to measure again. The photo is still useful for a first estimate from far away, and for laying the design over it.

### How long will the size last?

Children outgrow these hands, and I couldn't find a number for when to print a bigger one. So in the demo you can write the child's age (optional, it isn't saved), and the result shows the palm width and print size to expect in the next 3 years, for the two Phoenix hands.

- It comes from the palm widths of about 2,500 children in the USA ([Snyder et al., 1977](https://math.nist.gov/~SRessler/anthrokids/)). From 3 to 12 years old the middle palm gets 2 to 3 mm wider every year. 5% of print size is about 3 mm, so that's close to one size a year.
- Each child was measured once, at different ages. Nobody was followed as they grew, so it's an estimate and not a promise for one child. Measure again before printing the next size.
- After 12, boys' palms grow fast (about 4 mm a year) and girls' nearly stop, so the tool doesn't guess. It says to measure every 6 months.
- It isn't tested on children who wear these hands, and a hand with a limb difference may grow differently.
- Under 3 years old it shows a warning, because [e-NABLE says](https://enablingthefuture.org/faqs/) the small parts are a choking risk.

### See the printed palm on the photo

A percentage is hard to picture. So under the result, the demo can draw the printed palm over the photo at its real size:

![The printed palm drawn over a drawing of a hand without fingers, orange outside and blue inside](docs/images/palm_on_photo.jpg)

Click on the two sides of the wrist (thumb side first), the end of the palm, and its two widest sides. Orange is the outside of the print and blue is the space inside. From these 5 points the demo works out the smallest size the hand goes into, here 120%. You can also move the size yourself and save the picture.

If you measured the healthy hand first, you get one final size: the bigger of the two, so the hand goes in and still looks as close as it can to the other one. It comes with a PDF page for whoever prints it. When the two sizes are more than 20 points apart, the demo gives no final size. It says which side of the palm makes the difference, and the PDF page becomes a question to send to a volunteer.

That will happen often, because the print is as wide as the healthy hand on the outside, so a full palm doesn't fit inside. I tried it on 39 photos of whole hands (BHaM and Kent) with the fingers and thumb left out, all scaled to a palm 84 mm wide. The healthy size was 130%. At full size, and with the palm 15% smaller, every hand I counted was too far apart. At 30% smaller it was about 1 in 5. The base of the thumb is the main reason: without that point the middle size at 15% smaller goes from 175% to 130%. I don't know yet if the base of the thumb really has to go inside, so the demo doesn't guess.

"Goes into" means at least 2 mm of room next to every point, for the padding. The 2 mm (in `space/overlay.py`) and the 20 points (in `space/app.py`) are my own choices, so change them if you use thicker foam.

A real arm can turn and move a little inside the palm, so the demo tries up to 5 degrees and a few mm and keeps the best place. Without that, clicks that were 2 mm off could change the size by 25 points. Now 1 mm changes it by 5 at most on this drawing, and 2 mm by 5 or 10.

A finger on a phone easily misses by 2 or 3 mm, so every click also moves to the strongest edge within 4 mm. With that on, clicks up to 3 mm off changed the size by 5 points at most on the same drawing. I also tried it on 39 real hand photos (BHaM, blue table) with clicks 3 mm off: 90% ended up within 0.6 mm of the outline of the hand. With 19 of those hands pasted on a wood or skin-coloured table with a shadow, it was within 1 mm. The outline came from a program and not from a person, and it goes wrong on bracelets, so there is a box to turn it off.

It's made for a photo of the hand that needs the device. The tool can't measure a hand without fingers, but it only needs the card for this, and the arm can come from any side of the photo. On the healthy hand the palm goes past the blue line, because the size makes the outside of the print as wide as the healthy hand.

I took the outline from the Phoenix v3 file. It's a flat view, so it can't show the thickness of the hand, and a hand is higher than the card, so it looks a few percent bigger than it is. I didn't measure the UnLimbited Phoenix file, and I haven't compared the picture with a real print yet.

### Can the wrist move the hand?

The wrist is the motor of the Phoenix hands: bending it closes the fingers. [e-NABLE says](https://enablingthefuture.org/which-design/) it should bend at least 30 degrees each way, but a photo of the healthy hand says nothing about that. So at the end of the demo there is a separate check for the arm that needs the hand.

![Where to click: the forearm, the wrist and the end of the palm](space/wrist_guide.jpg)

Take two photos from the side, one with the wrist bent towards the palm and one towards the back of the hand. Click on 3 points in each, and you get the two angles and one of three answers:

| Smaller angle | Answer |
|---|---|
| 40° or more | It seems to bend enough |
| 20° to 40° | Too close to tell, measure it with a goniometer |
| Under 20° | Probably not enough, ask a physiotherapist and look at the elbow-powered arm |

- **Why the middle is so wide:** in the [Cyborg Beast study](https://doi.org/10.1186/s13104-015-0971-9) (9 children), wrist angles from photos were about 10 degrees away from a goniometer. I also simulated the clicks: with each one about 5 mm off on a small palm (50 mm), 9 of 10 angles were within 11 degrees.
- **I haven't compared it with a goniometer yet.** So far it was only tested on drawn arms.
- The angle isn't everything. The wrist also needs the strength to pull the strings, without pain, and a photo can't show that.

### After the hand arrives

Sizing is only the start. In [interviews with makers, clinicians and people who got a 3D-printed device](https://arxiv.org/abs/2210.14984) (7 countries), three people from places without follow-up said their device had become unusable. People whose makers worked closely with clinicians were still using theirs after two years.

So the demo has a box for people who already have the hand. They tick what they notice (red skin, pain, a broken part, too tight, fingers that don't close...), and get:

- what to do, starting with the reasons to take the hand off,
- a message to copy for the person who made it, also in English,
- a one-page PDF for the family, with what to check on day 1 and after 1 week, 1 month, 3 months and 6 months, and how to look after the hand.

Most of the advice comes from [e-NABLE's safety guidelines](https://enablingthefuture.org/safety-guidelines). The 15 minutes for red marks is from [Limbs 4 Life](https://www.limbs4life.org.au/health-matters/skin-care-and-hygiene). Some of it (straps, padding, elastic) is general advice, and the page hasn't been tried by families yet. It doesn't replace a doctor or a therapist.

There is also a plan to practise at home for about 8 weeks, with a page to print: open and close, pick up and let go, two hands together, then the person's own tasks. It's based on two small studies with 3D-printed hands ([5 people aged 5 to 19](https://www.nature.com/articles/s41598-022-11470-8), [one 6-year-old](https://pubmed.ncbi.nlm.nih.gov/36402711/)), [a US guideline](https://www.healthquality.va.gov/HEALTHQUALITY/guidelines/Rehab/ULA/VADODULACPG_ProviderSummary_Final_508.pdf) and [a prosthetics textbook](https://www.oandplibrary.org/alp/chap11-01.asp). The order of the steps is mine, and nobody has tried the plan as a whole yet.

## Test with a card and a ruler

The hand belongs to a 13-year-old volunteer (with parental consent). I compared the tool with a ruler. There are three photos, each with a different card position and camera angle. The numbers here are from before the height correction.

| Photo | Hand length | Knuckle width (joint centres) | Palm width (skin) |
|---|---|---|---|
| 1 | 173.9 mm | 59.3 mm | 81.8 mm |
| 2 | 188.2 mm | 64.5 mm | 89.0 mm |
| 3 | 179.0 mm | 60.0 mm | 82.8 mm |
| **Ruler** | **165 mm** | – | **85 mm** |

What I learned:

- **An early match was luck.** The first version gave 165.9 mm here, almost the same as the ruler. It had two mistakes that cancelled out: the fingertip was too short and the card corners were off. With both fixed, photos 1 and 3 average 176.5 mm, about 7% more than the ruler. With the height correction it's about 3% more. The rest could be the tool or where I put the ruler on the wrist, so I need to measure again.
- **Photo 2 shows why the reference matters.** The card I used has a printed sticker that doesn't reach its edges. In photo 2 the tool found the sticker instead of the card, so it thought the card was smaller and the hand came out too big. A plain bank card avoids this.
- **Width needed a correction.** MediaPipe gives the *centre* of each knuckle, about 25 mm narrower than the skin-to-skin width a ruler measures. I first looked for the skin edge by colour, which came out about 11% short here. With the 1.38 factor, photos 1 and 3 average 82.3 mm against 85 mm, about 3% short. With the height correction that becomes 6% short, so check the width on a child with a ruler.

| Photo 1 | Photo 2 (sticker problem) | Photo 3 |
|---|---|---|
| ![](docs/images/example_1.jpg) | ![](docs/images/example_2.jpg) | ![](docs/images/example_3.jpg) |

## Try it

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
pip install -e .

python -m hand_sizing photo.jpg --ref card
python -m hand_sizing photo.jpg --ref card --design phoenix
python -m hand_sizing photo.jpg --ref a4 --design-width 70
```

- `--ref`: `card` (bank/ID card), `a4`, or a custom size like `148x210` (mm).
- `--true-size`: also saves the photo at its real size.
- `--design phoenix` or `--design phoenix-v3`: suggests the scale for that hand. `--design unlimbited-arm` gives the hand length to enter on its page.
- `--design-width`: for any other design, the palm width (mm, skin to skin) the prosthetic design fits at 100%. When given, the tool prints the suggested scale.

Run the tests with `pytest`.

## Do you have a ruler?

What I need most is real hands measured with a ruler. In the demo, open "Do you have a ruler?" under the result. It shows where to measure (from the wrist crease to the end of the middle finger, and across the knuckles without the thumb), and compares your numbers with the tool's. If you want to share the comparison, it gives you a line with only the numbers to copy into [an issue](https://github.com/Rody144/prosthetic-hand-sizing/issues). It doesn't save or send them, and please don't post photos of the hand.

### No ruler? Print one page

The photo alone can be a few sizes off, so the demo has a page to print that measures the palm with only a book and a bank card. The book stands on a red line, the hand goes against it, and the card stops at the other side of the knuckles. Where the card stops, the page shows the palm width in mm and the Phoenix print size, with the same rule as the tool. There is a scale for each hand.

- **Printers change the size.** The page has a rectangle that a bank card should cover exactly. If it doesn't, the page was printed at the wrong size.
- **It doesn't need a photo.** With a photo too, write the mm in "Do you have a ruler?" and the tool says if the two are far apart.
- **Not tested on real hands yet.** I checked the drawing in the file (1 mm is 1 mm), not how well people measure with it. It measures straight across the hand, so it can come out a little narrower than along a slanted knuckle line.

## Taking a good photo

- Put the hand flat, palm down, with the fingers straight and a little apart, so all 5 fingers can be seen.
- Put the card next to the hand, not under it, with the whole card visible.
- Take the photo from straight above, about 50 cm away and without zoom, in good light.
- A plain table works best. A plain bank card works better than a card with a sticker.

## Limitations

- The wrist check hasn't been tested on real wrists yet.
- The tool was compared with a ruler on 39 adults and one child. The other 110 adults were compared with measurements made on the same photos. The X-rays say the width factor fits children too, but the whole measurement still needs more young hands before anyone relies on it.
- On the one child I tested, the length comes out about 3% too long and the width about 6% too narrow.
- Finding the card was tested on real cards and on hands, but only a few photos have both.
- Take the photo with the palm down. With the palm up, the same hands come out narrower for their length (about 7%, on 156 people from 11k Hands), and those photos have no ruler to show which side is right. The tool tells you when the palm is up. On 535 of these photos it noticed all 193 with the palm up, and was wrong about 1 of the 342 others.
- More photos only help with random mistakes. If the card or the hand is seen wrong the same way every time, the middle value is wrong too.
- If something covers the fingertips, the length can be wrong. The tool notices most of the time, but it can miss it when all of them are covered.
- The hand has thickness, so it looks bigger than the card next to it. The tool corrects for an average hand, so a much thinner or thicker one will be a little off. The true-size photo isn't corrected, the hand in it is still a few percent bigger.
- Only the two Phoenix hands and the UnLimbited Arm are built in. For other designs you need to know the width they fit at 100%.

## Next steps

- Measure the volunteer's hand again, with a plain card, to explain the length difference.
- Compare the forearm and wrist measurements with a tape measure on real arms.
- Test on children's hands, with a card in the photo.
- Compare the wrist check with a goniometer.

## Author

**Raghad Kafafy**: Physical Therapist · Computer Vision · 3D Design

MIT License
