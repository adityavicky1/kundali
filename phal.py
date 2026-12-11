"""
Hindi phalादेश (prediction) engine for kundali_tool.
Rule-based, using classical Vedic principles. Text is general guidance.
"""
import datetime as dt

from kundali_tool import (RASHI, NAK, P_HI, EXALT, OWN, DASHA_LORDS, compute, julian_day)

# ------------------------------------------------------------------ texts ----
LAGNA_PHAL = [
    'आप साहसी, ऊर्जावान और स्वभाव से नेतृत्व करने वाले हैं। नई शुरुआत करना आपको पसंद है। जल्दबाज़ी और क्रोध पर नियंत्रण रखने से सफलता कई गुना बढ़ती है।',
    'आप धैर्यवान, स्थिर और व्यावहारिक हैं। सुख-सुविधा, कला और अच्छे भोजन से प्रेम है। धन संचय की स्वाभाविक प्रवृत्ति है, पर कभी-कभी ज़िद्दी हो जाते हैं।',
    'आप बुद्धिमान, जिज्ञासु और बातचीत में कुशल हैं। लेखन, व्यापार, संचार और तकनीक में सफलता के योग हैं। मन चंचल रहता है, इसलिए एकाग्रता का अभ्यास लाभ देगा।',
    'आप भावुक, संवेदनशील और परिवार-प्रेमी हैं। माता और घर से गहरा लगाव है। दूसरों की देखभाल करना आपका स्वभाव है, पर मनोदशा में उतार-चढ़ाव रहता है।',
    'आप आत्मविश्वासी, स्वाभिमानी और उदार हैं। प्रशासन, नेतृत्व और सरकारी क्षेत्र में सफलता के योग हैं। अहंकार से बचें तो सम्मान स्वतः मिलता है।',
    'आप विश्लेषण करने वाले, व्यवस्थित और मेहनती हैं। हिसाब-किताब, स्वास्थ्य, सेवा और योजना के कामों में दक्ष हैं। ज़रूरत से ज़्यादा चिंता करने की आदत छोड़ें।',
    'आप संतुलित, न्यायप्रिय और सौम्य स्वभाव के हैं। कला, सौंदर्य और साझेदारी से लाभ मिलता है। निर्णय लेने में देरी आपकी कमज़ोरी हो सकती है।',
    'आप गहरे विचारों वाले, दृढ़ इच्छाशक्ति वाले और रहस्य-प्रिय हैं। शोध, जाँच और कठिन परिस्थितियों को संभालने में दक्ष हैं। क्रोध और ईर्ष्या पर संयम रखें।',
    'आप धार्मिक, आशावादी और ज्ञान-प्रेमी हैं। शिक्षा, धर्म, परामर्श और यात्रा में विशेष रुचि है। आप स्पष्टवादी हैं और ईमानदारी को महत्व देते हैं।',
    'आप परिश्रमी, अनुशासित और व्यावहारिक हैं। सफलता देर से पर स्थायी रूप से मिलती है। ज़िम्मेदारियाँ आप पर जल्दी आती हैं; निराशा से बचें।',
    'आप मानवतावादी, नवीन विचारों वाले और स्वतंत्र स्वभाव के हैं। तकनीक, विज्ञान और समाज सेवा में रुचि है। भावनाएँ कम प्रकट करते हैं।',
    'आप दयालु, कल्पनाशील और आध्यात्मिक हैं। कला, संगीत और सेवा में रुचि है। व्यावहारिक निर्णयों में थोड़ी सावधानी रखें।',
]
RASHI_PHAL = [
    'आपका मन उत्साही और थोड़ा अधीर है। नई चीज़ें शुरू करना पसंद है। गुस्सा जल्दी आता है पर जल्दी शांत भी हो जाता है।',
    'आपका मन स्थिर और शांत है (चंद्रमा यहाँ उच्च का होता है)। सुख-सुविधा, संगीत और अच्छे भोजन से मन प्रसन्न रहता है।',
    'आपका मन जिज्ञासु और बहुमुखी है। एक साथ कई काम करना पसंद है। बातचीत और पढ़ने से मन हल्का होता है।',
    'आपका मन अत्यंत भावुक और ममतामयी है (चंद्रमा स्वराशि में)। परिवार ही आपके सुख का केंद्र है।',
    'आपका मन स्वाभिमानी है और सम्मान चाहता है। आप उदार और रचनात्मक हैं।',
    'आपका मन विश्लेषण करने वाला और व्यावहारिक है। छोटी-छोटी बातों की चिंता करने की प्रवृत्ति है।',
    'आपका मन संतुलन और सौहार्द चाहता है। रिश्तों को बहुत महत्व देते हैं और कला में रुचि है।',
    'आपका मन गहरा है और भावनाएँ तीव्र हैं (चंद्रमा यहाँ नीच का होता है)। बातें मन में रखते हैं; साधना और ध्यान से शांति मिलती है।',
    'आपका मन आशावादी, धर्म और ज्ञान-प्रिय है। स्वतंत्रता आपको बहुत पसंद है।',
    'आपका मन गंभीर और ज़िम्मेदार है। भावनाएँ कम व्यक्त करते हैं और मेहनत से संतोष पाते हैं।',
    'आपका मन विचारशील है और सोच अलग है। मित्रों और समाज से जुड़ाव आपको ऊर्जा देता है।',
    'आपका मन संवेदनशील, कल्पनाशील और दयालु है। भक्ति और संगीत से मन को शांति मिलती है।',
]
NAK_PHAL = [
    'फुर्तीले, तेज़ निर्णय लेने वाले; चिकित्सा और उपचार में रुचि।',
    'दृढ़ और ज़िम्मेदार; जीवन के उतार-चढ़ाव सहने की अद्भुत क्षमता; कला-प्रेमी।',
    'तेजस्वी और स्पष्टवादी; नेतृत्व क्षमता; वाणी कभी-कभी कठोर।',
    'आकर्षक व्यक्तित्व; कला और सौंदर्य प्रिय; सुख-सुविधा संपन्न जीवन।',
    'खोजी और जिज्ञासु स्वभाव; यात्रा और नई जानकारी प्रिय।',
    'तीक्ष्ण बुद्धि; संघर्ष के बाद बड़ी सफलता; तकनीकी क्षमता।',
    'आशावादी और संतोषी; गिरकर बार-बार उठ खड़े होने की शक्ति।',
    'पोषण करने वाले, धार्मिक और विश्वसनीय — सबसे शुभ नक्षत्रों में से एक।',
    'चतुर और गहरी समझ वाले; संबंधों में सावधानी आवश्यक।',
    'परंपरा और पूर्वजों का सम्मान; प्रतिष्ठा प्रिय; नेतृत्व।',
    'आनंदप्रिय और रचनात्मक; प्रेम और कला से जुड़ाव।',
    'उदार और मददगार; विवाह और साझेदारी में सफलता।',
    'हाथ के कामों में कुशल; व्यवहार कुशल और हँसमुख।',
    'सृजनशील; सुंदर चीज़ें बनाने की क्षमता; आकर्षक व्यक्तित्व।',
    'स्वतंत्र विचार; व्यापार में कुशल; लचीला स्वभाव।',
    'लक्ष्य पर केंद्रित और महत्वाकांक्षी; धैर्य से सफलता।',
    'मित्रता निभाने वाले, अनुशासित; दूर स्थानों से लाभ।',
    'ज़िम्मेदार और रक्षक स्वभाव; वरिष्ठ पद पाने की क्षमता।',
    'गहराई तक जाने वाले, शोध-प्रिय; जीवन में बड़े परिवर्तन।',
    'आत्मविश्वासी और वाक्पटु; हार न मानने वाली भावना।',
    'सिद्धांतवादी; स्थायी सफलता और सम्मान।',
    'अच्छे श्रोता और ज्ञानी; शिक्षा व परामर्श में सफलता।',
    'धन कमाने की क्षमता; संगीत प्रेमी और सामाजिक।',
    'विज्ञान और रहस्य में रुचि; उपचारक; स्वतंत्र विचार।',
    'आदर्शवादी और गहन विचारक; त्याग की भावना।',
    'धैर्यवान, गंभीर और आध्यात्मिक; संयमी जीवन।',
    'दयालु और पोषक; यात्राओं और रचनात्मकता से लाभ।',
]
HOUSE_SIG = {1: 'शरीर, स्वभाव और व्यक्तित्व', 2: 'धन, परिवार और वाणी', 3: 'साहस, भाई-बहन और प्रयास',
             4: 'माता, घर, वाहन और सुख', 5: 'संतान, शिक्षा और बुद्धि', 6: 'रोग, शत्रु, ऋण और प्रतियोगिता',
             7: 'विवाह, जीवनसाथी और साझेदारी', 8: 'आयु, अचानक घटनाएँ और गुप्त विद्या',
             9: 'भाग्य, धर्म, पिता और गुरु', 10: 'कर्म, करियर और पद-प्रतिष्ठा',
             11: 'आय, लाभ, मित्र और इच्छापूर्ति', 12: 'व्यय, विदेश, नींद और मोक्ष'}
