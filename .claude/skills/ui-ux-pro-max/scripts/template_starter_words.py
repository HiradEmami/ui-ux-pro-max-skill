"""Words of the starter pages: labels in the reader's language, and what a brief asks for.

- ``label(name, language)``: one fixed label, in English when the language has no translation.
- ``guess_language(text)``: the language of a brief or of notes, from its script, its words and their spelling.
- ``language_code(value)``: the tag of a language given by tag or by its English name.
- ``match_brief(brief) -> Match``: the page kind, runners-up, colour set, picture and variant for a brief.
- ``brief_title(brief)``: the brief without its "make me a page about".
"""

from collections import Counter
from functools import lru_cache
from itertools import groupby
from math import exp, log
import re
from typing import NamedTuple
import unicodedata


_LABELS = {
    # language: skip, menu, legend for a table under a chart, recommended, right, wrong, answer, yes, no, no value, total, average, warning, subtotal, what an invoice lists, its amount
    "en": ("Skip to the content", "Main", "The numbers", "Suggested", "Correct", "Not this one", "Answer", "Yes", "No", "No number", "Total", "Average", "Warning", "Subtotal", "Item", "Amount", "Still to pay", "Upper", "Lower", "[photo]"),
    "fa": ("رفتن به متن", "فهرست", "عددها", "پیشنهاد", "درست", "این یکی نه", "پاسخ", "بله", "خیر", "بدون عدد", "جمع", "میانگین", "هشدار", "جمع پیش از مالیات", "شرح", "مبلغ", "مانده", "عدد بالا", "عدد پایین", "[عکس]"),
    "ar": ("انتقل إلى المحتوى", "القائمة", "الأرقام", "المقترح", "صحيح", "ليس هذا", "الإجابة", "نعم", "لا", "لا يوجد رقم", "المجموع", "المتوسط", "تحذير", "المجموع قبل الضريبة", "البند", "المبلغ", "المتبقي", "الرقم العلوي", "الرقم السفلي", "[صورة]"),
    "he": ("דילוג לתוכן", "תפריט", "המספרים", "מומלץ", "נכון", "לא זו", "תשובה", "כן", "לא", "אין מספר", "סך הכול", "ממוצע", "אזהרה", "סכום ביניים", "פריט", "סכום", "נותר לתשלום", "הערך העליון", "הערך התחתון", "[תמונה]"),
    "zh": ("跳到正文", "菜单", "数据", "推荐", "正确", "不是这个", "答案", "是", "否", "无数据", "合计", "平均", "注意", "小计", "项目", "金额", "尚需支付", "高压", "低压", "[照片]"),
    "ja": ("本文へ移動", "メニュー", "数値", "おすすめ", "正解", "ちがいます", "答え", "はい", "いいえ", "数値なし", "合計", "平均", "注意", "小計", "項目", "金額", "お支払い残額", "上の血圧", "下の血圧", "[写真]"),
    "hi": ("सामग्री पर जाएँ", "मेनू", "आँकड़े", "सुझाव", "सही", "यह नहीं", "उत्तर", "हाँ", "नहीं", "कोई संख्या नहीं", "कुल", "औसत", "चेतावनी", "उप-योग", "विवरण", "राशि", "बाकी राशि", "ऊपर का", "नीचे का", "[फ़ोटो]"),
    "de": ("Zum Inhalt", "Menü", "Die Zahlen", "Vorschlag", "Richtig", "Das nicht", "Antwort", "Ja", "Nein", "Keine Zahl", "Summe", "Durchschnitt", "Achtung", "Zwischensumme", "Posten", "Betrag", "Noch zu zahlen", "Oberer Wert", "Unterer Wert", "[Foto]"),
    "es": ("Ir al contenido", "Menú", "Los números", "Sugerencia", "Correcto", "Esta no", "Respuesta", "Sí", "No", "Sin dato", "Total", "Media", "Atención", "Subtotal", "Concepto", "Importe", "Queda por pagar", "Alta", "Baja", "[foto]"),
    "fr": ("Aller au contenu", "Menu", "Les chiffres", "Suggestion", "Exact", "Pas celle-ci", "Réponse", "Oui", "Non", "Aucun chiffre", "Total", "Moyenne", "Attention", "Sous-total", "Désignation", "Montant", "Reste à payer", "Systolique", "Diastolique", "[photo]"),
    "pt": ("Ir para o conteúdo", "Menu", "Os números", "Sugestão", "Certo", "Esta não", "Resposta", "Sim", "Não", "Sem número", "Total", "Média", "Atenção", "Subtotal", "Descrição", "Valor", "Falta pagar", "Máxima", "Mínima", "[foto]"),
    "id": ("Langsung ke isi", "Menu", "Angkanya", "Saran", "Benar", "Bukan ini", "Jawaban", "Ya", "Tidak", "Tidak ada angka", "Total", "Rata-rata", "Perhatian", "Subtotal", "Uraian", "Jumlah", "Sisa pembayaran", "Atas", "Bawah", "[foto]"),
    "ms": ("Terus ke kandungan", "Menu", "Angka", "Cadangan", "Betul", "Bukan ini", "Jawapan", "Ya", "Tidak", "Tiada angka", "Jumlah", "Purata", "Perhatian", "Subjumlah", "Butiran", "Amaun", "Baki perlu dibayar", "Atas", "Bawah", "[gambar]"),
    "tr": ("İçeriğe geç", "Menü", "Sayılar", "Öneri", "Doğru", "Bu değil", "Cevap", "Evet", "Hayır", "Sayı yok", "Toplam", "Ortalama", "Dikkat", "Ara toplam", "Açıklama", "Tutar", "Kalan tutar", "Büyük tansiyon", "Küçük tansiyon", "[fotoğraf]"),
    "ru": ("К содержанию", "Меню", "Цифры", "Рекомендуем", "Верно", "Не этот", "Ответ", "Да", "Нет", "Нет числа", "Итого", "Среднее", "Внимание", "Подытог", "Наименование", "Сумма", "Осталось оплатить", "Верхнее", "Нижнее", "[фото]"),
    "ko": ("본문으로 건너뛰기", "메뉴", "수치", "추천", "정답", "이건 아니에요", "답", "예", "아니요", "숫자 없음", "합계", "평균", "주의", "소계", "항목", "금액", "남은 금액", "최고 혈압", "최저 혈압", "[사진]"),
    "it": ("Vai al contenuto", "Menu", "I numeri", "Consigliato", "Giusto", "Non questa", "Risposta", "Sì", "No", "Nessun numero", "Totale", "Media", "Attenzione", "Subtotale", "Descrizione", "Importo", "Resta da pagare", "Massima", "Minima", "[foto]"),
    "nl": ("Naar de inhoud", "Menu", "De cijfers", "Suggestie", "Goed", "Deze niet", "Antwoord", "Ja", "Nee", "Geen cijfer", "Totaal", "Gemiddeld", "Let op", "Subtotaal", "Omschrijving", "Bedrag", "Nog te betalen", "Bovendruk", "Onderdruk", "[foto]"),
    "pl": ("Przejdź do treści", "Menu", "Liczby", "Propozycja", "Dobrze", "Nie ta", "Odpowiedź", "Tak", "Nie", "Brak liczby", "Razem", "Średnio", "Uwaga", "Suma częściowa", "Pozycja", "Kwota", "Pozostało do zapłaty", "Górne", "Dolne", "[zdjęcie]"),
    "vi": ("Đến phần nội dung", "Menu", "Các con số", "Gợi ý", "Đúng", "Không phải câu này", "Đáp án", "Có", "Không", "Không có số", "Tổng", "Trung bình", "Chú ý", "Tạm tính", "Nội dung", "Số tiền", "Còn phải trả", "Huyết áp trên", "Huyết áp dưới", "[ảnh]"),
    "ur": ("متن پر جائیں", "فہرست", "اعداد", "تجویز", "درست", "یہ نہیں", "جواب", "ہاں", "نہیں", "کوئی عدد نہیں", "کل", "اوسط", "خبردار", "ٹیکس سے پہلے", "تفصیل", "رقم", "باقی رقم", "اوپر والا", "نیچے والا", "[تصویر]"),
}
_LABEL_NAMES = ("skip", "menu", "numbers", "pick", "right", "wrong", "answer", "yes", "no", "none", "total", "average", "warning", "subtotal", "item", "amount", "due", "upper", "lower", "photo")

LANGUAGE_NAMES = {
    "en": "English", "fa": "Persian", "ar": "Arabic", "he": "Hebrew", "zh": "Chinese", "ja": "Japanese", "ko": "Korean",
    "hi": "Hindi", "de": "German", "es": "Spanish", "fr": "French", "pt": "Portuguese", "id": "Indonesian", "ms": "Malay",
    "tr": "Turkish", "ru": "Russian", "ur": "Urdu", "it": "Italian", "nl": "Dutch", "pl": "Polish", "vi": "Vietnamese",
    "bn": "Bengali", "pa": "Punjabi", "gu": "Gujarati", "ta": "Tamil", "te": "Telugu", "kn": "Kannada", "ml": "Malayalam",
    "si": "Sinhala", "th": "Thai", "el": "Greek", "ka": "Georgian", "hy": "Armenian", "am": "Amharic",
}


_OTHER_NAMES = {
    "farsi": "fa", "dari": "fa", "bahasa melayu": "ms", "bahasa malaysia": "ms", "malaysian": "ms", "bahasa indonesia": "id", "bahasa": "id",
    "mandarin": "zh", "simplified chinese": "zh", "traditional chinese": "zh-Hant", "brazilian portuguese": "pt-BR", "castilian": "es", "flemish": "nl",
}


def language_code(value):
    """Return the tag of a language given by tag or English name: "Persian" is fa, "pt_BR" is pt-BR."""
    text = re.sub(r"\s+", " ", str(value)).strip()
    known = {**_OTHER_NAMES, **{name.casefold(): code for code, name in LANGUAGE_NAMES.items()}}
    if text.casefold() in known:
        return known[text.casefold()]
    tag = text.replace("_", "-")
    if re.fullmatch(r"[A-Za-z]{2,3}(?:-[A-Za-z0-9]{1,8})*", tag):
        return tag
    named = next((known[word] for word in re.findall(r"[^\W\d_]+", text.casefold()) if word in known), None)       # "Spanish (Mexico)"
    if named:
        return named
    raise ValueError(f'Language "{text[:40]}" is not known by name. Use its short tag, such as en, fa, ms or pt-BR.')


def primary(language):
    return language.lower().split("-")[0]


# phone, email, address, website: agents write these in English even on a page in another language
_REACH = {
    "fa": ("تلفن", "ایمیل", "نشانی", "وب‌سایت"), "ar": ("الهاتف", "البريد الإلكتروني", "العنوان", "الموقع الإلكتروني"), "he": ("טלפון", "דוא\"ל", "כתובת", "אתר"), "ur": ("فون", "ای میل", "پتہ", "ویب سائٹ"),
    "zh": ("电话", "邮箱", "地址", "网站"), "ja": ("電話", "メール", "住所", "ウェブサイト"), "ko": ("전화", "이메일", "주소", "웹사이트"), "hi": ("फ़ोन", "ईमेल", "पता", "वेबसाइट"), "vi": ("Điện thoại", "Email", "Địa chỉ", "Trang web"),
    "de": ("Telefon", "E-Mail", "Adresse", "Website"), "es": ("Teléfono", "Correo", "Dirección", "Sitio web"), "fr": ("Téléphone", "E-mail", "Adresse", "Site web"), "pt": ("Telefone", "E-mail", "Endereço", "Site"), "it": ("Telefono", "E-mail", "Indirizzo", "Sito web"),
    "id": ("Telepon", "Email", "Alamat", "Situs web"), "ms": ("Telefon", "E-mel", "Alamat", "Laman web"), "tr": ("Telefon", "E-posta", "Adres", "Web sitesi"), "ru": ("Телефон", "Эл. почта", "Адрес", "Сайт"), "nl": ("Telefoon", "E-mail", "Adres", "Website"), "pl": ("Telefon", "E-mail", "Adres", "Strona"),
}


def reach_word(name, language):
    """Return "Phone" and the like in the language of the page, and any other name as it is."""
    names = ("phone", "email", "address", "website")
    row = _REACH.get(primary(language))
    return row[names.index(name.strip().casefold())] if row and name.strip().casefold() in names else name


# "To", "Deposit paid" and "Discount" stand in the guide, so agents write them in English on a bill in any language.
_BILL_WORDS = {
    "fa": ("برای", "پیش‌پرداخت دریافت‌شده", "تخفیف"), "ar": ("إلى", "عربون مدفوع", "خصم"), "he": ("לכבוד", "מקדמה ששולמה", "הנחה"), "ur": ("بنام", "پیشگی ادا شدہ", "رعایت"), "zh": ("客户", "已付定金", "折扣"),
    "ja": ("宛先", "内金（入金済み）", "割引"), "ko": ("받는 분", "계약금 입금", "할인"), "hi": ("प्रति", "अग्रिम भुगतान प्राप्त", "छूट"),
    "vi": ("Kính gửi", "Đã đặt cọc", "Giảm giá"), "de": ("An", "Anzahlung erhalten", "Rabatt"), "es": ("Para", "Anticipo pagado", "Descuento"), "fr": ("À", "Acompte versé", "Remise"), "pt": ("Para", "Sinal pago", "Desconto"),
    "it": ("A", "Acconto versato", "Sconto"), "id": ("Kepada", "Uang muka dibayar", "Diskon"), "ms": ("Kepada", "Deposit dibayar", "Diskaun"),
    "tr": ("Sayın", "Ödenen kapora", "İndirim"), "ru": ("Кому", "Внесённый аванс", "Скидка"), "nl": ("Aan", "Aanbetaling voldaan", "Korting"), "pl": ("Dla", "Zaliczka wpłacona", "Rabat"),
}


def bill_word(name, language):
    """Return "To", "Deposit paid" and "Discount" in the language of the bill, and any other name as it is."""
    names, row = ("to", "deposit paid", "discount"), _BILL_WORDS.get(primary(language))
    return row[names.index(name.strip().casefold())] if row and name.strip().casefold() in names else name


def label(name, language):
    row = _LABELS.get(primary(language), _LABELS["en"])
    return row[_LABEL_NAMES.index(name)]


# The language of a text --------------------------------------------------------------------------------------

