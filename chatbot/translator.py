import re

ROMAN_HINDI_MARKERS = {
    "kya", "kaise", "kaun", "kahan", "kab", "kyu", "kyon", "kitna", "kitni",
    "batao", "batado", "btao", "dikhao", "dikha", "dikha do", "dikado",
    "chahiye", "chaiye", "hai", "hain", "mera", "meri", "mere", "mujhe",
    "mujhko", "samjhao", "samjha", "kholna", "kripya", "kripiya",
    "pleaseji", "karna", "karni", "milta", "milti", "hoga", "hogi", "kon",
    "konsa", "kaunsa", "kabse", "nahi", "kya hai", "bata do", "dikha do",
    "namaste", "namaskar", "shukriya", "dhanyavad", "dhanyawad", "kaise ho", "kya haal",
}

ROMAN_PUNJABI_MARKERS = {
    "kiven", "kidda", "kiddan", "kiwe", "ki haal", "haal chaal", "tusi", "tuhada",
    "tuhadi", "tuhanu", "sanu", "dasso", "daso", "daso ji", "kholo",
    "vekhao", "vekhna", "vekh", "baare", "bare", "veerji", "hanji", "layi",
    "lai", "vich", "kithon", "keda", "kehda", "kehri", "kehde", "kehdi", "kehda hai",
    "kadon", "kado", "kithe", "kithe hai", "kithe aa", "mainu", "menu", "chahidi", "chahida",
    "honi", "chahidi aa", "honi chahidi", "honi chahidi aa", "karaan", "karan", "kiven karaan",
    "pata", "milde", "rab rakha", "gal", "da timetable", "de bare", "di timetable",
    "di details", "da result", "di fee", "di notice", "da notice", "kinni aa", "kinna", "kinni", "kinne",
    "saaf saaf", "saaf-saaf", "sat sri akal", "satsriakal", "sasrikaal", "dhanwad", "dhannwad",
}

HINGLISH_HINTS = {
    "admission", "fees", "hostel", "timetable", "result", "notice", "portal",
    "department", "faculty", "hod", "principal", "calendar", "holiday",
    "exam", "examinations", "makeup", "revaluation", "syllabus", "attendance",
}