KARAKA = {'Sun': 'आत्मविश्वास, पिता, सरकार और प्रतिष्ठा', 'Moon': 'मन, माता और भावनाओं',
          'Mars': 'साहस, ऊर्जा, भूमि और भाइयों', 'Mercury': 'बुद्धि, वाणी, व्यापार और गणना',
          'Jupiter': 'ज्ञान, धर्म, संतान, धन और गुरु', 'Venus': 'सुख, कला, विवाह, वाहन और सौंदर्य',
          'Saturn': 'परिश्रम, अनुशासन, सेवा और धैर्य', 'Rahu': 'महत्वाकांक्षा, तकनीक, विदेश और अचानक परिवर्तन',
          'Ketu': 'वैराग्य, अध्यात्म, शोध और अलगाव'}
BENEFIC = {'Jupiter', 'Venus', 'Mercury', 'Moon'}
DIGBALA = {'Sun': 10, 'Mars': 10, 'Jupiter': 1, 'Mercury': 1, 'Moon': 4, 'Venus': 4, 'Saturn': 7}
CAREER = {'Sun': 'सरकारी सेवा, प्रशासन, राजनीति, प्रबंधन', 'Moon': 'सेवा क्षेत्र, खाद्य, होटल, नर्सिंग, जल से जुड़े काम',
          'Mars': 'इंजीनियरिंग, पुलिस/सेना, भूमि-भवन, खेल, तकनीकी काम',
          'Mercury': 'व्यापार, लेखा, आईटी, लेखन, मीडिया, शिक्षण',
          'Jupiter': 'शिक्षा, परामर्श, बैंकिंग-वित्त, क़ानून, धर्म-ज्योतिष',
          'Venus': 'कला, फ़ैशन, मनोरंजन, सौंदर्य, होटल, वाहन',
          'Saturn': 'उद्योग, निर्माण, प्रोजेक्ट प्रबंधन, लोहा-तेल, श्रम प्रबंधन',
          'Rahu': 'तकनीक, विदेश से जुड़े काम, आयात-निर्यात, शोध',
          'Ketu': 'शोध, अध्यात्म, चिकित्सा, कोडिंग'}