# For each language the words that stand in almost any notes: the small words, the days, months and numbers, and some words about prices, people,
# meals and journeys. They do two jobs: they speak for their language, and their letters show what its other words look like.
# Only some of these languages have labels of their own here. The others stand here so that their pages do not get the labels of a neighbour.
_WORDS = {
    "latin": {
        "en": "the a an and or but not no yes of to in on at by for from with without about after before until between per as if than i you he she it we they my your his her our their this that these there here is are was were be has have "
              "had do does did will can could would should must may who what when where why which how many much more most less all every each any some only also just new old good best big small first last next open closed free monday "
              "tuesday wednesday thursday friday saturday sunday tue wed thu fri sat sun january february march april june july august september october november december one two three four five six seven eight nine ten day days week month "
              "year hour hours minutes today tomorrow yesterday morning evening night weekend price total paid discount tax bill invoice work job labour delivery customer call menu soup coffee bread cake water lunch dinner food children "
              "kids people men women family mother father mum dad house home kitchen bathroom room hall bike ticket school class lesson lessons birthday wedding party invitation bring born died funeral recipe steps trip arrival flight shop "
              "store please thank thanks lost found missing dog cat experience languages skills website page make guide list plan rules notes report sales quiz question questions answer name left right budget team am so out up off back us "
              "them him me book business cleaning customers daily friend friends garden great hair history holiday learn meeting monthly phone prices project repair results science site spring story student students summer survey teacher "
              "travel weekly winter bakery restaurant",
        "de": "der die das den dem des ein eine einen einem einer und oder aber nicht kein keine ja nein von zu zum zur in im an am auf aus bei für mit ohne über nach vor bis zwischen je pro ab als wenn ich du er sie es wir ihr mein meine "
              "meinen meiner meinem dein sein ihre ihres unser unsere unseren unserer uns euch sich dieser diese ist sind war waren hat haben wird werden kann können muss soll wer was wann wo warum wie welche welcher welches viel viele mehr "
              "weniger alle jede jeder jeden sehr nur auch noch schon hier neu neue alt gut beste besser groß klein erste letzte nächste offen geöffnet geschlossen frei kostenlos montag dienstag mittwoch donnerstag freitag samstag sonntag "
              "januar februar märz april mai juni juli august september oktober november dezember eins zwei drei vier fünf sechs sieben acht neun zehn tag tage woche monat jahr jahre jahren stunde stunden std minuten uhr heute morgen "
              "gestern abend nachmittag preis preise summe gesamt bezahlt zahlen anzahlung rabatt steuer mwst rechnung angebot arbeit arbeitszeit anfahrt lieferung kunde firma familie herr frau anruf telefon adresse suppe kaffee brot kuchen "
              "wasser mittagessen abendessen essen kinder leute herren damen mutter vater opa haus wohnung küche bad zimmer fahrrad schule klasse schüler unterricht geburtstag hochzeit feier fest einladung mitbringen geboren gestorben "
              "verstorben beerdigung rezept zutaten zubereitung reise ankunft anreise abreise laden geschäft bitte danke verloren vermisst gesucht hund katze erfahrung sprachen ausbildung beruf seite liste plan regeln bericht frage fragen "
              "antwort name links rechts mieten kaufen verkaufen restaurant man wieder wurde getränke umzug abschied bewerbung bäckerei bruder garten gegangen hunde katzen kurs kündigung lebenslauf lehrerin letzten letzter mitarbeiter müll "
              "schwester speisekarte strom tarif umsatz vergleich vom wochenplan",
        "fr": "le la les l un une des du de d et ou mais ne pas n non oui à au aux en dans sur sous par pour avec sans chez après avant entre jusqu dès comme si que qu je j tu il elle on nous vous ils elles mon ma mes ton votre vos notre "
              "nos son sa ses leur ce cet cette ces c est sont était a ont être avoir fait sera peut faut qui quoi quand où pourquoi comment quel quelle quels combien plus moins tout tous toute toutes chaque très aussi encore ici nouveau "
              "nouvelle bon bonne meilleur mieux grand petit premier dernier prochain ouvert ouverte fermé fermée fermeture gratuit lundi mardi mercredi jeudi vendredi samedi dimanche janvier février mars avril mai juin juillet août "
              "septembre octobre novembre décembre deux trois quatre cinq six sept huit neuf dix jour jours semaine mois an ans année heure heures minutes aujourd hui demain hier matin soir midi prix total payé versé acompte remise tva "
              "facture devis travail travaux main livraison déplacement client entreprise famille monsieur madame mme téléphone adresse soupe café pain gâteau eau dîner repas enfants enfant personnes hommes femmes mère père frère sœur "
              "maison appartement cuisine salle chambre vélo école classe cours anniversaire mariage fête invitation apporter né née mort décédé décès obsèques recette ingrédients préparation étapes voyage arrivée départ retour boutique "
              "magasin merci perdu disparu chien chat expérience langues formation page liste règles rapport question questions réponse nom gauche droite louer acheter vendre restaurant se s m lui boissons carte boulangerie chiens coiffure "
              "comparer créer depuis déménagement dépenses emploi faire femme fille loyer perdue plomberie recherche salon tarifs tâches vacances vente ventes veux voiture vélos vêtements électricien",
        "es": "el la los las un una unos unas lo y o e pero no sí de del a al en con sin por para sobre desde hasta entre como si que yo tú él ella nosotros mi mis tu su sus nuestro nuestra nuestros nuestras este esta estos eso es son era "
              "fue está están hay ha han tiene tienen ser hacer puede quién qué cuándo cuando dónde donde cómo cuál cuánto cuántos cuántas más menos todo todos toda todas cada muy también solo ya aquí nuevo nueva nuevos bueno buena mejor "
              "grande pequeño primer primero último próximo abierto abierta cerrado cerrada gratis lunes martes miércoles jueves viernes sábado domingo enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre "
              "uno dos tres cuatro cinco seis siete ocho nueve diez día días semana mes meses año años hora horas minutos hoy mañana ayer tarde noche precio precios total pagado anticipo descuento iva factura presupuesto trabajo trabajos "
              "obra mano entrega cliente empresa familia señor señora llamar teléfono dirección sopa café pan agua almuerzo comida cena niños personas hombres mujeres madre padre casa piso cocina baño habitación bici bicicleta escuela "
              "colegio clase clases cumpleaños boda fiesta invitación traer nacido nació murió falleció funeral receta ingredientes pasos preparación viaje llegada salida vuelta regreso tienda gracias perdido perdió perro gato experiencia "
              "idiomas formación página lista reglas informe pregunta preguntas respuesta nombre izquierda derecha alquilar comprar vender venta quiero se le les nos ni restaurante carta bebidas carrera abuela abuelo alquiler alquilo amiga "
              "amigo aviso comparar cáncer despido dinero empleo esquela estudio fallecimiento gastos hermana hermano hija hijo horario maestra mudanza negocio peluquería reunión ropa taller tarifas tenemos vacaciones ventas vuelo vuelos",
        "pt": "o a os as um uma uns umas e ou mas não sim de do da dos das em no na nos nas ao à aos com sem por pelo pela para sobre desde até entre como se que eu tu ele ela nós você meu minha meus minhas seu sua seus nosso nossa nossos "
              "este esta isso é são era foi está estão há tem têm ser fazer pode quem quê quando onde qual quanto quantos quantas mais menos todo todos toda todas cada muito também só já aqui novo nova novos bom boa melhor grande pequeno "
              "primeiro último próximo aberto aberta fechado fechada grátis segunda terça quarta quinta sexta feira sábado domingo janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro dois duas três "
              "quatro cinco seis sete oito nove dez dia dias semana mês meses ano anos hora horas minutos hoje amanhã ontem manhã tarde noite preço preços total pago paga sinal desconto iva fatura orçamento trabalho obra mão entrega cliente "
              "empresa família senhor senhora ligar telefone endereço morada sopa café pão bolo água almoço jantar comida crianças pessoas homens mulheres mãe pai filho filha casa cozinha banheiro quarto sala bicicleta escola turma aula "
              "aulas aniversário casamento festa convite trazer nasceu morreu faleceu falecimento funeral receita ingredientes preparo preparação passos viagem chegada saída volta loja obrigado obrigada bem perdido perdeu cão cachorro gato "
              "experiência línguas idiomas formação página lista regras relatório pergunta perguntas resposta nome esquerda direita alugar comprar vender venda quero negócio me lhe restaurante bebidas cardápio aluguel comparar currículo "
              "despesas emprego falecido férias padaria pintura prova roupas tarefas vendas voo voos",
        "it": "il lo la i gli le l un uno una e ed o ma non no sì di del dello della dei degli delle d a al allo alla ai agli alle da dal dalla dai in nel nella nei con senza per su sul sulla tra fra dopo prima fino come se che io tu lui "
              "lei noi voi mio mia miei tuo suo sua nostro nostra nostri questo questa è sono era ha hanno essere fare può chi cosa quando dove perché quale quali quanto quanti quante più meno tutto tutti tutta tutte ogni molto anche solo "
              "già qui nuovo nuova nuovi buono buona migliore meglio grande piccolo primo ultimo prossimo aperto aperta chiuso chiusa gratis lunedì martedì mercoledì giovedì venerdì sabato domenica gennaio febbraio marzo aprile maggio "
              "giugno luglio agosto settembre ottobre novembre dicembre due tre quattro cinque sei sette otto nove dieci giorno giorni settimana mese mesi anno anni ora ore minuti oggi domani ieri mattina sera pomeriggio prezzo prezzi "
              "totale pagato acconto sconto iva fattura preventivo lavoro lavori consegna cliente ditta famiglia signor signora chiamare telefono indirizzo zuppa caffè pane torta acqua pranzo cena cibo bambini persone uomini donne madre "
              "padre casa cucina bagno camera bici scuola classe lezione lezioni compleanno matrimonio festa invito portare nato morto funerale ricetta ingredienti preparazione viaggio arrivo partenza ritorno volo negozio grazie perso "
              "smarrito cane gatto esperienza lingue formazione pagina lista regole relazione domanda domande risposta nome sinistra destra affittare comprare vendere vendita spese spesa si ci mi ti vi ne ristorante bevande costi figlia "
              "figlio partiamo voli albergo confronto",
        "nl": "de het een en of maar niet geen ja nee van te ter in op aan bij voor met zonder over uit naar na tot tussen per vanaf als dan dat ik je jij hij zij ze wij we jullie u mijn jouw zijn haar ons onze uw deze dit die is was waren "
              "heeft hebben hebt wordt worden kan kunnen moet zal wie wat wanneer waar waarom hoe welke hoeveel veel meer minder alle elke ieder heel zeer ook nog al alleen hier nieuw nieuwe oud goed beste beter groot grote klein kleine "
              "eerste laatste volgende open gesloten gratis vrij maandag dinsdag woensdag donderdag vrijdag zaterdag zondag januari februari maart april mei juni juli augustus september oktober november december twee drie vier vijf zes "
              "zeven acht negen tien dag dagen week maand jaar uur uren minuten vandaag morgen gisteren ochtend middag avond prijs prijzen totaal betaald betalen aanbetaling ontvangen korting btw factuur offerte werk arbeid voorrijkosten "
              "levering klant bedrijf familie meneer mevrouw bellen telefoon adres soep koffie brood taart water lunch eten kinderen mensen mannen vrouwen moeder vader huis woning keuken badkamer kamer fiets school klas les lessen "
              "verjaardag bruiloft feest uitnodiging meenemen geboren overleden uitvaart recept ingrediënten bereiding stappen reis aankomst vertrek terug winkel graag bedankt dank kwijt vermist verloren gezocht hond kat ervaring talen "
              "opleiding pagina lijst regels verslag vraag vragen antwoord naam links rechts huren kopen verkopen verven menukaart zich weer dranken vakantie vergelijking bakkerij",
        "pl": "i a oraz lub albo ale nie tak z ze w we na do od dla po o u przy przez przed za bez pod nad między co jak jeśli że ja ty on ona my wy oni mój moja moje mojej mojego nasz nasza nasze naszej pan pani pana się ten ta to jest są "
              "był była było ma mają będzie może można kto kiedy gdzie dlaczego który która które ile ilu więcej mniej wszystko wszystkie każdy każda bardzo tylko też już tutaj nowy nowa nowe dobry dobra najlepszy lepszy duży mały pierwszy "
              "ostatni następny otwarte nieczynne zamknięte darmo poniedziałek wtorek środa czwartek piątek sobota niedziela stycznia lutego marca kwietnia maja czerwca lipca sierpnia września października listopada grudnia styczeń luty "
              "marzec kwiecień maj czerwiec lipiec sierpień wrzesień październik listopad grudzień jeden dwa trzy cztery pięć sześć siedem osiem dziewięć dziesięć dzień dni tydzień tygodnia miesiąc rok roku lat lata godz godzina godziny "
              "godzin minut dziś jutro wczoraj rano wieczorem cena ceny razem suma zapłacono zaliczka rabat vat faktura wycena praca robocizna dojazd dostawa klient firma rodzina telefon adres zupa kawa chleb ciasto woda obiad kolacja "
              "jedzenie dzieci osób osoby mężczyźni kobiety matka mama ojciec tata dom mieszkanie kuchnia łazienka pokój rower szkoła klasa lekcje urodziny ślub wesele impreza zaproszenie urodzony zmarł zmarła pogrzeb przepis składniki "
              "przygotowanie podróż wycieczka przyjazd wyjazd powrót sklep proszę dziękujemy zaginął zaginęła zgubiono pies kot doświadczenie języki wykształcenie strona lista zasady raport pytanie pytania odpowiedź imię lewo prawo wynająć "
              "kupić sprzedam jej jego ich napoje cennik kota porównanie wakacje zł",
        "tr": "ve veya ya da ama değil yok var hayır evet bir bu şu o ile için gibi kadar göre sonra önce arasında ben sen biz siz onlar benim bizim sizin senin onun mı mi mu mü olan olarak oldu olur ise de ki en çok az daha her tüm bütün "
              "bazı sadece hem artık burada kim ne nerede neden nasıl hangi kaç yeni eski iyi güzel büyük küçük ilk son gelecek açık kapalı ücretsiz pazartesi salı çarşamba perşembe cuma cumartesi pazar günü ocak şubat mart nisan mayıs "
              "haziran temmuz ağustos eylül ekim kasım aralık iki üç dört beş altı yedi sekiz dokuz on gün günler günlük hafta haftalık ay aylık yıl yıllık yaşında saat dakika bugün yarın dün sabah akşam öğle fiyat fiyatı fiyatlar toplam "
              "ödendi ödeme kapora indirim kdv fatura teklif iş işçilik teslimat müşteri şirket aile ailesi bay bayan ara telefon adres çorba çorbası kahve ekmek pasta su yemek yemeği çocuk çocuklar kişi erkek kadın anne annem baba babam ev "
              "kiralık mutfak banyo oda bisiklet okul okulu sınıf ders dersi doğum düğün nikah parti davet davetiye getirin doğdu öldü vefat cenaze tarif tarifi malzemeler yapılışı gezi gezisi varış dönüş dükkan mağaza lütfen teşekkürler "
              "kayıp kedi köpek deneyim diller eğitim sayfa sayfası liste listesi kurallar rapor soru cevap ad isim sol sağ satılık satış hakkında yap nedir içecekler annemin arkadaşım babamın borç davetiyesi dedem dedemin döngüsü etti "
              "haftanın işletme kardeşim karşılaştırma kedim köpeğim menüsü planı raporu satışı satışları teklifi vefatı özgeçmişim öğretmenim tl",
        "id": "dan atau tetapi tidak bukan ya yang di ke dari untuk dengan tanpa pada dalam oleh tentang setelah sebelum sampai antara per saya aku kamu anda dia kami kita mereka ini itu adalah ada akan sudah belum bisa harus dapat lebih "
              "kurang semua setiap sangat hanya juga lagi siapa apa kapan mana dimana mengapa kenapa bagaimana berapa baru lama bagus baik terbaik besar kecil pertama terakhir berikutnya buka tutup gratis senin selasa rabu kamis jumat sabtu "
              "minggu januari februari maret april mei juni juli agustus september oktober november desember satu dua tiga empat lima enam tujuh delapan sembilan sepuluh hari bulan tahun jam menit pukul besok kemarin pagi siang sore malam "
              "harga total dibayar bayar uang muka diskon ppn pajak tagihan faktur kerja pekerjaan jasa ongkos kirim pelanggan perusahaan keluarga bapak pak ibu bu telepon alamat kepada sup kopi roti kue air nasi ayam ikan makan makanan "
              "anak orang pria wanita ayah rumah dapur kamar mandi motor sepeda sekolah kelas pelajaran ulang pernikahan pesta undangan bawa lahir meninggal wafat pemakaman resep bahan cara membuat perjalanan tiba pulang berangkat toko "
              "warung tolong mohon terima kasih selamat datang hilang dicari anjing kucing pengalaman bahasa pendidikan halaman daftar aturan laporan pertanyaan jawaban nama kiri kanan sewa beli jual jualan penjualan jadwal buat karena "
              "sakit libur biaya utang rencana kuis kabar servis ganti bandingkan belajar berita buatkan cita duka gambar hidup hujan jalan kawan kesihatan lagu nenek surat ucapan umur potongan rambut perbandingan minuman acara berpulang "
              "bikin bisnis dokter gampang kabur karyawan liburan lowongan mau melunasi hewan rapat soal tarif tugas rp",
        "ms": "dan atau tetapi tidak tak bukan ya yang di ke dari daripada untuk dengan tanpa pada dalam oleh tentang selepas sebelum sehingga hingga antara per saya awak anda dia kami kita mereka ini itu adalah ialah ada akan telah sudah "
              "belum boleh perlu mesti lebih kurang semua setiap sangat hanya sahaja juga lagi siapa apa bila mana mengapa kenapa bagaimana berapa baru baharu lama bagus baik terbaik besar kecil pertama terakhir berikutnya buka tutup "
              "ditutup percuma isnin selasa rabu khamis jumaat sabtu ahad januari februari mac april mei jun julai ogos september oktober november disember satu dua tiga empat lima enam tujuh lapan sembilan sepuluh hari minggu bulan tahun "
              "jam minit pukul esok semalam pagi tengah petang malam harga jumlah dibayar bayar deposit diskaun cukai invois kerja upah penghantaran pelanggan syarikat keluarga encik puan cik telefon alamat kepada sup kopi roti kek air nasi "
              "ayam ikan makan makanan anak kanak orang lelaki wanita ibu bapa ayah emak rumah dapur bilik motosikal basikal sekolah kelas pelajaran cikgu jadi kahwin perkahwinan majlis kenduri jemputan bawa lahir meninggal dunia "
              "pengebumian jenazah resipi resepi bahan cara perjalanan percutian cuti tiba balik bertolak kedai gerai tolong sila terima kasih selamat datang hilang dicari anjing kucing pengalaman bahasa pendidikan laman halaman senarai "
              "peraturan laporan soalan jawapan kuiz nama kiri kanan sewa beli jual jualan jadual buat kerana sakit banjir notis perniagaan bajet hutang rancangan servis tukar kemas bandingkan belajar berita buatkan cita duka gambar hidup "
              "hujan jalan kawan kesihatan lagu nenek siang surat ucapan umur potongan rambut perbandingan minuman aturcara berhentikan doktor duit hantar homestay hujung kesan lepas maklumat mesyuarat nak pekerja peperiksaan perkhidmatan "
              "pindah projek sempena sukan tempahan terpaksa tuisyen ubat haiwan rm",
        "vi": "và hoặc hay nhưng không có của cho với ở tại trong ngoài trên dưới từ đến về sau trước giữa mỗi nếu là bị được đã đang sẽ rồi tôi bạn anh chị em ông bà chúng ta họ này đó kia các những một cái con người rất cũng chỉ còn hơn "
              "ít nhiều nhất tất cả ai gì khi nào đâu sao bao nhiêu mấy thế mới cũ tốt đẹp lớn nhỏ đầu cuối mở cửa đóng miễn phí thứ hai ba tư năm sáu bảy chủ nhật tháng bốn tám chín mười ngày tuần giờ phút hôm nay mai qua sáng trưa chiều "
              "tối giá tổng tiền trả cọc giảm thuế hóa đơn công việc làm giao hàng khách ty gia đình điện thoại địa súp cà phê bánh mì nước cơm gà cá ăn uống món trẻ nam nữ mẹ bố cha nhà bếp phòng xe đạp tàu trường lớp học bài cô sinh cưới "
              "tiệc mời mang mất tang lễ thức nguyên liệu cách nấu chuyến đi tiệm quán xin cảm ơn tìm lạc chó mèo kinh nghiệm tiếng ngôn ngữ trang danh sách nội quy báo cáo câu hỏi đáp tên trái phải thuê mua bán lịch sơn đ",
        "sv": "en ett den det de och eller men inte ingen ja nej av till i på från för med utan om efter innan före mellan per som jag du han hon vi ni min mitt mina din vår vårt våra er denna detta är var har hade blir kan ska måste vem "
              "vad när varför hur vilken många mycket mer alla varje bara också här ny nya gammal god bra bäst bästa stor liten första sista nästa öppet stängt gratis måndag tisdag onsdag torsdag fredag lördag söndag januari februari mars "
              "april maj juni juli augusti september oktober november december två tre fyra fem sex sju åtta nio tio dag dagar vecka månad år timmar timme minuter klockan idag imorgon morgon kväll pris summa betalt betalas rabatt moms "
              "faktura arbete arbetet kund företag familjen telefon adress soppa kaffe bröd kaka vatten middag mat barn personer mamma pappa hus hem kök köket badrum rum cykel skola klass födelsedag bröllop fest inbjudan född död begravning "
              "recept ingredienser gör så resa ankomst butik tack saknad försvunnen borttappad hund katt erfarenhet språk frågor svar vänster höger målning färg oss sig att betalning senast måla kr",
        "da": "en et den det de og eller men ikke ingen ja nej af til i på fra for med uden om efter før mellem per som jeg du han hun vi min mit mine din vores jeres jer denne dette er var har havde bliver kan skal må hvem hvad hvornår "
              "hvor hvorfor hvordan hvilken hvilke mange meget mere alle hver kun også her ny nye gammel god bedst bedste stor lille første sidste næste åben åbent lukket gratis mandag tirsdag onsdag torsdag fredag lørdag søndag januar "
              "februar marts april maj juni juli august september oktober november december to tre fire fem seks syv otte ni ti dag dage uge måned år timer time minutter klokken morgen aften pris betalt betales betaling rabat moms faktura "
              "regning arbejde arbejdet kunde firma familien telefon adresse suppe kaffe brød kage vand aftensmad mad børn personer mor far hus hjem køkken køkkenet badeværelse værelse have cykel skole klasse fødselsdag bryllup fest "
              "invitation født død begravelse opskrift ingredienser sådan gør rejse ankomst butik tak savnet væk hund kat erfaring sprog spørgsmål svar venstre højre maling senest udgifter os sig kr",
        "nb": "en et ei den det de og eller men ikke ingen ja nei av til i på fra for med uten om etter før mellom per som jeg du han hun vi min mitt mine din vår vårt våre dere deres denne dette er var har hadde blir kan skal må hvem hva "
              "når hvor hvorfor hvordan hvilken hvilke mange mye mer alle hver bare også her ny nye gammel god bra best beste stor liten første siste neste åpent stengt gratis mandag tirsdag onsdag torsdag fredag lørdag søndag januar "
              "februar mars april mai juni juli august september oktober november desember to tre fire fem seks sju åtte ni ti dag dager uke måned år timer time minutter klokken morgen kveld pris betalt betales betaling rabatt mva faktura "
              "arbeid arbeidet kunde firma familien telefon adresse suppe kaffe te brød kake vann lunsj middag mat barn personer mor far hus hjem kjøkken kjøkkenet bad rom sykkel skole klasse bursdag bryllup fest invitasjon født død "
              "begravelse oppskrift ingredienser slik gjør reise ankomst butikk takk savnet borte hund katt erfaring språk spørsmål svar venstre høyre maling kr",
        "fi": "ja tai mutta ei kyllä on ovat oli olla että jos kun kuin niin myös vain vielä jo tämä se ne nämä minä sinä hän me he minun sinun meidän teidän kanssa ilman jälkeen ennen välillä asti alkaen kuka mikä mitä milloin missä miksi "
              "miten kuinka monta paljon enemmän kaikki joka erittäin täällä uusi uudet vanha hyvä paras suuri pieni ensimmäinen viimeinen seuraava auki avoinna suljettu ilmainen maanantai tiistai keskiviikko torstai perjantai lauantai "
              "sunnuntai tammikuu helmikuu maaliskuu huhtikuu toukokuu kesäkuu heinäkuu elokuu syyskuu lokakuu marraskuu joulukuu yksi kaksi kolme neljä viisi kuusi seitsemän kahdeksan yhdeksän kymmenen päivä päivää viikko kuukausi vuosi "
              "vuotta tunti tuntia minuuttia klo tänään huomenna aamu ilta hinta yhteensä maksettu maksu alennus alv lasku työ asiakas yritys perhe puhelin osoite keitto kahvi leipä kakku vesi lounas päivällinen ruoka lapset henkilöä miehet "
              "naiset äiti isä talo koti keittiö kylpyhuone huone pyörä koulu luokka syntymäpäivä häät juhla kutsu syntynyt kuollut hautajaiset resepti ainekset ohje matka saapuminen lähtö kauppa kiitos kadonnut koira kissa kokemus kielet "
              "kysymys vastaus vasen oikea maalaus sekä",
        "cs": "a i nebo ale ne ano není z ze v ve na do od pro po o u při přes před za bez pod nad mezi co jak když že já ty on ona my vy můj moje náš naše vaše se si ten ta to je jsou byl byla bylo má mají bude jsme kdo kdy kde proč který "
              "která které kolik více méně všechno všechny každý velmi jen také už zde nový nová nové dobrý nejlepší velký malý první poslední další otevřeno zavřeno zdarma pondělí úterý středa čtvrtek pátek sobota neděle ledna února března "
              "dubna května června července srpna září října listopadu prosince leden únor březen duben květen červen červenec srpen říjen listopad prosinec jeden dva tři čtyři pět šest sedm osm devět deset den dny týden měsíc rok let hodin "
              "hodina minut dnes zítra ráno večer cena ceny celkem zaplaceno zaplatit záloha sleva dph faktura práce doprava zákazník firma rodina pan paní telefon adresa polévka káva chléb dort voda oběd večeře jídlo děti osob muži ženy "
              "matka otec dům byt kuchyně koupelna pokoj kolo škola třída narozeniny svatba oslava pozvánka narozen zemřel pohřeb recept suroviny postup cesta příjezd odjezd návrat obchod prosím děkujeme ztratil ztratila pes kočka "
              "zkušenosti jazyky otázka odpověď vlevo vpravo malování materiál rozpočet platba kč",
        "sk": "a aj i alebo ale nie áno z zo v vo na do od pre po o u pri cez pred za bez pod nad medzi čo ako keď že ja ty on ona my vy môj moje náš naše vaše sa si ten tá to je sú bol bola bolo má majú bude sme kto kedy kde prečo ktorý "
              "ktorá ktoré koľko viac menej všetko každý veľmi len tiež už tu nový nová nové dobrý najlepší veľký malý prvý posledný ďalší otvorené zatvorené zadarmo pondelok utorok streda štvrtok piatok sobota nedeľa január február marec "
              "apríl máj jún júl august september október november december jeden dva tri štyri päť šesť sedem osem deväť desať deň dni týždeň mesiac rok rokov hodín hodina minút dnes zajtra ráno večer cena spolu zaplatené zaplatiť záloha "
              "zľava dph faktúra práca doprava zákazník firma rodina pán pani telefón adresa polievka káva chlieb torta voda obed večera jedlo deti osôb muži ženy matka otec dom byt kuchyňa kúpeľňa izba bicykel škola trieda narodeniny "
              "svadba oslava pozvánka narodený zomrel pohreb recept suroviny postup cesta príchod odchod návrat obchod prosím ďakujeme stratil stratila pes mačka skúsenosti jazyky otázka odpoveď vľavo vpravo maľovanie materiál platba",
        "sl": "in ali pa ne da ni z s v na do od za po o ob pri pred brez pod nad med kaj kako če ki jaz ti on ona mi vi moj moja naš naša naše se ta to je so sem smo bila bilo ima imajo bo kdo kdaj kje zakaj kateri katera koliko več manj "
              "vse vsak zelo samo tudi že tukaj nov nova nove dober najboljši velik majhen prvi zadnji naslednji odprto zaprto brezplačno ponedeljek torek sreda četrtek petek sobota nedelja januar februar marec april maj junij julij avgust "
              "september oktober november december ena dva tri štiri pet šest sedem osem devet deset dan dni teden mesec leto let ura uri ur minut danes jutri zjutraj zvečer cena skupaj plačano plačilo predplačilo popust ddv račun delo "
              "prevoz stranka podjetje družina gospod gospa telefon naslov juha kava kruh torta voda kosilo večerja hrana otroci oseb moški ženske mama oče hiša stanovanje kuhinja kopalnica soba avto kolo šola razred rojstni poroka zabava "
              "vabilo rojen umrl pogreb recept sestavine priprava potovanje izlet prihod odhod vrnitev trgovina prosimo hvala izgubljen pes mačka izkušnje jeziki vprašanje odgovor levo desno material",
        "hr": "i ili ali ne da nije iz s sa u na do od za po o kod pri prije bez pod nad između što šta kako ako koji ja ti on ona mi vi moj moja naš naša naše se taj ta to je su sam smo bio bila bilo ima imaju će bit tko ko kada gdje gde "
              "zašto koja koje koliko više manje sve svaki vrlo samo također već ovdje nov novi nova nove dobar najbolji velik mali prvi zadnji sljedeći otvoreno zatvoreno besplatno ponedjeljak ponedeljak utorak srijeda sreda četvrtak petak "
              "subota nedjelja nedelja siječnja veljače ožujka travnja svibnja lipnja srpnja kolovoza rujna listopada studenoga prosinca januar februar mart april maj jun jul avgust septembar oktobar novembar decembar jedan dva tri četiri "
              "pet šest sedam osam devet deset dan dana tjedan nedelje mjesec mesec godina godine sati sat minuta danas sutra ujutro navečer cijena cena ukupno plaćeno plaćanje predujam popust pdv račun rad radovi prijevoz kupac tvrtka "
              "obitelj porodica gospodin gospođa telefon adresa juha supa kava kafa kruh hleb torta voda ručak večera hrana djeca deca osoba muškarci žene majka otac kuća stan kuhinja kupaonica soba vrt bicikl škola razred rođendan "
              "vjenčanje svadba proslava pozivnica rođen umro pogreb recept sastojci priprema putovanje izlet dolazak odlazak povratak trgovina molimo hvala izgubljen pas mačka iskustvo jezici pitanje odgovor lijevo desno materijal bojanje "
              "kuhinje",
        "ro": "și sau dar nu da un o unei unui de la în din pe cu fără pentru despre după înainte până între ca dacă că eu tu el ea noi voi ei meu mea mei nostru noastră noastre vostru se acest această este sunt e era a au fost are avem fi "
              "va poate trebuie cine ce când unde cum care cât câte câți mai mult puțin toate toți fiecare foarte doar aici nou nouă bun bună cel cea mare primul ultimul următor deschis închis gratuit luni marți miercuri joi vineri sâmbătă "
              "duminică ianuarie februarie martie aprilie iunie iulie august septembrie octombrie noiembrie decembrie unu doi două trei patru cinci șase șapte opt zece zi zile săptămână lună an ani ora ore minute azi mâine ieri dimineața "
              "seara preț prețuri total plătit plata plată avans reducere tva factură factura ofertă lucrare lucrări manoperă transport client firma familia domnul doamna telefon adresă adresa lei ciorbă supă cafea pâine tort apă dejun "
              "prânz cină mâncare copii persoane bărbați femei mama tata casă casa bucătărie bucătăriei baie cameră bicicletă școală clasa naștere nuntă petrecere invitație aduceți născut decedat înmormântare rețetă ingrediente preparare "
              "călătorie sosire plecare întoarcere magazin vă rugăm mulțumim bine pierdut câine pisică experiență limbi întrebare răspuns stânga dreapta zugrăvit materiale",
        "hu": "a az egy és vagy de nem igen van volt lesz lehet kell hogy ha mint is csak még már itt ez azt ezt ezek én ő mi ti ők nekem nekünk saját nélkül után előtt között alatt mellett szerint ki mit mikor hol miért hogyan melyik hány "
              "mennyi sok több kevesebb minden nagyon új régi jó legjobb nagy kis kicsi első utolsó következő nyitva zárva ingyenes hétfő kedd szerda csütörtök péntek szombat vasárnap január február március április május június július "
              "augusztus szeptember október november december kettő két három négy öt hat hét nyolc kilenc tíz nap napok hónap év éves óra perc ma holnap reggel este ár árak összesen fizetve fizetés előleg kedvezmény áfa számla árajánlat "
              "munka munkadíj szállítás ügyfél cég család úr asszony telefon cím ft leves kávé kenyér torta víz ebéd vacsora étel gyerek gyerekek fő férfi nő női anya apa ház lakás konyha fürdőszoba szoba kerékpár iskola osztály születésnap "
              "esküvő ünnepség meghívó született meghalt temetés recept hozzávalók elkészítés utazás érkezés indulás haza bolt kérjük köszönjük elveszett kutya macska tapasztalat nyelvek kérdés válasz bal jobb festés anyag",
        "lt": "ir ar arba bet ne nėra taip iš į nuo iki su be po prie per prieš už pas tarp kaip jei kad aš tu jis ji mes jūs mano tavo mūsų jūsų savo šis ši tai yra buvo bus turi gali reikia kas kada kur kodėl kuris kuri kiek daug daugiau "
              "mažiau visi visos kiekvienas labai tik dar jau čia naujas nauja nauji senas geras gera geriausias didelis mažas pirmas paskutinis kitas atidaryta uždaryta nemokamai pirmadienis antradienis trečiadienis ketvirtadienis "
              "penktadienis šeštadienis sekmadienis sausio vasario kovo balandžio gegužės birželio liepos rugpjūčio rugsėjo spalio lapkričio gruodžio vienas du trys keturi penki šeši septyni aštuoni devyni dešimt diena dienos dienų savaitė "
              "mėnuo metai metų val valandos min šiandien rytoj rytas vakaras kaina kainos viso sumokėta apmokėjimas avansas nuolaida pvm sąskaita darbas darbai pristatymas klientas įmonė šeima ponas ponia telefonas adresas sriuba kava "
              "duona tortas vanduo pietūs vakarienė maistas vaikai žmonių vyrai moterys mama tėtis namas namai butas virtuvė vonia kambarys dviratis mokykla klasė gimtadienis vestuvės šventė kvietimas gimė mirė laidotuvės receptas "
              "ingredientai kelionė atvykimas išvykimas grįžimas parduotuvė prašome ačiū dingo šuo katė patirtis kalbos klausimas atsakymas kairėje dešinėje dažymas",
        "et": "ja või aga ei jah on oli olid ole olema et kui nagu siis ka ainult veel juba see need mina sina tema meie teie nemad minu sinu koos ilma pärast enne vahel kuni alates kes mis millal kus miks kuidas milline mitu palju rohkem "
              "vähem kõik iga väga siin uus uued vana hea parim suur väike esimene viimane järgmine avatud suletud tasuta esmaspäev teisipäev kolmapäev neljapäev reede laupäev pühapäev jaanuar veebruar märts aprill mai juuni juuli august "
              "september oktoober november detsember üks kaks kolm neli viis kuus seitse kaheksa üheksa kümme päev päeva nädal kuu aasta aastat tund tundi minutit kell täna homme hommik õhtu hind hinnad kokku makstud ettemaks soodustus "
              "käibemaks arve töö klient ettevõte perekond härra proua telefon aadress supp kohv leib kook vesi lõuna õhtusöök toit lapsed inimest mehed naised ema isa maja kodu korter köök vannituba tuba jalgratas kool klass sünnipäev "
              "pulmad pidu kutse sündinud surnud matus retsept koostisosad valmistamine reis saabumine tagasi pood palun aitäh kadunud koer kass kogemus keeled küsimus vastus vasakul paremal värvimine",
        "sw": "na au lakini si hapana ndiyo ni ya wa za la cha vya kwa katika kutoka hadi bila kabla baada kati kama mimi wewe yeye sisi ninyi wao yangu yetu wetu zetu chetu yako yake hii hiyo huyu hizi kuna ana ina wana tuna ilikuwa "
              "alikuwa atakuwa inaweza nani nini lini wapi gani vipi ngapi wangapi mingapi zaidi kidogo yote wote kila sana tu pia bado hapa mpya zamani nzuri bora kubwa ndogo kwanza mwisho wazi imefungwa bure jumatatu jumanne jumatano "
              "alhamisi ijumaa jumamosi jumapili januari februari machi aprili mei juni julai agosti septemba oktoba novemba desemba moja mbili tatu nne tano sita saba nane tisa kumi siku wiki mwezi mwaka miaka saa dakika leo kesho jana "
              "asubuhi mchana jioni usiku bei jumla malipo imelipwa punguzo kodi ankara kazi mteja kampuni familia bwana simu anwani supu kahawa mkate keki maji chakula watoto mtoto watu wanaume wanawake mama baba nyumba nyumbani jikoni "
              "chumba bafu baiskeli shule darasa kuzaliwa harusi sherehe mwaliko leta alizaliwa alifariki mazishi mapishi viungo jinsi safari kuwasili kurudi duka tafadhali asante amepotea mbwa paka uzoefu lugha swali jibu kushoto kulia ksh",
        "tl": "ang ng mga sa si ni kay at o pero hindi oo wala may mayroon ay na nang para mula hanggang walang tungkol pagkatapos bago kung ako ikaw siya kami tayo kayo sila aking ating aming inyong kanyang ito iyan iyon dito po ba din rin "
              "lang pa ka ko mo namin natin sino ano kailan saan bakit paano alin aling ilan magkano marami higit lahat bawat napaka bagong luma maganda mabuti pinakamahusay malaki maliit una huli susunod bukas sarado libre lunes martes "
              "miyerkules huwebes biyernes sabado linggo enero pebrero marso abril mayo hunyo hulyo agosto setyembre oktubre nobyembre disyembre isa isang dalawa dalawang tatlo tatlong apat lima anim pito walo siyam sampu araw buwan taon "
              "oras minuto ngayon kahapon umaga tanghali hapon gabi presyo kabuuan bayad diskwento buwis trabaho kustomer kompanya pamilya ginoo ginang telepono tirahan sabaw kape tinapay tubig tanghalian hapunan pagkain bata tao lalaki "
              "babae nanay tatay bahay kusina banyo kwarto bisikleta paaralan klase guro kaarawan kasal handaan imbitasyon magdala ipinanganak namatay libing sangkap paraan pagluluto biyahe pagdating uwi tindahan pakiusap salamat nawawala "
              "aso pusa karanasan wika tanong sagot kaliwa kanan",
        "af": "die en of maar nie geen ja nee van te in op aan by vir met sonder oor uit na tot tussen per as dan dat ek jy hy sy ons julle hulle my jou hierdie is was het sal kan moet wie wat wanneer waar hoekom hoe watter hoeveel baie "
              "meer minder alle elke ook nog nuwe goeie beste groot klein eerste laaste oop gesluit gratis maandag dinsdag woensdag donderdag vrydag saterdag sondag januarie februarie maart april mei junie julie augustus september oktober "
              "november desember een twee drie vier vyf ses sewe agt nege tien dag dae week maand jaar uur vandag môre prys totaal betaal afslag faktuur werk kliënt mnr mev telefoon adres kinders huis kombuis badkamer skool klas verjaarsdag "
              "troue gebore oorlede",
        "ca": "el la els les l un una i o però no sí de d del dels al als a en amb sense per des fins entre com si que jo tu ell ella nosaltres meu meva nostre nostra aquest aquesta és són era ha han té tenen ser fer pot qui què quan on "
              "quin quina quant quants quantes més menys tot tots totes cada molt també només nou nova bo bona millor gran petit primer últim obert oberta tancat tancada gratuït dilluns dimarts dimecres dijous divendres dissabte diumenge "
              "gener febrer març abril maig juny juliol agost setembre octubre novembre desembre dos tres quatre cinc sis set vuit deu dia dies setmana mes any anys hora hores avui demà matí tarda vespre preu preus total pagat descompte "
              "factura feina treball client senyor senyora telèfon adreça dinar sopar nens persones casa cuina bany escola classe aniversari casament festa arribada tornada",
        "gl": "o a os as un unha e ou pero non si de do da dos das en no na nos nas ao á con sen por para sobre desde ata entre como que eu ti el ela nós meu miña noso nosa este esta é son era hai ten teñen facer pode quen cando onde canto "
              "cantos cal máis menos todo todos cada moi tamén só novo nova bo boa mellor grande pequeno primeiro último aberto aberta pechado pechada luns martes mércores xoves venres sábado domingo xaneiro febreiro marzo abril maio xuño "
              "xullo agosto setembro outubro novembro decembro dous dúas tres catro cinco seis sete oito nove dez día días semana mes ano anos hora horas hoxe mañá tarde noite prezo total pagado desconto factura traballo cliente señor "
              "señora teléfono enderezo xantar cea nenos persoas casa cociña baño escola clase aniversario voda festa chegada volta",
    },
    "cyrillic": {
        "ru": "и или но не нет да в во на из от до для с со без о об при по после перед между у к за под над как если что это этот эта я ты он она мы вы они мой моя мои моего моей наш наша наше ваш ваша его её есть был была было были будет "
              "можно нужно кто когда где почему который какая какой сколько больше меньше все всё каждый каждую очень только также уже ещё здесь новый новая новые старый хороший хорошее лучший лучшим большой маленький первый последний "
              "следующий открыто закрыто бесплатно понедельник вторник среда четверг пятница суббота воскресенье января февраля марта апреля мая июня июля августа сентября октября ноября декабря январь февраль март апрель май июнь июль "
              "август сентябрь октябрь ноябрь декабрь один два три четыре пять шесть семь восемь девять десять день дня дней неделя месяц год года лет час часа часов минут сегодня завтра вчера утро вечер вечером цена цены итого оплачено "
              "оплата аванс скидка ндс счёт работа доставка клиент фирма семья телефон адрес суп кофе хлеб торт вода обед ужин еда дети человек мужчины женщины мама мать отец дом квартира кухня ванная комната велосипед школа класс урок "
              "рождения свадьба праздник приглашение приглашаем родился умер похороны рецепт продукты приготовление поездка приезд отъезд домой магазин пожалуйста спасибо пропал пропала потерялась собака кошка опыт языки страница список "
              "правила отчёт вопрос ответ слева справа ремонт руб",
        "uk": "і й та або але не ні так в у на з із від до для без про при по після перед між як якщо що це цей ця я ти він вона ми ви вони мій моя мої наш наша наше ваш ваша його її є був була було були буде можна треба хто коли де чому "
              "який яка яке якій скільки більше менше все всі кожен дуже тільки також вже ще тут новий нова нові старий добрий найкращий великий малий перший останній наступний відчинено зачинено безкоштовно понеділок вівторок середа четвер "
              "пʼятниця ятниця субота неділя січня лютого березня квітня травня червня липня серпня вересня жовтня листопада грудня січень лютий березень квітень травень червень липень серпень вересень жовтень листопад грудень один два три "
              "чотири пять шість сім вісім девять десять день дні днів тиждень місяць рік роки років година годин хвилин сьогодні завтра ранок вечір ціна ціни разом сплачено оплата аванс знижка пдв рахунок робота доставка клієнт фірма "
              "родина пан пані телефон адреса грн суп кава хліб торт вода обід вечеря їжа діти осіб чоловіки жінки мама тато дім будинок квартира кухня кухні ванна кімната велосипед школа клас урок народження весілля свято запрошення "
              "запрошуємо народився помер похорон рецепт інгредієнти приготування подорож приїзд відїзд додому магазин будь ласка дякуємо зник загубився собака кішка досвід мови сторінка список правила звіт питання відповідь ліворуч "
              "праворуч фарбування ремонт",
        "bg": "и или но не да в във на от до за с със без по след преди между при към как ако че ще какво това този тази аз ти той тя ние вие те моят моя моето нашият нашата нашето нашите ни ви му се си е са съм беше бяха има няма може "
              "трябва кой кога къде защо коя кое колко повече малко всички всеки много само също вече още тук нов нова ново нови стар добър най добрият голям малък първи последен следващ отворено затворено безплатно понеделник вторник сряда "
              "четвъртък петък събота неделя януари февруари март април май юни юли август септември октомври ноември декември един една две три четири пет шест седем осем девет десет ден дни дена седмица месец година години час часа минути "
              "днес утре вчера сутрин вечер цена цени общо платено плащане капаро отстъпка ддс фактура работа труд доставка клиент фирма семейство господин телефон адрес лв лева евро супа кафе хляб торта вода обяд вечеря храна деца души "
              "мъже жени майка татко къща дом апартамент кухня баня стая колело училище клас рожден рожденият сватба празник покана заповядайте роден почина погребение рецепта продукти приготвяне пътуване пристигане заминаване връщане "
              "магазин моля благодарим изгубен изгубено куче котка опит езици страница списък правила отчет въпрос въпроси отговор ляво дясно боядисване ремонт",
        "sr": "и или али не да није у на из од до за са с без о по после пре између код како ако што шта који је су сам смо био била било биће има имају може треба ја ти он она ми ви мој моја наш наша наше се овај ова ово то ко када где "
              "зашто која које колико више мање све сваки врло само такође већ овде нов нова нове добар најбољи велики мали први последњи следећи отворено затворено бесплатно понедељак уторак среда четвртак петак субота недеља јануар "
              "фебруар март април мај јун јул август септембар октобар новембар децембар један два три четири пет шест седам осам девет десет дан дана недеље месец година године час часова сати минута данас сутра јутро вече цена укупно "
              "плаћено плаћање аванс попуст пдв рачун рад радови превоз купац фирма породица господин госпођа телефон адреса дин динара супа кафа чај хлеб торта вода доручак ручак вечера храна деца особа мушкарци жене мајка отац кућа стан "
              "кухиња купатило соба бицикл школа разред рођендан свадба прослава позивница рођен умро сахрана рецепт састојци припрема путовање долазак одлазак повратак продавница молимо хвала изгубљен пас мачка искуство језици питање "
              "одговор лево десно материјал",
    },
    "arabic": {
        "fa": "و یا اما نه بله از به در با برای تا که این آن من تو او ما شما آنها است هست نیست بود شد شده می نمی را هم هر همه خیلی بیشتر کمتر فقط چند چه کی کجا چرا چگونه چطور کدام اگر بعد قبل بین روی درباره بدون ها های نو جدید خوب بهترین "
              "بزرگ کوچک اول آخر باز بسته رایگان شنبه یکشنبه دوشنبه چهارشنبه پنجشنبه جمعه فروردین اردیبهشت خرداد تیر مرداد شهریور مهر آبان آذر دی بهمن اسفند یک دو سه چهار پنج شش هفت هشت ده روز هفته ماه سال ساعت دقیقه امروز فردا دیروز صبح "
              "ظهر عصر شب زمان مکان قیمت جمع پرداخت پیش تخفیف مالیات فاکتور کار دستمزد مشتری شرکت خانواده آقای خانم تلفن نشانی آدرس تومان ریال هزار میلیون سوپ قهوه نان آب ناهار شام غذا کودکان نفر مرد مردانه زنانه مادر پدر مادرم پدرم دخترم "
              "پسرم خانه آشپزخانه حمام اتاق مدرسه کلاس تولد عروسی جشن دعوت درگذشت مراسم ختم دستور پخت مواد لازم سفر رسیدن برگشت فروشگاه مغازه فروش لطفا ممنون گم سگ گربه سابقه زبان سوال پرسش پاسخ صفحه سایت",
        "ar": "و أو لكن لا نعم من إلى في على مع عن بدون بعد قبل بين حتى هذا هذه ذلك التي الذي هو هي نحن أنا أنت هم كان كانت ليس كل جميع أكثر أقل فقط أيضا كيف ماذا ما متى أين لماذا كم أي إذا عند يوم لي جديد جديدة جيد جيدة أفضل كبير صغير أول "
              "آخر مفتوح مغلق مغلقة مجانا الاثنين الثلاثاء الأربعاء الخميس الجمعة السبت الأحد يناير فبراير مارس أبريل مايو يونيو يوليو أغسطس سبتمبر أكتوبر نوفمبر ديسمبر نيسان أيار حزيران تموز أيلول واحد اثنان ثلاثة أربعة خمسة ستة سبعة "
              "ثمانية تسعة عشرة أيام أسبوع شهر سنة عام ساعة الساعة ساعات دقيقة اليوم غدا صباحا مساء ظهرا الموعد المكان السعر رقم المجموع مدفوع عربون خصم ضريبة فاتورة العمل أجرة العميل شركة عائلة السيد السيدة الهاتف العنوان دينار درهم جنيه "
              "شوربة قهوة خبز ماء غداء عشاء أطفال نساء رجال أبي أمي أب أم بيت البيت المطبخ الحمام غرفة مدرسة الصف حفل زفاف عيد ميلاد دعوة الوفاة العزاء وصفة المكونات الطريقة رحلة الوصول العودة متجر محل مطعم فضلك شكرا مفقود كلب قطة خبرة "
              "اللغات سؤال الإجابة صفحة موقع",
        "ur": "اور یا لیکن نہیں ہاں کا کی کے کو سے میں پر تک نے ہے ہیں تھا تھی تھے ہو ہوا ہوں گا گی گے یہ وہ ہم آپ میرا میری میرے ہمارا ہماری ہمارے ان اس جو کہ بھی صرف بہت زیادہ کم سب ہر کیا کون کب کہاں کیوں کیسے کتنے کتنی کس بعد پہلے ساتھ "
              "بغیر لیے نیا نئی نئے اچھا اچھی بہترین بڑا چھوٹا پہلا آخری کھلا بند مفت پیر منگل بدھ جمعرات جمعہ ہفتہ اتوار جنوری فروری مارچ اپریل مئی جون جولائی اگست ستمبر اکتوبر نومبر دسمبر ایک دو تین چار پانچ چھ سات آٹھ نو دس دن مہینہ ماہ "
              "سال گھنٹے گھنٹہ بجے منٹ آج کل صبح شام رات دوپہر قیمت رقم ادا ادائیگی پیشگی رعایت ٹیکس بل کام مزدوری گاہک کمپنی خاندان جناب صاحب بیگم فون پتہ روپے سوپ کافی روٹی پانی کھانا بچے لوگ مرد خواتین والد والدہ گھر باورچی خانہ کمرہ "
              "سکول اسکول جماعت سالگرہ شادی دعوت پیدائش وفات جنازہ ترکیب اجزاء سفر آمد واپسی دکان براہ کرم شکریہ گم کتا بلی تجربہ سوال جواب صفحہ",
        "ps": "د په ته له او یا نه هو دا دی ده دي کې چې سره تر پورې وروسته مخکې زه موږ تاسو هغه زما زموږ څوک څه کله چیرته ولې څنګه څومره ډېر ټول هر نوی نوې ښه لوی کوچنی ورځ ورځې اونۍ میاشت کال بجې شنبه یکشنبه دوشنبه چهارشنبه پنجشنبه جمعه نن "
              "سبا بیه پیسې کار کور ښوونځی مننه",
        "ckb": "و لە بۆ بە لەگەڵ تا نا بەڵێ ئەم ئەو من تۆ ئێمە ئێوە ئەوان بوو دەبێت هەیە نییە کە چی کێ کەی کوێ بۆچی چۆن چەند زۆر هەموو هەر تەنها نوێ باش گەورە بچووک ڕۆژ ڕۆژی هەفتە مانگ ساڵ کاتژمێر شەممە یەکشەممە دووشەممە سێشەممە چوارشەممە "
              "پێنجشەممە هەینی ئەمڕۆ نرخ پارە کار ماڵ قوتابخانە سوپاس تکایە یەک دوو سێ",
    },
}
_RARE = frozenset(("af", "ca", "gl", "ps", "ckb"))       # so close to a much larger language that they have to fit clearly better
_TYPED = str.maketrans("ёیکșț", "еيكşţ")       # what many keyboards write instead
# What says nothing about the language: settings, the words the guide gives for a bill, and addresses.
_SETTING = re.compile(r"(?mi)^[ \t]*(?:picture|colou?r|kind|type|mode|language|layout)[ \t]*:.*$|^[ \t]*(?:name|date|tax)[ \t]*:|^[^\w\n]*(?:to|deposit paid|phone|email|address|website)[ \t]*:|https?://\S+|\S{0,64}@\S+")
# Signs that only Japanese or only Chinese has. The others say nothing, and a Chinese shop may well have a の in its name.
_JAPANESE = "々円気売駅帰価歳図県広単実対発変営様込働曜検読労毎処応畑枠絵桜楽増仮効両塩焼黒歯済険剤観覚転軽沢"
_CHINESE = "的了是我你他吗嗎呢吧很没沒从從给給还還这這们們时间车门电话钱页东买卖饭馆鸡鱼药师费单价总计员订营业请谢问题级课试选择对错图书见观长红绿蓝岁开关发运动场热爱听说读让过进远边头儿"
# Scripts that belong to one language, or to those of a table above: first and last code point.
_SCRIPTS = (
    ("arabic", 0x0600, 0x06FF), ("arabic", 0xFB50, 0xFEFC), ("he", 0x0590, 0x05FF), ("hi", 0x0900, 0x097F), ("bn", 0x0980, 0x09FF),
    ("pa", 0x0A00, 0x0A7F), ("gu", 0x0A80, 0x0AFF), ("ta", 0x0B80, 0x0BFF), ("te", 0x0C00, 0x0C7F), ("kn", 0x0C80, 0x0CFF),
    ("ml", 0x0D00, 0x0D7F), ("si", 0x0D80, 0x0DFF), ("th", 0x0E00, 0x0E7F), ("ka", 0x10A0, 0x10FF), ("am", 0x1200, 0x137F),
    ("el", 0x0370, 0x03FF), ("hy", 0x0530, 0x058F), ("cyrillic", 0x0400, 0x04FF), ("han", 0x3040, 0x30FF), ("han", 0x4E00, 0x9FFF),
    ("ko", 0xAC00, 0xD7A3),
)


