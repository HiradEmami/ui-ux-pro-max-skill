"""Days, months and times of day in the languages of the starter pages, to tell a timetable from a list and a week from a ranking."""

import re

from template_starter_figures import plain_digits


_DAYS = (r"(?:mon|tues?|wed(?:nes)?|thu(?:rs?)?|fri|sat(?:ur)?|sun)(?:days?)?|isnin|isn|selasa|sel|rabu|rab|kh?amis|kha|kam|juma?at|jum|sabtu|sab|ahad|ahd|minggu|senin|sen|lunes|martes|mi[ée]rcoles|jueves|viernes|s[áa]bado|domingo"
         r"|lun|mar|mi[ée]|jue|vie|s[áa]b|dom|lundi|mardi|mercredi|jeudi|vendredi|samedi|dimanche|mer|jeu|ven|sam|dim|(?:mon|diens|donners|frei|sams|sonn)tag|mittwoch|mo|di|mi|do|fr|sa|so|segunda(?:-feira)?|ter[çc]a(?:-feira)?|quarta(?:-feira)?|quinta(?:-feira)?|sexta(?:-feira)?"
         r"|luned[iì]|marted[iì]|mercoled[iì]|gioved[iì]|venerd[iì]|sabato|domenica|maandag|dinsdag|woensdag|donderdag|vrijdag|zaterdag|zondag|pazartesi|sal[ıi]|çarşamba|perşembe|cuma(?:rtesi)?|pazar|pzt|çar|per|cum|cmt|paz"
         r"|(?:یک|دو|سه|چهار|پنج)?[\u200c ]?شنبه|جمعه|(?:ال)?(?:اثنين|إثنين|ثلاثاء|أربعاء|خميس|جمعة|سبت|أحد)|(?:सोम|मंगल|बुध|गुरु|शुक्र|शनि|रवि)(?:वार)?|понедельник|вторник|среда|четверг|пятница|суббота|воскресенье|пн|вт|ср|чт|пт|сб|вс|(?:周|星期|週)[一二三四五六日天]|[月火水木金土日]曜日?|[월화수목금토일]요일|پیر|منگل|بدھ|جمعرات|ہفتہ|اتوار|thứ \w+|chủ nhật|pondělí|úterý|středa|čtvrtek|pátek|sobota|neděle|pondelok|utorok|streda|štvrtok|piatok|nedeľa|poniedziałek|wtorek|środa|czwartek|piątek|niedziela"
         r"|må?a?ndag|tis?r?s?dag|onsdag|torsdag|fredag|lø?ö?rdag|sø?ö?ndag|maanantai|tiistai|keskiviikko|torstai|perjantai|lauantai|sunnuntai|hétfő|kedd|szerda|csütörtök|péntek|szombat|vasárnap|luni|marți|miercuri|joi|vineri|sâmbătă|duminică"
         r"|ponedjeljak|ponedeljak|utorak|srijeda|sreda|četvrtak|petak|subota|nedjelja|nedelja|понеділок|вівторок|середа|четвер|п.?ятниця|субота|неділя|понеделник|вторник|сряда|четвъртък|петък|събота|неделя")
MONTHS = _MONTHS = (r"(?:jan|feb|mar|apr|may|jun|jul|aug|sept?|oct|nov|dec)(?:uary|ruary|ch|il|e|y|ust|tember|ober|ember)?|enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre|ene|abr|ago|dic|janvier|février|fév|mars|avril|avr|mai|juin|juillet|juil|août|septembre|octobre|novembre|décembre|déc"
           r"|januar|februar|märz|juni|juli|oktober|dezember|dez|okt|januari|februari|maret|mei|agustus|ogos|desember|disember|mac|julai|janeiro|fevereiro|março|maio|junho|julho|setembro|outubro|novembro|dezembro|gennaio|febbraio|aprile|maggio|giugno|luglio|settembre|ottobre|dicembre|ocak|şubat|mart|nisan|mayıs|haziran|temmuz|ağustos|eylül|ekim|kasım|aralık"
           r"|فروردین|اردیبهشت|خرداد|تیر|مرداد|شهریور|مهر|آبان|آذر|دی|بهمن|اسفند|يناير|فبراير|مارس|أبريل|مايو|يونيو|يوليو|أغسطس|سبتمبر|أكتوبر|نوفمبر|ديسمبر|جनवरी|फ़रवरी|फरवरी|मार्च|अप्रैल|मई|जून|जुलाई|अगस्त|सितंबर|अक्टूबर|नवंबर|दिसंबर|январ[ья]|феврал[ья]|марта?|апрел[ья]|ма[йя]|июн[ья]|июл[ья]|августа?|сентябр[ья]|октябр[ья]|ноябр[ья]|декабр[ья]"
           r"|ledna|února|března|dubna|května|června|července|srpna|září|října|listopadu|prosince|leden|únor|březen|duben|květen|červen|červenec|srpen|říjen|listopad|prosinec|januára|februára|marca|apríla|mája|júna|júla|augusta|septembra|októbra|novembra|decembra|január|február|máj|jún|júl|október"
           r"|stycznia|lutego|marca|kwietnia|maja|czerwca|lipca|sierpnia|września|października|listopada|grudnia|styczeń|luty|marzec|kwiecień|czerwiec|lipiec|sierpień|wrzesień|październik|grudzień|siječnja|veljače|ožujka|travnja|svibnja|lipnja|srpnja|kolovoza|rujna|studenoga?|prosinca"
           r"|tammi\w*|helmi\w*|maalis\w*|huhti\w*|touko\w*|kesäkuu\w*|heinäkuu\w*|eloku\w*|syysku\w*|lokaku\w*|marrasku\w*|jouluku\w*|március|április|május|június|július|augusztus|szeptember|maj|marts|augusti|ianuarie|februarie|martie|aprilie|iunie|iulie|septembrie|octombrie|noiembrie|decembrie|maart|augustus"
           r"|січня|лютого|березня|квітня|травня|червня|липня|серпня|вересня|жовтня|листопада|грудня|януари|февруари|март|април|юни|юли|август|септември|октомври|ноември|декември|tháng \d\d?")