SIGN_LORD = ['Mars', 'Venus', 'Mercury', 'Moon', 'Sun', 'Mercury', 'Venus', 'Mars', 'Jupiter', 'Saturn', 'Saturn', 'Jupiter']
RATNA = {'Sun': 'माणिक्य (रूबी)', 'Moon': 'मोती', 'Mars': 'मूंगा', 'Mercury': 'पन्ना', 'Jupiter': 'पुखराज',
         'Venus': 'हीरा / ओपल', 'Saturn': 'नीलम'}
COLOR = {'Sun': 'लाल, नारंगी', 'Moon': 'सफ़ेद, क्रीम', 'Mars': 'लाल', 'Mercury': 'हरा', 'Jupiter': 'पीला',
         'Venus': 'सफ़ेद, हल्का गुलाबी', 'Saturn': 'नीला, काला'}
DAY = {'Sun': 'रविवार', 'Moon': 'सोमवार', 'Mars': 'मंगलवार', 'Mercury': 'बुधवार', 'Jupiter': 'गुरुवार',
       'Venus': 'शुक्रवार', 'Saturn': 'शनिवार'}
NUMBER = {'Sun': 1, 'Moon': 2, 'Jupiter': 3, 'Rahu': 4, 'Mercury': 5, 'Venus': 6, 'Ketu': 7, 'Saturn': 8, 'Mars': 9}
DEVTA = {'Sun': 'सूर्य देव', 'Moon': 'भगवान शिव', 'Mars': 'हनुमान जी', 'Mercury': 'गणेश जी',
         'Jupiter': 'भगवान विष्णु', 'Venus': 'माँ लक्ष्मी', 'Saturn': 'शनि देव / हनुमान जी'}
MANTRA = {'Sun': 'ॐ घृणि सूर्याय नमः', 'Moon': 'ॐ सों सोमाय नमः', 'Mars': 'ॐ अं अंगारकाय नमः',
          'Mercury': 'ॐ बुं बुधाय नमः', 'Jupiter': 'ॐ बृं बृहस्पतये नमः', 'Venus': 'ॐ शुं शुक्राय नमः',
          'Saturn': 'ॐ शं शनैश्चराय नमः', 'Rahu': 'ॐ रां राहवे नमः', 'Ketu': 'ॐ कें केतवे नमः'}
DAAN = {'Sun': 'गेहूँ, गुड़', 'Moon': 'चावल, दूध', 'Mars': 'मसूर दाल, लाल वस्त्र', 'Mercury': 'हरी मूंग, हरी सब्ज़ी',
        'Jupiter': 'चने की दाल, हल्दी, केला', 'Venus': 'चावल, मिश्री, सफ़ेद वस्त्र', 'Saturn': 'काले तिल, सरसों का तेल',
        'Rahu': 'नारियल, कंबल', 'Ketu': 'कंबल, तिल'}