def _script(char):
    code = ord(char)
    if code < 0x0250 or 0x1E00 <= code <= 0x1EFF:
        return "latin" if char.isalpha() else None
    return next((name for name, first, last in _SCRIPTS if first <= code <= last), None)


def _main_script(text):
    """Return the script most words of a text stand in. Chinese has no spaces, so three signs are two words there, and a name such as iPhone is half a word, because it stands in any text."""
    counts = Counter()
    for script, signs in groupby(text, _script):
        signs = "".join(signs)
        counts[script] += len(signs) / 1.5 if script == "han" else .5 if script == "latin" and not signs.islower() else 1
    del counts[None]
    return max(counts, key=counts.get, default="latin")


@lru_cache(maxsize=None)
def _spellings(script):
    """Return for each language of a script its words, and how often each letter follows none, one or two others in them."""
    found = {}
    for code, words in _WORDS[script].items():
        known = frozenset(f"{words} {words.translate(_TYPED)}".split())
        places = [(f"  {word} ", at, size) for word in known for at in range(2, len(word) + 3) for size in range(3)]
        found[code] = known, Counter([word[at - size:at + 1] for word, at, size in places] + [word[at - size:at] + "\n" for word, at, size in places])       # "\n" stands for any letter
    return found


def _likeness(seen, word):
    """Return how much the letters of a word look like a language, as the logarithm of a probability."""
    total, word = 0, f"  {word} "
    for at in range(2, len(word)):
        chance = 1 / 60
        for size in range(3):
            before = word[at - size:at]
            chance = (seen[before + word[at]] + 4 * chance) / (seen[before + "\n"] + 4)
        total += log(chance)
    return total