MULTILINGUAL_REPLACEMENTS = [
    (r"\btime[\s-]*table\b", " timetable "),
    (r"\bclass[\s-]*routine\b", " timetable "),
    (r"\bclass[\s-]*schedule\b", " timetable "),
    (r"\bperiod[\s-]*table\b", " timetable "),
    (r"\b(?:time\s*tabel|timetbl|shedule|schedul|scedule)\b", " timetable "),
    (r"\b(?:libary|librari|libray|librery|libraray)\b", " library "),
    (r"\b(?:timming|timmings|timin|timeings)\b", " timing "),
    (r"\bwhat\s+timing\s+(?:is\s+)?(?:the\s+)?(?:college\s+)?library\s+open\b", " library timing "),
    (r"\b(?:when|what\s+time)\s+(?:does\s+)?(?:the\s+)?library\s+(?:open|close)\b", " library timing "),
    (r"\blibrary\s*(?:timing|hours|schedule|timings)\b", " library timing "),
    (r"\b(?:hotal|hostal|hostle|hsotel|hostelz)\b", " hostel "),
    (r"\b(?:admisn|admissn|adimission|admisison|admisson|addmission)\b", " admission "),
    (r"\b(?:principul|prinsipal|princpal|principle)\b", " principal "),
    (r"\b(?:profeser|proffesor|profecer|proffeser)\b", " professor "),
    (r"\b(?:faclety|faclty|faculity)\b", " faculty "),
    (r"\b(?:placment|placments|plsmnt)\b", " placement "),
    (r"\b(?:bonafid|bonafied|bona\s*fide)\b", " bonafide "),
    (r"\b(?:certifcate|crtificate|certifacation)\b", " certificate "),
    (r"\b(?:cantin|cantean|centeen)\b", " canteen "),
    (r"\b(?:cafetaria|cafetiria)\b", " cafeteria "),
    (r"\bc\s*\.?\s*s\s*\.?\s*e\b", " cse "),
    (r"\be\s*\.?\s*c\s*\.?\s*e\b", " ece "),
    (r"\be\s*\.?\s*e\b", " ee "),
    (r"\bi\s*\.?\s*t\b", " it "),
    (r"\bc\s*\.?\s*e\b", " ce "),
    (r"\bm\s*\.?\s*e\b", " me "),
    (r"\bb\s*\.?\s*tech\b", " btech "),
    (r"\bm\s*\.?\s*tech\b", " mtech "),
    (r"\bb\s*\.?\s*c\s*\.?\s*a\b", " bca "),
    (r"\bm\s*\.?\s*c\s*\.?\s*a\b", " mca "),
    (r"\bg\s*\.?\s*n\s*\.?\s*d\s*\.?\s*e\s*\.?\s*c\b", " gndec "),
    (r"\bg\s*\.?\s*n\s*\.?\s*e\b", " gne "),
    (r"\bmech\b", " mechanical "),
    (r"\bfeez\b", " fees "),
    (r"\bfee[\s-]*structure\b", " fees "),
    (r"\bexamz\b", " exams "),
    (r"\bexaminations\b", " exam "),
    (r"\bdate[\s-]*h?see?t\b", " datesheet "),
    (r"\bdatesheets?\b", " datesheet "),
    (r"\bdatehseets?\b", " datesheet "),
    (r"\bdatsheet\b", " datesheet "),
    (r"\bmse[\s-]*(?:1|i)\b", " mse-1 datesheet exam "),
    (r"\bmse[\s-]*(?:2|ii)\b", " mse-2 datesheet exam "),
    (r"\bmse\b", " mse datesheet exam "),
    (r"\bmst[\s-]*(?:1|i)\b", " mst-1 datesheet exam "),
    (r"\bmst[\s-]*(?:2|ii)\b", " mst-2 datesheet exam "),
    (r"\bmst\b", " mst datesheet exam "),
    (r"\bmid[\s-]*sem(?:ester)?\b", " mse datesheet exam "),
    (r"\bsyll?bus\b", " syllabus "),
    (r"\bsylabus\b", " syllabus "),
    (r"\bcalender\b", " calendar "),
    (r"\bmake[\s-]*up\b", " makeup "),
    (r"\bprincipal\s+name\b", " principal info "),
    (r"\bteacher[\s-]*timetable\b", " teacher timetable "),
    (r"\bfaculty[\s-]*timetable\b", " teacher timetable "),
    (r"\bteachers[\s-]*schedule\b", " teacher timetable "),
    (r"\bmadam[\s-]*timetable\b", " teacher timetable "),
    (r"\bsir[\s-]*timetable\b", " teacher timetable "),
    (r"\bhod\s+kon\b", " hod kaun "),
    (r"\bkon\b", " kaun "),
    (r"\bkonsa\b", " kaunsa "),
    (r"\bbtao\b", " batao "),
    (r"\bbtado\b", " bata do "),
    (r"\bdikado\b", " dikha do "),
    (r"\bdikhaado\b", " dikha do "),
    (r"\bplz\b", " please "),
    (r"\bpls\b", " please "),
    (r"\bdept\b", " department "),
    (r"\buni\b", " university "),
    (r"\bcafeteria\b", " canteen "),
    (r"\bcanteen\b", " canteen "),
    (r"\bopen[\s-]*air[\s-]*theatre\b", " oat "),
    (r"\bopen[\s-]*air[\s-]*theater\b", " oat "),
    (r"\boat\b", " oat "),
    (r"\bsre\b", " sre exam "),
    (r"\bsikh[\s-]*religion[\s-]*exam(?:ination)?\b", " sre exam "),
    (r"\bsports[\s-]*department\b", " sports department "),
    (r"\bsports[\s-]*complex\b", " sports department "),
    (r"\bdocuments?\b", " documents "),
    (r"\bdoc(?:ument)?s?\b", " documents "),
    # Indic Admissions
    (r"(?<!\S)(?:ਦਾਖਲਾ|ਦਾਖਲੇ|ਦਾਖ਼ਲਾ|ਦਾਖ਼ਲੇ|ਦਾਖਲਾ ਪ੍ਰਕਿਰਿਆ|ਐਡਮਿਸ਼ਨ|ਐਡਮਿਸ਼ਨਾਂ|ਦਾਖਲੇ ਦੀ ਮਿਤੀ)(?!\S)", " admission "),
    (r"(?<!\S)(?:दाखिला|दाखिले|प्रवेश|एडमिशन|एडमिशन प्रक्रिया)(?!\S)", " admission "),
    (r"(?<!\S)(?:ਯੋਗਤਾ|ਐਲੀਜੀਬਿਲਿਟੀ|पात्रता|योग्यता)(?!\S)", " eligibility "),
    (r"(?<!\S)(?:ਦਸਤਾਵੇਜ਼|ਦਸਤਾਵੇਜ|ਕਾਗਜ਼ਾਤ|दस्तावेज|दस्तावेज़)(?!\S)", " documents "),
    (r"(?<!\S)(?:ਕੌਂਸਲਿੰਗ|ਕਾਉਂਸਲਿੰਗ|काउंसलिंग)(?!\S)", " counselling "),
    (r"(?<!\S)(?:ਅਰਜ਼ੀ|ਅਪਲਾਈ|ਆਵੇਦਨ|आवेदन)(?!\S)", " apply "),

    # Indic Hostels & Mess
    (r"(?<!\S)(?:ਹੋਸਟਲ|ਹੌਸਟਲ|ਹੋਸਟਲਾਂ|ਹੌਸਟਲਾਂ)(?!\S)", " hostel "),
    (r"(?<!\S)(?:हॉस्टल|होस्टल|छात्रावास)(?!\S)", " hostel "),
    (r"(?<!\S)(?:ਗਰਲਜ਼|ਗਰਲਸ|ਕੁੜੀਆਂ)(?!\S)", " girls "),
    (r"(?<!\S)(?:गर्ल्स|लड़कियों?)(?!\S)", " girls "),
    (r"(?<!\S)(?:ਬੁਆਏਜ਼|ਬੁਆਇਜ਼|ਮੁੰਡਿਆਂ|ਮੁੰਡੇ)(?!\S)", " boys "),
    (r"(?<!\S)(?:बॉयज|बॉयज़|लड़कों?)(?!\S)", " boys "),
    (r"(?:ਗਰਲਜ਼|ਗਰਲਸ|ਕੁੜੀਆਂ)\s*(?:ਦੇ|ਦਾ|ਦੀ)?\s*(?:ਹੋਸਟਲ|ਹੌਸਟਲ)", " girls hostel "),
    (r"(?:ਬੁਆਏਜ਼|ਬੁਆਇਜ਼|ਮੁੰਡਿਆਂ|ਮੁੰਡੇ)\s*(?:ਦੇ|ਦਾ|ਦੀ)?\s*(?:ਹੋਸਟਲ|ਹੌਸਟਲ)", " boys hostel "),
    (r"(?:गर्ल्स|लड़कियों?)\s*(?:का|के|की)?\s*(?:हॉस्टल|होस्टल|छात्रावास)", " girls hostel "),
    (r"(?:बॉयज|बॉयज़|लड़कों?)\s*(?:का|के|की)?\s*(?:हॉस्टल|होस्टल|छात्रावास)", " boys hostel "),
    (r"(?<!\S)(?:ਵਾਰਡਨ|ਚੀਫ ਵਾਰਡਨ|ਕੇਅਰਟੇਕਰ|वार्डन|चीफ वार्डन|केयरटेकर)(?!\S)", " warden "),
    (r"(?<!\S)(?:ਮੈਸ|ਮੈੱਸ|ਮੈਸ ਦਾ ਖਾਣਾ|ਮੈਸ ਬਿੱਲ|ਮੈਸ ਚਾਰਜਿਸ|ਮੈੱਸ ਫੀਸ|ਮੈਸ ਫੀਸ|ਮੇਸ|ਮੇੱਸ|ਮੇਸ ਦਾ ਖਾਣਾ|ਮੇਸ ਬਿੱਲ|ਮੇਸ ਚਾਰਜਿਸ|ਮੇਸ ਫੀਸ|ਮੇੱਸ ਫੀਸ|ਰੋਟੀ|ਭੋਜਨ|मेस|मैस)(?!\S)", " mess "),
    (r"(?<!\S)(?:ਕਮਰਾ|ਕਮਰੇ|ਰੂਮ|कमरा|कमरे|रूम)(?!\S)", " room "),

    # Indic Fees & Scholarships
    (r"(?<!\S)(?:ਫੀਸ|ਫੀਸਾਂ|ਕਾਲਜ ਫੀਸ|ਸਮੈਸਟਰ ਫੀਸ|ਫੀਸ ਸਟ੍ਰਕਚਰ|फीस|शुल्क)(?!\S)", " fees "),
    (r"(?<!\S)(?:ਵਜ਼ੀਫ਼ਾ|ਵਜੀਫਾ|ਸਕਾਲਰਸ਼ਿਪ|ਸਕਾਲਰਸ਼ਿਪਾਂ|छात्रवृत्ति|स्कॉलरशिप)(?!\S)", " scholarship "),
    (r"(?<!\S)(?:ਪੋਸਟ\s*ਮੈਟ੍ਰਿਕ|ਪੀ\s*ਐਮ\s*ਐਸ|ਪੋਸਟ ਮੈਟ੍ਰਿਕ ਸਕਾਲਰਸ਼ਿਪ|पोस्ट\s*मैट्रिक)(?!\S)", " pms scholarship "),
    (r"(?<!\S)(?:ਟੀ\s*ਐਫ\s*ਡਬਲਯੂ|ਟਿਊਸ਼ਨ\s*ਫੀਸ\s*ਵੇਵਰ|फीस माफी)(?!\S)", " fee waiver "),

    # Indic Examinations, Datesheets, Results & Syllabus
    (r"(?<!\S)(?:ਡੇਟ\s*ਸ਼ੀਟ|ਡੇਟਸ਼ੀਟ|ਡੇਟ\s*ਸੀਟ|ਡੇਟਸੀਟ|ਡੇਟ-ਸ਼ੀਟ|डेट\s*शीट|डेटशीट)(?!\S)", " datesheet "),
    (r"(?<!\S)(?:ਇਮਤਿਹਾਨ|ਪਰੀਖਿਆ|ਪ੍ਰੀਖਿਆ|ਪੇਪਰ|ਪ੍ਰੀਖਿਆਵਾਂ|इम्तिहान|परीक्षा|परीक्षाएं)(?!\S)", " exam "),
    (r"(?<!\S)(?:ਐਮ\s*ਐਸ\s*ਈ|ਐਮਐਸਈ|ਐਮ\s*ਐਸ\s*ਟੀ|ਐਮਐਸਟੀ|ਮਿਡ\s*ਸੈਮ|ਮਿਡ\s*ਸਮੈਸਟਰ|मिड\s*सेम)(?!\S)", " mse "),
    (r"(?<!\S)(?:ਐਡਮਿਟ\s*ਕਾਰਡ|ਰੋਲ\s*ਨੰਬਰ\s*ਸਲਿੱਪ|एडमिट\s*कार्ड)(?!\S)", " admit card "),
    (r"(?<!\S)(?:ਰੀ[\s-]*ਇਵੈਲੂਏਸ਼ਨ|ਰੀ[\s-]*ਚੈਕਿੰਗ|ਰੀਵੈਲੂਏਸ਼ਨ|ਮੁੜ\s*ਮੁਲਾਂਕਣ|ਰੀਚੈਕਿੰਗ|रीएवैल्यूएशन|पुनर्मूल्यांकन)(?!\S)", " re-evaluation "),
    (r"(?<!\S)(?:ਫੋਨ\s*ਨੰਬਰ|ਮੋਬਾਈਲ\s*ਨੰਬਰ|ਸੰਪਰਕ\s*ਨੰਬਰ|ਦਾ\s*ਨੰਬਰ|ਫੋਨ|ਸੰਪਰਕ|फोन\s*नंबर|मोबाइल\s*नंबर|संपर्क)(?!\S)", " contact "),
    (r"(?<!\S)(?:ਰੋਲ\s*ਨੰਬਰ|ਕਮਰਾ\s*ਨੰਬਰ|ਰੂਮ\s*ਨੰਬਰ)(?!\S)", " number "),
    (r"(?<!\S)(?:ਕਿੰਨੇ\s*ਨੰਬਰ|ਕੁੱਲ\s*ਨੰਬਰ|ਪ੍ਰੀਖਿਆ\s*ਅੰਕ)(?!\S)", " result "),
    (r"(?<!\S)(?:ਨਤੀਜਾ|ਨਤੀਜੇ|ਰਿਜ਼ਲਟ|ਰਿਜਲਟ|ਅੰਕ|परिणाम|रिजल्ट)(?!\S)", " result "),
    (r"(?<!\S)(?:ਸਿਲੇਬਸ|ਪਾਠਕ੍ਰਮ|ਸਿਲੇਬਸਾਂ|ਨੋਟਸ|ਪੜ੍ਹਾਈ|सिलेबस|पाठ्यक्रम)(?!\S)", " syllabus "),
    (r"(?<!\S)(?:ਪਿਛਲੇ\s*ਸਾਲ\s*ਦੇ\s*ਪੇਪਰ|ਪੁਰਾਣੇ\s*ਪੇਪਰ|ਪ੍ਰਸ਼ਨ\s*ਪੱਤਰ|पुराने\s*पेपर)(?!\S)", " previous papers "),

    # Indic Placements & Training
    (r"(?<!\S)(?:ਪਲੇਸਮੈਂਟ|ਪਲੇਸਮੈਂਟਾਂ|ਪਲੇਸਮੈਂਟ ਸੈੱਲ|ਨੌਕਰੀ|ਪੈਕੇਜ|ਸਭ ਤੋਂ ਵੱਧ ਪੈਕੇਜ|ਪਲੇਸਮੈਂਟ ਰਿਕਾਰਡ|प्लेसमेंट)(?!\S)", " placements "),
    (r"(?<!\S)(?:ਟ੍ਰੇਨਿੰਗ|ਸਿਖਲਾਈ|ਇੰਟਰਨਸ਼ਿਪ|ਟ੍ਰੇਨਿੰਗ ਐਂਡ ਪਲੇਸਮੈਂਟ|ट्रेनिंग|इंटर्नशिप)(?!\S)", " training "),
    (r"(?<!\S)(?:ਟੀ\s*ਐਂਡ\s*ਪੀ|ਟੀ\s*ਐਨ\s*ਪੀ|ਟੀਐਂਡਪੀ|ਟੀਐਨਪੀ)(?!\S)", " tnp "),

    # Indic Principal, Leadership & Departments
    (r"(?<!\S)(?:ਪ੍ਰਿੰਸੀਪਲ|ਪ੍ਰਿੰਸੀਪਲ ਸਾਹਿਬ|ਪ੍ਰਿੰਸੀਪਲ ਕੌਣ|ਪ੍ਰਿੰਸੀਪਲ ਦਾ ਨੰਬਰ|ਡਾਇਰੈਕਟਰ|प्रिंसिपल|प्राचार्य)(?!\S)", " principal "),
    (r"(?<!\S)(?:ਐਚ\s*ਓ\s*ਡੀ|ਐਚਓਡੀ|ਵਿਭਾਗ\s*ਮੁਖੀ|ਵਿਭਾਗ\s*ਦਾ\s*ਮੁਖੀ|ਮੁਖੀ|एचओडी|विभागाध्यक्ष)(?!\S)", " hod "),
    (r"(?<!\S)(?:ਡਿਪਾਰਟਮੈਂਟ|ਵਿਭਾਗ|विभाग|डिपार्टमेंट)(?!\S)", " department "),
    (r"(?<!\S)(?:ਕੰਪਿਊਟਰ\s*ਸਾਇੰਸ|ਸੀ\s*ਐਸ\s*ਈ|ਸੀਐਸਈ|कंप्यूटर\s*साइंस|सीएसई)(?!\S)", " cse "),
    (r"(?<!\S)(?:ਇਲੈਕਟ੍ਰਾਨਿਕਸ|ਈ\s*ਸੀ\s*ਈ|ਈਸੀਈ|इलेक्ट्रॉनिक्स|ईसीई)(?!\S)", " ece "),
    (r"(?<!\S)(?:ਇਲੈਕਟ੍ਰੀਕਲ|ਈ\s*ਈ|ਈਈ|इलेक्ट्रिकल|ईई)(?!\S)", " ee "),
    (r"(?<!\S)(?:ਇਨਫਰਮੇਸ਼ਨ\s*ਟੈਕਨਾਲੋਜੀ|ਆਈ\s*ਟੀ|ਆਈਟੀ|आईटी)(?!\S)", " it "),
    (r"(?<!\S)(?:ਸਿਵਲ|ਸਿਵਲ\s*ਇੰਜੀਨੀਅਰਿੰਗ|सिविल)(?!\S)", " civil "),
    (r"(?<!\S)(?:ਮਕੈਨੀਕਲ|ਮਕੈਨੀਕਲ\s*ਇੰਜੀਨੀਅਰਿੰਗ|मैकेनिकल)(?!\S)", " mechanical "),

    # Indic Library & Campus Amenities
    (r"(?<!\S)(?:ਲਾਇਬ੍ਰੇਰੀ|ਲਾਇਬਰੇਰੀ|ਪੁਸਤਕਾਲਾ|ਕਿਤਾਬਾਂ|ਕਿਤਾਬ|लाइब्रेरी|पुस्तकालय|किताबें)(?!\S)", " library "),
    (r"(?<!\S)(?:ਕੰਟੀਨ|ਕੈਂਟੀਨ|ਕੈਫੇ|ਕੈਫੇਟੇਰੀਆ|कैंटीन|कैफे)(?!\S)", " canteen "),
    (r"(?<!\S)(?:ਸਪੋਰਟਸ|ਖੇਡਾਂ|ਖੇਡ\s*ਵਿਭਾਗ|ਖੇਡ\s*ਮੈਦਾਨ|ਗਰਾਊਂਡ|ਜਿੰਮ|ਸਵਿਮਿੰਗ\s*ਪੂਲ|स्पोर्ट्स|खेल|जिम)(?!\S)", " sports department "),
    (r"(?<!\S)(?:ਡਿਸਪੈਂਸਰੀ|ਹਸਪਤਾਲ|ਦਵਾਈ|ਡਾਕਟਰ|ਐਂਬੂਲੈਂਸ|डिस्पेंसरी|अस्पताल)(?!\S)", " dispensary "),
    (r"(?<!\S)(?:ਓ\s*ਏ\s*ਟੀ|ਓਏਟੀ|ਖੁੱਲ੍ਹਾ\s*ਮੰਚ|ਓਪਨ\s*ਏਅਰ\s*ਥੀਏਟਰ|ओपन\s*एयर\s*थिएटर)(?!\S)", " oat "),
    (r"(?<!\S)(?:ਸਿੱਖ\s*ਰਿਲੀਜਨ\s*ਐਗਜ਼ਾਮ|ਐਸ\s*ਆਰ\s*ਈ|ਐਸਆਰਈ|सिख\s*रिलीजन)(?!\S)", " sre exam "),
    (r"(?<!\S)(?:ਬੈਂਕ|ਏ\s*ਟੀ\s*ਐਮ|ਏਟੀਐਮ|ਡਾਕਖਾਨਾ|ਪੋਸਟ\s*ਆਫਿਸ)(?!\S)", " bank "),

    # Indic Attendance, Calendar, Notices & Certificates
    (r"(?<!\S)(?:ਹਾਜ਼ਰੀ|ਹਾਜਰੀ|ਹਾਜ਼ਰੀ\s*ਦੀ\s*ਘਾਟ|ਸ਼ਾਰਟੇਜ|ਡੀਟੇਨ|ਡੀਟੈਂਸ਼ਨ|हाजिरी|उपस्थिति|शॉर्टेज|डिटेन)(?!\S)", " attendance "),
    (r"(?<!\S)(?:ਕੈਲੰਡਰ|ਅਕਾਦਮਿਕ\s*ਕੈਲੰਡਰ|ਛੁੱਟੀਆਂ|ਛੁੱਟੀ|कैलेंडर|छुट्टियां|अवकाश)(?!\S)", " calendar "),
    (r"(?<!\S)(?:ਨੋਟਿਸ|ਨੋਟਿਸ\s*ਬੋਰਡ|ਸਰਕੂਲਰ|नोटिस|सर्कुलर)(?!\S)", " notice "),
    (r"(?<!\S)(?:ਸਰਟੀਫਿਕੇਟ|ਬੋਨਾਫਾਈਡ|ਕਰੈਕਟਰ\s*ਸਰਟੀਫਿਕੇਟ|ਡਿਗਰੀ|ਸਰਟੀਫਿਕੇਟਾਂ|सर्टिफिकेट|बोनाफाइड)(?!\S)", " certificates "),

    # Indic Timetables (Hindi & Punjabi)
    (r"(?<!\S)(?:ਟਾਈਮ\s*ਟੇਬਲ|ਟਾਈਮਟੇਬਲ|ਸਮਾਂ\s*ਸਾਰਣੀ|ਸਮਾਸਾਰਣੀ)(?!\S)", " timetable "),
    (r"(?<!\S)(?:टाइम\s*टेबल|टाइमटेबल|समय\s*सारिणी|समयसारिणी)(?!\S)", " timetable "),
    (r"(?<!\S)(?:ਸ਼ਡਿਊਲ|ਸ਼ੈਡਿਊਲ|ਸ਼ਡਿਯੂਲ|ਸਡਿਊਲ|ਸ਼ੈਡਿਉਲ|ਸ਼ੈਡੂਲ|शेड्यूल|शैड्यूल|शेड्युल)(?!\S)", " timetable "),
    (r"(?<!\S)(?:ਟੀਚਰ|ਅਧਿਆਪਕ|ਫੈਕਲਟੀ)\s*(?:ਟਾਈਮ\s*ਟੇਬਲ|ਟਾਈਮਟੇਬਲ|ਸ਼ਡਿਊਲ|ਸ਼ੈਡਿਊਲ)(?!\S)", " teacher timetable "),
    (r"(?<!\S)(?:टीचर|शिक्षक|फैकल्टी)\s*(?:टाइम\s*टेबल|टाइमटेबल|समयसारिणी|शेड्यूल)(?!\S)", " teacher timetable "),

    # Indic Faculty Titles
    (r"(?<!\S)(?:ਪ੍ਰੋਫੈਸਰ|ਪ੍ਰੋ\.|ਪ੍ਰੋ|प्रोफेसर|प्रो\.|प्रो)(?!\S)", " prof "),
    (r"(?<!\S)(?:ਡਾਕਟਰ|ਡਾ\.|ਡਾ|डॉक्टर|डा\.|डा)(?!\S)", " dr "),
    (r"(?<!\S)(?:ਅਧਿਆਪਕ|ਟੀਚਰ|शिक्षक|टीचर)(?!\S)", " teacher "),

    # Indic CSE Faculty Names (Gurmukhi & Devanagari)
    (r"(?<!\S)(?:ਕਮਲਦੀਪ\s*ਕੌਰ|ਕਮਲਦੀਪ|कमलदीप\s*कौर|कमलदीप)(?!\S)", " kamaldeep kaur "),
    (r"(?<!\S)(?:ਪਰਮਿੰਦਰ\s*ਸਿੰਘ|ਪਰਮਿੰਦਰ|परमिंदर\s*सिंह|परमिंदर)(?!\S)", " parminder singh "),
    (r"(?<!\S)(?:ਕਿਰਨ\s*ਜਯੋਤੀ|ਕਿਰਨਜਯੋਤੀ|ਕਿਰਨ\s*ਜੋਤੀ|ਕਿਰਨਜੋਤੀ|ਕਿਰਨ|किरण\s*ज्योति|किरणज्योति|किरण)(?!\S)", " kiran jyoti "),
    (r"(?<!\S)(?:ਵਿਵੇਕ\s*ਥਾਪਰ|ਵਿਵੇਕ|विवेक\s*थापर|विवेक)(?!\S)", " vivek thapar "),
    (r"(?<!\S)(?:ਜਸਬੀਰ\s*ਸਿੰਘ\s*ਸੈਣੀ|ਜਸਬੀਰ\s*ਸਿੰਘ|ਜਸਬੀਰ\s*ਸੈਣੀ|ਜਸਬੀਰ|जसबीर\s*सिंह\s*सैनी|जसबीर\s*सिंह|जसबीर)(?!\S)", " jasbir singh saini "),
    (r"(?<!\S)(?:ਅਮਨਪ੍ਰੀਤ\s*ਸਿੰਘ\s*ਬਰਾੜ|ਅਮਨਪ੍ਰੀਤ\s*ਸਿੰਘ|ਅਮਨਪ੍ਰੀਤ\s*ਬਰਾੜ|ਅਮਨਪ੍ਰੀਤ|अमनप्रीत\s*सिंह\s*बराड़|अमनप्रीत\s*सिंह|अमनप्रीत)(?!\S)", " amanpreet singh brar "),
    (r"(?<!\S)(?:ਅਮਨਦੀਪ\s*ਕੌਰ\s*ਸੋਹਲ|ਅਮਨਦੀਪ\s*ਕੌਰ|ਅਮਨਦੀਪ\s*ਸੋਹਲ|ਅਮਨਦੀਪ|अमनदीप\s*कौर\s*सोहल|अमनदीप\s*कौर|अमनदीप)(?!\S)", " amandeep kaur sohal "),
    (r"(?<!\S)(?:ਮਨਜੋਤ\s*ਕੌਰ\s*ਗਿੱਲ|ਮਨਜੋਤ\s*ਕੌਰ|ਮਨਜੋਤ\s*ਗਿੱਲ|ਮਨਜੋਤ|मनजोत\s*कौर\s*गिल|मनजोत\s*कौर|मनजोत)(?!\S)", " manjot kaur gill "),
    (r"(?<!\S)(?:ਪ੍ਰਿਯੰਕਾ\s*ਅਰੋੜਾ|ਪ੍ਰਿਅੰਕਾ\s*ਅਰੋੜਾ|ਪ੍ਰਿਯੰਕਾ|ਪ੍ਰਿਅੰਕਾ|प्रियंका\s*अरोड़ा|प्रियंका)(?!\S)", " priyanka arora "),
    (r"(?<!\S)(?:ਦਲਜੀਤ\s*ਸਿੰਘ|ਦਲਜੀਤ|दलजीत\s*सिंह|दलजीत)(?!\S)", " daljit singh "),
    (r"(?<!\S)(?:ਇੰਦਰਜੀਤ\s*ਸਿੰਘ|ਇੰਦਰਜੀਤ|इंद्रजीत\s*सिंह|इंद्रजीत)(?!\S)", " inderjit singh "),
    (r"(?<!\S)(?:ਮਨਪ੍ਰੀਤ\s*ਕੌਰ\s*ਮੰਡ|ਮਨਪ੍ਰੀਤ\s*ਕੌਰ|ਮਨਪ੍ਰੀਤ\s*ਮੰਡ|ਮਨਪ੍ਰੀਤ|मनप्रीत\s*कौर\s*मंड|मनप्रीत\s*कौर|मनप्रीत)(?!\S)", " manpreet kaur mand "),
    (r"(?<!\S)(?:ਡਾਇਨਾ\s*ਨਾਗਪਾਲ|ਡਾਇਨਾ|डायना\s*नागपाल|डायना)(?!\S)", " diana nagpal "),
    (r"(?<!\S)(?:ਹਰਦੀਪ\s*ਸਿੰਘ\s*ਕੰਗ|ਹਰਦੀਪ\s*ਸਿੰਘ|ਹਰਦੀਪ\s*ਕੰਗ|ਹਰਦੀਪ|हरदीप\s*सिंह\s*कंग|हरदीप\s*सिंह|हरदीप)(?!\S)", " hardeep singh kang "),
    (r"(?<!\S)(?:ਗੋਲਡਨਦੀਪ\s*ਕੌਰ|ਗੋਲਡਨਦੀਪ|गोल्डनदीप\s*कौर|गोल्डनदीप)(?!\S)", " goldendeep kaur "),
    (r"(?<!\S)(?:ਹਰਕੋਮਲਪ੍ਰੀਤ\s*ਕੌਰ|ਹਰਕੋਮਲਪ੍ਰੀਤ|हरकोमलप्रीत\s*कौर|हरकोमलप्रीत)(?!\S)", " harkomalpreet kaur "),
    (r"(?<!\S)(?:ਸਤਿੰਦਰਪਾਲ\s*ਸਿੰਘ|ਸਤਿੰਦਰਪਾਲ|सतिंदरपाल\s*सिंह|सतिंदरपाल)(?!\S)", " satinderpal singh "),
    (r"(?<!\S)(?:ਜਸਵੰਤ\s*ਸਿੰਘ\s*ਤੌੜ|ਜਸਵੰਤ\s*ਸਿੰਘ|ਜਸਵੰਤ\s*ਤੌੜ|ਜਸਵੰਤ|जसवंत\s*सिंह\s*तौर|जसवंत\s*सिंह|जसवंत)(?!\S)", " jaswant singh taur "),
    (r"(?<!\S)(?:ਪ੍ਰੀਤਕਮਲ\s*ਸਿੰਘ|ਪ੍ਰੀਤ\s*ਕਮਲ\s*ਸਿੰਘ|ਪ੍ਰੀਤਕਮਲ|ਪ੍ਰੀਤ\s*ਕਮਲ|प्रीतकमल\s*सिंह|प्रीतकमल)(?!\S)", " preetkamal singh "),
    (r"(?<!\S)(?:ਹਰਮਿੰਦਰ\s*ਕੌਰ|ਹਰਮਿੰਦਰ|हरमिंदर\s*कौर|हरमिंदर)(?!\S)", " harminder kaur "),
    (r"(?<!\S)(?:ਕਵਲਜੀਤ\s*ਕੌਰ|ਕੰਵਲਜੀਤ\s*ਕੌਰ|ਕਵਲਜੀਤ|कवलजीत\s*कौर|कवलजीत)(?!\S)", " kawaljeet kaur "),
    (r"(?<!\S)(?:ਸਤਵਿੰਦਰਜੀਤ\s*ਕੌਰ|ਸਤਵਿੰਦਰਜੀਤ|सतविंदरजीत\s*कौर|सतविंदरजीत)(?!\S)", " satwinderjit kaur "),
    (r"(?<!\S)(?:ਅਕਸ਼ੈ\s*ਗਿਰਧਰ|ਅਕਸ਼ੇ\s*ਗਿਰਧਰ|ਅਕਸ਼ੈ|ਅਕਸ਼ੇ|अक्षय\s*गिरधर|अक्षय)(?!\S)", " akshay girdhar "),
    (r"(?<!\S)(?:ਸਚਿਨ\s*ਬੱਗਾ|ਸਚਿਨ|सचिन\s*बग्गा|सचिन)(?!\S)", " sachin bagga "),
    (r"(?<!\S)(?:ਜਸਦੀਪ\s*ਕੌਰ|ਜਸਦੀਪ|जसदीप\s*कौर|जसदीप)(?!\S)", " jasdeep kaur "),
    (r"(?<!\S)(?:ਜੈਸਮੀਨ\s*ਕੌਰ|ਜੈਸਮੀਨ|ਜੈਸਮਿਨ|जैस्मीन\s*कौर|जैस्मीन)(?!\S)", " jasmine kaur "),
    (r"(?<!\S)(?:ਕਪਿਲ\s*ਸ਼ਰਮਾ|ਕਪਿਲ|कपिल\s*शर्मा|कपिल)(?!\S)", " kapil sharma "),
    (r"(?<!\S)(?:ਅਮਿਤ\s*ਜੈਨ|ਅਮਿਤ|अमित\s*जैन|अमित)(?!\S)", " amit jain "),
    (r"(?<!\S)(?:ਕੁਲਜੀਤ\s*ਕੌਰ|ਕੁਲਜੀਤ|कुलजीत\s*कौर|कुलजीत)(?!\S)", " kuljit kaur "),
    (r"(?<!\S)(?:ਸੀਤਾ\s*ਰਾਣੀ|ਸੀਤਾ|सीता\s*रानी|सीता)(?!\S)", " sita rani "),
    (r"(?<!\S)(?:ਲਖਵੀਰ\s*ਕੌਰ|ਲਖਵੀਰ|लखवीर\s*कौर|लखवीर)(?!\S)", " lakhvir kaur "),
    (r"(?<!\S)(?:ਮਨਿੰਦਰ\s*ਕੌਰ|ਮਨਿੰਦਰ|मनिंदर\s*कौर|मनिंदर)(?!\S)", " maninder kaur "),
    (r"(?<!\S)(?:ਪਲਕ\s*ਸੂਦ|ਪਲਕ|पलक\s*सूद|पलक)(?!\S)", " palak sood "),
    (r"(?<!\S)(?:ਖੁਸ਼ੀ\s*ਢੁੰਨਾ|ਖੁਸ਼ੀ|खुशी\s*धुन्ना|खुशी)(?!\S)", " khushi dhunna "),
    (r"(?<!\S)(?:ਜਗਦੀਪ\s*ਕੌਰ|ਜਗਦੀਪ|जगदीप\s*कौर|जगदीप)(?!\S)", " jagdeep kaur "),
    (r"(?<!\S)(?:ਕਾਜਲ\s*ਚੁੱਘ|ਕਾਜਲ|काजल\s*चुघ|काजल)(?!\S)", " kajal chugh "),
    (r"(?<!\S)(?:ਸ਼ੈਲਜਾ|ਸ਼ੈਲਜ਼ਾ|शैलजा)(?!\S)", " shailja "),
    (r"(?<!\S)(?:ਮੀਤਾਲੀ|ਮਿਤਾਲੀ|मीताली|मिताली)(?!\S)", " meetali "),
    (r"(?<!\S)(?:ਹਰਸ਼ਿਮ|हरशिम)(?!\S)", " harshim "),
    (r"(?<!\S)(?:ਨੈਂਸੀ|नैन्सी)(?!\S)", " nancy "),
    (r"(?<!\S)(?:ਆਸ਼ੀਸ਼|आशीष)(?!\S)", " aashish "),
    (r"(?<!\S)(?:ਸੰਦੀਪ|ਸਨਦੀਪ|संदीप)(?!\S)", " sandeep "),
    (r"(?<!\S)(?:ਏਕਸਪ੍ਰੀਤ|ਏਕੁਸਪ੍ਰੀਤ|एकुसप्रीत)(?!\S)", " ekuspreet "),
    (r"(?<!\S)(?:ਸੁਮਨਪ੍ਰੀਤ\s*ਕੌਰ|ਸੁਮਨਪ੍ਰੀਤ|सुमनप्रीत)(?!\S)", " sumanpreet "),
    (r"(?<!\S)(?:ਹਰਸਿਮਰਨ|हरसिमरन)(?!\S)", " harsimran "),
    (r"(?<!\S)(?:ਸੁਖਮਿੰਦਰ\s*ਕੌਰ|ਸੁਖਮਿੰਦਰ|सुखमिंदर)(?!\S)", " sukhminder "),
    (r"(?<!\S)(?:ਗਗਨਦੀਪ\s*ਕੌਰ|ਗਗਨਦੀਪ|गगनदीप)(?!\S)", " gagandeep "),
    (r"(?<!\S)(?:ਖੁਸ਼ਕਰਨ|खुशकरन)(?!\S)", " khushkaran "),
    (r"(?<!\S)(?:ਹਿਤਿਕਾ|हितिका)(?!\S)", " hitika "),
    (r"(?<!\S)(?:ਇਸ਼ਵਿੰਦਰ|इश्विंदर)(?!\S)", " ishwinder "),
    (r"(?<!\S)(?:ਸ਼੍ਰੇਆ|श्रेया)(?!\S)", " shreya "),
    (r"(?<!\S)(?:ਨੀਰਜ|नीरज)(?!\S)", " neeraj "),
    (r"(?<!\S)(?:ਜਸਜੀਤ|जसजीत)(?!\S)", " jasjit "),
    (r"(?<!\S)(?:ਕੋਮਲਪ੍ਰੀਤ\s*ਕੌਰ|ਕੋਮਲਪ੍ਰੀਤ|कोमलप्रीत)(?!\S)", " komalpreet "),
    (r"(?<!\S)(?:ਰਣਬੀਰ|रणबीर)(?!\S)", " ranbir "),

    # Indic Common Query / Question / Action Words
    (r"(?<!\S)(?:ਕਿਵੇਂ|ਕਿਵੇਂ ਹੋਵੇਗਾ|ਕਿਵੇਂ ਲੈਣਾ|ਕਿਸ ਤਰ੍ਹਾਂ|ਕੈਸੇ)(?!\S)", " how "),
    (r"(?<!\S)(?:ਕਦੋਂ|ਕਦੋਂ ਆਵੇਗੀ|ਕਦੋਂ ਹੋਣਗੇ|ਕਦੋਂ ਸ਼ੁਰੂ|ਕਬ)(?!\S)", " when "),
    (r"(?<!\S)(?:ਕਿੱਥੇ|ਕਿੱਥੋਂ|ਕਹਾਂ)(?!\S)", " where "),
    (r"(?<!\S)(?:ਕੌਣ|ਕੌਣ ਹਨ|ਕੌਣ ਹੈ|ਕੌਨ)(?!\S)", " who "),
    (r"(?<!\S)(?:ਕਿੰਨਾ|ਕਿੰਨੀ|ਕਿੰਨੇ|ਕਿੰਨੇ ਪੈਸੇ|ਕਿੰਨੀ ਫੀਸ|ਕਿਤਨਾ|ਕਿਤਨੀ)(?!\S)", " how much "),
    (r"(?<!\S)(?:ਦੱਸੋ|ਦੱਸਣਾ|ਦੱਸ ਦਿਓ|ਦੱਸ ਸਕਦੇ ਹੋ|ਜਾਣਕਾਰੀ|ਜਾਣਕਾਰੀ ਦਿਓ|ਵੇਰਵਾ|ਬਤਾਓ|जानकारी)(?!\S)", " details "),
    (r"\bhinglish\b", " hinglish "),
    (r"\bpinglish\b", " punjabi "),
    (r"\bpunjlish\b", " punjabi "),

    # Indic Timetable Degree Groups (D1, D2, D3, D4)
    (r"(?<!\S)(?:डी|ਡੀ)\s*(?:वन|1|एक|ਵਨ|ਇੱਕ)(?!\S)", " d1 "),
    (r"(?<!\S)(?:डी|ਡੀ)\s*(?:टू|2|दो|ਟੂ|ਦੋ)(?!\S)", " d2 "),
    (r"(?<!\S)(?:डी|ਡੀ)\s*(?:थ्री|3|तीन|ਥ੍ਰੀ|ਤਿੰਨ)(?!\S)", " d3 "),
    (r"(?<!\S)(?:डी|ਡੀ)\s*(?:फोर|4|चार|ਫੋਰ|ਚਾਰ)(?!\S)", " d4 "),
    (r"(?<!\S)(?:डी1|ਡੀ1)(?!\S)", " d1 "),
    (r"(?<!\S)(?:डी2|ਡੀ2)(?!\S)", " d2 "),
    (r"(?<!\S)(?:डी3|ਡੀ3)(?!\S)", " d3 "),
    (r"(?<!\S)(?:डी4|ਡੀ4)(?!\S)", " d4 "),
    (r"(?<!\S)(?:सेकंड|ਸੈਕੰਡ|ਸੈਕਿੰਡ|ਦੂਜਾ|ਦੂਜੇ|दूसरा|दूसरे)\s*(?:ईयर|ਇਅਰ|year|ਈਅਰ|ਸਾਲ|साल)\b", " d2 "),
    (r"(?<!\S)(?:थर्ड|ਥਰਡ|ਤੀਜਾ|ਤੀਜੇ|तीसरा|तीसरे)\s*(?:ईयर|ਇਅਰ|year|ਈਅਰ|ਸਾਲ|साल)\b", " d3 "),
    (r"(?<!\S)(?:फोर्थ|ਫੋਰਥ|फाइनल|ਫਾਈਨਲ|ਚੌਥਾ|ਚੌਥੇ|चौथा|चौथे)\s*(?:ईयर|ਇਅਰ|year|ਈਅਰ|ਸਾਲ|साल)\b", " d4 "),
    (r"(?<!\S)(?:फर्स्ट|ਫਸਟ|ਪਹਿਲਾ|ਪਹਿਲੇ|पहला|पहले)\s*(?:ईयर|ਇਅਰ|year|ਈਅਰ|ਸਾਲ|साल)\b", " d1 "),

    # Indic Timetable Semesters
    (r"(?<!\S)(?:पहला|पहले|ਪਹਿਲਾ|ਪਹਿਲੇ)\s*(?:सेमेस्टर|ਸਮੈਸਟਰ)\b", " 1st sem "),
    (r"(?<!\S)(?:दूसरा|दूसरे|ਦੂਜਾ|ਦੂਜੇ)\s*(?:सेमेस्टर|ਸਮੈਸਟਰ)\b", " 2nd sem "),
    (r"(?<!\S)(?:तीसरा|तीसरे|ਤੀਜਾ|ਤੀਜੇ)\s*(?:सेमेस्टर|ਸਮੈਸਟਰ)\b", " 3rd sem "),
    (r"(?<!\S)(?:चौथा|चौथे|ਚੌਥਾ|ਚੌਥੇ)\s*(?:सेमेस्टर|ਸਮੈਸਟਰ)\b", " 4th sem "),
    (r"(?<!\S)(?:पांचवां|पांचवें|ਪੰਜਵਾਂ|ਪੰਜਵੇਂ)\s*(?:सेमेस्टर|ਸਮੈਸਟਰ)\b", " 5th sem "),
    (r"(?<!\S)(?:छठा|छठे|ਛੇਵਾਂ|ਛੇਵੇਂ)\s*(?:सेमेस्टर|ਸਮੈਸਟਰ)\b", " 6th sem "),
    (r"(?<!\S)(?:सातवां|सातवें|ਸੱਤਵਾਂ|ਸੱਤਵੇਂ)\s*(?:सेमेस्टर|ਸਮੈਸਟਰ)\b", " 7th sem "),
    (r"(?<!\S)(?:आठवां|आठवें|ਅੱਠਵਾਂ|ਅੱਠਵੇਂ)\s*(?:सेमेस्टर|ਸਮੈਸਟਰ)\b", " 8th sem "),

    # Indic Timetable Sections
    (r"(?<!\S)(?:section|sec|सेक्शन|ਸੈਕਸ਼ਨ)\s*(?:ए|ਏ)(?!\S)", " section a "),
    (r"(?<!\S)(?:section|sec|सेक्शन|ਸੈਕਸ਼ਨ)\s*(?:बी|ਬੀ)(?!\S)", " section b "),
    (r"(?<!\S)(?:section|sec|सेक्शन|ਸੈਕਸ਼ਨ)\s*(?:सी|ਸੀ)(?!\S)", " section c "),
    (r"(?<!\S)(?:section|sec|सेक्शन|ਸੈਕਸ਼ਨ)\s*(?:डी|ਡੀ)(?!\S)", " section d "),
    (r"(?<!\S)(?:section|sec|सेक्शन|ਸੈਕਸ਼ਨ)\s*(?:ई|ਈ)(?!\S)", " section e "),
    (r"(?<!\S)(?:section|sec|सेक्शन|ਸੈਕਸ਼ਨ)\s*(?:एफ|ਐਫ)(?!\S)", " section f "),
    (r"(?<!\S)(?:बी|ਬੀ)(?!\S)", " b "),
    (r"(?<!\S)(?:ए|ਏ)(?!\S)", " a "),
]


