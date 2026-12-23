# everything the demo says, in both languages

from hand_sizing.checks import CUT_OFF, ODD_SHAPE, UNSTABLE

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
        "design": "Design width at 100% scale, mm (optional)",
        "measure": "Measure",
        "result": "Result",
        "tips": (
            "**For a good result**\n"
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
        "need_width": "Enter the design's 100% palm width to get a suggested print scale.",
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
        "design": "عرض الكف في التصميم الأصلي (100%) بالمليمتر، اختياري",
        "measure": "ابدأ القياس",
        "result": "النتيجة",
        "tips": (
            "**للحصول على نتيجة جيدة**\n"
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
        "need_width": "أدخل عرض الكف في التصميم الأصلي (100%) لتظهر نسبة الطباعة المقترحة.",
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