def _evidence(text, script):
    """Return for each language of a script (points, code, how many words of the text it knows), the best first, and how many words tell something.

    A word costs the languages it does not fit up to 6 points if it stands in the table, and up to 2.5 if only its letters
    can tell. So one name or one letter never decides against the rest. A capital inside a line is a name or a German noun.
    """
    languages, weights = _spellings(script), {}
    for found in re.finditer(r"[^\W\d_]{1,40}", text):
        word, before = found[0], text[max(found.start() - 3, 0):found.start()].rstrip(" ")[-1:]
        if _script(word[0]) != script:
            continue
        name = word[0].isupper() and not word.isupper() and (before.isalnum() or before != "" and before in ",&.")
        weight = 0 if len(word) < 3 or word.isupper() and len(word) < 5 else .3 if name else 1       # cm, XL and CV stand in any language
        weights[word.lower()] = max(weights.get(word.lower(), 0), weight)
        if len(weights) == 300:
            break
    points, known, size = {code: -3 * (code in _RARE) for code in languages}, Counter(), 0
    for word, weight in weights.items():
        listed = [code for code, (words, _) in languages.items() if word in words]
        known.update(listed)
        size += bool(listed or weight)
        chances = {code: _likeness(seen, word) for code, (_, seen) in languages.items()}
        if listed:
            chances = {code: log(exp(chance) + .05 * (code in listed)) for code, chance in chances.items()}
        best = max(chances.values())
        for code, chance in chances.items():
            points[code] += max(chance - best, -6) if listed else weight * max(chance - best, -2.5)
    return sorted(((points[code], code, known[code]) for code in languages), reverse=True), size


def guess_language(text):
    """Return a language code for a brief or for notes, and ``en`` when nothing is sure: a few English words are better than those of a third language."""
    text = _SETTING.sub(" ", unicodedata.normalize("NFC", text.replace("İ", "i")))
    title = re.search(r"(?m)^[ \t]*#[ \t].*", text)       # small models fall back into English below a title in another script
    script = _main_script(title[0]) if title else "latin"
    if script == "latin":
        script = _main_script(text)
    if script == "han":
        return "ja" if len(re.findall(f"[\u3041-\u30ff{_JAPANESE}]", text)) > len(re.findall(f"[{_CHINESE}]", text)) else "zh"
    if script not in _WORDS:
        return script
    ranked, size = _evidence(text, script)
    points, best, known = ranked[0]
    if script == "arabic" or best == "en":
        return best       # English would turn an Arabic page around
    rivals = [(points, code) for points, code, _ in ranked[1:] if code != "en"]
    if {best, rivals[0][1]} == {"id", "ms"} and points - rivals[0][0] < 3:       # either is far better than English, and one line in words of both is Malay, which has example texts of its own
        best, rivals = best if "\n" in text.strip() else "ms", rivals[1:]
    # A text of which the best language knows hardly a word is in one that does not stand in the table.
    unsure = not known or known * 7 < size - 3 or best in _LABELS and points - rivals[0][0] < 3
    if script != "latin":       # a neighbour without labels of its own gets English ones, too
        return next(code for _, code, _ in ranked if code not in _LABELS) if unsure else best
    # A menu in English is full of the names of dishes, but its headline is in English.
    headline = {code: (points, known) for points, code, known in _evidence(title[0], script)[0]} if title else {}
    in_english = headline and headline["en"][0] - headline[best][0] > 2.5 and headline["en"][1] > headline[best][1]
    return "en" if unsure or in_english or points - next(points for points, code, _ in ranked if code == "en") < 2.5 else best


def sure_language(text):
    """Return whether anything in a brief says which language it is in. Two or three names or foreign words say nothing."""
    return guess_language(text) != "en" or any(word in _spellings("latin")["en"][0] for word in re.findall(r"[^\W\d_]+", text.lower()))


# What a brief asks for --------------------------------------------------------------------------------------

# Each entry: weight and words. A word matches at the start of a word, so "graduat" covers graduate and graduation.
# A Latin word of up to five letters matches only as a whole word, unless a star follows it: "invit*". So does any word with
# a space behind it, which matters where a short word starts many others: "سفر " is a journey, "سفره" a tablecloth.
# Several languages share one line. A word that means something else in English counts only in its own language: "fr:pain".
_KIND_WORDS = {
    # A funeral must never start as a party or an offer, so these words win over every other list.
    "memorial": (5, "funeral|obituar*|memorial(?! day).?|in memory of|in loving memory|remembrance|passed away|condolence*|celebration of life|eulogy|tribute to my|"
                    "ترحیم|مراسم ختم|مجلس ختم|درگذشت|فوت |چهلم |عزاداری|یادبود|سوگواری|خاکسپاری|تسلیت|جنازة|جنازه|عزاء|نعي|تأبين|تعزية|fallecimiento|funeraria|velorio|velatorio|obituario|en memoria de|"
                    "obsèques|funérailles|avis de décès|en mémoire de|enterrement|beerdigung|trauerfeier|trauerkarte|nachruf|traueranzeige|velório|obituário|em memória de|falecimento|"
                    "pemakaman|pengebumian|belasungkawa|takziah|tahlil|arwah|cenaze|taziye|tr:vefat*|pogrzeb|nekrolog|funerale|necrologio|begrafenis|uitvaart|tang lễ|"
                    "похорон|некролог|поминк|в память о|светлой памяти|葬礼|葬禮|追思会|讣告|追悼|悼念|葬儀|告別式|偲ぶ会|장례|추모|부고|श्रद्धांजलि|अंतिम संस्कार|शोक सभा|جنازے|تعزیت|my [a-z]+'s death.?|death anniversary|anniversary of the death|death of my.?|burial of|cremation of|ceremony for my late|fallecido|falleció|misa de difuntos|mort de mon|mort de ma|décès|beisetzung|enterro|missa de sétimo dia|meninggal dunia|berpulang|соболезн|葬式|तेरहवीं|وفاة|ur:انتقال|wyrazy współczucia|condoglianz|"
                    "duka cita|berduka|almarhum|innalillahi|esquela|انتقل إلى رحمة|संवेदना|स्वर्गवास|देहांत|निधन|perdimos a nuestr|سالگرد فوت|سالگرد درگذشت|death of our"),
    "invitation": (3, "invit*|birthday|wedding|getting married|get married|save our date|party|parties|engagement dinner|engagement lunch|engagement celebration|baby shower|graduation party|save the date|anniversary|engagement party|our engagement|engagement of|"
                      "دعوت|تولد|عروسی|جشن|مهمانی|حفل|زفاف|عيد ميلاد|دعوة|cumpleaños|boda|fiesta|anniversaire|mariage|fête|"
                      "geburtstag|hochzeit|einladung|aniversário|casamento|festa|undangan|ulang tahun|pernikahan|jemputan|"
                      "majlis|kenduri|kesyukuran|doa selamat|rumah terbuka|akikah|aqiqah|hari jadi|kahwin|davet|düğün|doğum günü|приглашен|свадьб|день рождения|招待|婚礼|生日|誕生日|結婚|शादी|जन्मदिन|निमंत्रण|zaproszenie|urodziny|ślub|wesele|invito|compleanno|matrimonio|uitnodiging|verjaardag|bruiloft|thiệp mời|lời mời|sinh nhật|đám cưới|초대|결혼식|생일|دعوت نامہ|شادی کی|سالگرہ|سالگرد ازدواج|سالگرد عروسی|"
                      "weihnachtsfeier|abschiedsfeier|firmenfeier|gartenparty|schulfest|tr:davet*|tr:düğün*|tr:nişan*|thank you page|thank you card|thank you note|thank you letter|thank you message|thank you to|to thank my|to thank our|to thank the|saying thank you|congratulations to|get well soon|farewell|"
                      "تشکر از|قدردانی از|carta de agradecimiento|remerci*|dankeskarte|dankesbrief|ucapan terima kasih|teşekkür mektubu|teşekkür kartı|благодарност*|お礼の|감사 카드|감사 편지|धन्यवाद पत्र|आभार"),
    "notice": (3, "a notice|notice for|notice about|notice to|notice that|public notice|door sign|warning sign|announcement to|announcement for|announcement that|"
                  "out of order|water outage|power outage|power cut|water cut|no water|closed for|closed on|closed until|we are closed|house rules|to all residents|"
                  "lost dog|lost cat|lost pet|lost puppy|lost kitten|lost parrot|lost bird|lost wallet|lost phone|lost keys|lost bag|lost passport|lost ring|missing dog|missing cat|missing pet|"
                  "missing person|have you seen|lost and found|gone missing|went missing|dog is missing|cat is missing|dog is lost|cat is lost|ran away|"
                  "اطلاعیه|اعلامیه|آگهی|هشدار به|قطع آب|قطع برق|قطعی آب|قطعی برق|گم.?شده|گم شد|إعلان|إشعار|تنبيه|مفقود|ضائع|قطة ضائعة|انقطاع|aviso|anuncio a|corte de agua|corte de luz|se busca|"
                  "perro perdido|gato perdido|mascota perdida|extravi|avis de coupure|avis aux|avis à|chat perdu|chien perdu|aushang|bekanntmachung|mitteilung an|vermisst|entlaufen|"
                  "comunicado|procura-se|cachorro perdido|gato perdido|desaparecid|pengumuman|pemberitahuan|notis|makluman|hilang|duyuru|kayıp|ogłoszenie|zaginął|zaginęła|avviso|smarrit|mededeling|vermist|thông báo|"
                  "объявлен|уведомлен|пропал|разыскив|通知|公告|告示|启事|寻猫|寻狗|寻人|お知らせ|貼り紙|迷子|안내문|공지|찾습니다|सूचना|नोटिस|गुमशुदा|लापता|اطلاع نامہ|help wanted|now hiring|we are hiring|we're hiring|job vacancy|job opening|job advert*|vacancy|استخدام |استخدامی |دعوت به همکاری|وظيفة شاغرة|وظائف|oferta de empleo|oferta de trabajo|se necesita|offre d'emploi|stellenangebot|stellenanzeige|vaga de emprego|vaga para|lowongan|jawatan kosong|kerja kosong|iş ilanı|eleman aranıyor|ваканси|招聘|求人募集|채용|"
                  # bad news and letters
                  "laid off|layoff*|lay off|redundancies|made redundant|redundancy letter|redundancy notice|dismissal letter|notice of dismissal|termination letter|termination of employment|terminated employees|eviction|bankrupt*|insolven*|"
                  "overdue|payment reminder|a reminder|reminder to|reminder for|letter to|letter for|letter about|complaint letter|apology to|apology for|apology letter|sick leave|sick note|absence note|service times|prayer times|"
                  "rent increase|price increase|pemutusan hubungan kerja|phk|pemberhentian pekerja|kündigung*|entlassung*|insolvenz*|mahnung|اخراج |تعدیل نیرو|ورشکست|یادآوری پرداخت|إنهاء خدمات|تسريح|فصل موظف|إفلاس|despido*|desahucio|"
                  "quiebra|bancarrota|licenciement*|expulsion|faillite|demissão|demissões|despejo|falência|işten çıkarma|iflas|увольнен|банкротств|выселен|裁员|解雇|破产|解雇通知|倒産|해고|파산|छंटनी|दिवालिया|zwolnieni*|licenziament*|ontslag|"
                  # closures and changed rules
                  "is closed|are closed|be closed|is closing|are closing|closing down|closing early|closes early|closed today|closed tomorrow|closed due|closed because|new opening hours|new hours|holiday hours|change of hours|"
                  "rules for the|rules for our|rules of the|rules of our|pool rules|classroom rules|class rules|library rules|تعطیل |تعطیلی |تعطیل‌|مغلق|إغلاق|cerrado|cerrada|cierre de|cierre por|geschlossen|schließung|fermé |fermée |fermeture|"
                  "fechado|fechada|fechamento|tr:kapalı |tr:kapanıyor|tutup |ditutup|chiuso|chiusura|gesloten|zamknięt*|закрыт*|закрыва*|停业|停课|停水|停电|关门|闭馆|休業|休校|閉店|断水|停電|휴업|휴무|휴교|단수|정전|बंद |बंद।|"
                  "se perdió|se me perdió|ha perdido|j'ai perdu|ho perso|perdi meu|perdi minha|kayboldu|kaybolan|потерял*|丢了|走丢|いなくな|잃어버|खो गया|खो गई|खो गयी|गुम हो|lost our dog|lost our cat|lost my dog|lost my cat|lost my phone|lost my wallet|lost my keys"),
    "recipe": (3, "recipe|how to cook|how to bake|cook book|ingredients|طرز تهیه|طرز درست کردن|طرز پخت|دستور پخت|دستور تهیه|آموزش پخت|پختن |وصفة|receta|recette|rezept|receita|resep|resipi|рецепт|食谱|菜谱|レシピ|रेसिपी|विधि|resepi|przepis na|ricetta|nl:recept |tr:tarif*|tr:tarifi*|công thức nấu|레시피|요리법|ترکیب"),
    "trip": (3, "itinerary|trip|travel plan|travel guide|vacation|holiday plan|road trip|days in|one day in |a day in |day trip|weekend in|سفر |سفرنامه|سفری |سفرهای|برنامه سفر|رحلة|رحلتنا|رحلتي|viaje|voyage|reise|viagem|perjalanan|liburan|percutian|tr:gezi*|seyahat|поездк|путешеств|旅行|行程|यात्रा|podróż|wycieczk|viaggio|vakantie|nl:reis |du lịch|chuyến đi|여행"),
    "compare": (3, "compare|comparison|versus| vs | or should|which one|which is better|should i buy|should i choose|should we buy|should we choose|should we go|should we get|should we take|pros and cons|choose between|مقایسه|کدام|مقارنة|comparar|comparación|comparatif|comparer|vergleich|perbandingan|bandingkan|karşılaştır|сравнен|比较|对比|比較|तुलना|porównanie|confronto|vergelijk|so sánh|비교"),
    "quiz": (3, "quiz|test my|test yourself|trivia|flash card|flashcard|practice questions|exam practice|کوئیز|آزمون|مسابقه اطلاعات عمومی|مسابقه علمی|مسابقه هوش|چیستان|اختبار|cuestionario|questionnaire|kuis|kuiz|bilgi yarışması|викторин|测验|クイズ|प्रश्नोत्तरी|câu đố|퀴즈"),
    "person": (3, "looking for work|looking for a job|seeking work|cv|en:resume |en:resumes|en:résumé|curriculum vitae|my portfolio|personal page|personal website|about me|my profile|profile page|رزومه|درباره من|صفحه شخصی|معرفی من|سيرة ذاتية|سيرتي|السيرة|currículum|hoja de vida|lebenslauf|currículo|daftar riwayat|özgeçmiş|резюме|简历|履歴書|自己紹介|बायोडाटा|życiorys|sơ yếu lý lịch|이력서|자기소개"),
    "numbers": (3, "energy use|electricity use|water use|power use|energy consumption|water consumption|dashboard|kpi|metrics|sales|turnover|takings|earnings|numbers for|the numbers|statistics|stats|chart|graph|revenue|analytics|budget|expenses|tracker|داشبورد|آمار|فروش |فروش هفته|فروش ماه|نمودار|بودجه|هزینه|لوحة|إحصا|مبيعات|ميزانية|panel de|ventas|estadístic|presupuesto|tableau de bord|chiffres|statistiques|budget|kennzahlen|umsatz|statistik|vendas|estatístic|penjualan|jualan|anggaran|perbelanjaan|tr:satış*|tr:bütçe*|продаж|статистик|бюджет|仪表|数据|销售|予算|売上|ダッシュボード|आँकड़े|बिक्री|बजट|bajet|sprzedaż|budżet|vendite|bilancio|verkoopcijfers|begroting|doanh thu|doanh số|ngân sách|매출|예산|통계"),
    "report": (3, "es:resumen|report|summary|status update|weekly update|monthly update|findings|review of|memo|case study|white paper|proposal|for my boss|for the board|گزارش|خلاصه|پیشنهاد پروژه|تقرير|ملخص|informe|propuesta|rapport|fr:résumé|compte rendu|bericht|zusammenfassung|relatório|resumo|laporan|ringkasan|rapor|özet|отчет|отчёт|доклад|报告|总结|報告|レポート|रिपोर्ट|सारांश|raport|relazione|verslag|báo cáo|보고서|요약|tr:rapor*|tr:özet*|"
                  "survey|results of our|results of the|poll results|نظرسنجی|encuesta|sondage|umfrage|pesquisa de|survei|tinjauan|tr:anket*|опрос |опроса |опросы |调查|アンケート|설문|सर्वेक्षण|استطلاع|استبيان"),
    "project": (3, "school project|science fair|science project|class project|homework|assignment|experiment|my class|for school|for my teacher|پروژه مدرسه|تحقیق مدرسه|پروژه علوم|آزمایش|روزنامه دیواری|مشروع مدرس|بحث مدرس|تجربة|proyecto escolar|proyecto de ciencias|feria de ciencias|tarea|exposé|projet scolaire|schulprojekt|referat|trabalho escolar|projeto escolar|tugas sekolah|proyek sekolah|projek sekolah|kerja sekolah|okul projesi|tr:ödev*|школьн|проект для школ|学校项目|作业|自由研究|स्कूल प्रोजेक्ट|विज्ञान परियोजना|projek sains|proyek sains|eksperimen|projekt szkolny|progetto scolastico|schoolproject|bài tập|숙제|과제"),
    "invoice": (3, "invoice|bill for|receipt|quotation for|price quotation|quotation no|quote for|price quote|estimate for|فاکتور|صورتحساب|صورت حساب|فاتورة|عرض سعر|factura|facture|devis|rechnung|angebot|fatura|orçamento|faktur|kwitansi|invois|sebut harga|teklif|счет на |счет за |счет-фактур|счет для |счёт на |счёт за |счёт-фактур|счёт для |发票|账单|請求書|見積|चालान|faktura|fattura|preventivo|factuur|offerte|hóa đơn|báo giá|영수증|견적서|청구서|tagihan|ms:bil "),
    "links": (3, "link page|links page|link in bio|bio link|my links|links to my|linktree|لینک|روابط|enlaces|liens|tautan|pautan|bağlantı|ссылк|链接|リンク|लिंक"),
    "menu": (2, "drinks list|wine list|cocktail list|snacks list|drinks and snacks|getränkekarte|weinkarte|carta de vinos|carta de bebidas|carta de postres|carte des boissons|carte des vins|lista de bebidas|menu|price list|pricelist|منو|لیست قیمت|فهرست قیمت|قائمة طعام|قائمة الأسعار|menú|lista de precios|tarifs|speisekarte|preisliste|cardápio|lista de preços|daftar harga|daftar menu|senarai harga|menü|fiyat listesi|меню|прайс|菜单|价目|メニュー|料金表|मेनू|मूल्य सूची|cennik|listino prezzi|prijslijst|menukaart|thực đơn|bảng giá|메뉴|가격표"),
    "plan": (2, "plan |plans |planner|計画|meeting|minutes of|to-do|todo|to do list|checklist|onboarding|schedule|timetable|roadmap|برنامه هفتگی|برنامه کار|صورت جلسه|صورتجلسه|جلسه|چک لیست|محضر|خطة|جدول|reunión|cronograma|horario|réunion|planning|protokoll|zeitplan|stundenplan|reunião|notulen|rapat|jadwal|rencana|jadual|rancangan|mesyuarat|toplantı|расписан|план |плана |плану |планы |планов |планирован|会议|计划|日程|議事録|予定|योजना|समय सारणी|zebranie|harmonogram|riunione|vergadering|cuộc họp|kế hoạch|회의|계획|일정|"
                "en:rota |roster|chore*|duty list|cleaning schedule|شیفت|tr:plan*|tr:program*|dienstplan|putzplan|turni |turnos|график |дежурств|值班|当番|당번"),
    "explainer": (2, "explain|tutorial|how to|how [a-z' ]+ works?.?|timeline|how does|how do|how it works|what is|what are|why do|why does|guide to|introduction to|learn about|lesson on|lesson about|teach |teaching |concept|the story of|history of|cycle|توضیح|چگونه|چطور|چیست|آموزش |آموزشی |درس |درسی |درس‌|تاریخچه|چرخه|شرح|كيف|ما هو|ما هي|درس عن|تاريخ|explica|cómo funciona|qué es|historia de|lección|expliquer|comment fonctionne|qu'est-ce|histoire de|leçon|erkläre|erklär|wie funktioniert|was ist|geschichte|explicar|como funciona|o que é|jelaskan|menjelaskan|cara kerja|apa itu|pelajaran|sejarah|terangkan|bagaimana|açıkla|nasıl|nedir|объясн|как работает|что такое|урок|история|解释|什么是|如何|介绍|説明|とは|仕組み|समझाएं|क्या है|कैसे|kitaran|jak działa|wyjaśni|come funziona|spiega|hoe werkt|uitleg|giải thích|là gì|설명|이란|tr:döngü*|cara "),
    "product": (2, "product |products |app|startup|saas|software|launch|waitlist|coming soon|tool for|platform|handmade|for sale|sell my|selling|محصول|اپلیکیشن|برنامه موبایل|فروش محصول|منتج|تطبيق|producto|aplicación|produit|web application|mobile application|fr:application|produkt|produto|aplicativo|produk|aplikasi|ürün|uygulama|продукт|приложени|产品|应用|製品|アプリ|उत्पाद|ऐप|aplikacja|prodotto|applicazione|sản phẩm|ứng dụng|제품|vendo |se vende|en venta|a vendre|à vendre|zu verkaufen|verkaufe |vende-se|à venda|satılık|dijual|untuk dijual|nak jual|jual motor|jual basikal|للبيع|برای فروش |می.?فروشم|بفروشم|بفروشیم|می.?فروشیم|продаю|продам|продается|продаётся|出售|转让|売ります|बेचना है|बिकाऊ|sprzedam|vendesi|te koop|cần bán|팝니다"),
    "business": (1, "es:taller|klinik|clínica|électricien|plombier|menuisier|elektriker|klempner|electricista|fontanero|blumenladen|buchladen|hofladen|our prices|السعر|أسعارنا|دورة تدريبية|دورة صيفية|business|service|shop|store|restaurant|cafe|café|coffee shop|bakery|salon|barber|clinic|studio|gym|lessons|tutor|cleaning|repair|"
                    "plumber|electrician|photograph|dog walk|garden|farm|hotel|guest house|dentist|physio|lawyer|agency|nonprofit|charity|club|"
                    "کسب و کار|مغازه|فروشگاه|مخبز|حلاق|بقالة|صيدلية|رستوران|کافه|نانوایی|آرایشگاه|کلینیک|مطب|خدمات|کلاس|باشگاه|تعمیر|متجر|مطعم|مقهى|عيادة|خدمة|محل|صالون|"
                    "negocio|tienda|restaurante|panadería|peluquería|servicio|clases|entreprise|boutique|boulangerie|coiffeur|cours de|geschäft|laden|bäckerei|friseur|praxis|"
                    "negócio|loja|padaria|serviço|aulas|toko|warung|usaha|jasa|kedai|gerai|perniagaan|perkhidmatan|işletme|dükkan|mağaza|kuaför|магазин|кафе |услуг|салон|"
                    "商店|餐厅|咖啡|服务|店|教室|サービス|दुकान|रेस्तरां|सेवा|گل.?فروشی|میوه.?فروشی|شیرینی.?فروشی|کتاب.?فروشی|آموزشگاه|piekarni|sklep|restauracj|fryzjer|kawiarni|negozio|panetteria|ristorante|parrucchier|winkel|bakkerij|kapper|cửa hàng|tiệm |quán |dịch vụ|가게|식당|카페|학원|미용실|빵집"),
}
KIND_ORDER = tuple(_KIND_WORDS)
# Notes of a meeting are a plan, whatever the meeting was about.
_MINUTES = ("meeting notes|meeting minutes|meeting agenda|minutes of the|minutes from|notes from the meeting|notes from our meeting|notes of the meeting|agenda for|صورت جلسه|صورتجلسه|محضر اجتماع|acta de la reunión|acta de reunión|"
            "compte rendu de réunion|compte-rendu de réunion|besprechungsprotokoll|sitzungsprotokoll|ata de reunião|ata da reunião|notulen|minit mesyuarat|toplantı tutanağı|toplantı notları|протокол собрани|протокол совещани|"
            "会议记录|会议纪要|議事録|회의록|बैठक का विवरण|verbale della riunione|notatki ze spotkania")