# "01.12.2026", "16. 1. 2027", "01.05.", "2027. 01. 15."
_DAY = r"(?:\d{1,2}\.\s?\d{1,2}\.\s?(?:\d{4}|\d{2})(?!\d)|\d{1,2}\.\s?\d{1,2}\.(?!\s?\d)|\d{4}\.\s?\d{1,2}\.\s?\d{1,2}\.?(?!\d))"
_COUNTED_TIMES = (r"(?:day|week|month|year|hour|quarter|term|hari|minggu|bulan|tahun|d[ií]a|semana|mes|jour|semaine|mois|tag|woche|monat|giorno|settimana|gün|hafta|ay|روز|هفته|ماه|سال|اليوم|يوم|الأسبوع|أسبوع|दिन|सप्ताह|महीना|день|неделя|第)\s?(?:\d+|ke-\d+|one|two|three|four|five|six|seven|اول|دوم|سوم|چهارم|پنجم|ششم|هفتم|الأول|الثاني|الثالث|الرابع|الخامس|पहला|pertama|kedua|ketiga)"
                  r"|(?:first|second|third|fourth|fifth|last|next) (?:day|week|month|term|quarter)|q[1-4]|\d+(?:st|nd|rd|th)? (?:day|week|month|hour)s?|\d+\.? (?:gün|hafta|tag|woche)|\d+\s?(?:日|月|年|주차|일|월)")
_PARTS = (r"(?:pagi|siang|sore|petang|malam|tengah (?:hari|malam)|noon|midnight|in the (?:morning|afternoon|evening)|at night|de la (?:ma[ñn]ana|tarde|noche)|da (?:manhã|tarde|noite)|du (?:matin|soir)|de l.après-midi|(?:di|del) (?:mattina|pomeriggio|sera)|uhr(?: (?:morgens|abends))?"
          r"|صبح|ظهر|بعد ?از ?ظهر|بعدازظهر|عصر|غروب|شب|نیمه ?شب|صباح[اً]*|ظهر[اً]*|مساء[اً]*|عصر[اً]*|ليل[اً]*|बजे|सुबह|दोपहर|शाम|रात|утра|дня|вечера|ночи)")
_DAYPARTS = (r"(?:early |late )?(?:morning|afternoon|evening|night|noon|midnight|breakfast|lunch|dinner)|pagi|petang|malam|siang|sore|tengah hari|mañana|tarde|noche|mediodía|matin|midi|après-midi|soir(?:ée)?|morgens?|mittags?|nachmittags?|abends?|manhã|noite|mattina|pomeriggio|sera|sabah|öğle|öğleden sonra|akşam|gece"
             r"|صبح|ظهر|بعد ?از ?ظهر|بعدازظهر|عصر|غروب|شب|الصباح|الظهر|المساء|सुबह|दोपहर|शाम|रात|утро|день|вечер|ночь")
_CLOCK = (rf"(?:[01]?\d|2[0-4])[:.][0-5]\d(?!\d|\.(?:\s|\d|:|\Z))(?:\s?[ap]\.?m\b\.?|\s{_PARTS}(?!\w))?|\d{{1,2}}\s?[ap]\.?m\b\.?|\d{{1,2}}\s?(?:uhr|h)\b(?:\s?[0-5]\d)?|\d{{1,2}}\s{_PARTS}(?!\w)"
          r"|(?:ساعت|الساعة|pukul|jam|a las|à)\s\d{1,2}(?![\d:.,%])")