JUP_GOCHAR = {1: ('मध्यम', 'स्थान या विचारों में परिवर्तन, खर्च बढ़ सकते हैं'), 2: ('शुभ', 'धन वृद्धि, परिवार में सुख'),
              3: ('अशुभ', 'प्रयास अधिक, काम में रुकावट'), 4: ('अशुभ', 'घरेलू चिंता, मन अशांत'),
              5: ('शुभ', 'संतान सुख, शिक्षा व बुद्धि से लाभ'), 6: ('अशुभ', 'स्वास्थ्य व शत्रु से सावधानी, ऋण से बचें'),
              7: ('शुभ', 'विवाह-साझेदारी में शुभ, सम्मान'), 8: ('अशुभ', 'अचानक बाधाएँ, स्वास्थ्य का ध्यान'),
              9: ('शुभ', 'भाग्य वृद्धि, धर्म-कर्म, गुरु कृपा'), 10: ('मध्यम', 'कार्य में बदलाव, ज़िम्मेदारी बढ़ेगी'),
              11: ('शुभ', 'आय में वृद्धि, इच्छापूर्ति'), 12: ('अशुभ', 'व्यय अधिक, यात्राएँ')}
SAT_GOCHAR = {1: ('साढ़ेसाती (चरम)', 'मानसिक दबाव, स्वास्थ्य व निर्णयों में सावधानी'),
              2: ('साढ़ेसाती (अंतिम चरण)', 'धन व परिवार पर ध्यान, वाणी संयमित रखें'),
              3: ('शुभ', 'साहस बढ़ेगा, मेहनत का अच्छा फल'), 4: ('ढैय्या', 'घर-परिवार व सुख में चिंता'),
              5: ('मध्यम', 'संतान व पढ़ाई की चिंता, सट्टे से बचें'), 6: ('शुभ', 'शत्रु व ऋण पर विजय, स्वास्थ्य सुधार'),
              7: ('मध्यम', 'साझेदारी व दांपत्य में धैर्य रखें'), 8: ('ढैय्या', 'अचानक बाधाएँ, स्वास्थ्य का ध्यान'),
              9: ('मध्यम', 'भाग्य में देरी, पिता की चिंता'), 10: ('मध्यम', 'काम का दबाव पर स्थिरता'),
              11: ('शुभ', 'लाभ, आय में स्थायी वृद्धि'), 12: ('साढ़ेसाती (आरंभ)', 'खर्च बढ़ेंगे, नींद व यात्रा पर ध्यान')}
RAHU_GOCHAR = {3: ('शुभ', 'साहस और नए अवसर'), 6: ('शुभ', 'प्रतियोगिता में जीत'), 11: ('शुभ', 'अचानक लाभ')}

YOGA_TEXT = {
    'Ruchaka': ('रुचक योग (पंच महापुरुष)', 'मंगल बलवान होकर केंद्र में है — साहस, नेतृत्व, भूमि-संपत्ति और प्रतिष्ठा देता है।'),
    'Bhadra': ('भद्र योग (पंच महापुरुष)', 'बुध बलवान होकर केंद्र में है — तीव्र बुद्धि, वाणी कौशल और व्यापार में सफलता।'),
    'Hamsa': ('हंस योग (पंच महापुरुष)', 'गुरु बलवान होकर केंद्र में है — ज्ञान, धर्म, सम्मान और सद्गुण।'),
    'Malavya': ('मालव्य योग (पंच महापुरुष)', 'शुक्र बलवान होकर केंद्र में है — सुख-सुविधा, वाहन, कला और सुंदर जीवन।'),
    'Shasha': ('शश योग (पंच महापुरुष)', 'शनि बलवान होकर केंद्र में है — अधिकार, अनुशासन और दीर्घकालीन सफलता।'),
}
MAHAPURUSHA = {'Mars': 'Ruchaka', 'Mercury': 'Bhadra', 'Jupiter': 'Hamsa', 'Venus': 'Malavya', 'Saturn': 'Shasha'}


def _quality(h):
    if h in (1, 4, 7, 10, 5, 9, 11, 2):
        return 'good'
    if h == 3:
        return 'effort'
    return 'hard'


def _lord_of_house(lagna, h):
    return SIGN_LORD[(lagna + h - 1) % 12]


def _houses_ruled(lagna, planet):
    return [(s - lagna) % 12 + 1 for s in range(12) if SIGN_LORD[s] == planet]


ORD = {1: 'पहले', 2: 'दूसरे', 3: 'तीसरे', 4: 'चौथे', 5: 'पाँचवें', 6: 'छठे', 7: 'सातवें', 8: 'आठवें',
       9: 'नौवें', 10: 'दसवें', 11: 'ग्यारहवें', 12: 'बारहवें'}


def _hn(h):
    return ORD[h]