# What a school book explains, and who it is explained to: these pages teach when the brief names no kind.
_LESSON = ("for grade|for class|for year|for kids|for children|for beginners|for my students|photosynthe*|gravity|evolution|fractions|algebra|geometry|magnet*|digestion|ecosystem*|climate change|world war|civil war|ancient|pythagoras|"
           "human body|human heart|black hole*|dinosaur*|فتوسنتز|جاذبه|كسور|کسرها|الضوئي|الجاذبية|fotosíntesis|gravedad|photosynthèse|gravité|photosynthese|schwerkraft|fotossíntese|fotosintesis|gravitasi|graviti|fotosentez|yerçekimi|"
           "фотосинтез|гравитац|光合作用|光合成|重力|광합성|중력|प्रकाश संश्लेषण|गुरुत्वाकर्षण")
# Someone close and a word for dying, both in one brief: "my dog Rex died" is no page for a dog walker.
_CLOSE = ("mother|father|mum|mom|dad|son|daughter|brother|sister|husband|wife|grandmother|grandfather|grandma|grandpa|granny|aunt|uncle|cousin|friend|baby|teacher|colleague|neighbour|neighbor|dog|cat|rabbit|horse|hamster|parrot|"
          "پدر|مادر|مامان|بابا|برادر|خواهر|همسر|دوست|سگ|گربه|فرزند|پسر|دختر|عمو|خاله|دایی|عمه|أبي|أمي|والد|جدي|جدتي|أخي|أختي|زوج|ابني|ابنتي|صديق|كلبي|قطتي|madre|padre|abuel*|herman*|hijo|hija|esposo|esposa|marido|mujer|amig*|tío|"
          "perro|gato|mère|père|frère|sœur|soeur|mari|femme|fils|fille|ami|amie|chien|chat|mutter|vater|oma|opa|bruder|schwester|mann|frau|sohn|tochter|freund|hund|katze|mãe|pai|avó|avô|irmão|irmã|filho|filha|cachorro|"
          "ibu|ayah|bapa|nenek|datuk|kakek|abang|kakak|adik|suami|istri|isteri|anak|kucing|anjing|tr:anne*|tr:baba*|tr:dede*|tr:nine*|tr:abla*|tr:abi*|kardeş*|tr:eşi*|köpeğ*|tr:kedi*|мам|пап|бабушк|дедушк|брат|сестр|муж|жен|сын|дочь|дочер|друг|собак|"
          "кошк|母亲|父亲|妈妈|爸爸|爷爷|奶奶|外公|外婆|狗|猫|母|父|祖|엄마|아빠|어머니|아버지|할머니|할아버지|강아지|고양이|माँ|मां|माता|पिता|दादा|दादी|नाना|नानी|भाई|बहन|पति|पत्नी|बेटा|बेटी|कुत्त|बिल्ली|matk*|ojc*|tata|babci*|dziad*|pies|kot|nonna|nonno|cane|gatto|moeder|vader|hond|kat")
_GONE = ("died|has died|have died|is dead|passed on|gone forever|مرد.?$|مرده |فوت |فوت‌|از دنیا رفت|درگذشت|جان باخت|مات |ماتت |توفي|توفى|توفیت|توفي|رحل |gestorben|verstorben|starb|est mort|est morte|sont morts|est décédé|nous a quitté|"
         "murió|ha muerto|falleci|se murió|morreu|faleceu|è morto|è morta|è mancat|meninggal|berpulang|telah pergi|mati |tr:öldü*|tr:vefat*|hayatını kaybet|умер|скончал|погиб|去世|过世|走了|亡くな|他界|死ん|돌아가|죽었|세상을 떠|मर गय|मर गई|गुज़र गय|गुजर गय|चल बस|"
         "मृत्यु|निधन|देहांत|zmarł*|odszedł|odeszła|overleden|qua đời")
# Words that point to a kind only when nothing stronger does: an event is an invitation, unless it is a trip or a plan.
_WEAK_WORDS = {
    "invitation": "open day|open house|open evening|open mic|fundraiser|fundraising|garage sale|yard sale|car boot sale|jumble sale|flea market|bake sale|street party|community event|event|event for|"
                  "meetup|reunion|repair caf[eé].?|church service|prayer meeting|festival|concert|talent show|school play|school fair|free workshop|our workshop|workshop on|screening of|exhibition|book club|charity run|"
                  "رویداد|همایش|جشنواره|کنسرت|نمایشگاه|گردهمایی|کارگاه|فعالية|مهرجان|معرض|evento|concierto|festival|mercadillo|événement|vide.?grenier|concert|kermesse|veranstaltung|flohmarkt|konzert|tag der offenen tür|sommerfest|"
                  "exposição|feira|acara|bazar|bazaar|gotong.?royong|etkinlik|konser|şenlik|kermes|мероприяти|фестивал|концерт|ярмарк|活动|音乐会|イベント|コンサート|バザー|행사|कार्यक्रम|मेला",
}
# One of these alone does not say what the page is: "service" is in "church service", "club" in "book club".
_VAGUE = frozenset("service|studio|club|garden|farm|agency|store|reise|goal|cycle|teach |teaching |concept|tool for|software|launch|platform|selling|chart|tracker|schedule|plan |plans |"
                   "خدمات|خدمة|محل|کلاس|servicio|serviço|services|usaha|jasa|услуг|店|服务|サービス|सेवा".split("|"))

# Some subjects need other words than the example of their kind. The first variant with a hit is used.
_VARIANTS = {
    "business": (
        ("lessons", "lessons|lesson|classes|tutor*|tuition|course|teacher|coach|coaching|driving school|music school|language school|کلاس|آموزش|تدریس|معلم خصوصی|آموزشگاه|دروس|دورة|مدرس|clases|curso|profesor|cours|leçons|"
                    "professeur|unterricht|nachhilfe|kurs|aulas|professor|les|kursus|bimbel|kelas|tuisyen|özel ders|ders|lezioni|corso|lekcje|korepetycje|lớp|dạy|уроки|репетитор|курс|课|教室|辅导|レッスン|塾|과외|학원|कोचिंग|कक्षा|ट्यूशन|क्लास"),
        ("place", "bakery|cafe|café|coffee shop|tea house|tea shop|restaurant|pizzeria|food truck|food stall|bistro|diner|pub|bar|shop|store|butcher|grocer|kiosk|florist|bookshop|ice cream|market stall|"
                  "نانوایی|کافه|رستوران|قنادی|شیرینی.?فروشی|گل.?فروشی|میوه.?فروشی|کتاب.?فروشی|مغازه|فروشگاه|چای.?خانه|ساندویچ|مخبز|مقهى|مطعم|متجر|بقالة|محل|panadería|cafetería|restaurante|tienda|pastelería|boulangerie|pâtisserie|épicerie|boutique|"
                  "bäckerei|konditorei|bistro|imbiss|laden|padaria|confeitaria|loja|lanchonete|warung|toko|kedai|gerai|restoran|fırın|pastane|lokanta|dükkan|kahvehane|panetteria|trattoria|negozio|bakkerij|winkel|piekarnia|sklep|"
                  "kawiarnia|quán|tiệm|cửa hàng|пекарн|кафе |ресторан|магазин|столов|面包店|餐厅|咖啡|商店|小吃|パン屋|カフェ|食堂|店|빵집|카페|식당|가게|दुकान|बेकरी|ढाबा|रेस्तरां|चाय"),
    ),
    "invitation": (
        ("wedding", "wedding|engagement dinner|engagement lunch|engagement celebration|engagement party|our engagement|engagement of|marriage|getting married|عروسی|عقد|نامزدی|ازدواج|زفاف|خطوبة|boda|casamiento|mariage|fiançailles|hochzeit|verlobung|casamento|noivado|pernikahan|lamaran|tunangan|kahwin|perkahwinan|"
                    "bertunang|walimatul|düğün|nişan|matrimonio|nozze|bruiloft|trouwen|ślub|wesele|đám cưới|свадьб|помолвк|婚礼|订婚|結婚|결혼|शादी|विवाह|सगाई|شادی|نکاح"),
        # Not for a private party, whose example is the plain one.
        ("event", _WEAK_WORDS["invitation"]),
    ),
    "notice": (
        ("lost", "lost|missing|stolen|robado|robada|me robaron|nos robaron|gestohlen|geklaut|volé |volée |roubad|furtad|dicuri|çalındı|دزدیده|سرقت|مسروق|سرق|украден|украли|угнали|rubat|gestolen|skradzion|ukradzion|被盗|被偷|盗まれ|चोरी|도난|bị trộm|have you seen|ran away|گم|مفقود|ضائع|perdid|se busca|extravi|perdu|vermisst|entlaufen|procura-se|desaparecid|hilang|kayıp|zagin|smarrit|vermist|пропал|разыскив|寻猫|寻狗|寻人|走失|走丢|丢了|迷子|いなくな|찾습니다|잃어버|गुमशुदा|लापता|खो ग|गुम हो|se perdió|ha perdido|j'ai perdu|ho perso|perdi |kaybol|потерял"),
    ),
}
_PRIVATE = ("thank|congratulations|get well|farewell|تشکر|قدردانی|agradecimiento|remerci*|dankes*|terima kasih|teşekkür|благодарност*|お礼|감사|धन्यवाद|आभार|birthday|baby shower|anniversary|تولد|عيد ميلاد|cumpleaños|anniversaire|geburtstag|aniversário|ulang tahun|hari jadi|doğum günü|compleanno|verjaardag|urodziny|sinh nhật|день рождения|生日|誕生日|생일|जन्मदिन")

# Subjects that a smiling team or balloons would hurt: the page starts without a picture and in calm colours.
_GRAVE = ("violence|abuse|suicid*|self-harm|cancer|grief|griev*|bereave*|death|dying|died|en:war |refugee|genocide|holocaust|dementia|depress*|addiction|miscarriage|stillbirth|terminal illness|hospice|divorce|"
          "خشونت|خودکشی|سرطان|سوگ|مرگ|جنگ|پناهنده|افسردگی|اعتیاد|طلاق|عنف|انتحار|حرب|لاجئ|وفاة|اكتئاب|إدمان|violencia|suicidio|cáncer|duelo|muerte|guerra|refugiad|depresión|cancer|deuil|guerre|"
          "réfugié|dépression|gewalt|suizid|krebs|trauer|krieg|flüchtling|depression|violência|câncer|cancro|luto|morte|kekerasan|bunuh diri|kanker|kematian|perang|pengungsi|keganasan|kanser|pelarian|"
          "şiddet|intihar|ölüm|savaş|mülteci|przemoc|żałoba|wojna|violenza|lutto|geweld|kanker|rouw|oorlog|bạo lực|ung thư|chiến tranh|насили|суицид|смерт|войн|беженц|депресси|暴力|自杀|癌|战争|死亡|难民|自殺|戦争|難民|"
          "laid off|layoff*|lay off|redundancies|made redundant|redundancy letter|dismissal|termination|eviction|bankrupt*|insolven*|pemutusan hubungan kerja|phk|kündigung*|entlassung*|insolvenz*|اخراج |تعدیل نیرو|ورشکست|إنهاء خدمات|تسريح|إفلاس|"
          "despido*|desahucio|quiebra|licenciement*|faillite|demissão|falência|işten çıkarma|iflas|увольнен|банкротств|裁员|解雇|破产|倒産|해고|파산|छंटनी|दिवालिया|"
          "폭력|자살|전쟁|हिंसा|आत्महत्या|कैंसर|युद्ध|मृत्यु|शरणार्थी")
# Drawings and colours quiet enough for a memorial page.
CALM_PICTURES, CALM_COLORS = ("candle", "sea", "mountain", "plant", "books", "music"), ("slate", "ink", "plum", "olive")

