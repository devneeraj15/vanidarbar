import verse


def test_real_dohas_scan_and_rhyme():
    for doha in (
        "बड़ा हुआ तो क्या हुआ, जैसे पेड़ खजूर।\nपंथी को छाया नहीं, फल लागे अति दूर॥",
        "बुरा जो देखन मैं चला, बुरा न मिलिया कोय।\nजो दिल खोजा आपना, मुझसे बुरा न कोय॥",
    ):
        assert verse.doha_drift(doha) <= 3
    assert verse.doha_problem("बड़ा हुआ तो क्या हुआ, जैसे पेड़ खजूर।\nपंथी को छाया नहीं, फल लागे अति दूर॥") is None


def test_non_rhyme_is_caught():
    assert verse.doha_problem("घर में मेरे काम है, कैसे जाऊँ आज।\nबॉस बुलाए शाम को, मन में भारी बोझ॥")


def test_sher_with_refrain():
    assert verse.sher_problem("ہم نے مانا کہ ہے تاخیر مقدر اپنا\nپھر بھی تکتے ہیں سرِ شام و سحر در اپنا") is None
    assert verse.sher_problem("ہم نے مانا کہ ہے تاخیر مقدر اپنا\nپھر بھی تکتے ہیں سرِ شام و سحر گھر میرا")


def test_abhanga():
    good = "जे का रंजले गांजले । त्यासी म्हणे जो आपुले ॥\nम्हणे कोड्या धीर धरा । हाचि मार्ग असे खरा ॥"
    assert verse.abhanga_problem(good) is None
    assert verse.abhanga_drift(good) == 0
    assert verse.abhanga_problem(good.replace("कोड्या", "तुका"))


def test_sanskrit_is_not_hindi():
    assert verse.hindi_problem("सावधान! भोजन अपहृत हुआ है। इति राजाज्ञा!") is None
    assert verse.hindi_problem("सर्वे श्रोतारः श्रृण्वन्तु, शुल्कं समर्पितम्। इति राजाज्ञा!")