def planet_house_phal(p, house, dignity_txt, retro, lagna):
    key, name = p['key'], p['name']
    sig, kar = HOUSE_SIG[house], KARAKA[key]
    if key in BENEFIC:
        if house in (1, 2, 4, 5, 7, 9, 10, 11):
            base = f"शुभ फल — {sig} के क्षेत्र में {kar} के माध्यम से वृद्धि और सहयोग मिलेगा।"
        elif house == 3:
            base = f"मध्यम फल — प्रयासों से {sig} में प्रगति; {kar} का फल मेहनत से मिलेगा।"
        else:
            base = f"मिश्रित फल — {sig} से जुड़े विषयों में ध्यान आवश्यक; {kar} के फल में देरी हो सकती है।"
    else:
        good = {3, 6, 11} | ({10} if key in ('Sun', 'Mars', 'Saturn') else set())
        if house in good:
            base = f"शुभ फल — संघर्ष के बाद सफलता; {sig} में विजय और उन्नति।"
        elif dignity_txt in ('उच्च', 'स्वराशि'):
            base = f"मिश्रित-शुभ फल — {sig} के क्षेत्र में {kar} का प्रभाव प्रबल रहेगा; शुरुआती उतार-चढ़ाव के बाद अच्छे परिणाम।"
        else:
            base = f"सावधानी — {sig} से जुड़े विषयों में चुनौतियाँ या तनाव संभव; धैर्य और संयम से लाभ होगा।"
    mods = []
    if dignity_txt == 'उच्च':
        mods.append('ग्रह उच्च का होने से फल प्रबल और शुभ होंगे।')
    elif dignity_txt == 'नीच':
        mods.append('ग्रह नीच राशि में है, इसलिए फल पाने में अधिक प्रयास लगेगा।')
    elif dignity_txt == 'स्वराशि':
        mods.append('स्वराशि में होने से ग्रह बलवान है।')
    if DIGBALA.get(key) == house:
        mods.append('इस भाव में ग्रह दिग्बली है।')
    if retro:
        mods.append('वक्री होने से फल में देरी या पुनर्विचार।')
    ruled = _houses_ruled(lagna, key)
    lord_txt = f" यह आपकी कुंडली में {', '.join(_hn(h) for h in ruled)} भाव का स्वामी है।" if ruled else ''
    return f"<b>{name} – {_hn(house)} भाव:</b> {base} {' '.join(mods)}{lord_txt}"


def lord_in_house_txt(from_h, to_h):
    q = _quality(to_h)
    if q == 'good':
        tail = 'जो शुभ स्थिति है — इन विषयों में प्रगति और सहयोग मिलेगा।'
    elif q == 'effort':
        tail = 'जो प्रयास और साहस से फल देने वाली स्थिति है।'
    else:
        tail = 'जो चुनौतीपूर्ण स्थिति है — इन विषयों में धैर्य, योजना और सावधानी ज़रूरी है।'
    return f"{_hn(from_h)} भाव ({HOUSE_SIG[from_h]}) का स्वामी {_hn(to_h)} भाव ({HOUSE_SIG[to_h]}) में है, {tail}"