# Subject words choose the picture and the colour set together. The first list wins a tie.
_SUBJECTS = (
    ("nowruz", "forest", "nowruz|norouz|haft.?sin|persian new year|نوروز|هفت.?سین|عید باستانی"),
    ("ramadan", "violet", "ramadan|ramzan|eid|iftar|hari raya|aidilfitri|lebaran|idul fitri|رمضان|عید فطر|عيد الفطر|عيد الأضحى|عيد الاضحى|عيد مبارك|عيد سعيد|افطار|إفطار|ramazan|bayram|ईद|रमज़ान|开斋"),
    ("tap", "ocean", "water (?:cut|outage|shut.?off|supply|main)|no water|without water|water (?:is|will be|goes|turned|shut) (?:cut |turned |shut )?off|burst pipe|قطع آب|قطعی آب|آب قطع|انقطاع المياه|انقطاع الماء|قطع المياه|corte de agua|corte del agua|sin agua|coupure d'eau|coupure de l'eau|wasser abgestellt|wasserabstellung|kein wasser|"
     "corte de água|falta de água|sem água|bekalan air|gangguan air|air mati|air dipotong|su kesintisi|su kesik|sular kesi|sular kesil|отключение воды|не будет воды|нет воды|停水|断水|단수|पानी बंद|पानी नहीं|brak wody|mancanza d'acqua|senza acqua|geen water|waterstoring|cúp nước"),
    ("plug", "honey", "power cut|power outage|power failure|no power|no electricity|without power|blackout|load.?shedding|electricity (?:is|will be|goes) off|power (?:is|will be|goes) off|قطع برق|قطعی برق|برق قطع|انقطاع الكهرباء|قطع الكهرباء|corte de luz|corte de energía|sin luz|apagón|coupure de courant|coupure d'électricité|coupure électrique|"
     "stromausfall|strom abgestellt|kein strom|stromabschaltung|falta de luz|corte de energia|sem energia|bekalan elektrik|pemadaman|listrik padam|mati listrik|elektrik kesintisi|elektrik kesi|отключение света|отключение электр|нет света|не будет света|停电|停電|정전|बिजली बंद|बिजली नहीं|बिजली कट|brak prądu|senza corrente|stroomstoring|geen stroom|cúp điện|mất điện"),
    ("water", "ocean", "water cycle|rain|clouds|weather|climate|river|flood|چرخه آب|چرخهٔ آب|باران|آب و هوا|دورة الماء|المطر|ciclo del agua|cycle de l'eau|wasserkreislauf|ciclo da água|siklus air|kitaran air|su döngüsü|круговорот воды|水循环|水の循環|जल चक्र"),
    ("volcano", "brick", "volcano|earthquake|lava|آتشفشان|زلزله|بركان|volcán|volcan|vulkan|vulcão|gunung berapi|gunung api|yanardağ|вулкан|火山|ज्वालामुखी"),
    ("planets", "violet", "planet|solar system|in space|outer space|space station|space mission|spaceship|astronaut*|astronom|moon|stars|galaxies|the galaxy|milky way|سیاره|منظومه|فضا |فضانورد|فضاپیما|فضایی |نجوم|کره ماه|کرهٔ ماه|كوكب|الفضاء|النظام الشمسي|planeta|sistema solar|espacio|système solaire|espace|sonnensystem|weltraum|tata surya|sistem suria|angkasa|gezegen|uzay|солнечн|космос|планет|太阳系|太空|宇宙|惑星|सौर मंडल|अंतरिक्ष"),
    ("rocket", "cobalt", "rocket|launch|startup|موشک|استارتاپ|صاروخ|cohete|fusée|rakete|foguete|roket|ракет|火箭|ロケット"),
    ("flowers", "berry", "naming ceremony|naming day|namkaran|naamkaran|mother.?s day|florist*|flower shop|flower stall|bouquet*|نامگذاری|روز مادر|گل ?فروشی|عيد الأم|محل زهور|día de la madre|floristería|florería|fête des mères|fleuriste|muttertag|blumenladen|blumengeschäft|dia das mães|dia da mãe|floricultura|hari ibu|kedai bunga|toko bunga|anneler günü|çiçekçi|день матери|цветочный|母亲节|花店|母の日|花屋|नामकरण|dzień matki|kwiaciarni|festa della mamma|fiorista|moederdag|bloemenwinkel|ngày của mẹ|어버이날|꽃집"),
    ("bonfire", "brick", "bonfire|campfire|camp fire|autumn fair|autumn festival|autumn party|harvest festival|چهارشنبه سوری|چهارشنبه‌سوری|آتش بازی|fogata|hoguera|feu de camp|feu de joie|lagerfeuer|osterfeuer|herbstfest|erntefest|erntedank|fogueira|api unggun|kamp ateşi|костёр|костер|праздник урожая|篝火|たき火|अलाव|ognisk|dożynk|święto ziemniaka|święto pieczonego ziemniaka|falò|kampvuur|lửa trại|모닥불"),
    ("birthday", "berry", "birthday|تولد|عيد ميلاد|cumpleaños|anniversaire|geburtstag|aniversário|ulang tahun|hari jadi|doğum günü|день рождения|生日|誕生日|जन्मदिन|urodziny|compleanno|verjaardag|sinh nhật|생일|سالگرہ"),
    ("cake", "berry", "cake|کیک|كعكة|es:pastel|gâteau|kuchen|bolo|kek|kue|tr:pasta|торт|ケーキ"),
    ("candle", "honey", "candles|candle maker|candle shop|شمع|velas|bougie|kerzen|lilin|свеч|蜡烛|キャンドル|मोमबत्ती"),
    ("wedding", "plum", "wedding|engagement party|our engagement|engagement of|bride|anniversary|marriage|عروسی|ازدواج|نامزدی|زفاف|خطوبة|boda|mariage|hochzeit|casamento|pernikahan|kahwin|perkahwinan|düğün|nişan|свадьб|婚礼|結婚|शादी|ślub|wesele|matrimonio|bruiloft|đám cưới|결혼|شادی"),
    ("graduation", "ocean", "graduat|diploma|scholarship|university|college|فارغ.?التحصیل|دانشگاه|تخرج|جامعة|graduación|universidad|diplôme|université|abschluss|universität|formatura|wisuda|konvokesyen|mezuniyet|üniversite|выпускн|университет|毕业|大学|卒業"),
    ("party", "violet", "festa junina|festas juninas|arraiá|arraial|quermesse|party|celebrat|festival|carnival|جشن|مهمانی|حفل|fiesta|fête|feier|festa|pesta|parti|kutlama|праздник|вечеринк|派对|パーティ|पार्टी"),
    ("dog", "forest", "dog|puppy|pet |pets|veterin|سگ|حیوان خانگی|دامپزشک|كلب|بيطري|perro|es:perra |es:perrit|cadela|hündin|cagnolin|mascota|chien|vétérinaire|hund|tierarzt|cachorro|pt:cachorra |cão|anjing|köpek|veteriner|собак|ветеринар|狗|宠物|犬|ペット|कुत्ता|pl:pies |pl:psa |it:cane|honden|nl:hond|con chó|강아지"),
    ("cat", "plum", "en:cat |cats|kitten|گربه|قطة|قطط|gato|fr:chat |chaton|katze|kucing|kedi|кошк|кот |кота |коту |котом |коты |котов |котик|котен|котён|猫|बिल्ली|pl:kot |pl:kota |gatto|gatta |gattin|es:gata |pt:gata |fr:chatte |mèo|고양이"),
    ("bread", "honey", "bakery|bread|baker|sourdough|pastry|croissant|نانوایی|نان |شیرینی|مخبز|خبز|panadería|es:pan |boulangerie|fr:pain|bäckerei|brot|padaria|pão|roti|kedai roti|fırın|ekmek|пекарн|хлеб|面包|パン|बेकरी|piekarni|panetteria|bakkerij|tiệm bánh|빵"),
    ("coffee", "brick", "coffee|cafe|café|tea house|tea shop|کافه|قهوه|چای|قهوة|مقهى|شاي|cafetería|kaffee|cafeteria|kopi|kahve|кофе|кафе |чай|咖啡|茶|カフェ|コーヒー|चाय|कॉफ़ी|kawiarni|koffie|caffè|cà phê|커피|카페"),
    ("meal", "brick", "restaurant|food|gelato|ice cream|juice|street food|soup|cook|kitchen|recipe|meal|dinner|lunch|catering|stew|curry|pasta|rice|salad|غذا|رستوران|آش |آشپزی|آشپزخانه|سوپ|خورش|پلو|آشپز |طعام|مطعم|شوربة|طبخ|comida|restaurante|es:sopa|pt:sopa|receta|cuisine|repas|soupe|recette|essen|suppe|rezept|küche|receita|makan|masak|resep|resipi|nasi|yemek|çorba|tr:tarif|ресторан|еда|суп |супа |супы |супов |рецепт|餐|食|菜|料理|レシピ|भोजन|खाना|resepi|قورمه|قرمه|przepis|restauracj|ristorante|ricetta|nl:recept |món ăn|nhà hàng|요리|레시피|식당"),
    ("guitar", "plum", "guitar|ukulele|گیتار|جيتار|غيتار|guitarra|guitare|gitarre|gitar|chitarra|gitara|гитар|吉他|ギター|गिटार|đàn ghi"),
    ("music", "plum", "music|piano|band |concert|singer|choir|podcast|موسیقی|پیانو|کنسرت|موسيقى|بيانو|música|concierto|musique|musik|klavier|konzert|müzik|konser|muzik|музык|пианино|концерт|音乐|钢琴|音楽|ピアノ|संगीत|muzyk|muziek|âm nhạc|음악"),
    ("fitness", "teal", "gym|fitness|yoga|workout|strength training|weight training|personal train|pilates|runner|marathon|باشگاه|ورزش|یوگا|تمرین|رياضة|لياقة|نادي رياضي|gimnasio|ejercicio|salle de sport|sport |fitnessstudio|academia|olahraga|senaman|tr:spor|спорт|йога|健身|瑜伽|ジム|ヨガ|योग "),
    ("football", "forest", "football|soccer|basketball|tennis|team sport|match|league|فوتبال|بسکتبال|مسابقه فوتبال|كرة القدم|fútbol|fr:foot |fußball|futebol|sepak bola|bola sepak|futbol|футбол|足球|サッカー|फुटबॉल|क्रिकेट|cricket|calcio|voetbal|piłk|bóng đá|축구"),
    ("health", "teal", "clinic|doctor|health|physio|dentist|hospital|nurse|pharmacy|therap|medical|mental|کلینیک|پزشک|دکتر|سلامت|فیزیوتراپی|دندان|بیمارستان|عيادة|طبيب|صحة|مستشفى|clínica|médic*|salud|santé|médecin|arzt|gesundheit|saúde|klinik|dokter|kesehatan|kesihatan|doktor|sağlık|клиник|врач|здоров|诊所|医|健康|クリニック|病院|स्वास्थ्य|डॉक्टर"),
    ("scissors", "berry", "hair|barber|salon|beauty|nail|spa |آرایشگاه|مو |زیبایی|سالن|صالون|حلاق|تجميل|peluquería|belleza|coiffeur|beauté|friseur|beleza|salão|rambut|kecantikan|kuaför|güzellik|парикмахер|салон|理发|美容|サロン|सैलून"),
    ("clothes", "berry", "cloth*|fashion|dress|t-shirt|tailor|shoe|fashion boutique|clothing boutique|لباس|پوشاک|خیاط|مد |ملابس|أزياء|ropa|moda|vêtement|kleidung|fr:mode |de:mode |roupa|baju|pakaian|fesyen|giyim|elbise|одежд|мода|服装|ファッション|कपड़े"),
    ("plant", "forest", "garden|plants|houseplant*|planting|plant shop|plant care|pot plant|our plant|the plant|flower|florist|tree|farm|seeds|compost|photosynthesis|nature|باغ|گیاه|گل |گل‌|درخت|کشاورز|فتوسنتز|طبیعت|حديقة|نبات|زهور|شجرة|jardín|planta|flor|flores|florería|floricultura|florist*|jardin|plante|fleur|garten|pflanze|blume|árvore|taman|tanaman|bunga|pokok|kebun|bahçe|bitki|çiçek|сад |растени|цвет|дерев|鲜花|花店|花园|养花|花卉|お花|花束|花屋|植物|庭|पौधा|बगीचा|फूल|ogród|giardino|tuin|cây |꽃"),
    ("cleaning", "teal", "clean*|laundry|maid|نظافت|خشکشویی|تنظيف|limpieza|nettoyage|ménage|reinigung|putz*|limpeza|bersih|cuci|temizlik|уборк|清洁|掃除|सफाई"),
    ("tools", "slate", "repair|plumb*|electrician|electrical|handyman|mechanic|carpent|builder|construction|renovat|تعمیر|لوله|برق|نجار|مکانیک|ساختمان|إصلاح|سباك|كهربائي|نجار|reparación|fontaner|electricist|réparation|plomb*|menuisier|reparatur|handwerk|klempner|conserto|encanador|perbaikan|bengkel|tukang|baiki|tamir|ремонт|сантехник|维修|修理|मरम्मत"),
    ("house", "ocean", "house|home |apartment|rent|real estate|property|room|interior|خانه|آپارتمان|اجاره|املاک|اتاق|منزل|شقة|إيجار|عقار|casa|piso|alquiler|maison|appartement|fr:location|haus|wohnung|miete|aluguel|imóve*|rumah|sewa|hartanah|tr:ev |kiralık|emlak|дом |квартир|аренд|房|新家|搬家|我的家|我们家|住宅|家居|マイホーム|引っ越し|アパート|घर |मकान|mieszkani|huis |căn hộ|아파트"),
    ("camera", "ink", "photograph|camera|film|video|movie|عکاس|دوربین|فیلم|تصوير|كاميرا|فيلم|fotograf|cámara|película|photo|caméra|kamera|foto|filme|fotoğraf|фото|камер|摄影|写真|カメラ|फोटो"),
    ("paint", "brick", "art |artist|paint|drawing|craft|ceramic|pottery|gallery|هنر|نقاش|صنایع دستی|سفال|فن |رسم |حرف يدوية|arte|pintura|artesan|peinture|artisan|kunst|malerei|artesanato|seni|lukis|kerajinan|kraf|sanat|resim|el yapımı|искусств|рисов|рукодел|艺术|绘画|画画|画家|油画|画展|国画|漫画|絵画|手工|アート|कला"),
    ("books", "ocean", "book|library|reading|novel|writer|story|poem|کتاب|کتابخانه|داستان|شعر|مطالعه|كتاب|مكتبة|قصة|libro|biblioteca|lectura|livre|bibliothèque|fr:lecture|buch|bibliothek|de:lesen|livro|leitura|buku|perpustakaan|cerita|kitap|kütüphane|книг|библиотек|书店|图书|书籍|读书|看书|买书|卖书|旧书|书单|图书馆|本 |図書|किताब|पुस्तकालय"),
    ("science", "cobalt", "science|chemistry|physics|biology|experiment|laborator|atom*|cells|dna|علوم|شیمی|فیزیک|زیست|آزمایش|كيمياء|فيزياء|أحياء|تجربة|ciencia|química|física|biología|chimie|physique|wissenschaft|chemie|physik|ciência|sains|kimia|fisika|fizik|bilim|kimya|наук|хими|физик|биолог|科学|化学|物理|実験|विज्ञान"),
    ("mountain", "teal", "mountain|hik*|camp|campsite*|campfire|campground|campervan|trail|national park|outdoor|کوه|کوهنوردی|کمپ |کمپینگ|جبل|تخييم|montaña|senderismo|montagne|randonnée|berg|wandern|montanha|trilha|gunung|mendaki|berkemah|dağ|yürüyüş|kamp|горы|поход|登山|爬山|雪山|山区|山登り|登山|キャンプ|पहाड़"),
    ("sea", "ocean", "sea|beach|ocean|island|fishing|boat|swim*|surf|marine|دریا|ساحل|جزیره|ماهیگیری|قایق|شنا |بحر|شاطئ|جزيرة|سباحة|es:mar |pt:mar |playa|isla|mer |plage|île|meer|strand|insel|praia|ilha|laut|pantai|pulau|deniz|plaj|tr:ada |море|пляж|остров|大海|看海|海边|海滩|海洋|海岛|海辺|海岛旅|小岛|岛屿|島|समुद्र"),
    ("plane", "ocean", "travel|trip|flight|tour|itinerary|vacation|holiday|visa|سفر |سفرنامه|سفری |سفرهای|پرواز|تور |تورهای |گردش|رحلة|سياحة|طيران|viaje|vuelo|turismo|voyage|fr:vol |vacances|reise|flug|urlaub|viagem|voo|férias|perjalanan|wisata|liburan|pelancongan|percutian|seyahat|gezi|tatil|путешеств|поездк|отпуск|旅|飞|航|यात्रा|podróż|viaggio|du lịch|여행"),
    ("bridge", "teal", "mosque|masjid |مسجد |mezquita|mosquée|moschee|tr:cami |мечеть"),
    ("city", "slate", "city|town|street|urban|neighbo|council|community|شهر |شهرها|شهری |شهرداری|محله|خیابان|شهرداری|مدينة|شارع|حي |ciudad|barrio|calle|ville|quartier|rue |stadt|straße|cidade|bairro|kota|bandar|kampung|şehir|mahalle|город|улиц|城市|社区|街|町|शहर"),
    ("bike", "forest", "mountain bike|bicicleta de montaña|bike|bicycle|cycling|دوچرخه|دراجة|bicicleta|vélo|fahrrad|sepeda|basikal|bisiklet|велосипед|自行车|自転車|साइकिल"),
    ("car", "slate", "car |cars|driving|taxi|garage|vehicle|delivery|bus |truck|transport|خودرو|ماشین|رانندگی|تاکسی|اتوبوس|حمل و نقل|حمل بار|باربری|سيارة|تعليم القيادة|قيادة السيارات|مدرسة قيادة|نقل|توصيل|coche|carro|es:taller|transporte|voiture|livraison|de:auto |it:auto |nl:auto |fahrschule|lieferung|entrega|id:mobil|kereta|pengiriman|penghantaran|araba|nakliye|машин|авто |автомоб|автосерв|автобус|доставк|车|運転|配送|गाड़ी"),
    ("phone", "cobalt", "phone|smartphone|mobile phone|text message|messages|messaging|sms|whatsapp|telegram|scam|phishing|social media|screen time|پیامک|پیام|تلفن|گوشی|موبایل|کلاهبرداری|هاتف|جوال|رسائل|رسالة نصية|احتيال|teléfono|móvil|mensaje|estafa|téléphone|arnaque|handy|nachricht|betrug|telefone|celular|mensage|telepon|ponsel|pesan singkat|penipuan|telefon|mesej|mesaj|dolandırıcı|телефон|сообщен|мошенни|手机|短信|电话|诈骗|電話|スマホ|詐欺|फ़ोन|मोबाइल|संदेश"),
    ("energy", "honey", "energy|solar panel|electricity|wind power|recycl|carbon|sustainab|the environment|environmental|انرژی|برق خورشید|بازیافت|محیط زیست|طاقة|إعادة التدوير|بيئة|energía|reciclaje|medio ambiente|énergie|recyclage|environnement|energie|umwelt|energia|reciclagem|energi|daur ulang|kitar semula|tenaga|enerji|geri dönüşüm|çevre|энерги|эколог|能源|环保|環境|エネルギー|ऊर्जा|पर्यावरण"),
    ("school", "honey", "school|pta |uniform shop|class|teacher|student|homework|math|lesson|course|learn|exam|tutor|مدرسه|کلاس|معلم|دانش.?آموز|ریاضی|درس |درسی |درس‌|آموزش |آموزشی |آموزشگاه|مدرسة|طالب|معلم|رياضيات|escuela|clase|maestr|matemátic|école|classe|élève|mathémat|schule|klasse|lehrer|mathe*|escola|aula|professor|sekolah|kelas|guru|matematik|pelajar|okul|sınıf|öğretmen|matemati|школ|урок|учител|математ|学校|老师|数学|学習|授業|स्कूल|कक्षा|गणित|szkoł|scuola|trường|lớp học|학교"),
    ("people", "teal", "team|people|community|volunteer|charity|nonprofit|club|family|support|customer|تیم|داوطلب|خیریه|خانواده|مشتری|پشتیبانی|فريق|متطوع|خيرية|عائلة|عملاء|equipo|voluntari|familia|clientes|équipe|bénévole|famille|familie|freiwillig|kunden|equipe|família|id:tim |relawan|keluarga|pelanggan|pasukan|sukarelawan|ekip|gönüllü|aile|müşteri|команд|волонт|семья|семьи|семье|семей|клиент|团队|志愿|家庭|客户|チーム|家族|टीम|परिवार"),
    ("shop", "brick", "shop|store|sale|sell|retail|market |markets|market stall|marketplace|grocer|product|gift|مغازه|فروشگاه|فروش |فروشی|بازار|هدیه|متجر|سوق|بيع|هدية|tienda|mercado|venta|regalo|boutique|magasin|marché|vente|cadeau|laden|geschäft|verkauf|geschenk|loja|venda|presente|toko|pasar|jual|hadiah|kedai|dükkan|mağaza|satış|pazar|hediye|магазин|рынок|продаж|подар|商店|市场|销售|礼物|店|दुकान|बाज़ार"),
    ("laptop", "cobalt", "app |apps|software|website|computer|code|coding|program|digital|online|data|dashboard|internet|robot|artificial intelligence| ai |saas|نرم.?افزار|اپلیکیشن|برنامه.?نویسی|کامپیوتر|هوش مصنوعی|اینترنت|داده|برمجة|تطبيق|حاسوب|ذكاء اصطناعي|بيانات|aplicación|programación|inteligencia artificial|datos|logiciel|ordinateur|données|anwendung|daten|aplicativo|programação|dados|aplikasi|komputer|perangkat lunak|perisian|yazılım|uygulama|bilgisayar|veri|программ|приложени|компьютер|данн|软件|应用|电脑|数据|编程|アプリ|データ|ソフト|ऐप|कंप्यूटर"),
    ("chart", "slate", "report|numbers|quarter|budget|finance|money|invest|account|tax|revenue|expense|business plan|گزارش|بودجه|مالی|پول|حساب|مالیات|درآمد|تقرير|ميزانية|مال |ضريبة|informe|presupuesto|finanzas|dinero|rapport|finances|argent|bericht|finanzen|geld|relatório|finanças|dinheiro|laporan|keuangan|kewangan|uang|ms:wang|rapor|bütçe|tr:para |отчет|отчёт|финанс|деньг|报告|财务|预算|報告|予算|रिपोर्ट|बजट|पैसा"),
)


class Match(NamedTuple):
    kind: str
    sure: bool        # False when the brief holds no word, or only a vague one, that points to a kind
    picture: str      # "" when no subject matched
    color: str        # "" when no subject matched
    variant: str = ""     # another example of the same kind, such as "wedding"
    grave: bool = False   # a subject that calls for a calm page


# Cities of domes and arches. They are the subject of a trip or of a page about them; a shop in Shiraz is about what it sells.
_ARCHES = "isfahan |esfahan |shiraz |istanbul |estambul |اصفهان |شیراز |استانبول |إسطنبول |اسطنبول "
_SEEING = re.compile(r"\bvisit|\b(?:city )?guide\b|\b\d+ (?:days?|nights?)\b|\bweekend\b|\bsights?|راهنما|دیدنی|\d+ روز|زيارة|دليل|visitar|\bguía|\bpanduan|\bmelawat|gezilecek")
_ERRAND = re.compile(r"\b(?:buying|shopping|registration|enrol\w*|patients?|students?|our (?!\d|family|first|last|next|week|long|short|days|nights|kids|children|holiday|vacation|visit|trip|tour|stay|journey|honeymoon|group|friends|city|summer|winter|spring|autumn|easter|nowruz|route|plan|istanbul|isfahan|esfahan|shiraz)|(?:visit|contact|call) us|we are (?!\d|going|travel|visiting|flying|driving|planning|spending|staying|leaving|off|a family|a couple|a group|two|three|four|five|six)|open|deliver\w*|(?:car|auto|spare) parts|parts (?:for|dealer|shop)|(?:days?|times) (?:a|per) week)\b|\b(?:nuestr[ao]s?|abiert[ao]|entregas?|a domicilio|kami|penghantaran|teslimat\w*|sipariş\w*|dükkan\w*)\b|روز هفته|خانگی|(?<!\w)ما(?!\w)|ساعت|سفارش|ارسال|تحویل|توصيل|طلبات|خرید|ثبت.?نام|دانشجو|دانشگاه|بیمار|شراء|تسجيل|مرضى")
_ASKS = re.compile(r"\W*(?:why|what|how|when|who|where|warum|wieso|wie|was|por qué|cómo|qué|pourquoi|comment|por que|como|kenapa|mengapa|bagaimana|apa|neden|nasıl|почему|как|что|چرا|چگونه|چطور|لماذا|كيف|ما|क्यों|कैसे)(?!\w)")
# What a trip to such a city may also be about: with the family, art and food. A clinic, a school or a shop there is no trip.
_ON_A_TRIP = frozenset(("plane", "city", "bridge", "people", "meal", "coffee", "camera", "paint", "books", "car", "bike", "sea", "mountain"))
# These words say little about the subject, so any other drawing that matches comes first.
_GENERAL = {"bridge": 3, "science": 1, "plane": 1, "city": 2, "school": 2, "people": 2, "shop": 2, "laptop": 2, "chart": 2}
_APP = "app |apps |mobile app|اپلیکیشن|برنامه موبایل|تطبيق|aplicación|fr:application|aplicativo|aplikasi|tr:uygulama*|приложени|应用|アプリ|앱|ऐप|aplikacja|applicazione|ứng dụng"
# "laser or inkjet printer": a choice at the start of the brief.
_CHOICE = re.compile(r"^\W*(?:(?:[^\W\d_]|\u200c)+[ ,:]+){1,4}(?:or|یا|أو|atau|ou|oder|veya|или)\s+\w")


