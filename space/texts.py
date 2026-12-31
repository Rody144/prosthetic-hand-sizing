# everything the demo says, in both languages

from hand_sizing.checks import CUT_OFF, HIDDEN_TIP, ODD_SHAPE, UNSTABLE, UNSURE_CARD
from hand_sizing.designs import PHOENIX, PHOENIX_V3, UNLIMBITED_ARM

REPO = "https://github.com/Rody144/prosthetic-hand-sizing"
SPACE = "https://huggingface.co/spaces/Rody144/prosthetic-hand-sizing"

# the page that makes the scaled UnLimbited Phoenix files, and the sizes it can make (%)
SIZING_PAGE = PHOENIX.url + "/customizer"
SIZING_RANGE = (100, 160)
ARM_PAGE = UNLIMBITED_ARM.url + "/customizer"

TEXTS = {
    "en": {
        "intro": (
            "# Prosthetic Hand Sizing\n"
            "Take **one photo** of a hand with a bank card or A4 paper beside it. "
            "The tool measures the hand and tells you what size to print a prosthetic hand.\n\n"
            "Your photo is only used for measuring and is deleted within an hour. "
            "Any writing on the card is blurred in the result. "
            f"[Code on GitHub]({REPO})"
        ),
        "photo": "Photo of the hand + card",
        "upload": "Drop the photo here\n- or -\nClick to upload",
        "which_box": "Which design fits? Start here if you're not sure",
        "which_help": "Answer for the arm that **needs** the device. The answer follows [e-NABLE's rules](https://enablingthefuture.org/which-design/) for each design.",
        "which_ask": {
            "age": ("1. How old is the person?", {"young": "Under 3", "ok": "3 or older"}),
            "arm": ("2. What is there now?", {
                "palm": "Most of the palm, without the fingers or with very short ones",
                "fingers": "The whole palm, and only one or two fingers are missing",
                "forearm": "Little or no palm, but the elbow and some of the forearm are there",
                "above": "The arm ends at the elbow or above it",
            }),
            "wrist": ("3. Does the wrist bend about 30 degrees both ways, easily and without pain?", {"yes": "Yes", "no": "No, or there is no wrist", "unsure": "Not sure"}),
            "elbow": ("4. Does the elbow bend easily?", {"yes": "Yes", "no": "No"}),
        },
        "which_go": "Show the design",
        "which_missing": "Answer this one too: **{question}**",
        "which_result": {
            "young": "### Not yet\ne-NABLE doesn't recommend these devices for children under 3: small parts can choke them, and they fall more. A doctor or prosthetist can say what helps until then.",
            "above": "### None of these designs\nThey are all moved by the wrist or the elbow, so the right size won't make them work here. Ask a prosthetist about arms moved by the shoulder or by a motor.\n\nI opened **\"Arm that ends above the elbow\"** below: it helps you measure, and makes a page to take with you.",
            "fingers": "### Ask before printing a whole hand\nThe designs here replace all the fingers, so they can get in the way of the ones that work. Ask a hand therapist or a prosthetist about a device for one finger.",
            "none": "### None of these designs\nThey need a wrist or an elbow that bends easily, because that is what closes the fingers. Ask a doctor, physiotherapist or prosthetist what is possible.",
            "phoenix": "### A Phoenix hand\nBending the wrist closes the fingers, and the palm pushes the device. I chose **{design}** below.\n\n"
            "- **UnLimbited Phoenix** is easier: a website makes the files in your size, from 100% to 160%.\n"
            "- **Phoenix v3** is for other sizes, and you change the size yourself.",
            "check": "### Probably a Phoenix hand, but check the wrist first\nBending the wrist is what closes the fingers. Use \"Can the wrist move the hand?\" further down this page. "
            "If the wrist doesn't bend enough but the elbow does, the answer is the UnLimbited Arm.",
            "arm": "### The UnLimbited Arm\nBending the elbow closes the fingers, so it works without a wrist. I chose it below. "
            "It holds on to the forearm, so if the forearm is short, ask someone who makes these arms first.",
        },
        "which_note": "It's a first check, not a medical decision. A child who isn't steady on their feet yet may not be ready for one. "
        "Ask a doctor, physiotherapist or prosthetist before printing.",
        "arm_box": "Arm that ends above the elbow: measure it for a prosthetist",
        "arm_help": "You need a soft tape measure and someone to help. This page doesn't choose or design a device. It gives a prosthetist good numbers to start from.\n\n"
        "- Measure on the skin, not over clothes, and don't pull the tape tight.\n"
        "- The shoulder point is the hard bone at the **outer top of the shoulder**. Use the same point on both sides.\n"
        "- Measure everything twice. If the two numbers are more than 1 cm apart, measure again.\n"
        "- Don't measure over a wound, or if it hurts.",
        "arm_side": ("Which arm needs the device?", {"right": "Right", "left": "Left"}),
        "arm_fields": {
            "limb": ("1. The shorter arm: shoulder point to the end of the arm (cm)", "Let the arm hang down"),
            "upper": ("2. The other arm: shoulder point to the bottom of the elbow (cm)", "Bend the elbow like the letter L"),
            "fore": ("3. The other arm: bone on the outer side of the elbow to the tip of the thumb (cm)", "Elbow still bent. You can leave it empty"),
            "armpit": ("4. The shorter arm: around it, close to the armpit (cm)", "You can leave it empty"),
            "middle": ("5. The shorter arm: around it, halfway down (cm)", "You can leave it empty"),
        },
        "arm_height": ("No other arm to measure? Height of the person (cm)", "Adults only. Leave number 2 empty"),
        "arm_go": "Check the numbers",
        "arm_wrong": "This number doesn't look right: **{field}**. Write it in cm, like 31.5",
        "arm_need": "I need number 1, and number 2 or the height of an adult.",
        "arm_longer": "### Measure again\nThe shorter arm came out longer than the other upper arm ({limb} cm and {upper} cm). Check that both start from the same shoulder point, and that the numbers aren't swapped.",
        "arm_odd": "**Check numbers 2 and 3 again:** they don't usually go together in one arm.",
        "arm_share": "The arm that is there is **{limb} cm**, about **{share}%** of the other upper arm ({upper} cm).",
        "arm_share_guess": "The arm that is there is **{limb} cm**, about **{share}%** of a full upper arm. I guessed the full one from the height: {upper} cm, and it can be 2 cm off.",
        "arm_room": {
            "yes": "**Room for an elbow:** about {room} cm. An average prosthetic elbow is about 14 cm long, so there looks to be room for one.",
            "close": "**Room for an elbow:** about {room} cm. An average prosthetic elbow is about 14 cm long, so it's too close to tell. Ask the prosthetist to measure it.",
            "no": "**Room for an elbow:** about {room} cm. An average prosthetic elbow is about 14 cm long, so with that kind the elbow would sit lower than the other one. Ask which shorter kinds there are.",
        },
        "arm_short": "**The arm is short:** less than 30% of the upper arm. It can be harder for a device to hold on, so ask how it will stay in place.",
        "arm_fore": "**Forearm and hand of the device:** {fore} cm from the elbow to the tip of the thumb, to match the other side.",
        "arm_note": "The part that holds the arm (the socket) can't be made from these numbers. A prosthetist has to measure and try it, because a bad one can hurt the skin.",
        "arm_sheet": "Download the page for the prosthetist (PDF)",
        "arm_page": {
            "title": "Arm that ends above the elbow",
            "how": "Measured at home with a tape measure. Please measure again before making anything.\nShoulder point: acromion. Outer elbow bone: lateral epicondyle. Bottom of the elbow: olecranon. Elbow at 90 degrees.",
            "side": "The arm that needs the device: {side}",
            "numbers": "Measurements",
            "means": "What they say",
            "fill_title": "To fill in together",
            "fill": ["Shape of the end, scars and skin: ______________________________", "Pain, or places that can't take pressure: ______________________",
                     "How far the shoulder moves: _________________________________", "What the person wants to do with it: __________________________",
                     "Name and date: ____________________________________________"],
            "guess": "Upper arm guessed from a height of {height} cm",
        },
        "arm_ask_box": "What to ask the prosthetist, and when to take the device off",
        # the same lines go on the second page of the PDF
        "arm_ask": {
            "title": "What to ask the prosthetist",
            "questions": [
                "How many people whose arm ends above the elbow did you fit in the last year? Can I talk to one of them?",
                "Which kinds could work for me, and what is good and bad about each one? What if I choose none?",
                "How does it stay on? What do I do if it slips or turns?",
                "How heavy is it? Can I try that weight first?",
                "Who will teach me to use it, and how many sessions are there?",
                "How many fittings and changes are in the price?",
                "Who repairs it, how long does it take, and what do I use until then?",
                "Which exercises should I do now, and how do I protect my other arm, neck and shoulders?",
            ],
            "stop_title": "Take the device off, and don't wear it again until it's checked",
            "stop": [
                "The skin is open or has a sore: see a doctor and the prosthetist. If it looks infected, see the doctor right away.",
                "Red marks stay for more than 15 minutes after you take it off, or there is a rash, a crack or hard skin: ask the prosthetist or a doctor.",
                "It hurts: say exactly where. Don't add padding over the sore place yourself, it can press more.",
            ],
            "care_title": "Every day",
            "care": [
                "Look at the skin all around, morning and night. A mirror helps with the back.",
                "Wash and dry the skin well, and clean the part that touches it.",
                "If you feel less in that arm, look more often, and keep it away from hot water and strong sun.",
            ],
        },
        "arm_ask_note": "After an amputation, Norway's national guideline suggests meeting a specialist team within a month and, if a device is needed, fitting it within 6 months. "
        "It also says not to use an ordinary elastic bandage for the swelling, so ask the doctor what to use. It's different for each person, and for children it depends on how they develop.\n\n"
        "From the [Norwegian guideline](https://files.magicapp.org/guideline/e910b12f-5921-4e26-ba8e-a7a18df60d0b/published_guideline_3491-2_1.pdf), and the Amputee Coalition's pages on [questions](https://amputee-coalition.org/resources/upper-limb-loss-questions/) and [skin](https://amputee-coalition.org/resources/skin-care-101/). A few questions are my own. It doesn't replace a doctor.",
        "arm_tips_box": "Doing things with one hand",
        "arm_tips": {
            "Kitchen and food": [
                "Put a non-slip mat under plates, bowls and jars. If you get only one thing, get this.",
                "A chopping board with spikes holds the food while you cut it. Food that is already cut is fine too.",
                "Cook in a wire basket inside the pan. Then you lift the food out, not a heavy pan of hot water. Fill the pan with a jug.",
                "A deep bowl, or a plate with a high edge, makes it easier to pick up food.",
                "If you wear a device, keep it away from the cooker: plastic can melt, and metal gets very hot.",
            ],
            "Clothes and shoes": [
                "Put the shorter arm in first, and take it out last.",
                "Elastic waists, clothes that close at the front, and a button hook save a lot of time.",
                "Shoes without laces, with Velcro, or with elastic laces. You can also learn to tie laces with one hand.",
            ],
            "Washing": [
                "Use pump bottles for soap and shampoo. Lay the toothbrush on something flat, then put the toothpaste on it.",
                "A sponge with a long handle reaches the other arm and the back. A bathrobe dries you without a towel.",
                "To squeeze a cloth, twist it around the tap.",
                "Put a non-slip mat in the bath or shower, and a seat if your balance isn't good.",
            ],
            "Phone, paper and car": [
                "Look for one-handed mode in the phone's settings.",
                "Something heavy on the paper holds it while you write.",
                "Don't drive until you've asked what the car needs and what the law says where you live.",
            ],
            "Looking after the other arm": [
                "Keep the things you use most between your waist and your eyes, and use a trolley instead of carrying.",
                "Do the important jobs first, sit when you can, and take your time.",
                "Simple exercises for strength and stretching help the neck, the shoulders and the other arm. Ask a physiotherapist which ones, and tell them early if something starts to hurt.",
            ],
        },
        "arm_tips_note": "An occupational therapist can show you these, and find what fits your home. Try things at home first, and buy only what you need.\n\n"
        "From guides by [Guy's and St Thomas'](https://guysandstthomas.nhs.uk/health-information/daily-tasks-using-one-hand), [NHS Lanarkshire](https://www.nhslanarkshire.scot.nhs.uk/patient-information-leaflets/occupational-therapy/pil-onehnd-21-23275-l/) and [Cambridge University Hospitals](https://cuh.nhs.uk/patient-information/one-handed-living-tips), and the [Norwegian guideline](https://files.magicapp.org/guideline/e910b12f-5921-4e26-ba8e-a7a18df60d0b/published_guideline_3491-2_1.pdf). The hospital guides are for people with an injured hand, so I left out what doesn't fit here.",
        "arm_open_box": "Are there open designs to print?",
        "arm_open": "I found one set of parts made for this: [NIOP](https://hub.e-nable.org/s/e-nable-devices/wiki/156/niop-modules-no-insurance-optimized-prosthetics), by e-NABLE volunteers. **Don't print it and wear it on your own.** Show this to your prosthetist, or ask in e-NABLE for someone who has built one.\n\n"
        "**The parts**\n"
        "- [Shelbow 2.0](https://3d.nih.gov/entries/3DPX-020308): the elbow. You push the arm to the angle you want, it doesn't bend by itself.\n"
        "- [Helix Cuff](https://3d.nih.gov/entries/3DPX-020294): goes around the upper arm. The files are for a left arm, so the cuff has to be mirrored for a right one.\n"
        "- [XO-Shoulder](https://hub.e-nable.org/s/e-nable-devices/wiki/278/xo-shoulder): plates and straps around the shoulder, instead of the cuff.\n"
        "- A printed hand or a hook goes on the end.\n\n"
        "**What I know**\n"
        "- The files of the elbow and the cuff are free, with an open licence (CC BY 4.0).\n"
        "- With the hand and the cuff, the first version [weighed about 700 grams](https://hub.e-nable.org/s/e-nable-devices/wiki/279/shelbow) at 100% size.\n\n"
        "**What I couldn't find**\n"
        "- How many people have worn it, for how long, and how it went.\n"
        "- How much it can lift, a clear rule for its size, and advice for children.\n"
        "- News on its e-NABLE pages since 2021. The files on the NIH site were posted again in October 2026.\n\n"
        "**Others**\n"
        "- [Limbitless Arm](https://enablingthefuture.org/upper-limb-prosthetics/the-limbitless-arm/): moved by a motor. Its page calls it experimental and says the files are changing.\n"
        "- [PEC HAND](https://github.com/pedrocandeias/pechand): only a computer model so far, and its maker says not to use it on a person without testing.\n\n"
        "Not much is known about printed arms in general: a [review from 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5808817/) found 8 studies, and only one was about an arm above the elbow. I looked in December 2026, so there may be something newer.",
        "length_box": "Is the device the right length? Check before the last print",
        "length_help": "For a device with a forearm, above or below the elbow. Print a quick test first or put the parts together, try it on, then measure. You need the other arm to compare with.\n\n"
        "- Bend both elbows like the letter L.\n"
        "- Measure in a straight line, and twice.\n"
        "- Hook or hand: measure to its tip, or to the tip of its thumb.",
        "length_fields": {
            "fore": ("1. The other arm: bone on the outer side of the elbow to the tip of the thumb (cm)", ""),
            "device_fore": ("2. The device: the same, from the elbow to the tip (cm)", "Start from the elbow bone, or from the axle if the device has its own elbow"),
            "part": ("3. The printed forearm piece alone (cm)", "You can leave it empty"),
            "upper": ("4. The other arm: shoulder point to the bone on the outer side of the elbow (cm)", "Only if the device has its own elbow"),
            "device_upper": ("5. The device: shoulder point to the axle of its elbow (cm)", "Only if the device has its own elbow"),
        },
        "length_go": "Check the length",
        "length_need": "I need numbers 1 and 2.",
        "length_both": "For the elbow I need both numbers 4 and 5.",
        "length_again": "### Measure again\nThe device and the other arm are more than 10 cm apart. Check that you started from the same place on both sides, and that the numbers aren't swapped.",
        "length_good": "### The forearm is a good length\nThe device is **{device} cm** and the other arm is **{fore} cm**.",
        "length_change": {
            "shorter": "### Make the forearm {least} to {most} cm shorter\nThe device is **{device} cm** and the other arm is **{fore} cm**.",
            "longer": "### Make the forearm {least} to {most} cm longer\nThe device is **{device} cm** and the other arm is **{fore} cm**.",
        },
        "length_part": "**The new forearm piece:** {low} to {high} cm instead of {part} cm. Change only its length. If you scale the whole piece, the holes and the joints change too.",
        "length_part_odd": "**Number 3 doesn't fit:** the piece would change too much. Measure it again.",
        "length_elbow": {
            "level": "**The elbow** is level with the other one.",
            "lower": "**The elbow is {off} cm lower** than the other one. The forearm can't fix this. Ask the prosthetist if the upper part can be shorter, before you print the forearm again.",
            "higher": "**The elbow is {off} cm higher** than the other one. The forearm can't fix this. Ask the prosthetist to move it down, before you print the forearm again.",
        },
        "length_note": "The rule is from a [Red Cross guide](https://www.icrc.org/sites/default/files/external/doc/en/assets/files/other/eng-trans-humeral.pdf) for arms above the elbow: the forearm with a hook should be 1 to 2 cm shorter than the other side. I use the same for a hand and for arms below the elbow. "
        "A tape can be 1 cm off, so small differences don't count. If the person can't reach their mouth or the table easily, that matters more than the numbers.",
        "clinic_box": "Going to a clinic? Make a page to send before the first visit",
        "clinic_help": "Answer what you can, and you get a PDF in English for the clinic. If you use the tool in Arabic, the second page is the same thing in Arabic, so you know what you are sending.\n\n"
        "- The tool doesn't send it to anyone. You decide who gets it.\n"
        "- Don't write a name here. There is a line for it on the page, to fill in by hand.\n"
        "- If you measured a hand or an arm on this page before, the numbers are added.",
        "clinic_age": "1. Age of the person",
        "clinic_ask": {
            "side": ("2. Which side needs the device?", {"right": "Right", "left": "Left", "both": "Both"}),
            "level": ("3. Where does the arm or hand end?", {
                "fingers": "Some fingers are missing", "palm": "In the palm", "wrist": "At the wrist", "below": "Between the wrist and the elbow",
                "elbow": "At the elbow", "above": "Between the elbow and the shoulder", "shoulder": "At the shoulder",
            }),
            "cause": ("4. What happened?", {"born": "Born this way", "injury": "An injury", "illness": "An illness", "skip": "I'd rather not say"}),
            "since": ("5. How long ago?", {"new": "Less than 3 months", "year": "3 to 12 months", "old": "More than a year", "born": "Since birth"}),
            "before": ("6. A device before?", {"never": "Never had one", "uses": "Uses one now", "stopped": "Had one and stopped using it"}),
            "now": ("7. How is the arm now? You can tick more than one", {
                "infection": "Skin is red, hot and swollen, or something leaks from it", "wound": "A wound that hasn't healed", "pain": "Pain at the end of the arm",
                "phantom": "Pain in the part that isn't there", "touch": "The skin is numb, or hurts when touched", "stiff": "The shoulder, elbow or wrist doesn't move all the way", "fine": "None of these",
            }),
            "want": ("8. What matters most to the person? You can tick more than one", {
                "eat": "Eating and drinking", "dress": "Getting dressed and washing", "school": "School or writing", "work": "Work", "home": "Cooking and housework",
                "play": "Sport, playing or a bike", "look": "How it looks", "care": "Looking after children or family",
            }),
            "visit": ("9. About the visit. You can tick more than one", {
                "far": "Lives more than 2 hours away", "language": "Needs someone who speaks Arabic", "video": "Can join a video call first", "photos": "Can send photos of the arm",
            }),
        },
        "clinic_go": "Make the page",
        "clinic_urgent": "### ⚠️ See a doctor first\nRed, hot and swollen skin, or something leaking, can be an infection. Don't wait for the clinic visit.",
        "clinic_odd_age": "This age doesn't look right. Write it in years, like 7.",
        "clinic_ready": "The page is ready. Read it before you send it.",
        "clinic_file": "Download the page for the clinic (PDF)",
        "clinic_note": "The questions are my choice. They follow what [a US guideline](https://www.healthquality.va.gov/HEALTHQUALITY/guidelines/Rehab/ULA/VADODULACPG_ProviderSummary_Final_508.pdf) says to check and what [a prosthetics clinic](https://hangerclinic.com/wp-content/uploads/what-happens-at-the-first-appointment.pdf) says it asks at the first visit. Your clinic may have its own form, so ask first.",
        "clinic_page": {
            "title": "Before the first visit",
            "how": "Filled in at home by the person or the family. No clinician has checked it.",
            "first": "Please look at this first: {what}",
            "empty": "Not answered",
            "numbers": "Measured at home",
            "hand": "Other hand, from a photo: length {length} mm, palm width {palm} mm",
            "arm": {"limb": "Shorter arm, acromion to its end", "upper": "Other arm, acromion to olecranon", "fore": "Other arm, lateral epicondyle to thumb tip", "armpit": "Shorter arm, around it near the armpit", "middle": "Shorter arm, around it halfway"},
            "cm": "cm",
            "again": "Please measure again before making anything.",
            "fill": ["Name: ______________________________   Phone: ______________________________", "In the person's own words: ______________________________________________"],
        },
        "people_box": "For clinics: sizes for everyone on the waiting list",
        "people_help": "Paste the measurements of several people at once, and get a print size for each one, and how many people need each size.\n\n"
        "- One person per line: **code, age, palm width, hand length**. Copying four columns from a spreadsheet works too.\n"
        "- Measure the other hand, in mm or cm. Leave the age or the length empty if you don't have it.\n"
        "- **No names.** Use a code or a number with a digit in it. Anything else is replaced by the line number in the result.\n"
        "- The numbers go to the server this page runs on. The file with the result is deleted within a couple of hours.",
        "people_list": "The list",
        "people_go": "Work out the sizes",
        "people_file": "Download the table (CSV)",
        "people_none": "Paste at least one line, like this: A1, 7, 62, 140",
        "people_many": "That's too many lines. Please paste up to {most} at a time.",
        "people_columns": ["Code", "Print size", "In 1 year", "Look at", "Age", "Palm (mm)", "Length (mm)"],
        "people_line": "line {n}",
        "people_total": "### {sized} of {all} have a size",
        "people_sizes": "How many people need each size: {sizes}.",
        "people_check": "**{n} to look at first**, the reason is in the table.",
        "people_dropped": "Some codes looked like names or couldn't be read, so I put the line number instead.",
        "people_notes": {
            "line": "can't read this line",
            "age": "can't read the age",
            "palm": "palm width is missing or odd",
            "length": "can't read the hand length",
            "swapped": "palm and length look swapped",
            "young": "under 3, small parts are a choking risk",
            "apart": "width and length ask for different sizes, measure again",
            "range": f"outside {SIZING_RANGE[0]}% to {SIZING_RANGE[1]}%, needs Phoenix v3 and someone experienced",
            "teen": "may still be growing",
            "twice": "same code twice",
        },
        "people_note": "The sizes are for the Phoenix hands, by palm width, the same rule as for one person. They say nothing about who can use one: that needs a palm and a wrist that bends. "
        "\"In 1 year\" is a guess from how children usually grow. Measure again right before printing, especially a child who has waited for months.",
        "what_ref": "What's next to the hand?",
        "card": "Bank / ID card (85.6 × 54 mm)",
        "a4": "A4 paper (297 × 210 mm)",
        "what_design": "What will you print?",
        "designs": {
            "phoenix": "UnLimbited Phoenix: a website makes the files in your size",
            "phoenix-v3": "Phoenix v3: you change the size in the printing program",
            "unlimbited-arm": "UnLimbited Arm: a hand and forearm, moved by bending the elbow",
        },
        "other_design": "Another design",
        "design": "Hand width that design is made for, in mm",
        "measure": "Measure",
        "waiting": "Waiting for the photo…",
        "height": "Height of the person, in cm (optional)",
        "height_why": "Used to check the result: the length of a hand follows the height, for children too. It isn't saved.",
        "age": "Age of the person, in years (optional)",
        "age_why": "For a child: shows when the hand will probably get too small. It isn't saved.",
        "age_unclear": "I couldn't read the age, so there's no growth plan. Write it in years, like 7.",
        "growth": (
            "### How long will this size last?\n"
            "At this age the palm usually gets about **{mm:.1f} mm** wider in a year. Each 5% of print size is about 3 mm, "
            "so measure again **every year**, or as soon as the hand feels tight."
        ),
        "growth_when": "When",
        "growth_size": "Print size",
        "growth_years": ["Now", "In 1 year", "In 2 years", "In 3 years"],
        "growth_note": (
            "It's an estimate, from the average palms of about 2,500 children (USA, 1977). Every child grows differently, "
            "so don't print the bigger sizes before measuring again."
        ),
        "growth_teen": (
            "**Measure again every 6 months.** Between 12 and 15, boys' palms usually grow fast (about 4 mm a year) "
            "and girls' palms nearly stop, so I don't guess the next sizes."
        ),
        "growth_sheet": "Probably needed later (measure again first):",
        "too_young": (
            "⚠️ **Not for a child under 3.** e-NABLE says the person should be at least 3 years old, "
            "because the small parts are a choking risk."
        ),
        "height_unclear": "I couldn't read the height, so the size wasn't checked with it. Write it in cm, like 140.",
        "long_for_height": "⚠️ **This hand looks {percent}% too long for this height.** It's usually around {usual}. "
        "Check that the green outline sits exactly on the card, that you chose the right one (card or A4) and that the height is right. "
        "If all of that is fine, measure the hand with a ruler before printing.",
        "short_for_height": "⚠️ **This hand looks {percent}% too short for this height.** It's usually around {usual}. "
        "Check that the green outline sits exactly on the card, that you chose the right one (card or A4) and that the height is right. "
        "If all of that is fine, measure the hand with a ruler before printing.",
        "dropped": "That didn't work, maybe the connection dropped. Please try again.",
        "result": "Result",
        "download": "Download the photo at its real size",
        "measure_box": "Measure anything on the photo",
        "measure_help": "Click on two points to get the distance between them: the wrist, the palm, or the forearm if it's in the photo. Zoom in on a phone, because a small miss is 1 or 2 mm. "
        "To check it, measure the long side of the green frame: a card is 85.6 mm, an A4 sheet is 297 mm. For the distance **around** the arm, use a tape measure.",
        "fit_box": "See the printed palm over the photo",
        "fit_help": (
            "Check the size with your eyes before printing. It works best on a photo of the hand that **needs** the device, lying flat next to a card. Measure the healthy hand first, then change the photo to this hand: the tool compares the two and gives you one size.\n\n"
            "1. Click on the **thumb side** of the wrist, where it bends. No thumb? The side where it would be.\n"
            "2. Click on the other side of the wrist.\n"
            "3. Click where the palm ends.\n"
            "4. Click on the two widest sides of the palm that goes in. The tool then works out the smallest size it fits in.\n"
            "5. Move the size to see it. You can save the picture with the arrow on its corner.\n\n"
            "**Orange** is the outside of the printed palm, **blue** is the space inside. The part of the palm that goes in should stay inside the blue line, "
            "with a few mm on each side for the padding.\n\n"
            "On a photo of the healthy hand, the palm goes past the blue line. That's normal: there, the **outside** of the print should be about as wide as the hand."
        ),
        "fit_size": "Print size (%)",
        "fit_clicks": [
            "Click on the thumb side of the wrist.",
            "Now click on the other side of the wrist.",
            "Now click where the palm ends.",
        ],
        "fit_close": "The two sides of the wrist are too close together. Remove the last point and try again.",
        "fit_near": "That's too close to the wrist. Remove the last point and click where the palm ends.",
        "fit_now": "**At {percent}%**\n\n- Wrist: **{wrist:.0f} mm**, and the space for it is {inside:.0f} mm.\n- Palm, from the wrist to its end: **{palm:.0f} mm**, and the space for it is {deep:.0f} mm.",
        "fit_gap": "That leaves about **{gap:.0f} mm** on each side of the wrist for the padding.",
        "fit_wide": [
            "**Now click on one side of the palm, at its widest place.**",
            "**Now click on the other side of the palm, at its widest place.**",
        ],
        "fit_snap": "Move my clicks to the edge of the hand",
        "fit_snap_info": "Up to 4 mm. If a point jumps to a sleeve, a bracelet or a shadow, untick this, remove the point and click again.",
        "fit_out": "⚠️ Part of the palm is past the blue line, so it won't go in at this size.",
        "fit_smallest": "### Smallest size: {size}%\n\nThere, the wrist and the points you clicked have at least {padding} mm of room. That's only for the hand that needs the device. To compare it with the healthy hand, measure the healthy hand first, then this one.",
        "fit_final": "### Print at {size}%",
        "fit_both": "- To match the healthy hand: **{healthy}%** ({by})\n- Smallest size this hand goes into: **{size}%**, with at least {padding} mm of room at the wrist and the points you clicked",
        "fit_by_photo": "from the photo",
        "fit_matches": "This hand goes in at the size that matches the healthy one.",
        "fit_bigger": "The matching size is too tight for this hand, so the device will look a little bigger than the healthy hand.",
        "fit_far": "### ⚠️ The two sizes are far apart\n\nCheck the points first. If they're right, don't pick a size yet. Download the page below and send it to an e-NABLE volunteer.",
        "fit_far_why": "This is normal when the palm is almost as big as the healthy one: the print is as wide as the healthy hand on the **outside**, so there's less space inside.",
        "fit_why": {
            "thumb": "**What makes it bigger is the thumb side of the palm.** Without that point, {size}% would be enough. I can't tell from a photo if the base of the thumb has to go inside, so ask about it.",
            "other": "**What makes it bigger is the side of the palm away from the thumb.** Without that point, {size}% would be enough. Check that the point is in the right place.",
        },
        "fit_ask": "Download a page to send to a volunteer (PDF)",
        "fit_ask_title": "Which size fits this hand?",
        "fit_sheet": "Download the final size as a page (PDF)",
        "fit_sheet_healthy": "Healthy palm width",
        "fit_sheet_other": "The hand that needs the device (from the photo): wrist {wrist:.0f} mm wide, palm {palm:.0f} mm from the wrist to its end.",
        "fit_sheet_from": "On the photo it goes in from {size}%, with at least {padding} mm of room.",
        "fit_sheet_never": "On the photo it doesn't go in, even at {most}%.",
        "fit_none": "### Too big, even at {most}%\n\nCheck the points first. If they're right, this design may not suit this hand, so ask an e-NABLE volunteer.",
        "fit_no_padding": "⚠️ Only about {gap:.0f} mm is left on each side of the wrist, hardly any room for the padding. Try a bigger size.",
        "fit_tight": "⚠️ The wrist is wider than the space. Try a bigger size.",
        "fit_long": "The palm is longer than the space. That's normal for the healthy hand. For the hand that needs the device, try a bigger size.",
        "fit_note": (
            "The shape comes from the [Phoenix v3](https://www.thingiverse.com/thing:4056253) file (by e-NABLE, CC BY). The UnLimbited Phoenix is close to it, but I didn't measure its file. "
            "The hand is higher than the card, so it looks a few percent bigger than it is. The picture can't show how thick the hand is, so also check that with a ruler. Zoom in to click, then check that every red circle is on the edge of the hand: a miss of a few mm can change the size by 5 to 10%."
        ),
        "first_point": "Click on the first point.",
        "second_point": "Now click on the second point.",
        "next_point": "Click on another point to measure something else.",
        "enough_points": "That's the most it can show. Remove some points to measure more.",
        "photo_gone": "The photo was deleted to protect your privacy. Measure it again to continue.",
        "undo": "Remove the last point",
        "only_flat": "You can still measure on the photo below, or download the photo at its real size, seen straight from above. "
        "This is useful for the hand that needs the prosthetic. First check that the blurred card or paper is a clean rectangle.",
        "flat_help": "The real-size photo is for checking the fit: 10 pixels = 1 mm. Put it in Blender or Fusion with the width written "
        "at the bottom, and lay the design over it. To print it, choose 100% (actual size) and check the ruler. "
        "The hand is a little higher than the card, so it can look a few percent bigger here. The numbers above are already corrected for that.",
        "tips": (
            "**How to take the photo**\n"
            "1. Use the **healthy** hand, so both hands end up the same size.\n"
            "2. Lay it flat on a plain table, palm down, fingers straight and a little apart.\n"
            "3. Put the card next to the hand, not under it, and keep other cards and papers out of the photo.\n"
            "4. Shoot from straight above, about 50 cm away and without zoom, in good light, with the whole hand and card showing.\n\n"
            "A plain card works better than one with a sticker or a photo on it."
        ),
        "no_photo": "Upload a photo first.",
        "photo_failed": "The photo didn't go through. Make sure that the file is a photo, "
        "then check the internet and try again.",
        "cant_open": "This photo can't be opened. The file may be damaged. "
        "Try another photo, or save this one as JPG first.",
        "errors": {
            "reference not found": "Couldn't find the card/paper. Make sure all 4 corners are visible and it isn't touching the photo's edge.",
            "no hand found": "Couldn't find a hand. Try a flat, open hand with all 5 fingers visible.",
        },
        "mm": "mm",
        "hand": "Hand",
        "Left": "Left",
        "Right": "Right",
        "length": "Hand length",
        "knuckles": "Width between the knuckle joints",
        "palm": "Palm width",
        "scale": "Print the hand at {percent:.0f}%",
        "need_width": "To get a print size, enter the hand width your design is made for.",
        "print_it": {
            "phoenix": f"1. Open the [design page]({SIZING_PAGE}) and sign in first (a free account is needed to download).\n"
            "2. Choose left or right: the side of the hand that **needs** the prosthetic, not the one in the photo.\n"
            "3. Set **Printing Scale** to **{percent}**, then download the files.",
            "phoenix-v3": f"1. Open the [design page]({PHOENIX_V3.url}) and download the files (sign in if it asks, it's free).\n"
            "2. Choose left or right: the side of the hand that **needs** the prosthetic, not the one in the photo.\n"
            "3. In the printing program (the slicer), set the scale of **every part** to **{percent}%** in all directions, "
            "so the parts still fit together.",
        },
        "out_of_range": (
            f"The [design page]({SIZING_PAGE}) only makes sizes from {SIZING_RANGE[0]}% to {SIZING_RANGE[1]}%, "
            "so this hand needs Phoenix v3 instead, resized by someone experienced."
        ),
        "arm_title": "Hand length for the arm: {hand} mm",
        "arm_limit": "⚠️ The hand measured {length:.0f} mm, but the page only makes hands from {low} to {high} mm. "
        "So the printed hand won't be the same size as the other one. Ask someone experienced if it's still a good choice.",
        "arm_steps": (
            "This arm needs **3 measurements**. The photo gives the first one:\n"
            "1. **Wrist Joint to Fingertip: {hand} mm**\n"
            "2. **Wrist Joint to Elbow Crease:** the **healthy** arm, from the wrist to the fold inside the elbow. {forearm}\n"
            "3. **Bicep Circumference:** the arm that **needs** the device. Put a tape measure around the middle of the upper arm.\n\n"
            f"Open the [design page]({ARM_PAGE}), sign in (it's free), choose left or right (the side that needs the device), "
            "enter the 3 numbers and download the files."
        ),
        "arm_forearm": {
            "card": "Use a tape measure. A card is too small to measure this far from it, but a photo with A4 paper works.",
            "a4": "Use a tape measure, or click on both points in the photo below if the elbow fold is in it.",
        },
        "arm_before": (
            "**Before you print**\n"
            "- This design only works if the elbow can bend, because that's what closes the hand.\n"
            "- Ask someone who has made these arms if it suits this person, and to check the 3 numbers."
        ),
        "before": (
            "**Before you print**\n"
            "- Ask someone who has made these hands to check the size.\n"
            "- Measure the widest part of the palm that will go **inside** the prosthetic. The space there will be about "
            "**{inside:.0f} mm** at its narrowest, and the padding needs some of it. If the palm doesn't fit, print a bigger size.\n"
            "- This design only works if the wrist can bend (e-NABLE says at least 30 degrees each way) and most of the palm is there to push with."
        ),
        "why": (
            "The palm width needs {width:.0f}% and the hand length needs {length:.0f}%. "
            "We go by the width and round up, because a hand that is too narrow can't be worn."
        ),
        "credit": {
            "phoenix": f"The design is by {PHOENIX.credit}. It's free to use, but not for selling.",
            "phoenix-v3": f"The design is by {PHOENIX_V3.credit}. It's free to use if you credit them.",
            "unlimbited-arm": f"The design is by {UNLIMBITED_ARM.credit}. It's free to use, but not for selling.",
        },
        "far_apart": "⚠️ The hand's width and length point to different sizes, so have this one checked carefully.",
        "mark_box": "No green frame on the card, or not in the right place? Mark the card yourself",
        "mark_help": "Click on the 4 corners of the card or paper, in any order. Close is enough, the tool then looks for the exact edges. "
        "If the corners are rounded, click where the straight sides would meet.",
        "mark_next": "Corner {n} of 4",
        "mark_ready": "Now press the button below.",
        "mark_bad": "These 4 points don't make a card. Remove the last one and try again.",
        "mark_go": "Measure with these corners",
        "mark_flat": "If there is a card or paper in the photo, mark its corners below and you can still measure on the photo.",
        "marked": "You marked the card yourself, so check that the green frame lies exactly on its edges.",
        "compare_box": "Do you have a ruler? Get a better size",
        "compare_help": "Lay the hand flat with the back up, and measure in a straight line, like in the picture:\n\n"
        "**1. Hand length:** from the crease between the palm and the wrist to the end of the middle finger. The crease is on the palm side, so mark its place on the side of the wrist first.\n\n"
        "**2. Palm width:** the widest part across the knuckles, without the thumb.\n\n"
        "Measure before looking at the tool's numbers if you can.\n\nNo ruler? There is a page to print further down that measures the palm.",
        "compare_length": "1. Hand length (mm)",
        "compare_palm": "2. Palm width (mm)",
        "compare_age": "Whose hand is it? (optional)",
        "child": "A child",
        "adult": "An adult",
        "compare_go": "Compare",
        "compare_check": "Check the numbers. Hand length is usually 80 to 250 mm, and palm width 35 to 130 mm.",
        "by_tool": "Tool",
        "by_ruler": "Ruler",
        "difference": "Difference",
        "compare_line": "Copy this",
        "palm_box": "No ruler? Print a page that measures the palm",
        "palm_help": (
            "The palm width decides the print size, and a photo can be a few steps off. This page gives you the width on paper, "
            "with nothing but a book and a bank card. It works without a photo too.\n\n"
            "1. Print it on A4 at **100% (actual size)**, not \"fit to page\".\n"
            "2. Lay a bank card on the rectangle. If it doesn't match, the printer changed the size, so don't use that page.\n"
            "3. Put the hand between the book and the card like in the picture, and read the number.\n"
            "4. Measured a photo here too? Write the mm in \"Do you have a ruler?\" under the result, and the tool tells you if the two are far apart."
        ),
        "palm_download": "Download the measuring page (PDF)",
        "palm_page": {
            "title": "Measure the palm without a ruler",
            "check": "Print at 100% (actual size). Then lay a bank card on the rectangle: it should cover it exactly. If not, don't use this page, print it again.",
            "card": "Bank card here",
            "steps": [
                "Stand a thick book with its edge on the red line. Use the scale for that hand.",
                "Lay the hand flat with the back up and the fingers together, thumb out. Push the little finger side against the book.",
                "Stand the card on the paper on the thumb side, and slide it in until it touches the widest part of the knuckles. Don't press.",
                "Draw a line along the card, on the side that touches the hand. Take the hand away and read the numbers at the line.",
                "Do it again. If the two are more than 2 mm apart, measure a third time and use the middle one.",
            ],
            "left": "LEFT hand - palm width in mm, print size below",
            "right": "RIGHT hand - palm width in mm, print size below",
            "notes": ["The print sizes are only for the Phoenix hands. For any other design use the mm.",
                      f"The UnLimbited Phoenix page only makes {SIZING_RANGE[0]}% to {SIZING_RANGE[1]}%. Outside that, use Phoenix v3 with someone experienced.",
                      "If the line is between two sizes, use the bigger one."],
        },
        "wrist_box": "Can the wrist move the hand? Check it with 2 photos",
        "wrist_help": (
            "The wrist is the motor of the Phoenix hands: bending it closes the fingers. "
            "[e-NABLE says](https://enablingthefuture.org/which-design/) it should bend at least 30 degrees each way. "
            "Check this before printing, on the arm that **needs** the hand.\n\n"
            "1. Rest the forearm on a table, with the wrist just past the edge.\n"
            "2. Hold the phone at the height of the wrist, looking straight at it **from the side**.\n"
            "3. Take one photo with the wrist bent towards the palm, and one bent towards the back of the hand. As far as it goes by itself: "
            "don't push it, and stop if it hurts.\n"
            "4. Click on the 3 points, like in the picture: the middle of the forearm, the middle of the wrist, and the end of the palm (where the fingers start). "
            "No card is needed."
        ),
        "wrist_ways": {"down": "Bent towards the palm", "up": "Bent towards the back of the hand"},
        "wrist_photo": "Photo from the side",
        "wrist_points": [
            "**1.** Click on the middle of the forearm, far from the wrist.",
            "**2.** Now the middle of the wrist, where it bends.",
            "**3.** Now the end of the palm, where the fingers start.",
        ],
        "wrist_angle": "### {angle:.0f}°",
        "wrist_bad": "These points can't be right: two of them are too close, or the bend is more than a wrist can do. Remove the last point and try again.",
        "wrist_again": "Use another photo",
        "wrist_other": "Now do the other photo to get the answer.",
        "wrist_result": {
            "yes": "### ✅ The wrist seems to bend enough\nBoth angles are well over the 30 degrees that e-NABLE asks for.",
            "unsure": (
                "### ⚠️ Too close to tell\nA photo can be about 10 degrees off, and one of the angles is too close to 30 degrees. "
                "Ask a physiotherapist to measure it with a goniometer before printing."
            ),
            "no": (
                "### ⚠️ The wrist probably doesn't bend enough\nOne of the angles is well under 30 degrees, so a hand moved by the wrist may not close or open well. "
                "Ask a physiotherapist to measure it. If the elbow bends well, look at the **UnLimbited Arm**, which is moved by the elbow."
            ),
        },
        "wrist_strength": "The angle isn't everything. The wrist also has to be strong enough to pull the strings, without pain, and there has to be enough palm to push with. A photo can't show that.",
        "after_box": "Already have the printed hand? Check how it fits",
        "after_help": (
            "A hand that hurts, slips or breaks can end up in a drawer. Tick what you notice, and you get what to do and a message for the person who made it."
        ),
        "after_ask": "What do you notice? You can tick more than one",
        "after_go": "Check",
        "after_problems": {
            "skin": ("The skin stays red for more than 15 minutes after taking it off, or there is a sore",
                     "**Skin:** don't wear it again until someone has checked the fit. If the redness doesn't go away or the skin is broken, see a doctor. "
                     "Then show the maker exactly where it presses (a photo helps)."),
            "pain": ("It hurts, or the wrist or elbow hurts after using it",
                     "**Pain:** stop using it and rest. It can be overuse or a bad fit, so ask a doctor or physiotherapist before starting again."),
            "broken": ("A part is broken, loose or popped out",
                       "**Broken or loose part:** don't wear it until it's fixed, and keep small parts away from children, they can choke on them. Ask the maker for a new part."),
            "tight": ("It's too tight now",
                      "**Too tight:** don't force the hand in. Children grow, so measure again at the top of this page and send the new size to the maker."),
            "loose": ("It slips or moves around",
                      "**Slips:** ask the maker to look at the straps and the padding first. If that doesn't help, the size may be too big, so measure again."),
            "closing": ("The fingers don't close all the way, or the wrist has to bend too far",
                        "**Fingers don't close:** the strings may need adjusting. e-NABLE says wrong string tension is the most common mistake in building a Phoenix hand: "
                        "the palm should be tilted about 30 to 45 degrees from the forearm part. If the strings are fine, check the wrist with 2 photos (the box above this one)."),
            "opening": ("The fingers don't open again",
                        "**Fingers don't open:** the elastic may be worn out or too weak, or a joint is rubbing. Ask the maker to check them."),
            "unused": ("It works, but it isn't used much",
                       "**Not used much:** ask the person why, without pushing. It only holds light things, and it takes practice, so an occupational therapist or physiotherapist can help. "
                       "Some people do fine without it, and that's OK too."),
        },
        "after_stop": "### ⛔ Take it off for now",
        "after_fix": "### 🔧 This can probably be fixed",
        "after_fine": "### ✅ Nothing ticked\nGood. Check again after a week, a month, and then every 3 months. The page below has a box for each time.",
        "after_message": "Message for the person who made the hand",
        "after_hello": "Hello, this is about the 3D-printed hand you made. I noticed:",
        "after_bye": "What should we do? I can answer questions or send more details.",
        "after_page": "Download the follow-up page (PDF)",
        "after_note": "The page is for the family: what to check and when, and how to look after the hand. Most of the advice comes from [e-NABLE's safety guidelines](https://enablingthefuture.org/safety-guidelines). It doesn't replace a doctor.",
        "follow_up": {
            "title": "After the hand arrives",
            "how": "Check the hand on these days and tick what is fine.",
            "when": ["Day 1", "1 week", "1 month", "3 mo.", "6 mo."],
            "checks": [
                "Red marks fade within 15 minutes",
                "No pain in the hand, wrist or elbow",
                "Nothing is broken, loose or missing",
                "It isn't too tight",
                "It doesn't slip",
                "The fingers close all the way",
                "The fingers open again",
                "The person still wants to use it",
            ],
            "wrong": "If a box stays empty, tell the maker. For pain, sores or a broken part, take the hand off first.",
            "care_title": "Looking after it",
            "care": [
                "Start with 5 to 10 minutes at a time, then a little more every day.",
                "An adult should be there when a child uses it. It isn't for children under 3.",
                "Only for light things. No hot drinks or dishes, tools, driving, or leaning body weight on it.",
                "Keep it away from heat. A hot car can bend it.",
                "Clean it with warm water and mild soap. Let the skin breathe, and wear a thin sock if it's sensitive.",
                "Measure a growing child's palm again every 6 to 12 months.",
            ],
            "fill": ["Made by: ______________________   Phone or email: ______________________", "Print size: ________ %   Date: ______________   Next measuring: ______________"],
        },
        "train_box": "Practise with the new hand or arm at home",
        "train_help": "A new hand takes practice. This is a simple plan for about 8 weeks. Check the fit first (the box above), and show the plan to a physiotherapist or occupational therapist if you can.\n\n"
        "- **How often:** 2 or 3 times a week, up to 30 minutes, with breaks.\n"
        "- **When to move on:** when the step feels easy. There is no rush.\n"
        "- **A child** needs an adult there the whole time. Make it a game.\n"
        "- **An arm from a prosthetist:** follow their plan first.",
        "train_steps": {
            "Step 1: open and close, with nothing in the hand": [
                "Put it on and take it off until it's easy.",
                "Find the movement. A wrist hand closes when the wrist bends to the palm. An elbow arm closes when the elbow bends. An arm with a shoulder cable moves when you bring the arm forward or spread the shoulder blades.",
                "If the elbow has a lock, learn to lock and unlock it first. Lock it before you use the hand.",
                "Do it slowly in front of you at table height, then a little lower, higher, closer and farther. Above the head and behind the back are the hardest.",
            ],
            "Step 2: pick up and let go": [
                "Before you reach, turn the hand so the fingers face the thing.",
                "Start with a sponge. Then try an empty paper cup without crushing it.",
                "Move small blocks from one side to the other. Once a week, count how many you move in one minute.",
                "Pass a light thing from one hand to the other.",
            ],
            "Step 3: two hands together": [
                "The other hand does the fine work. The new one holds and helps.",
                "Hold a paper while the other hand draws, then fold it.",
                "Hold a paper while the other hand cuts it with scissors.",
                "Carry a light tray with two empty plastic cups.",
                "Pick up a soft ball from the floor and throw it.",
            ],
            "Step 4: your own things": [
                "Choose 3 things you really want to do, and practise those.",
                "Try each one in different ways, and keep the easiest. If it's easier without the device, that's fine.",
                "Look in a mirror. If the shoulder goes up or the body leans, turn the hand first and come closer.",
            ],
        },
        "train_stop": "**Stop and take it off** if there is pain, numbness, a sore, or a broken part, or if the skin stays red for more than 15 minutes. Then use the box above this one.",
        "train_note": "Two small studies used a home plan with 3D-printed hands. [In one](https://www.nature.com/articles/s41598-022-11470-8), 5 people aged 5 to 19 practised twice a week for 8 weeks. They needed less help and got faster at some tasks, but there was no group to compare with. "
        "[In the other](https://pubmed.ncbi.nlm.nih.gov/36402711/), one 6-year-old practised 3 times a week for 30 minutes, for 4 weeks. The rest comes from [a US guideline](https://www.healthquality.va.gov/HEALTHQUALITY/guidelines/Rehab/ULA/VADODULACPG_ProviderSummary_Final_508.pdf) and [a prosthetics textbook](https://www.oandplibrary.org/alp/chap11-01.asp) for other kinds of arms. "
        "I put the steps in this order myself, and I found no study of home practice with a printed arm above the elbow.",
        "train_page": "Download the practice page (PDF)",
        "train_sheet": {
            "title": "Practice plan",
            "how": "2 or 3 times a week, up to 30 minutes, with breaks. A child needs an adult there. Go to the next step when this one feels easy.",
            "log_title": "How is it going?",
            "when": ["Week 1", "Week 2", "Week 4", "Week 6", "Week 8"],
            "log": ["Practised 2 or 3 times", "Blocks moved in one minute", "Longest time worn (minutes)", "Red marks fade within 15 minutes", "No pain"],
            "fill": ["3 things I want to do: ____________________________________________________"],
        },
        "check_wrist": "**Not sure about the wrist?** Check it with 2 photos in \"Can the wrist move the hand?\", further down this page.",
        "sheet_wrist": "Wrist bend (needs 30° or more): to the palm ____°  to the back ____°",
        "compare_send": "This helps me a lot, even when the difference is big. The tool doesn't save or send these numbers, so if you want to share it, copy the line below "
        "into a reply to [my e-NABLE post](https://hub.e-nable.org/content/perma?id=93161) or [a GitHub issue](https://github.com/Rody144/prosthetic-hand-sizing/issues). It only has numbers. Please don't post a photo of the hand.",
        "palm_up": "⚠️ **The palm is facing up.** Turn the hand over so its back faces the camera, and take the photo again. "
        "The tool was tested on the back of the hand. With the palm up, the hand looks narrower and the size can come out wrong.",
        "too_close": "⚠️ **The phone was close to the hand.** The hand is higher than the card, so it looks bigger from close. The tool corrects for that, but the size is less exact from this distance. "
        "Take the photo again from about 50 cm, without zoom. If you cropped this photo, use the whole one instead, or the size can come out too small.",
        "another": "Add another photo of the same hand",
        "add_now": "Now put the new photo in place of the old one",
        "middle": "This is the middle of **{n} photos** of this hand:",
        "one_photo": "Photo {i}: length {length} · palm {palm}",
        "kept": "This photo wasn't added. The {n} before it are still counted, so try again with a new photo.",
        "other_side": "This looks like the other hand ({now}), but the photos before it show the {before} one.",
        "disagree": "⚠️ The photos don't agree: they are more than {percent}% apart. Check that they're all of the same hand, "
        "lying flat and seen from straight above, then add another one.",
        "new_hand": "To measure a different hand, just change the photo and measure again.",
        "sheet": "Download the result as a page (PDF)",
        "sheet_name": "Prosthetic hand sizing · {date}",
        "sheet_design": "Design: {name}",
        "sheet_side": "Side that needs the device:  ☐ left  ☐ right",
        "sheet_forearm": "Wrist joint to elbow crease (healthy arm): ________ mm",
        "sheet_upper_arm": "Around the upper arm (the one that needs it): ________ mm",
        "sheet_photos": "Middle of {n} photos",
        "dont_use": "Don't use this result",
        "retake": "Retake the photo:",
        "problems": {
            CUT_OFF: "part of the hand is outside the photo",
            HIDDEN_TIP: "the end of the middle finger may be covered or bent, so keep it straight with nothing on it",
            ODD_SHAPE: "the hand's proportions look wrong",
            UNSTABLE: "the hand points aren't stable, the tool may be looking at the wrong thing",
            UNSURE_CARD: "the card or paper isn't clear, so put it on a plain table with nothing similar beside it",
        },
        "likely": "Real size, probably",
        "between": "{low:.0f} to {high:.0f} mm",
        "use_ruler": "**Measure the palm with a ruler before you print.** From a photo, the right size could be anywhere from "
        "**{low:.0f}% to {high:.0f}%**. Write the ruler number under the photo, in \"Do you have a ruler?\", and you get the size from it.",
        "use_ruler_arm": "**Measure the hand with a ruler before you print.** From a photo, the right length could be anywhere from "
        "**{low:.0f} to {high:.0f} mm**.",
        "ruler_size": "With your ruler:",
        "ruler_inside": "The space inside is about {inside:.0f} mm at its narrowest, padding included.",
        "ruler_palm": "Add the palm width too, it's the one that decides the print size.",
        "ruler_sheet": "Use this size, it's better than the one from the photo. The PDF page below has it too now.",
        "ruler_far": "⚠️ The ruler and the photo are far apart. Measure again with the ruler, straight across the knuckles and without the thumb, before you print.",
        "sheet_on_photo": "The numbers written on the picture come from the photo, not from the ruler.",
        "sheet_by_ruler": "measured with a ruler",
        "sheet_with_ruler": "Download the page with the ruler size (PDF)",
        "sheet_ruler": "The size comes from a photo. Measure the hand with a ruler before printing.",
        "note": "This is an experimental tool, not a medical device. It hasn't been properly tested on children.",
        "more": "More details",
        "tested": (
            "Compared with a ruler on 39 adults: on average about 4% away in length and 5% in width. "
            "Only one child's hand was compared with a ruler: the length came out about 3% too long and the width 6% too narrow. "
            "Finding the card was tested on 296 photos of real cards: it was right in 253, so check that the green outline sits on the card."
        ),
    },
    "ar": {
        "intro": (
            "# قياس اليد للأطراف الصناعية\n"
            "صوّر اليد **صورة واحدة**، وبجانبها بطاقة بنكية أو ورقة A4. "
            "الأداة تقيس اليد، وتخبرك بالمقاس المناسب لطباعة اليد الصناعية.\n\n"
            "نستخدم الصورة للقياس فقط، وتُحذف خلال ساعة. "
            "وأي كتابة على البطاقة تظهر مموّهة في النتيجة. "
            f"[الكود على GitHub]({REPO})"
        ),
        "photo": "صورة اليد وبجانبها البطاقة",
        "upload": "اسحب الصورة إلى هنا\n- أو -\nاضغط لاختيار صورة",
        "which_box": "أي تصميم يناسبك؟ ابدأ من هنا إذا لم تكن متأكدًا",
        "which_help": "أجب عن الذراع التي **تحتاج** الجهاز. الإجابة حسب [شروط <bdi>e-NABLE</bdi>](https://enablingthefuture.org/which-design/) لكل تصميم.",
        "which_ask": {
            "age": ("1. كم عمر الشخص؟", {"young": "أقل من 3 سنوات", "ok": "3 سنوات أو أكثر"}),
            "arm": ("2. ما الموجود الآن؟", {
                "palm": "معظم الكف موجود، والأصابع غير موجودة أو قصيرة جدًا",
                "fingers": "الكف كامل، والناقص إصبع أو إصبعان فقط",
                "forearm": "الكف غير موجود أو جزء صغير منه، والكوع وجزء من الساعد موجودان",
                "above": "الذراع تنتهي عند الكوع أو فوقه",
            }),
            "wrist": ("3. هل ينثني الرسغ حوالي 30 درجة في الاتجاهين، بسهولة ومن غير ألم؟", {"yes": "نعم", "no": "لا، أو لا يوجد رسغ", "unsure": "لست متأكدًا"}),
            "elbow": ("4. هل ينثني الكوع بسهولة؟", {"yes": "نعم", "no": "لا"}),
        },
        "which_go": "اعرض التصميم",
        "which_missing": "أجب عن هذا السؤال أيضًا: **{question}**",
        "which_result": {
            "young": "### ليس الآن\nلا تنصح <bdi>e-NABLE</bdi> بهذه الأجهزة لأقل من 3 سنوات: القطع الصغيرة قد تسبب الاختناق، والأطفال في هذا العمر يقعون أكثر. اسأل طبيبًا أو أخصائي أطراف صناعية عما يفيد حتى ذلك الوقت.",
            "above": "### لا يناسبك أي تصميم هنا\nكلها يحركها الرسغ أو الكوع، فلن تعمل هنا حتى لو كان مقاسها صحيحًا. اسأل أخصائي أطراف صناعية عن الأذرع التي يحركها الكتف أو محرك.\n\nفتحت لك **\"ذراع تنتهي فوق الكوع\"** بالأسفل: تساعدك في القياس، وتجهز ورقة تأخذها معك.",
            "fingers": "### اسأل قبل أن تطبع يدًا كاملة\nالتصميمات هنا بدل كل الأصابع، فقد تعطل الأصابع السليمة. اسأل أخصائي علاج اليد أو الأطراف الصناعية عن جهاز لإصبع واحد.",
            "none": "### لا يناسبك أي تصميم هنا\nكلها تحتاج إلى رسغ أو كوع ينثني بسهولة، لأن هذا ما يغلق الأصابع. اسأل طبيبًا أو أخصائي علاج طبيعي أو أطراف صناعية عن الحلول الممكنة.",
            "phoenix": "### يد Phoenix\nثني الرسغ يغلق الأصابع، والكف يدفع الجهاز. اخترت لك <bdi>**{design}**</bdi> بالأسفل.\n\n"
            "- تصميم **<bdi>UnLimbited Phoenix</bdi>** أسهل: موقع يجهز الملفات بمقاسك، من 100% إلى 160%.\n"
            "- تصميم **<bdi>Phoenix v3</bdi>** للمقاسات الأخرى، وتغيّر الحجم بنفسك.",
            "check": "### يد Phoenix على الأغلب، لكن افحص الرسغ أولًا\nثني الرسغ هو ما يغلق الأصابع. استخدم \"هل يستطيع الرسغ تحريك اليد؟\" بالأسفل في هذه الصفحة. "
            "وإذا كان الرسغ لا ينثني بما يكفي والكوع ينثني، فالمناسب هو <bdi>UnLimbited Arm</bdi>.",
            "arm": "### ذراع UnLimbited Arm\nثني الكوع يغلق الأصابع، فتعمل من غير رسغ. اخترتها لك بالأسفل. "
            "وهي تثبت على الساعد، فإذا كان الساعد قصيرًا فاسأل أولًا شخصًا يصنع هذه الأذرع.",
        },
        "which_note": "هذا فحص مبدئي وليس قرارًا طبيًا. والطفل الذي لا يمشي بثبات بعد قد لا يكون مستعدًا لها. "
        "اسأل طبيبًا أو أخصائي علاج طبيعي أو أطراف صناعية قبل الطباعة.",
        "arm_box": "ذراع تنتهي فوق الكوع: قِسها لأخصائي الأطراف الصناعية",
        "arm_help": "تحتاج إلى شريط قياس مرن وشخص يساعدك. هذه الصفحة لا تختار جهازًا ولا تصممه، بل تعطي الأخصائي أرقامًا جيدة يبدأ منها.\n\n"
        "- قِس على الجلد وليس فوق الملابس، ولا تشد الشريط.\n"
        "- نقطة الكتف هي العظمة البارزة في **أعلى الكتف من الخارج**. استخدم النقطة نفسها في الناحيتين.\n"
        "- قِس كل شيء مرتين. إذا كان الفرق أكثر من 1 سم فقِس مرة أخرى.\n"
        "- لا تقِس فوق جرح، أو إذا كان القياس يؤلم.",
        "arm_side": ("أي ذراع تحتاج الجهاز؟", {"right": "اليمنى", "left": "اليسرى"}),
        "arm_fields": {
            "limb": ("1. الذراع الأقصر: من نقطة الكتف إلى نهاية الذراع (سم)", "اترك الذراع تنزل بجانب الجسم"),
            "upper": ("2. الذراع الأخرى: من نقطة الكتف إلى أسفل الكوع (سم)", "اثنِ الكوع مثل حرف L"),
            "fore": ("3. الذراع الأخرى: من العظمة في جانب الكوع الخارجي إلى طرف الإبهام (سم)", "والكوع ما زال مثنيًا. يمكنك تركه فارغًا"),
            "armpit": ("4. الذراع الأقصر: محيطها قرب الإبط (سم)", "يمكنك تركه فارغًا"),
            "middle": ("5. الذراع الأقصر: محيطها في منتصفها (سم)", "يمكنك تركه فارغًا"),
        },
        "arm_height": ("لا توجد ذراع أخرى تقيسها؟ اكتب طول الشخص (سم)", "للكبار فقط. واترك رقم 2 فارغًا"),
        "arm_go": "راجع الأرقام",
        "arm_wrong": "هذا الرقم لا يبدو صحيحًا: **{field}**. اكتبه بالسنتيمتر، مثل 31.5",
        "arm_need": "أحتاج إلى رقم 1، ومعه رقم 2 أو طول الشخص البالغ.",
        "arm_longer": "### قِس مرة أخرى\nالذراع الأقصر ظهرت أطول من العضد في الناحية الأخرى ({limb} سم و{upper} سم). تأكد أن القياسين يبدآن من نقطة الكتف نفسها، وأن الرقمين غير معكوسين.",
        "arm_odd": "**راجع رقم 2 ورقم 3:** لا يجتمعان عادة في ذراع واحدة.",
        "arm_share": "طول الذراع الموجودة **{limb} سم**، أي حوالي **{share}%** من العضد في الناحية الأخرى ({upper} سم).",
        "arm_share_guess": "طول الذراع الموجودة **{limb} سم**، أي حوالي **{share}%** من عضد كامل. قدّرت العضد الكامل من طول الشخص: {upper} سم، وقد يختلف 2 سم.",
        "arm_room": {
            "yes": "**المكان المتاح للكوع:** حوالي {room} سم. متوسط طول الكوع الصناعي حوالي 14 سم، فيبدو أن له مكانًا.",
            "close": "**المكان المتاح للكوع:** حوالي {room} سم. متوسط طول الكوع الصناعي حوالي 14 سم، فالفرق أصغر من أن نحكم. اطلب من الأخصائي أن يقيسه.",
            "no": "**المكان المتاح للكوع:** حوالي {room} سم. متوسط طول الكوع الصناعي حوالي 14 سم، فمع هذا النوع سيكون الكوع أوطى من الكوع الآخر. اسأل عن الأنواع الأقصر.",
        },
        "arm_short": "**الذراع قصيرة:** أقل من 30% من العضد. قد يكون تثبيت الجهاز أصعب، فاسأل كيف سيثبت في مكانه.",
        "arm_fore": "**ساعد الجهاز ويده:** {fore} سم من الكوع إلى طرف الإبهام، ليطابق الناحية الأخرى.",
        "arm_note": "الجزء الذي تدخل فيه الذراع (التجويف) لا يمكن صنعه من هذه الأرقام. لا بد أن يقيسه الأخصائي ويجربه، لأن التجويف السيئ قد يجرح الجلد.",
        "arm_sheet": "نزّل الورقة لأخصائي الأطراف (PDF)",
        "arm_page": {
            "title": "ذراع تنتهي فوق الكوع",
            "how": "قياسات من البيت بشريط قياس. من فضلك قِس مرة أخرى قبل صنع أي شيء.\nنقطة الكتف: acromion\nعظمة الكوع الخارجية: lateral epicondyle\nأسفل الكوع: olecranon، والكوع مثني 90 درجة",
            "side": "الذراع التي تحتاج الجهاز: {side}",
            "numbers": "القياسات",
            "means": "ماذا تعني",
            "fill_title": "تُكتب مع الأخصائي",
            "fill": ["شكل نهاية الذراع والندبات والجلد: ______________________________", "ألم أو أماكن لا تتحمل الضغط: ______________________________",
                     "حركة الكتف: ______________________________", "ماذا يريد الشخص أن يفعل بالجهاز: ______________________________",
                     "الاسم والتاريخ: ______________________________"],
            "guess": "العضد مقدّر من طول {height} سم",
        },
        "arm_ask_box": "ماذا تسأل الأخصائي، ومتى تخلع الجهاز",
        # the same lines go on the second page of the PDF
        "arm_ask": {
            "title": "ماذا تسأل أخصائي الأطراف الصناعية",
            "questions": [
                "كم شخصًا تنتهي ذراعه فوق الكوع ركّبت له جهازًا في السنة الأخيرة؟ وهل يمكنني التحدث مع أحدهم؟",
                "ما الأنواع التي قد تناسبني، وما مميزات كل نوع وعيوبه؟ وماذا لو لم أختر أي جهاز؟",
                "كيف يثبت الجهاز؟ وماذا أفعل إذا انزلق أو دار؟",
                "كم وزنه؟ وهل يمكنني تجربة هذا الوزن أولًا؟",
                "من سيدربني على استخدامه، وكم عدد الجلسات؟",
                "كم جلسة قياس وتعديل يشملها السعر؟",
                "من يصلحه، وكم يستغرق ذلك، وماذا أستخدم حتى ينتهي؟",
                "ما التمارين المناسبة لي الآن، وكيف أحمي ذراعي الأخرى ورقبتي وكتفيّ؟",
            ],
            "stop_title": "اخلع الجهاز، ولا تلبسه حتى يُفحص",
            "stop": [
                "الجلد مفتوح أو فيه جرح: اذهب إلى طبيب وإلى الأخصائي. وإذا بدا ملتهبًا فاذهب إلى الطبيب فورًا.",
                "علامات حمراء تبقى أكثر من 15 دقيقة بعد خلعه، أو طفح أو تشقق أو جلد متصلب: اسأل الأخصائي أو طبيبًا.",
                "الجهاز يؤلمك: حدد المكان بالضبط. ولا تضع بطانة فوق المكان المؤلم بنفسك، فقد تزيد الضغط.",
            ],
            "care_title": "كل يوم",
            "care": [
                "انظر إلى الجلد من كل ناحية صباحًا ومساءً. المرآة تساعدك في رؤية الخلف.",
                "اغسل الجلد وجففه جيدًا، ونظف الجزء الذي يلمسه.",
                "إذا كان إحساسك بهذه الذراع أقل، فافحصها أكثر، وأبعدها عن الماء الساخن والشمس القوية.",
            ],
        },
        "arm_ask_note": "بعد البتر، يقترح الدليل الوطني في النرويج مقابلة فريق متخصص خلال شهر، وتركيب الجهاز خلال 6 أشهر إذا كان الشخص يحتاجه. "
        "وينصح أيضًا بعدم استخدام الرباط الضاغط العادي للتورم، فاسأل الطبيب عما تستخدمه. ويختلف ذلك من شخص لآخر، وعند الأطفال حسب نموهم.\n\n"
        "من [الدليل النرويجي](https://files.magicapp.org/guideline/e910b12f-5921-4e26-ba8e-a7a18df60d0b/published_guideline_3491-2_1.pdf)، وصفحات <bdi>Amputee Coalition</bdi> عن [الأسئلة](https://amputee-coalition.org/resources/upper-limb-loss-questions/) و[الجلد](https://amputee-coalition.org/resources/skin-care-101/). وبعض الأسئلة من عندي. ولا يغني هذا عن الطبيب.",
        "arm_tips_box": "أعمال اليوم بيد واحدة",
        "arm_tips": {
            "المطبخ والأكل": [
                "ضع قطعة تمنع الانزلاق تحت الأطباق والأوعية. إذا كنت ستشتري شيئًا واحدًا فقط، فليكن هذه.",
                "لوح تقطيع فيه مسامير يثبّت الطعام وأنت تقطعه. والطعام المقطّع الجاهز حل جيد أيضًا.",
                "اطبخ في سلة سلك داخل القدر، فترفع الطعام وحده وليس قدرًا ثقيلًا فيه ماء ساخن. واملأ القدر بإبريق.",
                "الطبق العميق، أو الذي حافته عالية، يسهّل عليك أخذ الطعام.",
                "إذا كنت تلبس جهازًا فأبعده عن الموقد: البلاستيك قد يذوب، والمعدن يسخن جدًا.",
            ],
            "الملابس والأحذية": [
                "أدخل الذراع الأقصر أولًا، وأخرجها آخر شيء.",
                "الوسط المطاط، والملابس التي تُقفل من الأمام، وأداة تقفيل الأزرار توفر وقتًا كثيرًا.",
                "حذاء من غير رباط، أو بلاصق، أو برباط مطاط. ويمكنك أيضًا أن تتعلم ربط الحذاء بيد واحدة.",
            ],
            "الاستحمام والنظافة": [
                "استخدم الصابون والشامبو في عبوة بمضخة. وضع فرشاة الأسنان على سطح ثابت ثم ضع المعجون عليها.",
                "إسفنجة بيد طويلة تصل إلى الذراع الأخرى والظهر. وروب الحمام يجففك من غير منشفة.",
                "لعصر قطعة قماش، لفها حول الصنبور.",
                "ضع قطعة تمنع الانزلاق في الحمام، وكرسيًا إذا كان توازنك غير جيد.",
            ],
            "الهاتف والورق والسيارة": [
                "ابحث في إعدادات الهاتف عن وضع الاستخدام بيد واحدة.",
                "شيء ثقيل فوق الورقة يثبتها وأنت تكتب.",
                "لا تقد السيارة قبل أن تسأل عن التعديلات التي تحتاجها وعن القانون في بلدك.",
            ],
            "حماية الذراع الأخرى": [
                "ضع الأشياء التي تستخدمها كثيرًا في مستوى بين الوسط والعينين، واستخدم عربة صغيرة بدل الحمل.",
                "ابدأ بالأعمال المهمة، واجلس كلما أمكن، ولا تستعجل.",
                "تمارين بسيطة للقوة والإطالة تفيد الرقبة والكتفين والذراع الأخرى. اسأل أخصائي العلاج الطبيعي عن المناسب لك، وأخبره مبكرًا إذا بدأ أي ألم.",
            ],
        },
        "arm_tips_note": "أخصائي العلاج الوظيفي يمكنه أن يدربك على هذا، ويختار ما يناسب بيتك. جرّب في البيت أولًا، ولا تشترِ إلا ما تحتاجه.\n\n"
        "من كتيبات مستشفيات [<bdi>Guy's and St Thomas'</bdi>](https://guysandstthomas.nhs.uk/health-information/daily-tasks-using-one-hand) و[<bdi>NHS Lanarkshire</bdi>](https://www.nhslanarkshire.scot.nhs.uk/patient-information-leaflets/occupational-therapy/pil-onehnd-21-23275-l/) و[<bdi>Cambridge</bdi>](https://cuh.nhs.uk/patient-information/one-handed-living-tips)، ومن [الدليل النرويجي](https://files.magicapp.org/guideline/e910b12f-5921-4e26-ba8e-a7a18df60d0b/published_guideline_3491-2_1.pdf). كتيبات المستشفيات مكتوبة لمن أصيبت يده، فتركت منها ما لا يناسب هذه الحالة.",
        "arm_open_box": "هل توجد تصميمات مفتوحة للطباعة؟",
        "arm_open": "وجدت مجموعة قطع واحدة مصنوعة لهذه الحالة: [<bdi>NIOP</bdi>](https://hub.e-nable.org/s/e-nable-devices/wiki/156/niop-modules-no-insurance-optimized-prosthetics) من متطوعي <bdi>e-NABLE</bdi>. **لا تطبعها وتلبسها وحدك.** اعرضها على أخصائي الأطراف، أو اسأل في <bdi>e-NABLE</bdi> عن شخص صنعها من قبل.\n\n"
        "**القطع**\n"
        "- قطعة [<bdi>Shelbow 2.0</bdi>](https://3d.nih.gov/entries/3DPX-020308): الكوع. تدفع الذراع إلى الزاوية التي تريدها، فهو لا ينثني وحده.\n"
        "- قطعة [<bdi>Helix Cuff</bdi>](https://3d.nih.gov/entries/3DPX-020294): تلتف حول العضد. الملفات لذراع يسرى، فيجب عكسها للذراع اليمنى.\n"
        "- قطعة [<bdi>XO-Shoulder</bdi>](https://hub.e-nable.org/s/e-nable-devices/wiki/278/xo-shoulder): ألواح وأحزمة حول الكتف، بدل القطعة السابقة.\n"
        "- في النهاية تُركب يد مطبوعة أو خطاف.\n\n"
        "**ما أعرفه**\n"
        "- ملفات الكوع وقطعة العضد مجانية وبرخصة مفتوحة (<bdi>CC BY 4.0</bdi>).\n"
        "- النسخة الأولى مع اليد وقطعة العضد [كانت تزن حوالي 700 جرام](https://hub.e-nable.org/s/e-nable-devices/wiki/279/shelbow) بمقاس 100%.\n\n"
        "**ما لم أجده**\n"
        "- كم شخصًا لبسها، وكم من الوقت، وماذا كانت النتيجة.\n"
        "- كم تحمل، وطريقة واضحة لاختيار مقاسها، ونصائح للأطفال.\n"
        "- أخبار جديدة في صفحاتها على <bdi>e-NABLE</bdi> منذ 2021. أما الملفات على موقع <bdi>NIH</bdi> فنُشرت من جديد في أكتوبر 2026.\n\n"
        "**تصميمات أخرى**\n"
        "- ذراع [<bdi>Limbitless Arm</bdi>](https://enablingthefuture.org/upper-limb-prosthetics/the-limbitless-arm/): تعمل بمحرك. صفحتها تقول إنها تجريبية وإن الملفات تتغير.\n"
        "- تصميم [<bdi>PEC HAND</bdi>](https://github.com/pedrocandeias/pechand): نموذج على الكمبيوتر فقط حتى الآن، ويقول صانعه ألا يستخدمه أحد من غير اختبار.\n\n"
        "والمعروف عن الأذرع المطبوعة عمومًا قليل: وجدت [مراجعة من 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5808817/) 8 دراسات، وواحدة منها فقط عن ذراع فوق الكوع. بحثت في ديسمبر 2026، فقد يوجد ما هو أحدث.",
        "length_box": "هل طول الجهاز مناسب؟ افحصه قبل الطباعة الأخيرة",
        "length_help": "لجهاز فيه ساعد، فوق الكوع أو تحته. اطبع نسخة تجربة سريعة أو ركّب القطع معًا، ثم جرّبه على الشخص وقِس. تحتاج إلى الذراع الأخرى للمقارنة.\n\n"
        "- اثنِ الكوعين مثل حرف L.\n"
        "- قِس في خط مستقيم، ومرتين.\n"
        "- خطاف أو يد: قِس إلى طرف الخطاف، أو إلى طرف إبهام اليد.",
        "length_fields": {
            "fore": ("1. الذراع الأخرى: من العظمة في جانب الكوع الخارجي إلى طرف الإبهام (سم)", ""),
            "device_fore": ("2. الجهاز: القياس نفسه، من الكوع إلى الطرف (سم)", "ابدأ من عظمة الكوع، أو من محور الكوع إذا كان للجهاز كوع"),
            "part": ("3. قطعة الساعد المطبوعة وحدها (سم)", "يمكنك تركه فارغًا"),
            "upper": ("4. الذراع الأخرى: من نقطة الكتف إلى العظمة في جانب الكوع الخارجي (سم)", "فقط إذا كان للجهاز كوع"),
            "device_upper": ("5. الجهاز: من نقطة الكتف إلى محور كوع الجهاز (سم)", "فقط إذا كان للجهاز كوع"),
        },
        "length_go": "افحص الطول",
        "length_need": "أحتاج إلى رقم 1 ورقم 2.",
        "length_both": "لفحص الكوع أحتاج إلى رقم 4 ورقم 5 معًا.",
        "length_again": "### قِس مرة أخرى\nالفرق بين الجهاز والذراع الأخرى أكثر من 10 سم. تأكد أنك بدأت من المكان نفسه في الناحيتين، وأن الأرقام غير معكوسة.",
        "length_good": "### طول الساعد مناسب\nطول الجهاز **{device} سم**، والذراع الأخرى **{fore} سم**.",
        "length_change": {
            "shorter": "### قصّر الساعد من {least} إلى {most} سم\nطول الجهاز **{device} سم**، والذراع الأخرى **{fore} سم**.",
            "longer": "### طوّل الساعد من {least} إلى {most} سم\nطول الجهاز **{device} سم**، والذراع الأخرى **{fore} سم**.",
        },
        "length_part": "**قطعة الساعد الجديدة:** من {low} إلى {high} سم بدل {part} سم. غيّر طولها فقط. إذا كبّرت القطعة كلها أو صغّرتها فستتغير الفتحات والمفاصل أيضًا.",
        "length_part_odd": "**رقم 3 غير مناسب:** القطعة ستتغير كثيرًا. قِسها مرة أخرى.",
        "length_elbow": {
            "level": "**الكوع** في مستوى الكوع الآخر.",
            "lower": "**الكوع أوطى بـ {off} سم** من الكوع الآخر. تغيير الساعد لا يصلح هذا. اسأل الأخصائي هل يمكن تقصير الجزء العلوي، قبل أن تطبع الساعد من جديد.",
            "higher": "**الكوع أعلى بـ {off} سم** من الكوع الآخر. تغيير الساعد لا يصلح هذا. اطلب من الأخصائي أن ينزله، قبل أن تطبع الساعد من جديد.",
        },
        "length_note": "القاعدة من [دليل للصليب الأحمر](https://www.icrc.org/sites/default/files/external/doc/en/assets/files/other/eng-trans-humeral.pdf) للأذرع فوق الكوع: الساعد مع الخطاف يكون أقصر من الناحية الأخرى بـ 1 إلى 2 سم. وأستخدم القاعدة نفسها لليد وللأذرع تحت الكوع. "
        "شريط القياس قد يخطئ 1 سم، فلا تهتم بالفروق الصغيرة. وإذا كان الشخص لا يصل إلى فمه أو إلى الطاولة بسهولة، فهذا أهم من الأرقام.",
        "clinic_box": "ستذهب إلى عيادة؟ جهّز ورقة ترسلها قبل أول زيارة",
        "clinic_help": "أجب عما تعرفه، وستحصل على ملف PDF بالإنجليزية للعيادة. والصفحة الثانية هي الكلام نفسه بالعربية، لتعرف ماذا ترسل.\n\n"
        "- الأداة لا ترسل الورقة لأحد. أنت تقرر من يستلمها.\n"
        "- لا تكتب الاسم هنا. له سطر في الورقة تملؤه بيدك.\n"
        "- إذا قست يدًا أو ذراعًا في هذه الصفحة قبل ذلك، فستضاف الأرقام.",
        "clinic_age": "1. عمر الشخص",
        "clinic_ask": {
            "side": ("2. أي ناحية تحتاج الجهاز؟", {"right": "اليمنى", "left": "اليسرى", "both": "الاثنتان"}),
            "level": ("3. أين تنتهي الذراع أو اليد؟", {
                "fingers": "بعض الأصابع غير موجودة", "palm": "في الكف", "wrist": "عند الرسغ", "below": "بين الرسغ والكوع",
                "elbow": "عند الكوع", "above": "بين الكوع والكتف", "shoulder": "عند الكتف",
            }),
            "cause": ("4. ما السبب؟", {"born": "منذ الولادة", "injury": "إصابة", "illness": "مرض", "skip": "أفضل ألا أقول"}),
            "since": ("5. منذ متى؟", {"new": "أقل من 3 أشهر", "year": "من 3 إلى 12 شهرًا", "old": "أكثر من سنة", "born": "منذ الولادة"}),
            "before": ("6. هل كان هناك جهاز من قبل؟", {"never": "لم يستخدم جهازًا من قبل", "uses": "يستخدم جهازًا الآن", "stopped": "كان عنده جهاز وتوقف عن استخدامه"}),
            "now": ("7. كيف حال الذراع الآن؟ يمكنك اختيار أكثر من إجابة", {
                "infection": "الجلد أحمر وساخن ومتورم، أو يخرج منه سائل", "wound": "جرح لم يلتئم", "pain": "ألم في نهاية الذراع",
                "phantom": "ألم في الجزء غير الموجود", "touch": "الجلد لا يحس، أو يؤلم عند اللمس", "stiff": "الكتف أو الكوع أو الرسغ لا يتحرك حركة كاملة", "fine": "لا شيء من هذا",
            }),
            "want": ("8. ما الأهم بالنسبة للشخص؟ يمكنك اختيار أكثر من إجابة", {
                "eat": "الأكل والشرب", "dress": "اللبس والاغتسال", "school": "المدرسة أو الكتابة", "work": "العمل", "home": "الطبخ وأعمال البيت",
                "play": "الرياضة أو اللعب أو الدراجة", "look": "شكل الجهاز", "care": "رعاية الأطفال أو الأسرة",
            }),
            "visit": ("9. عن الزيارة. يمكنك اختيار أكثر من إجابة", {
                "far": "يسكن على بعد أكثر من ساعتين", "language": "يحتاج إلى شخص يتكلم العربية", "video": "يستطيع عمل مكالمة فيديو أولًا", "photos": "يستطيع إرسال صور للذراع",
            }),
        },
        "clinic_go": "جهّز الورقة",
        "clinic_urgent": "### ⚠️ اذهب إلى طبيب أولًا\nالجلد الأحمر الساخن المتورم، أو خروج سائل منه، قد يكون التهابًا. لا تنتظر موعد العيادة.",
        "clinic_odd_age": "هذا العمر لا يبدو صحيحًا. اكتبه بالسنوات، مثل 7.",
        "clinic_ready": "الورقة جاهزة. اقرأها قبل أن ترسلها.",
        "clinic_file": "نزّل الورقة للعيادة (PDF)",
        "clinic_note": "الأسئلة من اختياري، وتتبع ما يقول [دليل أمريكي](https://www.healthquality.va.gov/HEALTHQUALITY/guidelines/Rehab/ULA/VADODULACPG_ProviderSummary_Final_508.pdf) إنه يُفحص، وما تقول [عيادة أطراف صناعية](https://hangerclinic.com/wp-content/uploads/what-happens-at-the-first-appointment.pdf) إنها تسأل عنه في أول زيارة. وقد يكون لعيادتك نموذج خاص بها، فاسأل أولًا.",
        "clinic_page": {
            "title": "قبل أول زيارة",
            "how": "ملأها الشخص أو الأسرة في البيت، ولم يراجعها أخصائي.",
            "first": "من فضلك انظر إلى هذا أولًا: {what}",
            "empty": "بدون إجابة",
            "numbers": "قياسات من البيت",
            "hand": "اليد الأخرى من صورة: الطول {length} مم، وعرض الكف {palm} مم",
            "arm": {"limb": "الذراع الأقصر: من نقطة الكتف إلى نهايتها", "upper": "الذراع الأخرى: من نقطة الكتف إلى أسفل الكوع", "fore": "الذراع الأخرى: من عظمة الكوع الخارجية إلى طرف الإبهام", "armpit": "الذراع الأقصر: محيطها قرب الإبط", "middle": "الذراع الأقصر: محيطها في منتصفها"},
            "cm": "سم",
            "again": "من فضلك قِس مرة أخرى قبل صنع أي شيء.",
            "fill": ["الاسم: ______________________________   الهاتف: ______________________________", "بكلمات الشخص نفسه: ______________________________________________"],
        },
        "people_box": "للعيادات: مقاسات كل من في قائمة الانتظار",
        "people_help": "الصق قياسات عدة أشخاص مرة واحدة، لتعرف حجم الطباعة لكل شخص، وكم شخصًا يحتاج كل حجم.\n\n"
        "- كل شخص في سطر: **الرمز، العمر، عرض الكف، طول اليد**. ويمكنك نسخ أربعة أعمدة من جدول.\n"
        "- قس اليد الأخرى، بالمليمتر أو السنتيمتر. اترك العمر أو الطول فارغًا إذا لم تعرفه.\n"
        "- **لا تكتب أسماء.** استخدم رقمًا أو رمزًا فيه رقم. وأي شيء آخر يظهر مكانه رقم السطر في النتيجة.\n"
        "- تُرسل الأرقام إلى الخادم الذي تعمل عليه الصفحة. ويُحذف ملف النتيجة خلال ساعتين تقريبًا.",
        "people_list": "القائمة",
        "people_go": "احسب المقاسات",
        "people_file": "نزّل الجدول (CSV)",
        "people_none": "الصق سطرًا واحدًا على الأقل، مثل: A1, 7, 62, 140",
        "people_many": "عدد السطور كبير. الصق {most} سطر بحد أقصى في كل مرة.",
        "people_columns": ["الرمز", "حجم الطباعة", "بعد سنة", "راجع", "العمر", "الكف (مم)", "الطول (مم)"],
        "people_line": "سطر {n}",
        "people_total": "### ظهر المقاس لعدد {sized} من {all}",
        "people_sizes": "عدد الأشخاص لكل حجم: {sizes}.",
        "people_check": "**راجع هؤلاء أولًا: {n}**. السبب في الجدول.",
        "people_dropped": "بعض الرموز تشبه الأسماء أو غير مفهومة، فوضعت رقم السطر مكانها.",
        "people_notes": {
            "line": "السطر غير مفهوم",
            "age": "العمر غير مفهوم",
            "palm": "عرض الكف ناقص أو غريب",
            "length": "طول اليد غير مفهوم",
            "swapped": "يبدو أن الكف والطول معكوسان",
            "young": "أقل من 3 سنوات، والقطع الصغيرة قد تسبب الاختناق",
            "apart": "العرض والطول يعطيان حجمين مختلفين، أعد القياس",
            "range": f"خارج {SIZING_RANGE[0]}% إلى {SIZING_RANGE[1]}%، ويحتاج إلى Phoenix v3 وشخص خبير",
            "teen": "قد يكون ما زال ينمو",
            "twice": "الرمز مكرر",
        },
        "people_note": "المقاسات لتصميمات Phoenix، وتعتمد على عرض الكف، بالقاعدة نفسها المستخدمة لشخص واحد. وهي لا تحدد من يستطيع استخدام اليد: فذلك يحتاج إلى كف ورسغ ينثني. "
        "و«بعد سنة» تقدير من النمو المعتاد للأطفال. أعد القياس قبل الطباعة مباشرة، خصوصًا لطفل انتظر شهورًا.",
        "what_ref": "ما الموجود بجانب اليد؟",
        "card": "بطاقة بنكية أو بطاقة هوية (85.6 × 54 مم)",
        "a4": "ورقة A4 (297 × 210 مم)",
        "what_design": "ماذا ستطبع؟",
        "designs": {
            "phoenix": "يد UnLimbited Phoenix: موقع يجهّز لك الملفات بالمقاس",
            "phoenix-v3": "يد Phoenix v3: تغيّر المقاس بنفسك في برنامج الطباعة",
            "unlimbited-arm": "ذراع UnLimbited Arm: يد وساعد، وتتحرك بثني الكوع",
        },
        "other_design": "تصميم آخر",
        "design": "عرض اليد التي صُمّم لها، بالمليمتر",
        "measure": "ابدأ القياس",
        "waiting": "في انتظار الصورة…",
        "height": "طول الشخص بالسنتيمتر (اختياري)",
        "height_why": "للتأكد من النتيجة: طول اليد يتناسب مع طول الشخص، حتى عند الأطفال. ولا نحفظه.",
        "age": "عمر الشخص بالسنوات (اختياري)",
        "age_why": "للأطفال: يوضح متى ستصبح اليد صغيرة على الأغلب. ولا نحفظه.",
        "age_unclear": "لم أتمكن من قراءة العمر، فلم تظهر خطة النمو. اكتبه بالسنوات، مثل 7.",
        "growth": (
            "### إلى متى يكفي هذا المقاس؟\n"
            "في هذا العمر يزيد عرض الكف عادة حوالي <bdi>**{mm:.1f} مم**</bdi> في السنة. وكل 5% في حجم الطباعة تساوي حوالي 3 مم، "
            "لذلك أعد القياس **كل سنة**، أو عندما تصبح اليد ضيقة."
        ),
        "growth_when": "متى",
        "growth_size": "حجم الطباعة",
        "growth_years": ["الآن", "بعد سنة", "بعد سنتين", "بعد 3 سنوات"],
        "growth_note": (
            "هذا تقدير من متوسط عرض الكف عند حوالي 2500 طفل (أمريكا، 1977). كل طفل ينمو بشكل مختلف، "
            "فلا تطبع المقاسات الأكبر قبل أن تقيس من جديد."
        ),
        "growth_teen": (
            "**أعد القياس كل 6 أشهر.** بين 12 و15 سنة ينمو كف الأولاد عادة بسرعة (حوالي 4 مم في السنة)، "
            "ويكاد يتوقف عند البنات، لذلك لا أخمّن المقاسات القادمة."
        ),
        "growth_sheet": "المتوقع لاحقًا (بعد إعادة القياس):",
        "too_young": (
            "⚠️ **غير مناسبة لطفل أقل من 3 سنوات.** تقول e-NABLE إن العمر يجب ألا يقل عن 3 سنوات، "
            "لأن القطع الصغيرة قد تسبب الاختناق."
        ),
        "height_unclear": "لم أتمكن من قراءة طول الشخص، فلم تُراجع النتيجة به. اكتبه بالسنتيمتر، مثل 140.",
        "long_for_height": "⚠️ **اليد أطول من المعتاد لهذا الطول بنسبة {percent}%.** المعتاد حوالي {usual}. "
        "تأكد أن الإطار الأخضر على حدود البطاقة تمامًا، وأنك اخترت الصحيح (بطاقة أو A4)، وأن طول الشخص مكتوب صحيحًا. "
        "وإذا كان كل ذلك صحيحًا، فقِس اليد بالمسطرة قبل الطباعة.",
        "short_for_height": "⚠️ **اليد أقصر من المعتاد لهذا الطول بنسبة {percent}%.** المعتاد حوالي {usual}. "
        "تأكد أن الإطار الأخضر على حدود البطاقة تمامًا، وأنك اخترت الصحيح (بطاقة أو A4)، وأن طول الشخص مكتوب صحيحًا. "
        "وإذا كان كل ذلك صحيحًا، فقِس اليد بالمسطرة قبل الطباعة.",
        "dropped": "لم يكتمل الطلب، ربما انقطع الإنترنت. حاول مرة أخرى.",
        "result": "النتيجة",
        "download": "حمّل الصورة بالمقاس الحقيقي",
        "measure_box": "قِس أي مسافة على الصورة",
        "measure_help": "اضغط على نقطتين لمعرفة المسافة بينهما: عرض الرسغ أو الكف، أو طول الساعد إذا كان ظاهرًا في الصورة. كبّر الصورة على الهاتف، فالضغط بعيدًا قليلًا عن المكان يغيّر الرقم 1 أو 2 مم. "
        "وللتأكد، قِس الضلع الطويل للإطار الأخضر: البطاقة 85.6 مم، وورقة A4 297 مم. أما **محيط** الذراع فيُقاس بشريط القياس.",
        "fit_box": "شاهد الكف المطبوع فوق الصورة",
        "fit_help": (
            "راجع المقاس بعينك قبل الطباعة. الأفضل أن تكون الصورة لليد التي **تحتاج** الجهاز، مفرودة بجانب البطاقة. قِس اليد السليمة أولًا، ثم غيّر الصورة إلى هذه اليد، فتقارن الأداة بينهما وتعطيك حجمًا واحدًا.\n\n"
            "1. اضغط على الرسغ من **جهة الإبهام**، عند مكان انثنائه. وإذا لم يوجد إبهام، فمن الجهة التي كان سيكون فيها.\n"
            "2. اضغط على الجانب الآخر من الرسغ.\n"
            "3. اضغط على نهاية الكف.\n"
            "4. اضغط على جانبي الكف عند أعرض مكان سيدخل في الجهاز، فتحسب الأداة أصغر حجم يناسبه.\n"
            "5. غيّر الحجم لترى الفرق. ويمكنك حفظ الصورة من السهم الموجود في زاويتها.\n\n"
            "**البرتقالي** هو حدود الكف المطبوع من الخارج، و**الأزرق** هو المساحة بالداخل. الجزء الذي سيدخل من الكف يجب أن يبقى داخل الخط الأزرق، "
            "مع بضعة مليمترات من كل جانب للبطانة.\n\n"
            "أما في صورة اليد السليمة فسيخرج الكف عن الخط الأزرق، وهذا طبيعي: المهم فيها أن يكون الكف المطبوع **من الخارج** بعرض اليد تقريبًا."
        ),
        "fit_size": "حجم الطباعة (%)",
        "fit_clicks": [
            "اضغط على الرسغ من جهة الإبهام.",
            "والآن اضغط على الجانب الآخر من الرسغ.",
            "والآن اضغط على نهاية الكف.",
        ],
        "fit_close": "جانبا الرسغ قريبان جدًا من بعضهما. احذف آخر نقطة وحاول مرة أخرى.",
        "fit_near": "هذه النقطة قريبة جدًا من الرسغ. احذفها واضغط على نهاية الكف.",
        "fit_now": "**عند حجم {percent}%**\n\n- عرض الرسغ: **{wrist:.0f} مم**، والمساحة المتاحة له {inside:.0f} مم.\n- طول الكف من الرسغ حتى نهايته: **{palm:.0f} مم**، والمساحة المتاحة له {deep:.0f} مم.",
        "fit_gap": "يتبقى حوالي **{gap:.0f} مم** على كل جانب من الرسغ للبطانة.",
        "fit_wide": [
            "**والآن اضغط على أحد جانبي الكف، عند أعرض مكان فيه.**",
            "**والآن اضغط على الجانب الآخر من الكف، عند أعرض مكان فيه.**",
        ],
        "fit_snap": "انقل النقاط إلى حافة اليد تلقائيًا",
        "fit_snap_info": "بحد أقصى 4 مم. إذا انتقلت نقطة إلى كُم أو سوار أو ظل، فأوقف هذا الاختيار، ثم احذف النقطة واضغط من جديد.",
        "fit_out": "⚠️ جزء من الكف خارج الخط الأزرق، فلن يدخل بهذا الحجم.",
        "fit_smallest": "### أصغر حجم مناسب: {size}%\n\nعنده يبقى {padding} مم على الأقل حول الرسغ والنقاط التي ضغطت عليها. هذا الرقم لليد التي تحتاج الجهاز فقط. ولمقارنته باليد السليمة، قِس اليد السليمة أولًا ثم هذه اليد.",
        "fit_final": "### اطبع بحجم {size}%",
        "fit_both": "- ليكون مثل اليد السليمة: **{healthy}%** ({by})\n- أصغر حجم تدخل فيه هذه اليد: **{size}%**، مع {padding} مم على الأقل حول الرسغ والنقاط التي ضغطت عليها",
        "fit_by_photo": "من الصورة",
        "fit_matches": "هذه اليد تدخل في الحجم المماثل لليد السليمة.",
        "fit_bigger": "الحجم المماثل لليد السليمة ضيق على هذه اليد، لذلك سيظهر الجهاز أكبر قليلًا من اليد السليمة.",
        "fit_far": "### ⚠️ الفرق كبير بين الحجمين\n\nراجع النقاط أولًا. وإذا كانت صحيحة، فلا تختر حجمًا الآن. حمّل الصفحة بالأسفل وأرسلها إلى متطوع من <bdi>e-NABLE</bdi>.",
        "fit_far_why": "هذا طبيعي عندما يكون الكف قريبًا من حجم الكف السليم: عرض الجهاز من **الخارج** مثل عرض اليد السليمة، فالمساحة بالداخل أقل.",
        "fit_why": {
            "thumb": "**ما يجعل الحجم أكبر هو جانب الكف من جهة الإبهام.** من دون هذه النقطة يكفي حجم {size}%. ولا أستطيع أن أعرف من الصورة هل يجب أن تدخل قاعدة الإبهام في الجهاز، فاسأل عنها.",
            "other": "**ما يجعل الحجم أكبر هو جانب الكف البعيد عن الإبهام.** من دون هذه النقطة يكفي حجم {size}%. تأكد أن النقطة في مكانها الصحيح.",
        },
        "fit_ask": "حمّل صفحة لترسلها إلى متطوع (PDF)",
        "fit_ask_title": "ما الحجم المناسب لهذه اليد؟",
        "fit_sheet": "حمّل الحجم النهائي في صفحة (PDF)",
        "fit_sheet_healthy": "عرض الكف السليم",
        "fit_sheet_other": "اليد التي تحتاج الجهاز (من الصورة): عرض الرسغ {wrist:.0f} مم، وطول الكف من الرسغ حتى نهايته {palm:.0f} مم.",
        "fit_sheet_from": "في الصورة تدخل بدءًا من حجم {size}%، مع {padding} مم على الأقل.",
        "fit_sheet_never": "في الصورة لا تدخل، حتى عند {most}%.",
        "fit_none": "### اليد أكبر من المساحة، حتى عند {most}%\n\nراجع النقاط أولًا. وإذا كانت صحيحة، فقد لا يناسب هذا التصميم هذه اليد، فاسأل متطوعًا من <bdi>e-NABLE</bdi>.",
        "fit_no_padding": "⚠️ يتبقى حوالي {gap:.0f} مم فقط على كل جانب من الرسغ، وهذا لا يكاد يكفي للبطانة. جرّب حجمًا أكبر.",
        "fit_tight": "⚠️ الرسغ أعرض من المساحة المتاحة. جرّب حجمًا أكبر.",
        "fit_long": "الكف أطول من المساحة المتاحة. هذا طبيعي لليد السليمة. أما اليد التي تحتاج الجهاز فجرّب لها حجمًا أكبر.",
        "fit_note": (
            "الشكل مأخوذ من ملف [<bdi>Phoenix v3</bdi>](https://www.thingiverse.com/thing:4056253) (من <bdi>e-NABLE</bdi>، برخصة <bdi>CC BY</bdi>). وتصميم <bdi>UnLimbited Phoenix</bdi> قريب منه، لكني لم أقِس ملفه. "
            "اليد أعلى من البطاقة، فتظهر أكبر من حقيقتها قليلًا. والصورة لا تُظهر سُمك اليد، فراجعه بالمسطرة أيضًا. وكبّر الصورة عند الضغط، ثم تأكد أن كل دائرة حمراء على حافة اليد، فالخطأ بمقدار بضعة ملليمترات قد يغيّر الحجم 5 إلى 10%."
        ),
        "first_point": "اضغط على النقطة الأولى.",
        "second_point": "والآن اضغط على النقطة الثانية.",
        "next_point": "اضغط على نقطة جديدة لقياس شيء آخر.",
        "enough_points": "هذا أقصى عدد من القياسات. احذف بعض النقاط لتقيس غيرها.",
        "photo_gone": "حُذفت الصورة حفاظًا على خصوصيتك. ابدأ القياس من جديد للمتابعة.",
        "undo": "احذف آخر نقطة",
        "only_flat": "لكن يمكنك القياس على الصورة بالأسفل، أو تحميل الصورة بالمقاس الحقيقي، كأنها من فوق مباشرة. "
        "هذا مفيد لليد التي تحتاج الطرف الصناعي. تأكد أولًا أن البطاقة أو الورقة المموّهة تظهر كمستطيل سليم.",
        "flat_help": "الصورة بالمقاس الحقيقي تساعد في مراجعة المقاس: كل 10 بكسل = 1 مم. ضعها في <bdi>Blender</bdi> أو <bdi>Fusion</bdi> "
        "بالعرض المكتوب أسفلها، ثم ضع التصميم فوقها. ولطباعتها اختر 100% (<bdi>Actual size</bdi>) وراجع المسطرة. "
        "اليد أعلى قليلًا من البطاقة، فقد تظهر هنا أكبر بنسبة بسيطة. أما الأرقام في النتيجة فهي مصحّحة.",
        "tips": (
            "**طريقة التصوير**\n"
            "1. صوّر اليد **السليمة**، لتكون اليدان بنفس الحجم.\n"
            "2. افردها على طاولة سادة وظهرها لأعلى، والأصابع مفرودة ومتباعدة قليلًا.\n"
            "3. ضع البطاقة بجانب اليد، وليس تحتها، وأبعد أي بطاقات أو أوراق أخرى عن الصورة.\n"
            "4. صوّر من فوق مباشرة، من ارتفاع حوالي 50 سم ودون تقريب (زوم)، في إضاءة جيدة، مع ظهور اليد والبطاقة بالكامل.\n\n"
            "البطاقة السادة أفضل من بطاقة عليها ملصق أو صورة."
        ),
        "no_photo": "ارفع صورة أولًا.",
        "photo_failed": "لم تُرفع الصورة. تأكد أن الملف صورة، "
        "ثم تأكد من الإنترنت وحاول مرة أخرى.",
        "cant_open": "لم أستطع فتح هذه الصورة. قد يكون الملف تالفًا. "
        "جرّب صورة أخرى، أو احفظ هذه الصورة بصيغة JPG أولًا.",
        "errors": {
            "reference not found": "لم أجد البطاقة أو الورقة. تأكد من ظهور أركانها الأربعة، وأنها لا تلمس حافة الصورة.",
            "no hand found": "لم أجد يدًا في الصورة. جرّب يدًا مفرودة، مع ظهور الأصابع الخمسة.",
        },
        "mm": "مم",
        "hand": "اليد",
        "Left": "اليسرى",
        "Right": "اليمنى",
        "length": "طول اليد",
        "knuckles": "العرض بين مفاصل الأصابع",
        "palm": "عرض الكف",
        "scale": "اطبع اليد بحجم {percent:.0f}%",
        "need_width": "لمعرفة مقاس الطباعة، اكتب عرض اليد التي صُمّم لها التصميم.",
        "print_it": {
            "phoenix": f"1. افتح [صفحة التصميم]({SIZING_PAGE})، وسجّل الدخول أولًا (التحميل يحتاج حسابًا مجانيًا).\n"
            "2. اختر اليمنى أو اليسرى: جهة اليد التي **تحتاج** الطرف الصناعي، وليست اليد التي في الصورة.\n"
            "3. اضبط <bdi>**Printing Scale**</bdi> على **{percent}**، ثم حمّل الملفات.",
            "phoenix-v3": f"1. افتح [صفحة التصميم]({PHOENIX_V3.url}) وحمّل الملفات (سجّل الدخول إذا طُلب منك، وهو مجاني).\n"
            "2. اختر اليمنى أو اليسرى: جهة اليد التي **تحتاج** الطرف الصناعي، وليست اليد التي في الصورة.\n"
            "3. في برنامج الطباعة (<bdi>slicer</bdi>)، اضبط حجم **كل القطع** على **{percent}%** في كل الاتجاهات، "
            "لتظل القطع مناسبة لبعضها.",
        },
        "out_of_range": (
            f"[صفحة التصميم]({SIZING_PAGE}) تجهّز المقاسات من {SIZING_RANGE[0]}% إلى {SIZING_RANGE[1]}% فقط، "
            "لذلك اختر <bdi>Phoenix v3</bdi> لهذه اليد، مع شخص خبير يغيّر حجم الملفات."
        ),
        "arm_title": "طول اليد للذراع: {hand} مم",
        "arm_limit": "⚠️ طول اليد <bdi>{length:.0f} مم</bdi>، لكن الصفحة تجهّز أيدي من {low} إلى {high} مم فقط. "
        "لذلك لن تكون اليد المطبوعة بحجم اليد الأخرى. اسأل شخصًا خبيرًا إن كانت مناسبة.",
        "arm_steps": (
            "هذه الذراع تحتاج **3 مقاسات**، والصورة تعطيك الأول:\n"
            "1. <bdi>**Wrist Joint to Fingertip**</bdi>: <bdi>**{hand} مم**</bdi>\n"
            "2. <bdi>**Wrist Joint to Elbow Crease**</bdi>: الذراع **السليمة**، من الرسغ إلى ثنية الكوع من الداخل. {forearm}\n"
            "3. <bdi>**Bicep Circumference**</bdi>: الذراع التي **تحتاج** الجهاز. لُف شريط القياس حول منتصف أعلى الذراع.\n\n"
            f"افتح [صفحة التصميم]({ARM_PAGE})، وسجّل الدخول (مجاني)، واختر اليمنى أو اليسرى (الجهة التي تحتاج الجهاز)، "
            "ثم اكتب المقاسات الثلاثة وحمّل الملفات."
        ),
        "arm_forearm": {
            "card": "استخدم شريط القياس. البطاقة صغيرة ولا تكفي لقياس مسافة بعيدة عنها، لكن صورة مع ورقة A4 تكفي.",
            "a4": "استخدم شريط القياس، أو اضغط على النقطتين في الصورة بالأسفل إذا كانت ثنية الكوع ظاهرة.",
        },
        "arm_before": (
            "**قبل الطباعة**\n"
            "- هذا التصميم يعمل فقط إذا كان الكوع يُثنى، لأن ثنيه هو ما يغلق اليد.\n"
            "- اسأل شخصًا صنع هذه الأذرع من قبل إن كانت مناسبة للشخص، واطلب منه مراجعة المقاسات الثلاثة."
        ),
        "before": (
            "**قبل الطباعة**\n"
            "- اطلب من شخص صنع هذه الأيدي من قبل أن يراجع المقاس.\n"
            "- قِس أعرض جزء من الكف الذي سيدخل **داخل** اليد الصناعية. المساحة بالداخل ستكون حوالي "
            "<bdi>**{inside:.0f} مم**</bdi> في أضيق مكان، والبطانة تأخذ جزءًا منها. إذا لم تكفِ، فاطبع حجمًا أكبر.\n"
            "- هذا التصميم يعمل فقط إذا كان الرسغ ينثني (30 درجة على الأقل في كل اتجاه حسب e-NABLE)، ومعظم الكف موجود."
        ),
        "why": (
            "عرض الكف يحتاج {width:.0f}%، وطول اليد يحتاج {length:.0f}%. "
            "نعتمد على العرض ونقرّبه لأعلى، لأن اليد الضيقة لا يمكن لبسها."
        ),
        "credit": {
            "phoenix": f"التصميم من <bdi>{PHOENIX.credit}</bdi>. استخدامه مجاني، لكن ليس للبيع.",
            "phoenix-v3": f"التصميم من <bdi>{PHOENIX_V3.credit}</bdi>. استخدامه مجاني، بشرط ذكر المصدر.",
            "unlimbited-arm": f"التصميم من <bdi>{UNLIMBITED_ARM.credit}</bdi>. استخدامه مجاني، لكن ليس للبيع.",
        },
        "far_apart": "⚠️ عرض اليد وطولها يشيران إلى مقاسين مختلفين، فراجع المقاس جيدًا مع شخص خبير.",
        "mark_box": "لا يوجد إطار أخضر على البطاقة، أو ليس في مكانه؟ حدّدها بنفسك",
        "mark_help": "اضغط على الأركان الأربعة للبطاقة أو الورقة، بأي ترتيب. يكفي أن تضغط قريبًا منها، ثم تبحث الأداة عن الحواف بدقة. "
        "وإذا كانت الأركان مستديرة، فاضغط حيث يلتقي الضلعان لو كانا مستقيمين.",
        "mark_next": "الركن {n} من 4",
        "mark_ready": "اضغط الآن على الزر بالأسفل.",
        "mark_bad": "هذه النقاط الأربع لا تكوّن بطاقة. احذف آخر نقطة وحاول من جديد.",
        "mark_go": "ابدأ القياس بهذه الأركان",
        "mark_flat": "إذا كان في الصورة بطاقة أو ورقة، فحدّد أركانها بالأسفل، ويمكنك بعدها القياس على الصورة.",
        "marked": "أنت حدّدت البطاقة بنفسك، فتأكد أن الإطار الأخضر على حوافها تمامًا.",
        "compare_box": "عندك مسطرة؟ احصل على مقاس أدق",
        "compare_help": "ضع اليد مفرودة وظهرها لأعلى، وقِس في خط مستقيم كما في الصورة:\n\n"
        "**1. طول اليد:** من الخط الفاصل بين الكف والرسغ حتى نهاية الإصبع الأوسط. هذا الخط في باطن اليد، فضع علامة عند مكانه على جانب الرسغ أولًا.\n\n"
        "**2. عرض الكف:** أعرض مكان عند مفاصل الأصابع، دون الإبهام.\n\n"
        "ومن الأفضل أن تقيس قبل أن ترى أرقام الأداة.\n\nليس عندك مسطرة؟ بالأسفل صفحة تطبعها لتقيس الكف.",
        "compare_length": "1. طول اليد (مم)",
        "compare_palm": "2. عرض الكف (مم)",
        "compare_age": "لمن هذه اليد؟ (اختياري)",
        "child": "طفل",
        "adult": "شخص بالغ",
        "compare_go": "قارن",
        "compare_check": "راجع الأرقام. طول اليد يكون عادة بين 80 و250 مم، وعرض الكف بين 35 و130 مم.",
        "by_tool": "الأداة",
        "by_ruler": "المسطرة",
        "difference": "الفرق",
        "compare_line": "انسخ هذا السطر",
        "palm_box": "ليس عندك مسطرة؟ اطبع صفحة تقيس الكف",
        "palm_help": (
            "عرض الكف هو الذي يحدد حجم الطباعة، والصورة قد تبتعد عنه قليلًا. هذه الصفحة تقيس العرض على الورق، "
            "ولا تحتاج إلا إلى كتاب وبطاقة بنك. وتعمل من غير صورة أيضًا.\n\n"
            "1. اطبعها على ورق <bdi>A4</bdi> بحجم **100% (<bdi>Actual size</bdi>)**، وليس \"ملاءمة الصفحة\".\n"
            "2. ضع بطاقة بنك على المستطيل. إذا لم تطابقه فالطابعة غيّرت الحجم، فلا تستخدم هذه الورقة.\n"
            "3. ضع اليد بين الكتاب والبطاقة كما في الصورة، واقرأ الرقم.\n"
            "4. قِست بصورة هنا أيضًا؟ اكتب الرقم بالمليمتر في \"عندك مسطرة؟\" تحت النتيجة، وستنبهك الأداة إذا كان الفرق كبيرًا."
        ),
        "palm_download": "حمّل صفحة القياس (PDF)",
        "palm_page": {
            "title": "قِس عرض الكف من غير مسطرة",
            "check": "اطبع بحجم 100%. ثم ضع بطاقة بنك على المستطيل: يجب أن تغطيه تمامًا. إذا لم تطابقه فلا تستخدم هذه الورقة، واطبعها من جديد.",
            "card": "بطاقة البنك هنا",
            "steps": [
                "أوقف كتابًا سميكًا وحافته على الخط الأحمر. استخدم المقياس الخاص بهذه اليد.",
                "افرد اليد وظهرها لأعلى والأصابع مضمومة والإبهام بعيد. ألصق جانب الإصبع الصغير بالكتاب.",
                "أوقف البطاقة على الورقة من ناحية الإبهام، وحركها حتى تلمس أعرض مكان عند المفاصل. لا تضغط.",
                "ارسم خطًا بجانب البطاقة، من الناحية التي تلمس اليد. ارفع اليد واقرأ الأرقام عند الخط.",
                "كرر القياس. إذا كان الفرق أكثر من 2 مم، فقِس مرة ثالثة واستخدم الرقم الأوسط.",
            ],
            "left": "اليد اليسرى - عرض الكف بالمليمتر، وتحته حجم الطباعة",
            "right": "اليد اليمنى - عرض الكف بالمليمتر، وتحته حجم الطباعة",
            "notes": ["أحجام الطباعة لأيدي Phoenix فقط. لأي تصميم آخر استخدم الرقم بالمليمتر.",
                      f"صفحة UnLimbited Phoenix تجهز من {SIZING_RANGE[0]}% إلى {SIZING_RANGE[1]}% فقط. لغير ذلك استخدم Phoenix v3 مع شخص خبير.",
                      "إذا كان الخط بين حجمين، فاستخدم الأكبر."],
        },
        "wrist_box": "هل يستطيع الرسغ تحريك اليد؟ افحصه بصورتين",
        "wrist_help": (
            "الرسغ هو محرك أيدي <bdi>Phoenix</bdi>: عندما ينثني تنغلق الأصابع. "
            "[تقول <bdi>e-NABLE</bdi>](https://enablingthefuture.org/which-design/) إنه يجب أن ينثني 30 درجة على الأقل في كل اتجاه. "
            "افحص هذا قبل الطباعة، على الذراع التي **تحتاج** اليد.\n\n"
            "1. ضع الساعد على طاولة، والرسغ بعد الحافة مباشرة.\n"
            "2. أمسك الهاتف على ارتفاع الرسغ، وصوّره **من الجنب** تمامًا.\n"
            "3. خذ صورة والرسغ مثني ناحية باطن الكف، وصورة وهو مثني ناحية ظهر اليد. إلى أقصى ما يصل إليه وحده: "
            "لا تدفعه، وتوقف إذا شعر الشخص بألم.\n"
            "4. اضغط على النقاط الثلاث كما في الرسم: منتصف الساعد، ثم منتصف الرسغ، ثم نهاية الكف (حيث تبدأ الأصابع). "
            "لا تحتاج إلى بطاقة."
        ),
        "wrist_ways": {"down": "مثني ناحية باطن الكف", "up": "مثني ناحية ظهر اليد"},
        "wrist_photo": "صورة من الجنب",
        "wrist_points": [
            "**1.** اضغط على منتصف الساعد، بعيدًا عن الرسغ.",
            "**2.** والآن منتصف الرسغ، حيث ينثني.",
            "**3.** والآن نهاية الكف، حيث تبدأ الأصابع.",
        ],
        "wrist_angle": "### {angle:.0f} درجة",
        "wrist_bad": "هذه النقاط غير صحيحة: اثنتان منها قريبتان جدًا، أو الزاوية أكبر مما يستطيع الرسغ. احذف آخر نقطة وحاول من جديد.",
        "wrist_again": "استخدم صورة أخرى",
        "wrist_other": "والآن أكمل الصورة الثانية لتظهر النتيجة.",
        "wrist_result": {
            "yes": "### ✅ يبدو أن الرسغ ينثني بشكل كافٍ\nالزاويتان أكبر بوضوح من 30 درجة التي تطلبها <bdi>e-NABLE</bdi>.",
            "unsure": (
                "### ⚠️ النتيجة غير مؤكدة\nالقياس من صورة قد يخطئ بحوالي 10 درجات، وإحدى الزاويتين قريبة جدًا من 30 درجة. "
                "اطلب من أخصائي علاج طبيعي أن يقيسها بالجونيوميتر (مقياس الزوايا) قبل الطباعة."
            ),
            "no": (
                "### ⚠️ الرسغ على الأغلب لا ينثني بشكل كافٍ\nإحدى الزاويتين أقل بوضوح من 30 درجة، فقد لا تنغلق أو تنفتح اليد التي يحركها الرسغ جيدًا. "
                "اطلب من أخصائي علاج طبيعي أن يقيسها. وإذا كان الكوع ينثني جيدًا، فانظر إلى <bdi>**UnLimbited Arm**</bdi>، لأن الكوع هو الذي يحركها."
            ),
        },
        "wrist_strength": "الزاوية ليست كل شيء. يجب أيضًا أن يكون الرسغ قويًا بما يكفي لشد الخيوط من غير ألم، وأن يوجد جزء كافٍ من الكف. والصورة لا توضح ذلك.",
        "after_box": "استلمت اليد المطبوعة؟ افحص ملاءمتها",
        "after_help": (
            "اليد التي تؤلم أو تنزلق أو تنكسر قد تنتهي في الدرج. اختر ما تلاحظه، وسيظهر لك ما تفعله ورسالة جاهزة لمن صنع اليد."
        ),
        "after_ask": "ماذا تلاحظ؟ يمكنك اختيار أكثر من شيء",
        "after_go": "افحص",
        "after_problems": {
            "skin": ("الجلد يبقى أحمر أكثر من 15 دقيقة بعد خلعها، أو يوجد جرح",
                     "**الجلد:** لا تُلبس مرة أخرى حتى يراجع أحد ملاءمتها. وإذا لم يختفِ الاحمرار أو كان الجلد مجروحًا، فاذهب إلى طبيب. "
                     "ثم وضّح لمن صنعها مكان الضغط بالضبط (الصورة تساعد)."),
            "pain": ("تسبب ألمًا، أو يؤلم الرسغ أو الكوع بعد استخدامها",
                     "**الألم:** أوقف استخدامها وأرح الذراع. قد يكون السبب كثرة الاستخدام أو مقاسًا غير مناسب، فاسأل طبيبًا أو أخصائي علاج طبيعي قبل العودة إليها."),
            "broken": ("جزء منها مكسور أو مرتخٍ أو خرج من مكانه",
                       "**جزء مكسور أو مرتخٍ:** لا تُلبس حتى تُصلح، وأبعد القطع الصغيرة عن الأطفال لأنها قد تسبب الاختناق. اطلب قطعة جديدة ممن صنعها."),
            "tight": ("أصبحت ضيقة",
                      "**ضيقة:** لا تُدخل اليد فيها بالقوة. الأطفال يكبرون، فقِس من جديد من أول هذه الصفحة وأرسل المقاس الجديد لمن صنعها."),
            "loose": ("تنزلق أو تتحرك من مكانها",
                      "**تنزلق:** اطلب ممن صنعها أن يراجع الأحزمة والبطانة أولًا. إذا لم يكفِ ذلك فقد يكون المقاس كبيرًا، فقِس من جديد."),
            "closing": ("الأصابع لا تنغلق تمامًا، أو يجب ثني الرسغ كثيرًا",
                        "**الأصابع لا تنغلق:** قد تحتاج الخيوط إلى ضبط. تقول <bdi>e-NABLE</bdi> إن الشد غير الصحيح للخيوط هو أكثر خطأ شائع في تركيب يد <bdi>Phoenix</bdi>: "
                        "يجب أن يميل الكف حوالي 30 إلى 45 درجة عن جزء الساعد. وإذا كانت الخيوط سليمة، فافحص الرسغ بصورتين (في الجزء الذي فوق هذا)."),
            "opening": ("الأصابع لا تنفتح من جديد",
                        "**الأصابع لا تنفتح:** قد يكون المطاط ضعيفًا أو تالفًا، أو يوجد احتكاك في مفصل. اطلب ممن صنعها أن يراجعهما."),
            "unused": ("تعمل، لكنها لا تُستخدم كثيرًا",
                       "**لا تُستخدم كثيرًا:** اسأل الشخص عن السبب من غير ضغط. اليد تمسك الأشياء الخفيفة فقط وتحتاج إلى تدريب، ويمكن لأخصائي العلاج الوظيفي أو الطبيعي أن يساعد. "
                       "وبعض الناس يرتاحون من غيرها، وهذا طبيعي أيضًا."),
        },
        "after_stop": "### ⛔ اخلعها الآن",
        "after_fix": "### 🔧 هذا يمكن إصلاحه على الأغلب",
        "after_fine": "### ✅ لم تختر أي مشكلة\nممتاز. افحصها مرة أخرى بعد أسبوع، ثم بعد شهر، ثم كل 3 أشهر. في الصفحة بالأسفل خانة لكل مرة.",
        "after_message": "رسالة لمن صنع اليد",
        "after_hello": "مرحبًا، بخصوص اليد المطبوعة التي صنعتها، لاحظت الآتي:",
        "after_bye": "ماذا نفعل؟ يمكنني الإجابة عن أي سؤال أو إرسال تفاصيل أكثر.",
        "after_page": "حمّل صفحة المتابعة (PDF)",
        "after_note": "الصفحة للأسرة: ماذا تفحص ومتى، وكيف تحافظ على اليد. أغلب النصائح من [إرشادات السلامة من <bdi>e-NABLE</bdi>](https://enablingthefuture.org/safety-guidelines)، ولا تغني عن الطبيب.",
        "follow_up": {
            "title": "بعد استلام اليد",
            "how": "افحص اليد في هذه المواعيد، وضع علامة أمام كل شيء سليم.",
            "when": ["أول يوم", "أسبوع", "شهر", "3 أشهر", "6 أشهر"],
            "checks": [
                "الاحمرار يختفي خلال 15 دقيقة",
                "لا يوجد ألم في اليد أو الرسغ أو الكوع",
                "لا يوجد جزء مكسور أو مرتخٍ أو ناقص",
                "ليست ضيقة",
                "لا تنزلق",
                "الأصابع تنغلق تمامًا",
                "الأصابع تنفتح من جديد",
                "الشخص ما زال يريد استخدامها",
            ],
            "wrong": "إذا بقيت خانة فارغة فأخبر من صنع اليد. وعند الألم أو الجرح أو الكسر، اخلع اليد أولًا.",
            "care_title": "العناية باليد",
            "care": [
                "ابدأ بمدة 5 إلى 10 دقائق في المرة، ثم زدها قليلًا كل يوم.",
                "يجب أن يكون شخص بالغ مع الطفل وهو يستخدمها. وهي غير مناسبة لأقل من 3 سنوات.",
                "للأشياء الخفيفة فقط. لا للأشياء الساخنة أو أدوات العمل أو القيادة أو الاستناد عليها.",
                "أبعدها عن الحرارة. السيارة الساخنة قد تجعلها تنثني.",
                "نظفها بماء دافئ وصابون خفيف. اترك الجلد يتنفس، والبس جوربًا رقيقًا إذا كان حساسًا.",
                "قِس كف الطفل من جديد كل 6 إلى 12 شهرًا.",
            ],
            "fill": ["صنعها: ______________________   الهاتف أو البريد: ______________________", "حجم الطباعة: ________ %   التاريخ: ______________   القياس القادم: ______________"],
        },
        "train_box": "تدرّب على اليد أو الذراع الجديدة في البيت",
        "train_help": "اليد الجديدة تحتاج إلى تدريب. هذه خطة بسيطة لحوالي 8 أسابيع. افحص أولًا هل اليد مناسبة (الخانة السابقة)، واعرض الخطة على أخصائي علاج طبيعي أو وظيفي إذا استطعت.\n\n"
        "- **كم مرة:** مرتين أو 3 مرات في الأسبوع، حتى 30 دقيقة، مع فترات راحة.\n"
        "- **متى تنتقل للخطوة التالية:** عندما تصبح الخطوة سهلة. لا داعي للعجلة.\n"
        "- **الطفل** يحتاج إلى شخص بالغ معه طوال الوقت. اجعل التدريب لعبة.\n"
        "- **إذا كانت الذراع من أخصائي أطراف:** اتبع خطته أولًا.",
        "train_steps": {
            "الخطوة 1: افتح وأغلق، واليد فارغة": [
                "البسها واخلعها حتى يصبح ذلك سهلًا.",
                "تعرّف على الحركة. اليد التي يحركها الرسغ تنغلق عندما ينثني ناحية باطن الكف. والذراع التي يحركها الكوع تنغلق عندما ينثني الكوع. والذراع التي لها سلك من الكتف تتحرك عندما تقدّم ذراعك للأمام أو تباعد بين لوحي الكتف.",
                "إذا كان للكوع قفل، فتعلّم قفله وفتحه أولًا. واقفله قبل أن تستخدم اليد.",
                "تدرّب ببطء أمامك على ارتفاع الطاولة، ثم أوطى قليلًا وأعلى وأقرب وأبعد. فوق الرأس وخلف الظهر هما الأصعب.",
            ],
            "الخطوة 2: أمسك واترك": [
                "قبل أن تمد يدك، لفّ اليد لتكون الأصابع ناحية الشيء.",
                "ابدأ بإسفنجة. ثم جرّب كوبًا ورقيًا فارغًا من غير أن ينضغط.",
                "انقل مكعبات صغيرة من ناحية إلى أخرى. ومرة في الأسبوع عُدّ كم مكعبًا تنقل في دقيقة.",
                "انقل شيئًا خفيفًا من يد إلى الأخرى.",
            ],
            "الخطوة 3: اليدان معًا": [
                "اليد الأخرى تقوم بالعمل الدقيق، والجديدة تمسك وتساعد.",
                "ثبّت ورقة بينما ترسم اليد الأخرى، ثم اطوِها.",
                "أمسك ورقة بينما تقصها اليد الأخرى بالمقص.",
                "احمل صينية خفيفة عليها كوبان فارغان من البلاستيك.",
                "التقط كرة لينة من الأرض وارمها.",
            ],
            "الخطوة 4: أشياؤك أنت": [
                "اختر 3 أشياء تريد أن تعملها فعلًا، وتدرّب عليها.",
                "جرّب كل شيء بأكثر من طريقة، واختر الأسهل. وإذا كان أسهل من غير الجهاز فلا بأس.",
                "انظر في المرآة. إذا ارتفع الكتف أو مال الجسم، فلفّ اليد أولًا واقترب أكثر.",
            ],
        },
        "train_stop": "**توقف واخلعها** عند الألم أو التنميل أو الجرح أو الكسر، أو إذا بقي الجلد أحمر أكثر من 15 دقيقة. ثم استخدم الخانة السابقة.",
        "train_note": "دراستان صغيرتان جربتا خطة منزلية مع أيدٍ مطبوعة. [في الأولى](https://www.nature.com/articles/s41598-022-11470-8) تدرّب 5 أشخاص من 5 إلى 19 سنة مرتين في الأسبوع لمدة 8 أسابيع، فاحتاجوا إلى مساعدة أقل وأصبحوا أسرع في بعض المهام، لكن لم تكن هناك مجموعة للمقارنة. "
        "[وفي الثانية](https://pubmed.ncbi.nlm.nih.gov/36402711/) تدرّب طفل واحد عمره 6 سنوات 3 مرات في الأسبوع، 30 دقيقة في المرة، لمدة 4 أسابيع. والباقي من [دليل أمريكي](https://www.healthquality.va.gov/HEALTHQUALITY/guidelines/Rehab/ULA/VADODULACPG_ProviderSummary_Final_508.pdf) و[كتاب عن الأطراف الصناعية](https://www.oandplibrary.org/alp/chap11-01.asp) لأنواع أخرى من الأذرع. "
        "ترتيب الخطوات من عندي، ولم أجد دراسة عن التدريب في البيت بذراع مطبوعة لبتر فوق الكوع.",
        "train_page": "نزّل ورقة التدريب (PDF)",
        "train_sheet": {
            "title": "خطة التدريب",
            "how": "مرتين أو 3 مرات في الأسبوع، حتى 30 دقيقة، مع فترات راحة. الطفل يحتاج إلى شخص بالغ معه. انتقل للخطوة التالية عندما تصبح الخطوة سهلة.",
            "log_title": "كيف يسير التدريب؟",
            "when": ["أسبوع 1", "أسبوع 2", "أسبوع 4", "أسبوع 6", "أسبوع 8"],
            "log": ["تدرّبت مرتين أو 3 مرات", "عدد المكعبات في دقيقة", "أطول مدة لبس (بالدقائق)", "الاحمرار يختفي خلال 15 دقيقة", "لا يوجد ألم"],
            "fill": ["3 أشياء أريد أن أعملها: ____________________________________________________"],
        },
        "check_wrist": "**لست متأكدًا من الرسغ؟** افحصه بصورتين في \"هل يستطيع الرسغ تحريك اليد؟\" بالأسفل في هذه الصفحة.",
        "sheet_wrist": "الرسغ ينثني (المطلوب 30 درجة أو أكثر): ناحية باطن الكف ____   ناحية ظهر اليد ____",
        "compare_send": "هذه المقارنة تساعدني كثيرًا، حتى لو كان الفرق كبيرًا. الأداة لا تحفظ هذه الأرقام ولا ترسلها، فإذا أحببت أن تشاركها فانسخ السطر بالأسفل "
        "في رد على [منشوري في <bdi>e-NABLE</bdi>](https://hub.e-nable.org/content/perma?id=93161) أو في [<bdi>GitHub</bdi>](https://github.com/Rody144/prosthetic-hand-sizing/issues). فيه أرقام فقط. ومن فضلك لا تنشر صورة اليد.",
        "palm_up": "⚠️ **باطن الكف لأعلى.** اقلب اليد ليكون ظهرها ناحية الكاميرا، وصوّرها من جديد. "
        "الأداة جُرّبت على ظهر اليد. وعندما يكون باطن الكف لأعلى تبدو اليد أضيق، وقد يظهر المقاس غير صحيح.",
        "too_close": "⚠️ **الهاتف كان قريبًا من اليد.** اليد أعلى من البطاقة، فتبدو أكبر من قريب. الأداة تصحّح ذلك، لكن المقاس أقل دقة من هذه المسافة. "
        "صوّرها من جديد من ارتفاع حوالي 50 سم ودون تقريب (زوم). وإذا كنت قصصت الصورة، فاستخدم الصورة الكاملة، وإلا فقد يظهر المقاس أصغر من الحقيقي.",
        "another": "أضف صورة أخرى لنفس اليد",
        "add_now": "ضع الآن الصورة الجديدة مكان القديمة",
        "middle": "هذه هي القيمة الوسطى من **{n} صور** لهذه اليد:",
        "one_photo": "الصورة {i}: الطول {length} · الكف {palm}",
        "kept": "لم تُضف هذه الصورة. الصور السابقة ({n}) ما زالت محسوبة، فجرّب صورة جديدة.",
        "other_side": "يبدو أن هذه هي اليد الأخرى ({now})، لكن الصور السابقة لليد {before}.",
        "disagree": "⚠️ الصور غير متفقة: الفرق بينها أكثر من {percent}%. تأكد أنها كلها لنفس اليد، "
        "وأن اليد مفرودة والتصوير من فوق مباشرة، ثم أضف صورة أخرى.",
        "new_hand": "لقياس يد مختلفة، غيّر الصورة وابدأ القياس من جديد.",
        "sheet": "حمّل النتيجة في صفحة (PDF)",
        "sheet_name": "قياس اليد للأطراف الصناعية · {date}",
        "sheet_design": "التصميم: {name}",
        "sheet_side": "الجهة التي تحتاج الجهاز:  ☐ اليمنى  ☐ اليسرى",
        "sheet_forearm": "من الرسغ إلى ثنية الكوع (الذراع السليمة): ________ مم",
        "sheet_upper_arm": "محيط أعلى الذراع (التي تحتاج الجهاز): ________ مم",
        "sheet_photos": "القيمة الوسطى من {n} صور",
        "dont_use": "لا تعتمد على هذه النتيجة",
        "retake": "أعد تصوير اليد، والسبب:",
        "problems": {
            CUT_OFF: "جزء من اليد خارج الصورة",
            HIDDEN_TIP: "ربما طرف الإصبع الأوسط مغطى أو مثني، فافرده ولا تضع فوقه شيئًا",
            ODD_SHAPE: "تناسب طول اليد مع عرضها يبدو غير صحيح",
            UNSTABLE: "تحديد نقاط اليد غير ثابت، وربما قاست الأداة شيئًا آخر",
            UNSURE_CARD: "البطاقة أو الورقة غير واضحة، فضعها على طاولة سادة وأبعد عنها أي شيء يشبهها",
        },
        "likely": "المقاس الحقيقي غالبًا",
        "between": "من {low:.0f} إلى {high:.0f} مم",
        "use_ruler": "**قِس عرض الكف بالمسطرة قبل الطباعة.** من الصورة وحدها، قد يكون الحجم الصحيح "
        "**من {low:.0f}% إلى {high:.0f}%**. اكتب قياس المسطرة تحت الصورة، في \"عندك مسطرة؟\"، وسيظهر لك الحجم على أساسه.",
        "use_ruler_arm": "**قِس طول اليد بالمسطرة قبل الطباعة.** من الصورة وحدها، قد يكون الطول الصحيح "
        "**من {low:.0f} إلى {high:.0f} مم**.",
        "ruler_size": "حسب قياس المسطرة:",
        "ruler_inside": "المساحة بالداخل حوالي {inside:.0f} مم في أضيق مكان، ومنها مكان البطانة.",
        "ruler_palm": "اكتب عرض الكف أيضًا، فهو الذي يحدد حجم الطباعة.",
        "ruler_sheet": "استخدم هذا الحجم، فهو أدق من الحجم المحسوب من الصورة. وهو الآن في ملف PDF بالأسفل أيضًا.",
        "ruler_far": "⚠️ الفرق كبير بين المسطرة والصورة. قِس بالمسطرة مرة أخرى قبل الطباعة: خط مستقيم بعرض المفاصل ودون الإبهام.",
        "sheet_on_photo": "الأرقام المكتوبة على الصورة نفسها محسوبة من الصورة، وليست من المسطرة.",
        "sheet_by_ruler": "بالمسطرة",
        "sheet_with_ruler": "حمّل الصفحة بحجم المسطرة (PDF)",
        "sheet_ruler": "هذا المقاس من صورة. قِس اليد بالمسطرة قبل الطباعة.",
        "note": "هذه أداة تجريبية، وليست جهازًا طبيًا. ولم تُختبر بشكل كافٍ على الأطفال.",
        "more": "تفاصيل أكثر",
        "tested": (
            "قورنت بالمسطرة على 39 بالغًا، ومتوسط الفرق حوالي 4% في الطول و5% في العرض. "
            "وقورنت يد طفل واحد فقط بالمسطرة، فظهر الطول أكبر بحوالي 3% والعرض أقل بحوالي 6%. "
            "والعثور على البطاقة جُرّب على 296 صورة لبطاقات حقيقية، ونجح في 253 منها، فتأكد أن الإطار الأخضر على حدود البطاقة."
        ),
    },
}