# ----------------------------------------------------------------- engine ----
def detect_yogas(data):
    P = {p['key']: p for p in data['planets']}
    lag, ms = data['lagna'], data['moon_sign']
    hl = {k: p['house'] for k, p in P.items()}
    hm = {k: (p['sign'] - ms) % 12 + 1 for k, p in P.items()}
    out = []  # (name, present, text)
    for pl, yk in MAHAPURUSHA.items():
        s = P[pl]['sign']
        if hl[pl] in (1, 4, 7, 10) and (s == EXALT[pl] or s in OWN[pl]):
            out.append((YOGA_TEXT[yk][0], True, YOGA_TEXT[yk][1]))
    if hm['Jupiter'] in (1, 4, 7, 10):
        out.append(('गजकेसरी योग', True, 'गुरु चंद्रमा से केंद्र में है — बुद्धि, यश, धन और समाज में सम्मान दिलाने वाला योग।'))
    if P['Sun']['sign'] == P['Mercury']['sign']:
        out.append(('बुधादित्य योग', True, 'सूर्य और बुध साथ हैं — तेज़ बुद्धि, शिक्षा और वाणी में कुशलता।'))
    if P['Moon']['sign'] == P['Mars']['sign']:
        out.append(('चंद्र-मंगल योग', True, 'धन कमाने की क्षमता और उद्यमशीलता; भावनाओं में तीव्रता।'))
    # Neecha bhanga
    for pl in EXALT:
        s = P[pl]['sign']
        if s == (EXALT[pl] + 6) % 12:
            lords = {SIGN_LORD[s], SIGN_LORD[EXALT[pl]]}
            ok = any(hl[l] in (1, 4, 7, 10) or (l != 'Moon' and hm[l] in (1, 4, 7, 10)) for l in lords)
            if ok:
                out.append((f'नीचभंग राजयोग ({P_HI[pl]})', True,
                            f'{P_HI[pl]} नीच राशि में है पर उसकी नीचता भंग हो रही है — शुरुआती संघर्ष के बाद अच्छी उन्नति।'))
    # Kemadruma
    others = [k for k in ('Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn')]
    if not any(hm[k] in (2, 12) for k in others) and not any(hm[k] in (1, 4, 7, 10) for k in others):
        out.append(('केमद्रुम योग', True, 'चंद्रमा के आसपास ग्रह नहीं हैं — मन में अकेलापन या अस्थिरता; शिव उपासना लाभकारी।'))
    # Grahan / Guru-chandal
    for lum in ('Sun', 'Moon'):
        if P[lum]['sign'] in (P['Rahu']['sign'], P['Ketu']['sign']):
            node = 'राहु' if P[lum]['sign'] == P['Rahu']['sign'] else 'केतु'
            out.append((f'ग्रहण योग ({P_HI[lum]}-{node})', True,
                        f'{P_HI[lum]} के साथ {node} — {"मन में बेचैनी या चिंता" if lum == "Moon" else "आत्मविश्वास और पिता से जुड़े विषयों में उतार-चढ़ाव"}; नियमित उपाय और ध्यान से राहत।'))
    if P['Jupiter']['sign'] == P['Rahu']['sign']:
        out.append(('गुरु-चांडाल योग', True, 'गुरु के साथ राहु — निर्णय और सलाह लेने में सावधानी; गुरु उपासना करें।'))
    # Mangal dosha
    md_l, md_m = hl['Mars'] in (1, 2, 4, 7, 8, 12), hm['Mars'] in (1, 2, 4, 7, 8, 12)
    if md_l or md_m:
        src = 'लग्न और चंद्र दोनों से' if md_l and md_m else ('लग्न से' if md_l else 'केवल चंद्र से (आंशिक)')
        out.append(('मांगलिक दोष', True, f'मंगल {src} दोष-स्थान में है। विवाह से पहले दोनों कुंडलियों का मिलान ज़रूर कराएँ; कई स्थितियों में दोष का परिहार हो जाता है।'))
    else:
        out.append(('मांगलिक दोष', False, 'कुंडली में मांगलिक दोष नहीं है।'))
    # Kaal sarp
    r = P['Rahu']['lon']
    side = [((P[k]['lon'] - r) % 360) < 180 for k in ('Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn')]
    if all(side) or not any(side):
        out.append(('कालसर्प दोष', True, 'सभी ग्रह राहु-केतु के एक ओर हैं — जीवन में संघर्ष और अचानक उतार-चढ़ाव; नाग पंचमी पूजा और शिव उपासना लाभकारी।'))
    else:
        out.append(('कालसर्प दोष', False, 'कुंडली में कालसर्प दोष नहीं है।'))
    return out