def _hits(words, text, language):
    """Count the words of one list that start a word of ``text`` (padded with spaces, lower case)."""
    return sum(only in ("", language) and bool(pattern.search(text)) for only, pattern in _patterns(words))


# Python counts the vowel signs of Hindi as no letters, so a match could start in the middle of a word.
_LETTER = r"[\w\u0900-\u0963]"


@lru_cache(maxsize=None)
def _patterns(words):
    """Compile one list. A word matches at the start of a word; a short Latin word, or one with a space behind it, only as a whole word."""
    patterns = []
    for entry in words.split("|"):
        only, _, word = entry.rpartition(":")
        if ".?" in word:
            patterns.append((only, re.compile(rf"(?<!{_LETTER}){word}")))
            continue
        stem = word.rstrip("*").casefold()
        pattern = re.escape(stem.rstrip(" ")) + (rf"(?!{_LETTER})" if stem[-1] == " " else "")
        if not any(ord(char) > 0x2E80 for char in stem):       # scripts without spaces match anywhere
            pattern = pattern if stem[0] == " " else rf"(?<!{_LETTER})" + pattern
            if word[-1] not in "* " and len(stem) <= 5 and ord(max(stem)) < 0x250:
                # "star" must not find "start", nor "exam" "example".
                pattern += r"(?:e?s|ing|ers?)?(?!\w)"
        patterns.append((only, re.compile(pattern)))
    return tuple(patterns)


# Phrases whose words would point the wrong way, and what they stand for here.
_MEANS = tuple((re.compile(rf"(?<!\w)(?:{phrase})(?!\w)"), f" {means} ") for phrase, means in (
    (r"(?:political|labou?r|conservative|democratic|republican|liberal|green) party|party (?:manifesto|politics|membership)|parti politi\w+|siyasi parti\w*", ""),
    (r"(?:employee|customer|community|staff|student|user|social media) engagement|engagement (?:survey|rate|metrics|strategy|score)s?", ""),
    (r"funeral (?:home|director|parlou?r|insurance|cover)s?", "undertaker business"), (r"(?:why|what|how|when|where) should we", ""),
    (r"сч[её]та? (?:матч|игр|финал|серии|в банк)\w*|банковск\w+ сч[её]т\w*", ""), (r"(?:school|class(?:es)?|lessons|training|work) resumes?", "school"),
    (r"day in (?:the life|january|february|march|april|may|june|july|august|september|october|november|december|our|my|school|court)", "day"), (r"hot ?dogs?", "food"), (r"samsung galaxy", "smartphone"), (r"cat scans?", "hospital"), (r"power plants?", "electricity"),
    (r"(?:\d|three|four|five)[ -]stars?|star (?:of the week|student|chart)|staring", ""), (r"wound dressing\w*", "medical"), (r"sopa de letras", ""),
    (r"rece(?:ta|ita)s? médicas?", "médico"), (r"receita (?:mensal|anual|bruta|líquida|federal)", "vendas"), (r"angebot der woche|unser angebot", ""),
    (r"evl(?:enme|ilik) teklif\w*", ""), (r"job application|loan application|application (?:form|letter)|cover letter", ""), (r"majlis (?:perbandaran|daerah|tempatan)|ahli majlis", ""),
    (r"دعوت به هم[کك]ار[یي]", "استخدام"), (r"live music|birthday card", "music"), (r"thank you(?: so much| very much)?(?=[ .!]*\Z)", ""), (r"(?:grade|class|year) reunions?", "reunion"), (r"thank[- ]you (?:letter|message)s?(?: to)?", "thank you card"), (r"thank-you", "thank you"),
    (r"(?:compared|comparison|versus|vs) (?:(?:with|to) )?(?:the )?(?:(?:last|previous|prior|same) (?:day|week|month|quarter|year|season|spring|summer|autumn|winter|time)|a year ago)", "statistics"),
    (r"(?:phone|telephone|emergency|contact) numbers", "notice for"), (r"(?:support|weekly|monthly|daily|our|these|quarterly|yearly) (?:numbers|figures)(?= )(?! (?:to call|is|are on))", "statistics"),
    (r"enterrement de vie de (?:jeune fille|garçon|célibataire)", "fête"), (r"star wars", "party"), (r"turns \d+", "birthday"), (r"cutting (?:\d+ )?jobs|let(?:ting)? \d+ (?:people |staff |employees |workers )?go", "job cuts"), (r"(?:will |we |to )resume", "restart"), (r"budget(?= (?:meals?|recipes?|travel|trips?|hotels?|friendly|laptops?|phones?)\b)", ""),
    (r"(?:chore|reward|seating|star|sticker) charts?", "checklist"), (r"(?<=^ )report (?:a|an|your|any)(?! on| about)", "notice for"), (r"(?:frequent\w*|common) (?:asked )?questions", "faq"),
    (r"جدول (?:الضرب|ضرب)", "ریاضی رياضيات درس"), (r"bersih\w* noda|(?:hilangkan|menghilangkan) (?:kesan|noda|bau)\w*", "cara membuat"), (r"unsere angebote", "geschäft"), (r"jualan (?:murah|gudang)|(?:garage|yard|clearance|summer|winter) sale", "promotion shop"),
    (r"(?:with|and|plus|have|has) (?:a |one )?(?:little |small |short |quick )?quiz at the end", ""),
))
# "wedding photographer", "birthday cake shop": a business that serves parties, not a party.
_TRADE = re.compile(r"\b(?:wedding|birthday|party|anniversary) (?:\w+ )?(?:shop|store|business|supplies|planner|photograph(?:er|y)|cater(?:er|ing)|florist|(?:dress(?:es)?|cakes?|decorations?|items) for sale|dress(?:es)? (?:shop|hire|rental))\b")
# In English the last word before "for", "about" or the end says what the page is: a "wedding checklist" is a list, a "party budget" is about money.
_PLEASE = re.compile(r"^\W*(?:(?:please|can you|could you|i need|i want|i would like|i'd like|we need|we want|help me|make|create|write|build|design|prepare|give|me|us|with)\W+)+")
_HEAD = re.compile(r"\W*(?:(?!(?:for|about|of|to|with|on|from|and|or|how|what|why|is|are|was|i|we|he|she|you|they|that|this)\b)[\w'’&-]+ ){0,6}?(?:"
                   r"(?P<plan>timetables?|schedules?|planner|rota|checklist|agenda|to-?do list)|(?P<report>reports?|essay|results)|(?P<quiz>quiz)|(?P<recipe>recipes?)|(?P<invoice>invoice|receipt)|"
                   r"(?P<menu>menu|price ?list)|(?P<numbers>budget|dashboard|statistics)|(?P<invitation>invitations?|invite)|(?P<person>cv|resume|résumé)|(?P<explainer>tips|instructions|ideas|advice)|(?P<trip>trip|itinerary|vacation|honeymoon))"
                   r"(?: (?:for|about|of|to|on|from|with|in|at)\b.*)?\W*\Z")
_WARNS = re.compile(r"\W*(?:warning|attention|caution|danger|beware|(?:important )?notice|please (?:note|do not|don't|keep|close|remember))\b")
_EXPLAIN = re.compile(r"\W*(?:(?:please|can you|i (?:have|need|want|would like|must)|i'd like|help me) (?:to )?)*(?:explain\b|how [\w' -]+ (?:is|are|was|were) (?:made|built|born|formed|grown|produced|written|baked)\b)")
# Signs of a kind that no single word gives: (kind, how strong, pattern). Above 12 the tool is sure.
_WHO = r"(?:baby|mother|mum|mom|mama|father|dad|papa|son|daughter|brother|sister|husband|wife|partner|nan|gran|grandma|grandpa|grandmother|grandfather|granny|uncle|aunt|cousin|(?:best |dear )?friend)"
_COUNT = r"(?:\d+|an?|one|two|three|four|five|six|seven|eight|nine|ten|une?|deux|trois|quatre|cinq|six|sept|huit|un[ao]?|dos|tres|cuatro|cinco|seis|siete|ein(?:e|en)?|zwei|drei|vier|fünf|dois|duas|três|quatro|due|tre|se|seminggu|dua|tiga|empat|lima|iki|üç|dört|beş|bir)"
_RULES = tuple((kind, score, re.compile(pattern)) for kind, score, pattern in (
    ("memorial", 50, rf"\b(?:lost|losing) (?:(?:my|our) )?(?:dear |beloved |little |dearest )?{_WHO}\b(?!['’]s|s?['’])"),
    ("memorial", 50, r"no longer with us|\bremembering (?:my|our)\b|\bput(?:ting)? (?:our|my) (?:dog|cat|pet|horse) (?:down|to sleep)|von uns gegangen|(?:vater|mutter|oma|opa|sohn|tochter|bruder|schwester|mann|frau) verloren|trauer(?:kaffee|rede)|"
                     r"cérémonie d.adieu|nous a quitté|nos (?:ha )?dej(?:ó|ado)|kembali ke rahmatullah|solat jenazah|jenazah|tahlil|(?:annem|babam|dedem|ninem|eşim|kardeşim|oğlum|kızım)\w* kaybett|mevlit|"
                     r"(?:پدر|مادر|مامان|بابا|برادر|خواهر|همسر|پسر|دختر|دوست|مادربزرگ|پدربزرگ)\S* (?:را |رو )?از دست (?:داد|رفت)|(?:إلى|الى) رحمة الله|(?:الی|إلی) رحمة|अंतिम यात्रा|(?:गुजर|गुज़र) ग|नहीं रहे|नहीं रहीं"),
    ("invitation", 36, r"\bcome (?:and |along|watch|over|celebrate|join|to (?:our|my))|\bjoin us\b|you(?: a|['’])re invited|bring a dish|potluck|house ?warming|\bat (?:my|our) place\b|(?:everyone|everybody|all) (?:is |are )?welcome|\binviting\b|movie night|game night"),
    ("compare", 35, r"help me (?:choose|decide)|decid\w+ between|should i (?:get|take|rent|lease)|is it (?:cheaper|better)|what(?:['’]s| is) better|which is (?:better|cheaper)|(?:rent|lease|mac|iphone|gas|buy)\w* or (?:rent|lease|buy|windows|android|a samsung|samsung|electric)|"
                    r"qué (?:es mejor|me conviene)|diferencia entre|différence entre|qu.est-ce qui est mieux|was ist besser|unterschied zwischen|apa bedanya|perbedaan antara|beza antara|mana lebih baik|(?:hangisi daha|satın almak m[ıi]|\w m[ıiuü] .+ m[ıiuü]\b)|"
                    r"أيهما أفضل|(?:ایهما|أیهما)|الفرق بين|الفرق بین|فرق .+ با |کدام بهتر|(?:में से|या) .*(?:बेहतर|सैमसंग|लूँ)|लूँ या|qual è meglio|qual (?:é )?(?:o )?melhor|diferença entre"),
    ("plan", 41, r"lista de tareas|listes? d(?:e|es) tâches|liste de choses à faire|choses à faire|aufgabenliste|who does what|quién hace qué|yapılacaklar|daftar tugas (?!sekolah)|senarai tugas|قائمة (?:ال)?مهام|قائمة مهام|لیست کار|काम(?:ों)? की सूची|lista de tarefas|elenco delle cose|"
                r"(?:notes|actions) from (?:today|yesterday|the|our)\S* (?:call|meeting|talk)|packing list|what to pack"),
    ("quiz", 34, rf"(?:{_COUNT}|diez|dix|zehn|sepuluh|on|dez|dieci) (?:questions|preguntas|fragen|perguntas|domande|soal(?:an)?|pertanyaan|soru)\b(?! (?:to ask|for))|सवाल"),
    ("quiz", 34, r"questions? (?:sur|about the|about (?:capitals|animals))|preguntas (?:sobre|de)|fragen (?:über|zu)|perguntas sobre|domande su|soal(?:an)? tentang|pertanyaan tentang|أسئلة عن|سوال(?:ات)? درباره|के (?:बारे में )?सवाल|to test (?:my|our)|soru(?:luk|lar)"),
    ("trip", 14, rf"(?<!\w){_COUNT} (?:days?|weeks?|nights?|weekend|jours|semaines?|días?|semanas?|tage|wochen?|wochenende|dias|giorni|settimana|hari|malam|minggu|gün|gece)(?: \d+ malam)? (?:in|at|à|en|em|a|di|ke|ne|around)\b|\w['’]d[ae] (?:\d+|bir|iki|üç|dört|beş) gün|"
                r"(?:يوم|يومين|أيام|ایام|أسبوع) في|(?:روز|هفته) در|में (?:\S+ )?(?:दिन|हफ्ते)|दिन (?:की|का) (?:छुट्टी|सफर)|tag für tag|jour par jour|day by day|día a día|jalan-jalan ke"),
    ("notice", 50, r"\b(?:tell|inform|notify|let) (?:\S+ ){1,3}(?:the )?(?:water|power|electricity|gas|heating|lift|road|street) (?:will|is|are)|(?:water|power|electricity|gas|heating|internet) (?:will be|is) (?:off|cut|switched off|turned off|shut off)|"
                   r"pas d.eau|coupure d|no hay agua|sin agua|kein wasser|wasser wird abgestellt|tiada air|air mati|listrik padam|su(?:lar)? kesi|elektrik(?:ler)? kesi|پانی بند|पानी नहीं|normal hours|new (?:opening )?hours|change of (?:address|hours)|we (?:have|are) mov(?:ed|ing) to"),
    ("notice", 34, r"\b(?:lost|left) (?:my|our|his|her) (?:\w+['’]s )?(?:\w+ ){0,3}\w+ (?:at|on|in|near|somewhere)\b"),
    # What people say when they do not name the page: "I need to tell", "next to each other", "in one place", "show my boss how much".
    ("memorial", 50, r"\b(?:est|sont|nous a) (?:décédée?s?|quittée?s?)\b|\bdécès de\b|dog died|cat died|kabar duka|rumah duka|dimakamkan|disemadikan|misa (?:por|de cuerpo)|messe pour|عقد العزاء|مراسم (?:ختم|خاکسپاری)|başsağlığı|passed away"),
    ("notice", 50, r"(?:shut|clos)(?:s|ing|es)? (?:down )?for good|broken into|break[- ]?ins?\b|(?:gas|doğalgaz|su|elektrik)\w* kesilecek|en panne|out of order|خراب(?:ه| است)|\brosak\b|\bbozuk\b|(?:wedding|party|event|trip|class) (?:is )?(?:cancell?ed|postponed)|annulée?s?\b|cancelad[oa]|dibatalkan|dibatalkan|iptal"),
    ("notice", 32, r"\b(?:need|have|want|got|like|time|how) to (?:tell|let|inform|warn)\b|\b(?:tell|let) (?:\S+ ){1,4}know\b|to know (?:that|about)|please (?:lock|be careful|avoid)|avisar (?:a|que)|hay que avisar|prévenir (?:les|nos|tous)|il faut (?:dire|prévenir)|"
                   r"(?:bagi ?tau|beritahu|maklumkan)|(?:kasih|ngasih|memberi) ?tahu|خبر (?:بدم|بدیم|بدهم|بدهیم|بدین)|(?:نقول|نخبر|نبلغ|أبلغ|ابلغ) |haber ver(?:mek|elim|ecek|mem)|duyur(?:mak|alım)"),
    ("compare", 34, r"(?:next to|beside) each other|side by side|can.t decide|torn between|hesitat\w+ between|(?:three|two|3|2|four|4) (?:quotes|offers|options|vendors)|on hésite|le pour et le contre|bingung antara|(?:di)?jejerin|yan ?yana|no sé si .+ o |کنار هم|جنب بعض|محتار بين"),
    ("links", 34, r"(?:everything|all\b.{0,60}) in one place|en un solo (?:lugar|sitio)|kumpulan link|kumpulin link|tout au même endroit"),
    ("numbers", 31, r"\b(?:show|see|tell)\b.{0,30}\bhow (?:much|many)\b|چق?در? (?:ثبت|فروش|پول|درآمد)|berapa (?:derma|jualan|ramai|banyak)|(?:sold|closed|solved|raised|made) [$€£]?\d.*\d|\d+ (?:tickets|orders|visitors|sales|signups|members)\b.*\d"),
    ("report", 34, r"whether (?:the|our|it|this|we)\b.{0,60}(?:worth|helped|works?|worked|should)|has to have a conclusion|i have to say why|back it up|vale la pena|enquête .+ réponses|\d+ réponses sur"),
    ("trip", 34, r"\bday (?:1|2|one|two)\b.*\bday (?:2|3|two|three)\b|روز به روز|يوم .+ ويوم .+ ويوم|(?:میریم|می.?رویم|رايحين|راح نسافر|gidiyoruz|nous partons|nos vamos a|we.re (?:off|going) to|are going to [a-z]+ \d)"),
    ("invoice", 34, r"(?:so|and) (?:she|he|they|we) can pay me|needs? paying by|\bpara pagarme\b|fiyat ver(?:mem|eceğim|elim)|kdv (?:hariç|dahil)|\b\d+ hours at [$€£]?\d|to be paid by|me pide que le (?:mande|haga)|\biva aparte\b|recibo|mano de obra|pour que je sois payée?|presupuesto para (?:la|el|los|las|mi) "),
    ("recipe", 34, r"(?:مامانم|مادرم|مادربزرگم|مامان.?بزرگم)$|(?:قرمه|قیمه|فسنجان|آش|کوکو|حلیم)\S* .{0,20}(?:مامان|مادر)|(?:annemin|anneannemin|babaannemin) .{0,30}(?:çorba|kek|börek|köfte|dolma|sarma|pilav)\w*|grand?m\w+s? (?:scones|\w*cakes?|pie|soup|stew)|how to make (?:a |the )?(?:simple |easy )?(?:\w+ )?(?:curry|soup|bread|cake|stew|pizza|tea)"),
    ("quiz", 33, r"(?:soalan|soal) .{0,40}(?:jawab|markah|nilai)|something fun to test|untuk (?:diuji|test)"),
    ("project", 33, r"\bfolio\b|(?:cikgu|guru|teacher|miss|mr|mrs) \w* ?(?:suruh|said|wants|asked)|(?:عنده|عندها|عندي) واجب|ödevi?\b|exposé"),
    ("person", 34, r"for an? \w+ job|ngelamar|melamar kerja|(?:whole life|his life|her life|life story)|(?:su|mi) historia desde|présenter (?:notre|mon|ma|le|la) (?:nouve\w+ )?\w+|introduce (?:our|my) new"),
    ("invitation", 34, r"عقد قران|كتب كتاب|(?:kumpul|reuni) .{0,20}angkatan|küçük bi\w* kutlama|let me know if (?:you|they)(?: can|.re)? com|\bmom.?s? turning|eid prayer|solat (?:hari )?raya"),
    ("menu", 24, r"^\W*(?:(?:my|our) )?(?:\w+ )?(?:prices|price list)\W*$|^\W*harga (?:kuih|kek|kue|makanan|lauk)|قائمة (?:أسعار|اسعار)|لیست قیمت|قیمت .{0,40} بفرستم"),
    ("quiz", 26, r"^\W*questions about|times tables?\b.*(?:right|wrong)|pilihan ganda|tebak-tebakan|multiple choice"),
    ("invitation", 33, r"dar(?:les)? las gracias a|remercier (?:tous|toutes|nos)|thank everyone|berterima kasih kepada"),
    ("product", 31, r"\bsatıyorum\b|(?:free|giving away) (?:sofa|bed|table|fridge|wardrobe|bike)|collection only|pick ?up from|\bono\b|(?:invented|inventé) (?:a|un)|(?:satu|on|one) (?:link|page).{0,30}(?:order|pesan)|(?:ابيعها|أبيعها|ابي ابيع)|(?:gebraucht|second ?hand|used) \w+ (?:for sale|zu)|selling my|jual (?:cepat|murah)|(?:petite )?appli (?:pour|qui)|i(?:.ve)? (?:made|make|built) an? (?:\w+ )?(?:app|game|tool|gadget)"),
    ("notice", 35, r"\b(?:warn|warning) (?:people|our|the|my|every\w*|customers|parents|neighbou?rs)\b"),
    ("notice", 9, r"\b(?:tell|inform|notify|remind|let) (?:our |the |all |my |your )?(?:\w+ )?(?:residents|neighbou?rs|parents|team|staff|employees|people|everyone|everybody|customers|tenants|guests|members|students|class|colleagues|clients|patients)\b"),
    ("numbers", 33, r"how much money (?:we|i|they) (?:spen[dt]|earn\w*|made)"),
    ("numbers", 15, r"\b(?:our|the|my|total|monthly|running) costs\b|how much (?:money )?(?:we|i|they) (?:spen[dt]|earn\w*|made|sold|used)|\bspent on\b|\b(?:per|by|each|every) (?:month|week|quarter)\b|month by month|visitors (?:to|per|in)|gasté|depenses|dépensé|ausgegeben"),
    ("business", 44, r"\d+ ?(?:dollars?|euros?|pounds?|rm|ringgit|usd|eur|[$€£])? ?(?:an|per|/|a) ?(?:hour|hr|lesson|session)\b|(?:pro|die) stunde|de l.heure|por hora|la hora|sejam\b|per jam|ساعتی|saat(?:i|lik) "),
    ("links", 34, r"all my (?:socials|links|profiles)|my socials|(?:instagram|tiktok) bio|mes réseaux|mis redes"),
    ("recipe", 33, r"\b(?:my|our) (?:\w+['’]s|mum|mom|gran\w*) (?:\w+ )?(?:lasagn\w+|soup|cake|pie|stew|curry|bread|cookies|biscuits|sauce|jam|chutney|dumplings|meatballs)\b"),
    ("product", 30, r"\b(?:new|my|our|first|next) (?:\w+ )?(?:board game|mobile game|video game|card game|ebook|e-book|audiobook|album|novel|podcast|water bottle|gadget|browser extension|online course)\b"),
    ("explainer", 34, r"cara (?:nak |untuk )?(?:membuat|buat|hilang|membersih|mencuci|cuci)|how to (?:register|apply|remove|clean|fix|get rid)|para maternelle|apprendre (?:les|à)|learn(?:ing)? (?:the )?(?:numbers|letters|alphabet|colou?rs)"),
    ("project", 33, r"\b(?:my|our) (?:\w+ )?(?:thesis|dissertation)\b"),
    ("person", 44, r"\b(?:a|my) cv\b(?! tips)|curr[ií]cul(?:um|o)|lebenslauf|özgeçmiş|رزومه|سيرة ذاتية|biodata\b|बायोडाटा"),
))
_LAYOFF = ("letting staff go|letting people go|let some staff go|let people go|let staff go|people go |job cuts|cutting jobs|downsiz*|redundan*|laying off|despedir|licencier|licenciements|leute entlassen|aus dem team entlassen|mitarbeiter entlassen|"
           "berhentikan|memberhentikan|pengurangan karyawan|pemberhentian|تعدیل کن|تعدیل نیرو|اخراج کارکن|الاستغناء عن|للاستغناء عن|işten çıkar|नौकरी से निकाल|छंटनी|demitir|licenziare")