def normalize_multilingual_text(text: str) -> str:
    normalized = (text or "").strip().lower()

    for pattern, replacement in MULTILINGUAL_REPLACEMENTS:
        normalized = re.sub(pattern, replacement, normalized, flags=re.IGNORECASE)

    normalized = normalized.replace("&", " and ")
    normalized = re.sub(r"[^0-9a-zA-Z\u0900-\u097F\u0A00-\u0A7F#]+", " ", normalized)
    normalized = re.sub(r"\s+", " ", normalized).strip()
    return normalized


def token_set(text: str):
    return set(re.findall(r"[a-zA-Z]+", (text or "").lower()))


def phrase_score(text: str, phrases) -> int:
    lower = (text or "").lower()
    return sum(1 for phrase in phrases if phrase in lower)


DEFINITIVE_PUNJABI_WORDS = {
    "da", "di", "de", "mainu", "menu", "tuhanu", "tuhada", "tuhadi", "sanu",
    "dasso", "daso", "vekhao", "kiven", "kithe", "kadon", "kado", "kehde",
    "kehda", "kehri", "kehdi", "kinni", "chahidi", "chahida", "karaan",
    "karan", "vich", "layi", "lai", "kithon", "satsriakal", "sasrikaal", "dhanwad"
}


def detect_language(text: str) -> str:
    text = (text or "").strip()
    lower = normalize_multilingual_text(text)
    tokens = token_set(lower)

    if re.search(r"[\u0A00-\u0A7F]", text):
        return "pa"

    if re.search(r"[\u0900-\u0963\u0970-\u097F]", text):
        return "hi"

    # Strict token-level check for definitive Roman Punjabi markers
    if tokens.intersection(DEFINITIVE_PUNJABI_WORDS):
        return "pa"

    punjabi_score = phrase_score(lower, ROMAN_PUNJABI_MARKERS)
    hindi_score = phrase_score(lower, ROMAN_HINDI_MARKERS)
    english_hint_score = sum(1 for word in HINGLISH_HINTS if word in tokens)

    if punjabi_score > 0 and punjabi_score >= hindi_score:
        return "pa"

    if hindi_score > 0 and hindi_score > punjabi_score:
        return "hi"

    if punjabi_score > 0:
        return "pa"

    if hindi_score > 0:
        return "hi"

    return "en"


def choose_language(ui_language: str, text: str) -> str:
    if ui_language and ui_language != "auto":
        return ui_language
    return detect_language(text)