def transits(data, months=36):
    lat, lon = data['lat'], data['lon']
    start = dt.datetime.combine(data['today'].date(), dt.time(12))
    rows, prev = [], None
    for i in range(0, months * 30 + 1, 5):
        t = start + dt.timedelta(days=i)
        sid = compute(julian_day(t - dt.timedelta(hours=5.5)), lat, lon)[0]
        cur = (int(sid['Jupiter'] // 30), int(sid['Saturn'] // 30), int(sid['Rahu'] // 30))
        if cur != prev:
            rows.append([t, cur])
            prev = cur
    # merge very short periods (boundary jitter / brief retro dips)
    merged = []
    for i, (t, cur) in enumerate(rows):
        nxt = rows[i + 1][0] if i + 1 < len(rows) else None
        if merged and nxt and (nxt - t).days < 25:
            continue
        if merged and merged[-1][1] == cur:
            continue
        merged.append([t, cur])
    rows = merged
    periods = []
    for i, (t, cur) in enumerate(rows):
        end = rows[i + 1][0] if i + 1 < len(rows) else start + dt.timedelta(days=months * 30)
        periods.append((t, end, cur))
    return periods


def sade_sati_status(sat_sign, moon_sign):
    h = (sat_sign - moon_sign) % 12 + 1
    if h == 12:
        return 'चल रही है — पहला चरण (आरंभ)'
    if h == 1:
        return 'चल रही है — दूसरा चरण (चरम)'
    if h == 2:
        return 'चल रही है — तीसरा चरण (अंतिम)'
    if h in (4, 8):
        return f'साढ़ेसाती नहीं, पर शनि की ढैय्या चल रही है (चंद्र से {ORD[h]} भाव में शनि)'
    return 'अभी नहीं चल रही'


def dasha_phal(lord, data, level='महादशा'):
    P = {p['key']: p for p in data['planets']}
    lag = data['lagna']
    p = P[lord]
    h = p['house']
    ruled = _houses_ruled(lag, lord)
    txt = f"<b>{P_HI[lord]} की {level}:</b> {P_HI[lord]} आपकी कुंडली में {_hn(h)} भाव ({HOUSE_SIG[h]}) में है"
    if ruled:
        txt += f" और {', '.join(_hn(x) for x in ruled)} भाव ({'; '.join(HOUSE_SIG[x] for x in ruled)}) का स्वामी है"
    else:
        disp = SIGN_LORD[p['sign']]
        txt += f"। यह {RASHI[p['sign']]} राशि में है, इसलिए राशि स्वामी {P_HI[disp]} जैसा फल देगा ({P_HI[disp]} {_hn(P[disp]['house'])} भाव में)"
    q = _quality(h)
    if lord in ('Rahu', 'Ketu', 'Saturn', 'Mars', 'Sun') and h in (3, 6, 11):
        q = 'good'
    txt += '। ' + {'good': 'यह अवधि इन विषयों में प्रगति, अवसर और सहयोग देने वाली है।',
                   'effort': 'यह अवधि मेहनत और साहस से सफलता देने वाली है।',
                   'hard': 'यह अवधि इन विषयों में संघर्ष और सावधानी की है; धैर्य से काम लें, उपाय लाभ देंगे।'}[q]
    return txt


def build_phal(data):
    P = {p['key']: p for p in data['planets']}
    lag, ms = data['lagna'], data['moon_sign']
    from kundali_tool import dignity
    ph = {}
    ph['lagna'] = LAGNA_PHAL[lag]
    ph['rashi'] = RASHI_PHAL[ms]
    ph['nak'] = f"{NAK[data['moon_nak']]}: {NAK_PHAL[data['moon_nak']]}"
    ph['planets'] = [planet_house_phal(p, p['house'], dignity(p['key'], p['sign']), p['retro'], lag)
                     for p in data['planets']]
    ph['yogas'] = detect_yogas(data)

    def lord_place(h):
        return P[_lord_of_house(lag, h)]['house']

    l1 = _lord_of_house(lag, 1)
    l10 = _lord_of_house(lag, 10)
    in10 = [p['key'] for p in data['planets'] if p['house'] == 10]
    career_pl = in10 + [l10]
    fields = '; '.join(dict.fromkeys(CAREER[k] for k in career_pl))
    in7 = [P_HI[p['key']] for p in data['planets'] if p['house'] == 7]
    ven = P['Venus']
    ph['areas'] = [
        ('स्वभाव एवं स्वास्थ्य', f"लग्नेश {P_HI[l1]} {_hn(lord_place(1))} भाव में है। " + lord_in_house_txt(1, lord_place(1))
         + (' नियमित दिनचर्या और योग से स्वास्थ्य उत्तम रहेगा।')),
        ('धन', lord_in_house_txt(2, lord_place(2)) + ' ' + lord_in_house_txt(11, lord_place(11))),
        ('करियर', lord_in_house_txt(10, lord_place(10)) + f" उपयुक्त क्षेत्र: {fields}।"),
        ('विवाह एवं दांपत्य', lord_in_house_txt(7, lord_place(7))
         + (f" सप्तम भाव में {', '.join(in7)} स्थित है।" if in7 else '')
         + f" विवाह कारक शुक्र {RASHI[ven['sign']]} राशि में {_hn(ven['house'])} भाव में है"
         + (' (उच्च — दांपत्य सुख के लिए शुभ)।' if ven['sign'] == 11 else ' (नीच — संबंधों में समझदारी आवश्यक)।' if ven['sign'] == 5 else '।')),
        ('संतान एवं शिक्षा', lord_in_house_txt(5, lord_place(5))),
    ]
    # dasha
    today = data['today']
    md = data['cur']
    ph['dasha'] = [dasha_phal(md[0], data, 'महादशा')]
    for sub, s, e in data['ads']:
        if e > today and s < today + dt.timedelta(days=3 * 365):
            ph['dasha'].append(f"<i>{s.strftime('%m/%Y')} – {e.strftime('%m/%Y')}</i> — " + dasha_phal(sub, data, 'अंतर्दशा'))
    # transits
    rows = []
    periods = transits(data)
    for s, e, (j, sa, r) in periods:
        hj, hs, hr = (j - ms) % 12 + 1, (sa - ms) % 12 + 1, (r - ms) % 12 + 1
        jq, jt = JUP_GOCHAR[hj]
        sq, st_ = SAT_GOCHAR[hs]
        rq, rt = RAHU_GOCHAR.get(hr, ('सावधानी', 'भ्रम और जल्दबाज़ी से बचें'))
        rows.append((s, e, f"{RASHI[j]} ({hj}) – {jq}: {jt}", f"{RASHI[sa]} ({hs}) – {sq}: {st_}",
                     f"{RASHI[r]} ({hr}) – {rq}: {rt}"))
    ph['gochar'] = rows
    ph['sadesati'] = sade_sati_status(periods[0][2][1], ms)
    # lucky
    ph['lucky'] = [('लग्नेश', P_HI[l1]), ('शुभ रत्न', RATNA[l1] + ' *'), ('शुभ रंग', COLOR[l1]),
                   ('शुभ दिन', DAY[l1]), ('शुभ अंक', str(NUMBER[l1])), ('इष्ट देव', DEVTA[l1]),
                   ('राशि अनुसार इष्ट', DEVTA[SIGN_LORD[ms]])]
    # remedies for weak planets
    weak = []
    for p in data['planets']:
        k = p['key']
        d = dignity(k, p['sign'])
        bad_house = p['house'] in (6, 8, 12) and not (k not in BENEFIC and p['house'] == 6)
        if d == 'नीच' or bad_house:
            weak.append(k)
    for y in ph['yogas']:
        if y[1] and ('ग्रहण' in y[0]):
            weak.append('Rahu')
    weak.append(md[0])
    weak = list(dict.fromkeys(weak))[:5]
    ph['upay'] = [(P_HI[k], MANTRA[k], DAAN[k]) for k in weak]
    return ph


def navamsa_sign(lon):
    return int(lon * 9 // 30) % 12


# --------------------------------------------------------------- rendering ----
def render_phal_html(data):
    ph = build_phal(data)
    yrows = ''.join(
        f"<tr><td><b>{n}</b></td><td class=\"{'yes' if pr else 'no'}\">{'हाँ' if pr else 'नहीं'}</td><td>{t}</td></tr>"
        for n, pr, t in ph['yogas'])
    areas = ''.join(f"<p><b class='ar'>{t}:</b> {x}</p>" for t, x in ph['areas'])
    planets = ''.join(f"<li>{x}</li>" for x in ph['planets'])
    dasha = ''.join(f"<p>{x}</p>" for x in ph['dasha'])
    goc = ''.join(f"<tr><td>{s.strftime('%m/%Y')} – {e.strftime('%m/%Y')}</td><td>{j}</td><td>{sa}</td><td>{r}</td></tr>"
                  for s, e, j, sa, r in ph['gochar'])
    lucky = ''.join(f"<tr><th>{k}</th><td>{v}</td></tr>" for k, v in ph['lucky'])
    upay = ''.join(f"<tr><td>{n}</td><td>{m} (108 बार)</td><td>{d}</td></tr>" for n, m, d in ph['upay'])
    return f"""
<h2 class="pb">फलादेश</h2>
<p><b class='ar'>लग्न फल:</b> {ph['lagna']}</p>
<p><b class='ar'>राशि फल (मन):</b> {ph['rashi']}</p>
<p><b class='ar'>नक्षत्र फल:</b> {ph['nak']}</p>
<h2>योग एवं दोष</h2>
<table class="grid yg"><tr><th>योग / दोष</th><th>स्थिति</th><th>फल</th></tr>{yrows}</table>
<p style="margin-top:6px"><b class='ar'>साढ़ेसाती (आज की स्थिति):</b> {ph['sadesati']}</p>
<h2>जीवन के प्रमुख क्षेत्र</h2>{areas}
<h2 class="pb">ग्रहों का भाव फल</h2><ul class="pl-list">{planets}</ul>
<h2>दशा फल (आगामी 3 वर्ष)</h2>{dasha}
<h2 class="pb">गोचर फल – आगामी 3 वर्ष (चंद्र राशि से)</h2>
<table class="grid gc"><tr><th>अवधि</th><th>गुरु</th><th>शनि</th><th>राहु</th></tr>{goc}</table>
<div style="font-size:10.5px;color:#666;margin-top:3px">कोष्ठक में अंक = चंद्र राशि से भाव संख्या।</div>
<div class="two" style="margin-top:8px">
 <div><h2>शुभ जानकारी</h2><table class="kv">{lucky}</table>
 <div style="font-size:10.5px;color:#666;margin-top:3px">* रत्न धारण करने से पहले किसी योग्य ज्योतिषी से परामर्श अवश्य करें।</div></div>
 <div><h2>उपाय</h2><table class="grid"><tr><th>ग्रह</th><th>मंत्र</th><th>दान</th></tr>{upay}</table></div>
</div>
<div class="note">यह फलादेश वैदिक ज्योतिष के सामान्य नियमों पर आधारित स्वचालित गणना है और केवल मार्गदर्शन हेतु है।
महत्वपूर्ण निर्णयों (स्वास्थ्य, धन, विवाह) के लिए विशेषज्ञ की सलाह लें।</div>"""
