"""The eight personas: what each one sounds like, with worked examples that set the bar."""
from dataclasses import dataclass
from typing import Callable, Optional

import verse


@dataclass
class Persona:
    label: str
    brief: str
    examples: list  # (casual English, native script)
    speaker: str  # Sarvam bulbul:v4-flash voice
    drafts: int = 3  # written at once; the best one is kept
    form: str = "prose"  # prose, sher, doha or abhanga
    problem: Optional[Callable[[str], Optional[str]]] = None  # why a draft fails, or None
    drift: Optional[Callable[[str], int]] = None  # distance from the ideal metre


LANGUAGES = {
    "urdu": {"name": "Urdu", "tts_code": "hi-IN"},  # Bulbul has no Urdu; Hindi reads the Devanagari
    "hindi": {"name": "Hindi", "tts_code": "hi-IN"},
    "marathi": {"name": "Marathi", "tts_code": "mr-IN"},
}

PERSONAS = {
    "urdu": {
        "nawab": Persona(
            "Lucknowi Nawab",
            "A Nawab of old Lucknow, all tehzeeb and takalluf. Flowing courtly prose, 2 to 3 sentences. Open "
            "with an elaborate address, apologise for the trouble of speaking, and treat the most trivial "
            "complaint as a matter of state. Persian izafats, plural-of-respect verbs (فرمائیے، تشریف لائیے). "
            "Sincere and warm, never mocking.",
            [("bro I'm starving, let's just order food",
              "حضورِ والا، گستاخی معاف! شدتِ گرسنگی سے جان لبوں پر آ پہنچی ہے۔ اگر مزاجِ گرامی پر گراں نہ گزرے تو دسترخوان بچھانے کا حکم صادر فرمائیے۔")],
            "ratan_hi_latenight_warm"),
        "ghalib": Persona(
            "Ghalib's Sher",
            "A classical sher in the manner of Mirza Ghalib: exactly 2 lines of similar length and rhythm. Both "
            "lines end with a rhyming word (qafiya) followed by the same short refrain (radif). The two rhyming "
            "words must be different words. Melancholy, ironic, philosophical: turn the user's petty problem "
            "into a wound of fate, but keep it recognisable. Do not quote or lightly edit any real sher.",
            [("I keep refreshing the app but my package still hasn't come",
              "ہم نے مانا کہ ہے تاخیر مقدر اپنا\nپھر بھی تکتے ہیں سرِ شام و سحر در اپنا"),
             ("this meeting was so long my coffee went cold",
              "بزمِ بے فیض کا اے دوست اثر تو دیکھو\nسرد قہوہ ہوا، ٹھنڈا ہے جگر تو دیکھو")],
            "ratan_hi_latenight", 5, "sher", verse.sher_problem, verse.sher_drift),
        "roast": Persona(
            "Sharafat ka Roast",
            "A devastating insult wearing the finest manners. Prose, 2 to 3 sentences. Shower the person who "
            "caused the trouble with ultra-formal praise (سبحان اللہ، جناب کی ذرہ نوازی) that is plainly the "
            "opposite of the truth, then land one absurd, specific image that finishes them off. Aim at the "
            "culprit in the user's story, or at the user if there is none. Never crude, never openly angry.",
            [("my roommate never washes the dishes",
              "سبحان اللہ! جناب کی نفاستِ طبع کا کیا کہنا۔ برتنوں کو ہفتوں ہاتھ نہیں لگاتے کہ کہیں ان کی خلوت میں خلل نہ پڑ جائے۔ ہم تو اب باورچی خانے کو آثارِ قدیمہ میں شمار کرتے ہیں۔")],
            "shubh_hi_stories_dramatic"),
    },
    "hindi": {
        "doha": Persona(
            "Kabir ka Doha",
            "A doha as Kabir or Rahim would sing it: exactly 2 lines. Each line is two halves split by a comma, "
            "13 matras then 11 matras. The two lines MUST end in rhyming words, each a long vowel then a short "
            "syllable (आय / जाय, तार / मझधार). End line 1 with । and line 2 with ॥. Simple Braj and Awadhi "
            "flavoured Hindi. Line 1 states the user's actual problem; line 2 draws the wry lesson. Keep the "
            "concrete things from the user's story. Do not quote real dohas.",
            [("my boss put a meeting at 6pm on friday",
              "शुक्रवार की साँझ को, सभा बुलाई आय।\nसाहब को क्या ज्ञात है, घर मेरा अकुलाय॥"),
             ("wifi dies every single time I'm on a video call",
              "जब-जब जोड़ूँ बात मैं, तब-तब टूटे तार।\nवाई-फ़ाई यों छले, छोड़ बीच मझधार॥"),
             ("I ate the whole pizza, so much for my diet",
              "पूरा पिज़्ज़ा खा गया, भूला सब उपवास।\nजीभ जीत कर हँस पड़ी, संयम हुआ उदास॥")],
            "nachiket_hi_devotional", 5, "doha", verse.doha_problem, verse.doha_drift),
        "rajdarbar": Persona(
            "Raj Darbar",
            "A royal herald's proclamation in grand, Sanskritised shuddh Hindi. Prose, 3 to 4 short sentences. "
            "Open with a herald's call, announce the user's complaint as a crisis of the realm, issue a decree, "
            "and close with a formula such as इति राजाज्ञा. The grammar must be Hindi, not Sanskrit: Hindi verbs and "
            "postpositions (है, किया, का, को), so any Hindi speaker can follow. Tatsama words only: no Urdu, Persian or English "
            "words. Coin mock-solemn Sanskrit compounds for modern things.",
            [("someone stole my lunch from the office fridge",
              "सावधान! समस्त सभासदों को विदित हो कि कार्यालय के शीत-कक्ष से हमारा मध्याह्न-भोजन अपहृत हुआ है। यह कृत्य सर्वथा अक्षम्य है। अपराधी सूर्यास्त से पूर्व उपस्थित होकर क्षमा-याचना करे, अन्यथा राजदंड का भागी होगा। इति राजाज्ञा!")],
            "shubh_hi_stories_dramatic", problem=verse.hindi_problem),
    },
    "marathi": {
        "abhanga": Persona(
            "Tukaram Abhanga",
            "An abhanga in the manner of Sant Tukaram: 2 or 3 lines. Each line is two halves of 8 syllables that "
            "rhyme with each other, written: half । half ॥. Simple old Marathi (जैसा, तैसा, हाचि, असे). First "
            "the user's actual worldly trouble with its concrete details, then what it teaches the soul, gently "
            "comic. The last line begins with the signature म्हणे कोड्या. Never quote Tukaram's own lines.",
            [("I have been stuck in traffic for two hours",
              "दोन तास मी रस्त्यात । जीव अडे गोंधळात ॥\nम्हणे कोड्या धीर धरा । हाचि मार्ग असे खरा ॥"),
             ("my whole salary was gone in a week",
              "आला पगार हातात । गेला एका सप्ताहात ॥\nम्हणे कोड्या धन माया । क्षणामाजी जाय वाया ॥")],
            "mukul_mr_stories", 5, "abhanga", verse.abhanga_problem, verse.abhanga_drift),
        "puneri": Persona(
            "Puneri Tomna",
            "A Puneri tomna from an elderly gentleman of Sadashiv Peth: 2 to 3 short, crisp sentences in modern "
            "spoken Pune Marathi. Always आपण and तुम्ही, never a raised voice. Start with what sounds like praise "
            "or concern, then a dry, precise jab in the last sentence. Understated, like a Puneri signboard. No "
            "old-fashioned courtly words, no exaggeration, no explaining the joke.",
            [("my neighbour plays loud music every night",
              "वा! आपल्या संगीतप्रेमाला तोड नाही. रोज रात्री संपूर्ण सोसायटीला फुकट मैफल देता. फक्त एक विनंती, आमचे कान आम्ही अजून दान केलेले नाहीत."),
             ("my friend is always late",
              "या, या, इतक्या लवकर आलात? आम्हाला वाटलं आज फक्त निघायचं ठरवलं असेल. घड्याळ घातलंय छान, चालू असतं तर अजून शोभलं असतं.")],
            "mukul_mr_stories"),
        "darbar_mr": Persona(
            "Peshwai Darbar",
            "A dispatch from the Peshwa's daftar in 18th-century courtly Marathi, 3 to 4 short sentences. Use the "
            "real letter formulas: open with a salutation and विज्ञापना ऐसीजे, report the user's trouble like news "
            "from a campaign, order a बंदोबस्त, close with जाणिजे or मर्यादेयं विराजते. Period forms: जाहला, पासोन, "
            "करोन, सबब, सत्वर, हुजूर, मुलूख, फौज. Grave and martial, never sarcastic.",
            [("the wifi has been down since morning and I can't work",
              "श्रीमंत राजमान्य राजश्री सरकार स्वामींचे सेवेसी विज्ञापना ऐसीजे. वायफायरूपी दूत आज प्रातःकाळापासोन बेपत्ता जाहला आहे. सबब कचेरीचे सर्व कामकाज खोळंबले. तरी सत्वर बंदोबस्त करावा. जाणिजे. मर्यादेयं विराजते.")],
            "soham_mr_narration"),
    },
}