_YEAR = r"(?:1[3-9]|20)\d\d"
_WHEN = re.compile(rf"(?:(?:ساعت|pukul|jam|at|um|à|a las|saat|الساعة|bei|on|بامداد|صبح)\s+)?(?:{_DAY}|(?:{_CLOCK})|(?:{_DAYPARTS})(?!\w)|(?:{_DAYS})(?![^\W\d_])|(?:{_COUNTED_TIMES})(?!\w)|(?:\d{{1,2}}(?:st|nd|rd|th|\.|er)?\s+(?:de\s+)?)?(?:{_MONTHS})\b\.?|\d{{1,2}}[./-]\d{{1,2}}(?:[./-]\d{{2,4}})?(?!\d)|{_YEAR}(?:\.\s?(?:{_MONTHS})\b)?(?!\d))", re.IGNORECASE)
TIME_FIRST = re.compile(rf"\s*((?:{_CLOCK})(?:\s*(?:-|–|—|to|bis|à|تا|hingga|sampai|until)\s*(?:{_CLOCK}))?)\s*(?:[:：,،|–—-]\s*)?(?=\S)(?![:\d])", re.IGNORECASE)
HOURS = re.compile(rf"(?:{_CLOCK}|\d{{1,2}})\s*(?:-|–|—|to|bis|à|às|as|a|تا|hingga|sampai|until|till|e|ate|até|do|إلى)\s*(?:{_CLOCK}|\d{{1,2}})|closed|tutup|تعطیل|بسته|cerrado|fermé|geschlossen|kapalı|مغلق|बंद|fechado|chiuso", re.IGNORECASE)
CLOCK = re.compile(rf"\s*(?:{_CLOCK})", re.IGNORECASE)
# "2.15" is as often an amount as a time of day, so only the colon and words such as "pm" tell.
DATED = re.compile(rf"\d\s*(?:{_MONTHS})\b|\b(?:{_MONTHS})\s*\d|\d:[0-5]\d|(?=\S*\s?[^\W\d_])(?!\d+[.:]\d+(?!\s?[ap]\.?m\b|\s{_PARTS}(?!\w)))(?:{_CLOCK})|\d[/.-]\d+[/.-]\d", re.IGNORECASE)

_DATE = rf"(?:\d{{1,2}}(?:st|nd|rd|th|er|º|\.)?\s(?:de\s|of\s)?(?:{_MONTHS})\b|(?<![^\W\d_])(?:{_MONTHS})\s\d{{1,2}}(?:st|nd|rd|th)?(?!\d))(?:,?\s(?:de\s)?{_YEAR}(?!\d))?"
# A day or an hour inside a sentence, with the weekday beside it: "Monday 6 September 2027", "3 Eylül 2027 Cuma", "9 to 3 pm", "07.35".
WHEN_IN_TEXT = re.compile(rf"(?:(?<![^\W\d_])(?:{_DAYS}),?\s)?{_DATE}(?:,?\s(?=[^\W\d_]{{4}})(?:{_DAYS})(?![^\W\d_]))?|(?<![\d.,:/+-])\d{{1,2}}(?:[:.][0-5]\d)?\s?(?:-|–|—|to|until|till|and|bis|und|et|à|a|y|e|i|en|tot|dan|تا|و|hingga|sampai)\s?(?:{_CLOCK})(?![\d%])"
                          rf"|(?<![\d.,:/+-])(?:{_CLOCK})(?:\s?(?:-|–|—|to|until|till|bis|a|à|às|as|até|hasta|tot|ile|تا|hingga|sampai|do|до)\s?(?:{_CLOCK}))?(?![\d%])", re.IGNORECASE)
AROUND = {"a", "partir", "das", "às", "as", "ab", "um", "from", "at", "about", "around", "ok", "od", "o", "godz", "około", "dès", "à", "de", "del", "desde", "las", "los", "alle", "dalle", "ore", "van", "vanaf", "om", "tot", "rond",
           "kl", "ca", "saat", "saati", "jam", "pukul", "mulai", "starting", "the", "on", "le", "el", "il", "am", "den", "dne", "v", "в", "с", "около", "از", "ساعت", "الساعة", "to", "until", "till", "bis", "uhr", "h", "u", "uur", "and", "و", "تا", "e", "y", "et", "und", "i"}


def is_day(words):
    """Say whether words name a day, perhaps with its hours, and nothing else: "Saturday 8 May 2027, about 21:00"."""
    plain = plain_digits(words)
    rest = _WHEN.sub(" ", WHEN_IN_TEXT.sub(" ", plain))
    return bool(re.search(_DATE, plain, re.IGNORECASE)) and all(word in AROUND for word in re.findall(r"[^\W_]+", rest.casefold()))


_AND = re.compile(r"(?:to|till|until|thru|and|bis|und|a|y|à|au|et|e|hingga|sampai|dan|ile|ve|t/m|en|до|и)\s+", re.IGNORECASE)


def is_time(name):
    """Say whether a name is a day, a month, a year or a time of day: "Mon", "14 June", "Week 2", "9:00", "2021 to 2024"."""
    plain = plain_digits(name).strip(" *")
    found = _WHEN.match(plain) if len(plain) <= 40 else None
    if found is None:
        return False
    # "Sun" is a day, and so is "Sat evening", but "Sun hat", "Do it" and "Sam Miller" are not.
    word, rest = found[0], plain[found.end():]
    return not (word.isalpha() and len(word) < 5 and word.isascii() and re.match(r"\s+[^\W\d_]", rest)) or bool(_WHEN.match(_AND.sub("", rest.strip())))