_PETS = ("dog|dogs|puppy|cat|kitten|rabbit|parrot|tortoise|hamster|hund|katze|kater|chien|chienne|chat|chatte|perro|perra|gato|gata|cachorro|cachorrinho|cane|gatto|kedi*|köpe*|anjing|kucing|سگ|گربه|طوطی|كلب|قطة|قطت|قطي|कुत्त|बिल्ली|собак|кошк|кот |pies|kot")
_AWAY = ("missing|got out|ran off|run off|ran away|run away|didn't come home|didn’t come home|did not come home|hasn't come home|not come home|lost|disappeared|escaped|help us find|disparu|échappé|enfui|perdu|perdue|escapó|no aparece|perdid|perdí|desapareci|"
         "weggelaufen|entlaufen|verschwunden|vermiss|ist weg |montag weg |gestern weg |kaçtı|kayboldu|kayıp|bulana|kabur|hilang|tak balik|tidak pulang|belum pulang|ضاع|ضايع|ضائع|فقدنا|مفقود|گم |گم‌|گم شد|فرار کرد|नहीं मिल|खो ग|गुम |потерял|пропал|sumiu|fugiu|scappat|smarrit|zaginął|zaginęła")
# Closing words, the plural days and "page for my shop" that turn them into opening hours.
_CLOSED = ("closed on|closed for|closed until|closed from|closed tomorrow|closed today|we are closed|shut on|shut until|shut tomorrow|won't be open|won’t be open|will not open|won't open|not open on|cerrado|cerrada|cerramos|no abre|no abrimos|fermé|fermée|fermeture|n'ouvre pas|n’ouvre pas|"
           "geschlossen|macht zu |montag zu |morgen zu |bleibt zu|tutup|ditutup|libur dulu|libur dari|libur sampai|cuti sampai|cuti dari|kapalı |تعطیل |تعطیله|باز نیست|بسته است|مسكر|مسکر|مغلق|बंद|नहीं खुलेगी|नहीं खुलेगा|encerrado|fechado|fechada|chiuso|chiusa|gesloten|zamknięt|закрыт|休業|閉店|关门|停业|휴무")
_PAGE_FOR = re.compile(r"\b(?:page|website|web ?site|site|página|seite|webseite|laman|halaman|sayfa\w*|pagina)\b|صفحه|صفحة|سایت|موقع|पेज|वेबसाइट|page pour")
_REGULAR = re.compile(r"\b(?:mon|tues|wednes|thurs|fri|satur|sun)days\b|\bopen \d|\bhours\b|\b(?:los|les|le) (?:lun|mar|mié|jue|vie|sáb|dom|mer|jeu|ven|sam|dim)\w+\b(?=.*(?:adresse|téléphone|dirección|teléfono))|\w+tags\b|günleri|جمعه.?ها|buka (?:jam|pukul|\d)")
_HOURS = "horario|jadual|jadwal|horaires|zeitplan|hours|ساعت کار|saat"
_SELLS = "فروش |tr:satış*|jualan|jual |बिक्री|sales of|vente de|venta de|verkauf von"
_FIGURES = ("week*|month*|year*|quarter*|last|today|sales report|figures|dashboard|january|february|march|april|june|july|august|september|october|november|december|هفته|ماه|سال|روز|فصل|گزارش|آمار|نمودار|چقدر|مقایسه|minggu*|bulan*|tahun*|hari ini|laporan|hafta*|ay |ayın|ayı|aylık|yıl*|rapor*|हफ्त|महीन|साल|रिपोर्ट|semana|mes |año|años|semaine|mois |année|woche*|monat*|jahr*")
# Four figures in a row, or three days or months with a figure each, are figures to show.
_SERIES = re.compile(r"\d[\d.,٫٬]*(?:\s?[%€$£])?(?:\s*[,،;/]\s*\d[\d.,٫٬]*(?:\s?[%€$£])?){3}(?!\d)|(?:\b[^\W\d_]{3,12}\.?:?\s\d[\d.,٫٬]*(?!\s*(?:am|pm|h\b|[:.]\d))\s*[,،;]\s*){3}")
# Three things with a price each, and nothing else to go by, are a price list.
_PRICE = re.compile(r"(?:RM|Rp|USD|EUR|[$€£₹₺¥₩])\s?\d|\d\s?(?:€|£|₺|₹|p\b|TL\b|euros?\b|dollars?\b|ringgit\b|rb\b|تومان|تومن|دينار|ریال|ريال|درهم|جنيه)", re.IGNORECASE)
_PRICED = re.compile(r"(?:[^\W\d][^\d,،;\n]{1,40}(?:(?:RM|Rp|USD|EUR|[$€£₹₺¥₩])\s?\d[\d.,]*|\d[\d.,]*\s?(?:€|£|₺|₹|TL\b|euros?\b|dollars?\b|ringgit\b|(?:هزار\s)?تومان|دينار|ریال|ريال|درهم))\W+){3}", re.IGNORECASE)
# Notes for whoever looks after a child, an animal or a home.
_SITTER = re.compile(r"\b(?:babysitter|baby sitter|(?:cat|dog|pet|house|plant)[ -]?sitter|nanny|au pair|childminder|carer)\b|\b(?:guide|information|info|instructions|rules|notes) for (?:our|my|the) (?:\w+ )?guests\b")
_SITTING_JOB = re.compile(r"\b(?:services?|business|website for|cv|resume|jobs?|wanted|hire|hiring|invoice|i am|i'm|looking for|lessons|course|rates)\b")
_HOST = re.compile(r"\b(?:invit\w*|guests?|our)\b")
# "a page about volcanoes" explains; "a page about my dog" does not.
_ABOUT = re.compile(r"\b(?:about|درباره|دربارهٔ|در مورد|tentang|sobre|über|hakkında|عن|про)\b")
_OWN = re.compile(r"\b(?:my|our|من|ما|خودم|saya|kami|mi|mis|nuestr[oa]s?|mon|ma|mes|notre|nos|meine?[nrs]?|unsere?[nrs]?|meu|minha|nossa|nosso|benim|bizim)\b|\bмо[йяёи]|\bнаш")
_DEATH = "death|died|مرگ|فوت |وفاة|muerte|mort |tod |todes*|morte|ölüm|kematian|смерт|死亡|죽음|मृत्यु"


def match_brief(brief, asked=None):
    """Choose the page kind, colour set, picture and variant for a brief. ``asked`` is a kind the author chose."""
    brief = brief[:1500]       # what a page is about stands at the start, and a pasted book must not take minutes
    text = " " + re.sub(r"\s+", " ", brief.casefold().replace("ي", "ی").replace("ك", "ک")) + " "
    raw = " " + re.sub(r"\s+", " ", brief.casefold()) + " "
    language = guess_language(brief)
    for phrase, means in _MEANS:
        text, raw = phrase.sub(means, text), phrase.sub(means, raw)
    text, raw = (re.sub("生日(?=常|记(?!录)|程|报|志|语)", "生 日", words) for words in (text, raw))     # 学生日记 is a diary, not a 生日

    # Arabic writes the article, "and" and "for" together with the word: الفاتورة is فاتورة, the invoice.
    bare = re.sub(r"(?<!\w)[وفبك]?ال(?=[\u0621-\u064a]{3})|(?<!\w)[وف]?لل(?=[\u0621-\u064a]{3})", "", raw) if language == "ar" else raw

    def hits_of(words):
        return max(_hits(words, form, language) for form in {text, raw, bare})

    scores, clear = {}, set()
    for kind, (weight, words) in _KIND_WORDS.items():
        hits = hits_of(words)
        if hits:
            scores[kind] = weight * 10 + hits
            if hits > hits_of("|".join(word for word in words.split("|") if word in _VAGUE) or "\0"):
                clear.add(kind)
    for kind, words in _WEAK_WORDS.items():
        hits = hits_of(words)
        if hits and kind not in scores:
            scores[kind] = 15 + hits
            clear.add(kind)
    if hits_of(_CLOSE) and hits_of(_GONE) and scores.get("memorial", 0) < 29:       # wins over a shop or a lesson, but not over "a recipe of my grandmother, who died"
        scores["memorial"] = 29
        clear.add("memorial")
    head = _HEAD.match(_PLEASE.sub(" ", raw))
    if head:
        named = head.lastgroup
        scores[named] = 45 if named in ("plan", "invitation", "person", "explainer", "trip") else 60       # a funeral checklist is still about the funeral, a report on funeral costs is a report
        clear.add(named)
    elif _WARNS.match(raw):
        scores["notice"] = max(scores.get("notice", 0), 45)
        clear.add("notice")
    if hits_of(_MINUTES) or re.match(r"\W*minutes\b", raw):
        scores["plan"] = 40
        clear.add("plan")
    if _CHOICE.match(raw):
        scores["compare"] = max(scores.get("compare", 0), 25)
        clear.add("compare")
    if _EXPLAIN.match(raw):
        scores["explainer"] = 40
        clear.add("explainer")
    if _SERIES.search(brief) and not scores.keys() & {"invoice", "menu", "recipe", "report", "compare", "quiz", "trip", "invitation"}:
        scores["numbers"] = 42
        clear.add("numbers")
    for named, score, pattern in _RULES:
        if score > scores.get(named, 0) and (pattern.search(raw) or pattern.search(text) or pattern.search(bare)):
            scores[named] = score
            if score > 12:
                clear.add(named)
    sad_news = hits_of(_LAYOFF) > 0
    if sad_news:
        scores["notice"] = 50
        clear.add("notice")
    if hits_of(_PETS) and hits_of(_AWAY) and "memorial" not in scores:
        scores["notice"], gone_pet = 50, True
        clear.add("notice")
    else:
        gone_pet = False
    if hits_of(_CLOSED):       # "closed on Sundays" on the page of a shop is its hours, "closed on Sunday" is news
        if "business" in scores and (_PAGE_FOR.search(raw) or _REGULAR.search(raw)):
            scores["notice"] = 5
        else:
            scores["notice"] = max(scores.get("notice", 0), 42)
            clear.add("notice")
    if "plan" in scores and "business" in scores and hits_of(_HOURS) and scores["plan"] < 30:       # the hours of a shop are no plan
        scores["plan"] = 5
    if scores.get("numbers", 0) < 40 and hits_of(_SELLS) and not hits_of(_FIGURES) and not re.search(r"\d\D+\d", raw):       # "selling honey" has no figures to show
        scores["numbers"] = 4
        scores["business"] = max(scores.get("business", 0), 12)
        clear.add("business")
    if len(_PRICE.findall(brief)) > 3 and _PRICED.search(brief) and not scores.keys() & {"invoice", "compare", "trip", "numbers"}:
        scores["menu"] = 37
        clear.add("menu")
    elif not scores and _PRICED.search(brief):
        scores["menu"] = 9
    subjects = [(-_GENERAL.get(picture, 0), hits_of(words), -index, picture, color)
                for index, (picture, color, words) in enumerate(_SUBJECTS)]
    about = {row[-2] for row in subjects if row[1]}
    # "Shiraz in 3 days" is a trip; "patients' guide, Shiraz hospital" only says where the hospital stands.
    if not scores and about <= _ON_A_TRIP and hits_of(_ARCHES) and _SEEING.search(raw) and not _ERRAND.search(raw):
        scores["trip"] = 12
    if not scores and re.search(r"\blanding page\b", raw):
        scores["product"] = 12
        clear.add("product")
    if _SITTER.search(raw) and not _SITTING_JOB.search(raw):
        scores["notice"] = 55
        clear.add("notice")
    if "invitation" in scores and _TRADE.search(raw) and not _HOST.search(raw):
        scores["invitation"], scores["business"] = 5, max(scores.get("business", 0), 10)
        clear.add("business")
    if scores.get("invitation") and "memorial" not in scores and hits_of(_DEATH) and not hits_of(_WEAK_WORDS["invitation"]):
        scores["memorial"] = 50
    ranked = sorted(scores, key=lambda kind: (-scores[kind], KIND_ORDER.index(kind)))
    picture, color = max((subject for subject in subjects if subject[1]), default=("", ""))[-2:]
    if picture in ("laptop", "city", "people") and "bridge" in about:       # the website of a mosque, or the mosque of our town
        picture, color = "bridge", "teal"
    if picture in ("candle", "cake") and "birthday" in about or picture == "candle" and "cake" in about:
        picture, color = "birthday", "berry"
    explains = picture in ("", "chart", "laptop", "volcano", "planets", "water") or (_ABOUT.search(raw) and not _OWN.search(raw)) or hits_of(_LESSON) > 0 or picture == "bridge" and bool(_ASKS.match(raw))
    sad = hits_of(_GRAVE) > 0 or sad_news
    kind = asked or (ranked[0] if ranked else "notice" if sad and _OWN.search(raw) else "explainer" if explains or sad else "business")
    if kind == "business" and not asked and "business" not in clear and (sad or hits_of(_LESSON)):
        kind = "notice" if sad else "explainer"
    if kind == "product" and hits_of(_APP):       # an app for the kitchen is something on a phone, not a bowl of soup
        picture, color = "phone", ""
    if kind == "trip" and picture in ("people", "school", "shop", "chart", "paint", "books"):       # "with the family" is not what the trip is about
        picture = color = ""
    if kind in ("trip", "explainer") and picture in ("", "plane", "city") and ("bridge" in about or hits_of(_ARCHES)):
        picture, color = "bridge", "teal"
    if kind == "links" and "school" in about:       # the lunch menu of a school is one link of many
        picture, color = "school", ""
    if kind == "product" and picture == "shop":       # one thing for sale is not a shop
        picture = color = ""
    variant = "lost" if kind == "notice" and gone_pet else _variant(kind, hits_of)
    if variant == "lost" and picture in ("dog", "cat"):       # a drawing of another cat would mislead whoever looks for this one
        picture = "paws"
    grave = kind == "memorial" or sad
    if grave and picture not in CALM_PICTURES:
        picture = color = ""
    return Match(kind, bool(asked) or kind in clear, picture, color, variant, grave)


def _variant(kind, hits_of):
    """Return the name of the example that fits the brief better than the plain one of its kind, or ""."""
    for name, words in _VARIANTS.get(kind, ()):
        if hits_of(words) and not (name == "event" and hits_of(_PRIVATE)):
            return name
    return ""


_ASK = re.compile(
    r"^\s*(?:please\s+)?(?:can you\s+)?(?:(?:i\s+(?:need|want)|make|create|build|design|write|generate|give me|show me)\s+)?(?:me\s+|us\s+)?"
    r"(?:(?:a|an|the|my|one|some)\s+)?(?:(?:simple|nice|small|quick|beautiful|good|short|one.?page|single)\s+)*"
    r"(?:(?:html|web|landing|home|info)\s*)*(?:page|website|site|webpage|homepage)\s+(?:for|about|on|that shows|showing|to show|to explain|explaining|of|with)\s+",
    re.IGNORECASE)
# Persian puts the verb last: "یک صفحه برای نانوایی من درست کن" is "a page for my bakery make".
_DO_FA = r"(?:(?:درست|طراحی|آماده)\s+کن(?:ید)?|بساز(?:ید)?|می.?خواهم|می.?خوام)"
_PAGE_FA = r"(?:صفحه|صفحهٔ|صفحه.?ای|سایت|سایتی|وب.?سایت|وب.?سایتی)(?:\s+وب|\s+ساده|\s+html)*"
_ASK_FA = re.compile(rf"^\s*(?:لطفا[ًا]?\s+)?(?:یک\s+|یه\s+)?{_PAGE_FA}(?:\s+(?:برایم|برام))?(?:\s+{_DO_FA})?(?:\s+(?:برای|درباره|دربارهٔ|در مورد))\s+", re.IGNORECASE)
_FOR_FA = re.compile(rf"^(?:لطفا[ًا]?\s+)?(?:برای|درباره|دربارهٔ|در مورد)\s+(.+?)\s+(?:یک\s+|یه\s+)?{_PAGE_FA}\s+{_DO_FA}$", re.IGNORECASE)
_LAST_FA = re.compile(rf"(?:\s+برای(?:\s+من|م))?\s+{_DO_FA}$")


def brief_title(brief, limit=64):
    """Return the subject of a brief as a title, or "" when it is too long to be one."""
    text = re.sub(r"\s+", " ", brief).strip().strip("\"'“”.!؟?").strip()
    text = _ASK.sub("", text).strip()
    turned = _FOR_FA.match(text)
    asked = turned[1] if turned else _ASK_FA.sub("", text)
    if asked != text or re.match(r"(?:لطفا[ًا]?|یک|یه)\s", text):
        text = re.sub(r"^(?:لطفا[ًا]?\s+)?(?:یک|یه)\s+", "", _LAST_FA.sub("", asked)) if _LAST_FA.search(asked) or asked != text else text
    explained = re.match(r"explain(?:ing)?(?: to me)?\s+(.+?)(?:\s+(?:to|for)\s+(?:my |a |the )?(?:\S+\s+)?(?:\d+.year.olds?|kids|children|class|beginners?|students?|pupils)\b.*)?$", text, re.IGNORECASE)
    text = explained[1] if explained else text
    if not text or len(text) > limit:
        return ""
    return text[0].upper() + text[1:]


_FOUND_OR_LOST = re.compile(
    r"\b(?:found|lost|missing|gefunden|zugelaufen|gesucht|trouvée?|encontrad[oa]|hallad[oa]|encontrei|trovat[oa]|gevonden|aangelopen|znalezion\w*|dijumpai|jumpa|ditemukan|bulundu|hittad|försv\w+|borttapp\w+|saknas?|saknad|fundet|forsvund\w+|savnet|mistet|ztrat\w+|nalezen\w*"
    r"|pierdut\w*|găsit\w*|elveszett|eltűnt|talált|kadonnut|löydetty|lạc|bị mất|tìm thấy|nhặt được)\b|найден|нашл|зник|загуб|пропал|знайд|پیدا (?:شد|کرد)|یافت شد|عثر|وجدنا|נמצא|אבד|נעלם|נעדר|मिला|मिली|捡到|拾到|发现|保護|見つけ|발견|보호 중", re.IGNORECASE)
_FOR_ANIMALS = re.compile(r"\b(?:vets?|veterin\w*|clinic|klinik|clínica|clinique|clinica|tier(?:arzt|ärzt)\w*|animal hospital|dierenarts\w*|weteryn\w*|pet ?shop|groom\w*|kennels?|zoohandlung)\b|ветерин|ветклин|دامپزشک|بيطر|پت.?شاپ|动物医院|宠物店|動物病院|ペットショップ|동물병원", re.IGNORECASE)
_ANIMALS = re.compile(r"\b(?:dogs|cats|pets|animals|hunde|katzen|perros|gatos|chiens|chats|cani|gatti)\b", re.IGNORECASE)


def drawing_color(name):
    """The colour set that goes with a drawing. Balloons go with any colour."""
    return next((color for picture, color, _ in _SUBJECTS if picture == name and name != "party"), "")


def one_animal(title, words, lost):
    """Say whether a notice looks for one animal, or for its owner. A vet who misses two nurses, or writes "Lost dogs: chip your pet", does not."""
    if _FOR_ANIMALS.search(words):
        return bool(_FOUND_OR_LOST.search(title)) and not _ANIMALS.search(title)
    return lost or bool(_FOUND_OR_LOST.search(words))
