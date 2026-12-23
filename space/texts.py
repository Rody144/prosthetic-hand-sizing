# everything the demo says, in both languages

from hand_sizing.checks import CUT_OFF, ODD_SHAPE, UNSTABLE
from hand_sizing.designs import PHOENIX

REPO = "https://github.com/Rody144/prosthetic-hand-sizing"

TEXTS = {
    "en": {
        "intro": (
            "# Prosthetic Hand Sizing\n"
            "Measure a hand from **one phone photo** with a bank card or A4 sheet beside it, "
            "to help scale 3D-printed e-NABLE prosthetic hands. "
            f"[Code on GitHub]({REPO})\n\n"
            "Photos are only used for the measurement and are deleted automatically within an hour. "
            "Anything printed on the card is blurred in the result."
        ),
        "photo": "Photo of the hand + card",
        "upload": "Drop the photo here\n- or -\nClick to upload",
        "what_ref": "What's next to the hand?",
        "card": "Bank / ID card (85.6 × 54 mm)",
        "a4": "A4 paper (297 × 210 mm)",
        "what_design": "Which prosthetic design?",
        "phoenix": "e-NABLE Phoenix hand (UnLimbited)",
        "other_design": "Another design",
        "design": "Hand width that design fits at 100%, mm",
        "measure": "Measure",
        "result": "Result",
        "tips": (
            "**For a good result**\n"
            "- To size a prosthetic, photograph the **unaffected** hand, so both hands end up the same size.\n"
            "- Hand flat on a plain table, fingers a little apart.\n"
            "- The card next to the hand (not under it), all 4 corners visible.\n"
            "- Photo from straight above, in good light.\n"
            "- A plain card works better than one with a sticker or a photo on it."
        ),
        "no_photo": "Upload a photo first.",
        "errors": {
            "reference not found": "Couldn't find the card/paper. Make sure all 4 corners are visible and it isn't touching the photo's edge.",
            "no hand found": "Couldn't find a hand. Try a flat, open hand with all 5 fingers visible.",
        },
        "mm": "mm",
        "hand": "Hand",
        "Left": "Left",
        "Right": "Right",
        "length": "Hand length (wrist → middle fingertip)",
        "knuckles": "Knuckle width (joint centres)",
        "palm": "Palm width (skin to skin)",
        "scale": "Suggested print scale",
        "need_width": "Enter the hand width the design fits at 100% to get a suggested print scale.",
        "print_it": (
            "**Next step:** open the "
            f"[{PHOENIX.name} page]({PHOENIX.url}), choose the side that **needs** the device (the opposite of the unaffected hand in the photo), and enter **{{percent}}%** in the Customizer. "
            "Width alone gives {width:.0f}% and length alone gives {length:.0f}%. "
            "The width decides, rounded up, because a device that is too narrow won't fit.\n\n"
            "This is a starting point. Someone with e-NABLE experience should check the size before printing. "
            "The Phoenix only suits people with a working wrist and enough palm to push against it.\n\n"
            f"Design by {PHOENIX.credit} (not for commercial use)."
        ),
        "far_apart": "⚠️ Width and length ask for quite different sizes, so check this one carefully.",
        "dont_use": "Don't use this result",
        "retake": "Retake the photo:",
        "problems": {
            CUT_OFF: "part of the hand is outside the photo",
            ODD_SHAPE: "the hand's proportions look wrong",
            UNSTABLE: "the hand points aren't stable, the tool may be looking at the wrong thing",
        },
        "note": (
            "Checked on 220 photos of 110 adult hands: palm width and hand length are each off by about 3% "
            "on average. Card reading was only checked on drawn cards. Not tested on children beyond one "
            "volunteer. It's a prototype, not a medical device."
        ),
    },
    "ar": {
        "intro": (
            "# قياس اليد للأطراف الصناعية\n"
            "قِس اليد من **صورة واحدة بالموبايل**، بجانبها بطاقة بنكية أو ورقة A4، "
            "للمساعدة في اختيار مقاس يد e-NABLE الصناعية المطبوعة بالطباعة ثلاثية الأبعاد. "
            f"[الكود على GitHub]({REPO})\n\n"
            "تُستخدم الصورة للقياس فقط، وتُحذف تلقائيًا خلال ساعة. "
            "وأي كتابة على البطاقة تظهر مموّهة في النتيجة."
        ),
        "photo": "صورة اليد وبجانبها البطاقة",
        "upload": "اسحب الصورة إلى هنا\n- أو -\nاضغط لاختيار صورة",
        "what_ref": "ما الموجود بجانب اليد؟",
        "card": "بطاقة بنكية أو بطاقة هوية (85.6 × 54 مم)",
        "a4": "ورقة A4 (297 × 210 مم)",
        "what_design": "ما تصميم اليد الصناعية؟",
        "phoenix": "يد Phoenix من e-NABLE (نسخة UnLimbited)",
        "other_design": "تصميم آخر",
        "design": "عرض اليد المناسب للتصميم بحجمه الأصلي (100%)، بالمليمتر",
        "measure": "ابدأ القياس",
        "result": "النتيجة",
        "tips": (
            "**للحصول على نتيجة جيدة**\n"
            "- لاختيار مقاس يد صناعية، صوّر اليد **السليمة**، لتكون اليدان بنفس الحجم.\n"
            "- ضع اليد مفرودة على طاولة سادة، والأصابع متباعدة قليلًا.\n"
            "- ضع البطاقة بجانب اليد وليس تحتها، مع ظهور أركانها الأربعة.\n"
            "- صوّر من فوق اليد مباشرة، في إضاءة جيدة.\n"
            "- البطاقة السادة أفضل من بطاقة عليها ملصق أو صورة."
        ),
        "no_photo": "ارفع صورة أولًا.",
        "errors": {
            "reference not found": "لم أجد البطاقة أو الورقة. تأكد من ظهور أركانها الأربعة، وأنها لا تلمس حافة الصورة.",
            "no hand found": "لم أجد يدًا في الصورة. جرّب يدًا مفرودة، مع ظهور الأصابع الخمسة.",
        },
        "mm": "مم",
        "hand": "اليد",
        "Left": "اليسرى",
        "Right": "اليمنى",
        "length": "طول اليد (من الرسغ إلى طرف الإصبع الأوسط)",
        "knuckles": "العرض بين مفاصل الأصابع",
        "palm": "عرض الكف (من الجلد إلى الجلد)",
        "scale": "نسبة الطباعة المقترحة",
        "need_width": "أدخل عرض اليد المناسب للتصميم بحجمه الأصلي (100%) لتظهر نسبة الطباعة المقترحة.",
        "print_it": (
            "**الخطوة التالية:** افتح "
            f"[صفحة تصميم {PHOENIX.name}]({PHOENIX.url})، واختر جهة اليد التي **تحتاج** الطرف الصناعي (عكس اليد السليمة في الصورة)، ثم اكتب النسبة **{{percent}}%** في Customizer. "
            "العرض وحده يعطي {width:.0f}%، والطول وحده يعطي {length:.0f}%. "
            "اعتمدنا على العرض مع التقريب لأعلى، لأن اليد الصناعية الضيقة لن تناسب صاحبها.\n\n"
            "هذه النسبة نقطة بداية، ويجب أن يراجعها شخص لديه خبرة مع e-NABLE قبل الطباعة. "
            "تصميم Phoenix يناسب فقط من لديه رسغ يتحرك وجزء كافٍ من الكف لتحريك اليد الصناعية.\n\n"
            f"التصميم من <bdi>{PHOENIX.credit}</bdi>، وغير مسموح باستخدامه تجاريًا."
        ),
        "far_apart": "⚠️ العرض والطول يعطيان مقاسين مختلفين كثيرًا، فراجع المقاس بعناية.",
        "dont_use": "لا تعتمد على هذه النتيجة",
        "retake": "أعد تصوير اليد، والسبب:",
        "problems": {
            CUT_OFF: "جزء من اليد خارج الصورة",
            ODD_SHAPE: "تناسب طول اليد مع عرضها يبدو غير صحيح",
            UNSTABLE: "تحديد نقاط اليد غير ثابت، وربما قاست الأداة شيئًا آخر",
        },
        "note": (
            "جُرّبت الأداة على 220 صورة لأيدي 110 بالغين، ومتوسط الخطأ حوالي 3% في عرض الكف وفي طول اليد. "
            "قراءة البطاقة جُرّبت على بطاقات مرسومة فقط. ولم تُجرَّب على الأطفال، باستثناء متطوع واحد. "
            "هذا نموذج تجريبي، وليس جهازًا طبيًا."
        ),
    },
}
