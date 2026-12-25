"""Tests for invoices from notes: the many ways to write a bill all have to come to the right sum."""

from html import unescape
from pathlib import Path
import re
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from template_starter import render_starter
import template_starter_facts as facts

# name, language, notes, the amounts that have to stand below the work, and how many mistakes the author is told about
BILLS = (
    # Money that is paid already, or still asked for
    ("deposit paid", "en", "## Work\n- Doors: 3 x $200\n- Fitting: $180\n- Deposit: $100 paid\n", ["$780", "$100", "$680"], 0),
    ("deposit already", "en", "## Work\n- Doors: 3 x $200\n- Fitting: $180\n- Deposit already paid: $100\n", ["$780", "$680"], 0),
    ("deposit neg + tax", "en", "tax: VAT 20%\n## Work\n- Doors: 3 x $200\n- Fitting: $180\n- Paid already: -$300\n", ["$780", "$156", "$936", "$636"], 0),
    ("deposit asked", "en", "## Work\n- Doors: 3 x $200\n- Fitting: $180\n- Deposit: $100\n", ["$780"], 0),
    ("balance", "en", "- Suit: $90\n- Shirts: 2 x $20\n- Deposit paid: $50\n- Balance due: $80\n", ["$130", "$50", "$80"], 0),
    ("full calc", "en", "- Suit: $90\n- Shirts: $40\n- Total: $130\n- Paid: $50\n- Amount due: $80\n", ["$130", "$50", "$80"], 0),
    ("full tax", "en", "- Painting: $800\n- Paint: $120\n- Subtotal: $920\n- VAT (20%): $184\n- **Total: $1,104**\n- Paid already: -$300\n- Still to pay: $804\n", ["$920", "$184", "$1,104", "$804"], 0),
    ("payment terms", "en", "## Work\n- Doors: 3 x $200\n- Fitting: $180\n## Payment\n- Deposit: $300 now\n- Rest: $480 when done\n", ["$780"], 0),
    ("halves", "en", "- Painting: $2,000\n- Deposit (50%): $1,000\n- Balance on completion: $1,000\n", ["$2,000"], 0),
    ("halves wrong", "en", "- Painting: $2,000\n- Deposit: $1,000\n- Balance on completion: $800\n", ["$2,000"], 1),
    ("anticipo", "es", "tax: IVA 16%\n## Trabajo\n- Pintura: $21,750\n- Taxi: $100\n## Condiciones\n- Anticipo: 50% ($12,615)\n- Resto al terminar: $12,615\n- Inicio: lunes\n", ["$21,850", "$3,496", "$25,346"], 0),
    ("anzahlung", "de", "- Tür: 300 €\n- Fenster: 500 €\n- Bereits angezahlt: 200 €\n", ["800 €", "200 €", "600 €"], 0),
    # What is taken off, added or left open
    ("disc %first", "en", "## Work\n- Doors: 3 x $200\n- Fitting: $180\n- 10% discount: $78\n", ["$702"], 0),
    ("disc %", "en", "## Work\n- Doors: 3 x $200\n- Fitting: $180\n- Discount: 10%\n", ["$702"], 0),
    ("disc -%", "en", "## Work\n- Doors: 3 x $200\n- Fitting: $180\n- Discount: -10%\n", ["$702"], 0),
    ("disc off", "en", "## Work\n- Doors: 3 x $200\n- Fitting: $180\n- 10% off: $78\n", ["$702"], 0),
    ("tax low", "en", "## Work\n- Doors: 3 x $200\n- Fitting: $180\ntax: VAT 20%\n", ["$780", "$156", "$936"], 0),
    ("tax incl", "en", "tax: VAT 20% included\n## Work\n- Doors: 3 x $200\n- Fitting: $180\n", ["$780"], 0),
    ("tax none", "en", "tax: none\n## Work\n- Doors: 3 x $200\n- Fitting: $180\n", ["$780"], 0),
    ("free", "en", "- Doors: $400\n- Handles: $60\n- Delivery: free\n", ["$460"], 0),
    ("open", "en", "- Doors: $400\n- Handles: $60\n- Shipping: [cost]\n", [], 0),
    ("optional", "en", "- Doors: $400\n- Fitting: $60\n- Soft closing (optional): $45\n", ["$460"], 0),
    ("options part", "en", "## Work\n- Doors: $400\n- Fitting: $60\n## Optional extras\n- Soft closing: $45\n- Lights: $80\n", ["$460"], 0),
    # A price for one and how many of them
    ("each name", "en", "- 4 chairs: $20 each\n- 2 tables: $50 each\n- Delivery: $15\n", ["$195"], 0),
    ("each pcs", "en", "- Doors: $200 each, 3 pcs\n- Handles: $10 each, 6 pcs\n", ["$660"], 0),
    ("price later", "en", "- Design (10 hours): $600\n- Website: 5 pages, $900\n- Hosting: 12 months x $20\n- Logo: 1 piece at $160\n", ["$1,900"], 0),
    ("at m2", "en", "- Ceiling: 12 m² at $25 per m²\n- Tent: 2 days at $75/day\n- Door: 2 hours, $90\n", ["$540"], 0),
    ("hour", "en", "- Cleaning (3 hours): $25 an hour\n- Travel: $10\n", ["$85"], 0),
    ("hour for", "en", "- Cleaning: $25/hour for 3 hours\n- Travel: $10\n", ["$85"], 0),
    ("monthly", "en", "- Website: $900\n- Hosting: $20 a month\n", ["$900"], 0),
    # Tables
    ("qty price table", "en", "| Item | Qty | Price |\n|---|---|---|\n| Doors | 3 | $200 |\n| Handles | 6 | $10 |\n", ["$660"], 0),
    ("price qty table", "en", "| Item | Price | Qty |\n|---|---|---|\n| Doors | $200 | 3 |\n| Handles | $10 | 6 |\n", ["$660"], 0),
    ("amount note", "en", "| Item | Amount | Note |\n|---|---|---|\n| Doors | $600 | 3 pieces |\n| Handles | $60 | 6 pieces |\n", ["$660"], 0),
    ("hours rate", "en", "| Work | Hours | Rate |\n|---|---|---|\n| Design | 10 | $60/h |\n| Coding | 25 | $80/h |\n", ["$2,600"], 0),
    ("table all", "en", "| Work | Hours | Rate | Amount |\n|---|---|---|---|\n| Design | 10 | $60 | $600 |\n| Coding | 25 | $80 | $2,000 |\n| Total | | | $2,600 |\n", ["$2,600"], 0),
    ("table wrong line", "en", "| Work | Hours | Rate | Amount |\n|---|---|---|---|\n| Design | 10 | $60 | $700 |\n| Coding | 25 | $80 | $2,000 |\n", ["$2,700"], 1),
    ("table x cell", "ms", "| Kerja | Amaun |\n|---|---|\n| Pintu | 2 x RM300 |\n| Kabel | RM100 |\n", ["RM700"], 0),
    ("table + lines", "en", "| Item | Qty | Price |\n|---|---|---|\n| Doors | 3 | $200 |\n| Handles | 6 | $10 |\n\nDiscount: $60\nVAT 20%: $120\nTotal: $720\nDeposit paid: $100\nBalance due: $620\n", ["$600", "$120", "$720", "$620"], 0),
    # Ways to write money
    ("rp dots", "id", "## Kamar\n- Cat dinding: Rp750.000\n- Listrik: Rp500.000\n- Lantai: Rp2.500.000\n## Dapur\n- Keran: Rp200.000\n- Lampu: Rp150.000\n", ["Rp4.100.000"], 0),
    ("ribu", "id", "- Ganti kapasitor: 2 x 85 ribu\n- Ongkos: Rp150.000\n", ["Rp320.000"], 0),
    ("juta", "id", "- Meja: Rp1,5 juta\n- Kursi: 4 x Rp250 ribu\n", ["Rp2.500.000"], 0),
    ("eur dots", "de", "- Haus: 1.250.000 €\n- Garage: 45.000 €\n", ["1.295.000 €"], 0),
    ("fr site", "fr", "- Website: 20 x 50 €\n- Logo: 100 €\n", ["1 100 €"], 0),
    ("ms phone", "ms", "- Phone: 2 x RM300\n- Kabel: RM100\n", ["RM700"], 0),
    ("es comma", "es", "tax: IVA 16%\n- 3 recámaras: 3 x $1,800\n- Sala comedor: $3,200\n- Fachada: $4,500\n- Impermeabilizar azotea: 60 m2 x $95\n- Material: $2,950\n", ["$21,750", "$3,480", "$25,230"], 0),
    ("fa million", "fa", "tax: ارزش افزوده ۱۰٪\n- کابینت زمینی: ۴ متر × ۱۲,۰۰۰,۰۰۰ تومان\n- کابینت دیواری: ۳ متر × ۹ میلیون تومان\n- صفحه: ۸,۵۰۰,۰۰۰ تومان\n- نصب: ۵ میلیون تومان\n", ["۸۸٬۵۰۰٬۰۰۰ تومان", "۸٬۸۵۰٬۰۰۰ تومان", "۹۷٬۳۵۰٬۰۰۰ تومان"], 0),
    ("fa hezar", "fa", "- صندلی: ۶ × ۱ میلیون و ۲۰۰ هزار تومان\n- میز: ۳ میلیون تومان\n", ["۱۰٬۲۰۰٬۰۰۰ تومان"], 0),
    ("fa all hezar", "fa", "- سمبوسه: ۳۲۰ هزار تومان\n- کیک: ۶۲۰ هزار تومان\n", ["۹۴۰ هزار تومان"], 0),
    ("kd", "en", "- Coffee: 3 x KD 1.250\n- Cake: KD 2.500\n", ["KD 6.250"], 0),
    ("plain numbers", "en", "- Doors: 600\n- Fitting: 180\n", ["780"], 0),
    ("tl bin", "tr", "- Boya: 5 bin TL\n- İşçilik: 7.500 TL\n", ["12.500 TL"], 0),
    ("hi", "hi", "- दरवाज़े: 3 x ₹4,500\n- मज़दूरी: ₹6,000\n", ["₹19,500"], 0),
    ("ar", "ar", "- أبواب: ٣ × ٥٠٠ ريال\n- تركيب: ٣٠٠ ريال\n- خصم: ١٠٪\n", ["١٬٦٢٠ ريال"], 0),
    # Several lists
    ("two heads", "en", "## Kitchen\n- Doors: 3 x $200\n- Fitting: $180\n## Bathroom\n- Shelf: $50\n- Colour: white\n", ["$830"], 0),
    ("wrong total", "en", "- Painting: $800\n- Paint: $120\n- Total: $1,000\n", ["$920"], 1),
    ("nested", "en", "- Kitchen:\n   - Doors: 3 x $200\n   - Fitting: $180\n- Bathroom:\n   - Shelf: $50\n", ["$830"], 0),
    ("total below", "en", "## Work\n- Paint: $300\n- Labour: $500\n\n**Total: $800**\n", ["$800"], 0),
)


# Bills that reviewers found wrong on 24 December 2026, with the sums worked out by hand.
FOUND = (
    ("at with thousands", "en", "- Workshop: 2 days at $1,250\n- Slides: 6 hours at $62.50\n- Handouts: 40 @ $1.75\n", ["$2,945.00"], 0),
    ("at pounds", "en", "- Fitting: 2 days at £1,050.00\n- Van: £40\n", ["£2,140.00"], 0),
    ("at with words", "en", "- Labor: 3 days at $1,420 per day\n- Permit: $95\n", ["$4,355"], 0),
    ("à", "de", "- Texte: 6 Seiten à 45,50 €\n- Beratung: 2 Tage à 1.250 €\n- Fotos: 3 Stunden je 62,50 €\n", ["2.960,50 €"], 0),
    ("à sign first", "de", "- Texte: 6 Seiten à €45,50\n- Fotos: 100 €\n", ["373,00 €"], 0),
    ("à fr", "fr", "- Supports : 6 heures à 62,50 €\n- Taxi : 25 €\n", ["400,00 €"], 0),
    ("à fr thousands", "fr", "- Formation : 2 jours à 1 250 €\n- Taxi : 25 €\n", ["2 525 €"], 0),
    ("a es", "es", "- Vino: 30 botellas a 12,50 €\n- Pan: 20 €\n", ["395,00 €"], 0),
    ("a it", "it", "- Materiale: 6 ore a 62,50 €\n- Viaggio: 25 €\n", ["400,00 €"], 0),
    ("por pt", "pt", "- Materiais: 6 horas por 62,50 €\n- Viagem: 25 €\n", ["400,00 €"], 0),
    ("due cents tax", "en", "tax: VAT 20%\n- Painting: 3 days x £211\n- Paint: £124\n- Deposit paid: £300\n", ["£908.40", "£608.40"], 0),
    ("due cents", "en", "- Painting: 3 days x £210\n- Paint: £124\n- Deposit paid: £150.50\n", ["£603.50"], 0),
    ("discount cents", "en", "- Lawn: 3 x $250\n- Soil: $89.50\n- Discount: 10%\n", ["$755.55"], 0),
    ("discount cents whole", "en", "- Lawn: 3 x $250\n- Soil: $89\n- Discount: 5%\n", ["$797.05"], 0),
    ("discount rupiah", "id", "- Lemari: Rp2.500.000\n- Kursi: 3 x Rp275.500\n- Diskon: 5%\n", ["Rp3.160.175"], 0),
    ("Rs.", "en", "tax: GST 18%\n- Wiring: Rs. 12,000\n- Lights: 10 x Rs. 450\n- Advance paid: Rs. 5,000\n", ["Rs. 16,500", "Rs. 2,970", "Rs. 19,470", "Rs. 14,470"], 0),
    ("Rp.", "id", "- Lemari: Rp. 2.500.000\n- Kursi: 4 x Rp. 275.000\n- Uang muka dibayar: Rp. 1.000.000\n", ["Rp. 3.600.000", "Rp. 2.600.000"], 0),
    ("arrhes", "fr", "- Table : 1 450 €\n- Chaises : 6 x 125 €\n- Arrhes versées : 600 €\n", ["2 200 €", "1 600 €"], 0),
    ("arrhes asked", "fr", "- Table : 1 450 €\n- Chaises : 6 x 125 €\n- Arrhes : 600 €\n", ["2 200 €"], 0),
    ("señal", "es", "- Mesa: 1.450 €\n- Sillas: 6 x 125 €\n- Señal: 300 €\n", ["2.200 €"], 0),
    ("depósito", "es", "- Mesa: 1.450 €\n- Sillas: 6 x 125 €\n- Depósito pagado: 300 €\n", ["2.200 €", "1.900 €"], 0),
    ("caparra", "it", "- Tavolo: 1.450 €\n- Sedie: 6 x 125 €\n- Caparra versata: 300 €\n", ["2.200 €", "1.900 €"], 0),
    ("depozito", "tr", "- Masa: 6.000 TL\n- Sandalye: 2.913 TL\n- Ödenen depozito: 2.000 TL\n", ["8.913 TL", "6.913 TL"], 0),
    ("ödenen", "tr", "- Masa: 6.000 TL\n- Sandalye: 2.913 TL\n- Ödenen: 5.000 TL\n", ["8.913 TL", "3.913 TL"], 0),
    ("net gross", "en", "- Logo: £1,250\n- Cards: £60\n- Net: £1,310\n- VAT 20%: £262\n- Gross: £1,572\n", ["£1,310", "£262", "£1,572"], 0),
    ("netto brutto", "de", "- Logo: 1.250 €\n- Karten: 60 €\n- Nettobetrag: 1.310 €\n- MwSt 19%: 248,90 €\n- Bruttobetrag: 1.558,90 €\n", ["1.558,90 €"], 0),
    ("base imponible", "es", "- Logo: 1.250 €\n- Tarjetas: 60 €\n- Base imponible: 1.310 €\n- IVA 21%: 275,10 €\n- Total: 1.585,10 €\n", ["1.585,10 €"], 0),
    ("imponibile", "it", "- Logo: 1.250 €\n- Biglietti: 60 €\n- Imponibile: 1.310 €\n- IVA 22%: 288,20 €\n- Totale: 1.598,20 €\n", ["1.598,20 €"], 0),
    ("nog te betalen", "nl", "- Logo: € 1.250\n- Kaartjes: € 60\n- Aanbetaling ontvangen: € 125\n- Nog te betalen: € 1.185\n", ["€ 1.185"], 0),
    ("net is a net", "en", "- Net: $45\n- Rackets: 4 x $20\n", ["$125"], 0),
    ("for 3 hours", "en", "- 4 windows: £210 each\n- Door: £385.50\n- Labour: £48.50 per hour, 32 hours\n- Skip hire: £240 for 2 weeks\n- Subtotal: £3,017.50\n- VAT 20%: £603.50\n- Total: £3,621\n", ["£3,621.00"], 0),
    ("for 4 hours", "en", "- DJ: $450 for 4 hours\n- Lights: $80\n- Travel: $35\n", ["$565"], 0),
    ("por 4 horas", "es", "- DJ: 600 € por 4 horas\n- Luces: 80 €\n", ["680 €"], 0),
    ("payment heading", "en", "## Work\n- Photos: 6 hours x $150\n- Album: $220\n\n## Payment\n- Deposit paid: $300\n- Bank: account 1234567\n- Pay by: 1 April\n", ["$1,120", "$820"], 0),
    ("discount in payment", "en", "## Work\n- Photos: 6 hours x $150\n- Album: $220\n\n## Payment\n- Discount: $50\n- Pay by: 1 April\n", ["$1,070"], 0),
    ("anticipo recibido", "es", "- Taller: 2 x 1.250 €\n- Impresión: 45 €\n- Anticipo recibido: 300 €\n", ["2.545 €", "2.245 €"], 0),
    ("acconto ricevuto", "it", "- Corso: 2 x 1.250 €\n- Stampa: 45 €\n- Acconto ricevuto: €300\n", ["2.245 €"], 0),
    ("acompte reçu", "fr", "- Cours : 2 x 1 250 €\n- Papier : 45 €\n- Acompte reçu : 300 €\n", ["2 245 €"], 0),
    ("alınan kapora", "tr", "- Kurs: 2 x 1.250 TL\n- Baskı: 45 TL\n- Alınan kapora: 300 TL\n", ["2.245 TL"], 0),
    ("hindi advance", "hi", "- काम: 2 x ₹12,500\n- सामान: ₹4,500\n- अग्रिम भुगतान प्राप्त: ₹15,000\n", ["₹14,500"], 0),
    ("hindi paid", "hi", "- काम: 2 x ₹12,500\n- सामान: ₹4,500\n- भुगतान किया गया: ₹20,000\n", ["₹9,500"], 0),
    ("extra hours", "en", "- Van and two men: 5 hours x $95\n- Extra hours: 2 x $60\n- Boxes: 30 x $1.80\n- Paid on 2 April: $200\n", ["$649.00", "$449.00"], 0),
    ("MwSt.", "de", "- Logo: 1.250 €\n- Karten: 60 €\n- MwSt. 19%: 248,90 €\n- Gesamt: 1.558,90 €\n", ["1.558,90 €"], 0),
    ("1. März", "de", "- Logo: 1.250 €\n- Karten: 60 €\n- Anzahlung vom 1. März bezahlt: 400 €\n", ["1.310 €", "910 €"], 0),
    ("1. März ()", "de", "- Logo: 1.250 €\n- Karten: 60 €\n- Anzahlung (erhalten am 1. März): 400 €\n", ["1.310 €", "910 €"], 0),
    ("on labor", "en", "- Timber: 24 boards at $18.40\n- Screws: 3 boxes at $12\n- Labor: 3 days at $420 per day\n- Permit: $95\n- Discount: 5% on labor\n", ["$1,769.60"], 0),
    ("tax no colon", "en", "- Weekly clean: 4 x $85\n- VAT 20%\n- Deposit paid: $100\n", ["$408", "$308"], 0),
    ("iva no colon", "es", "- Limpieza: 4 x 85 €\n- IVA 21%\n", ["411,40 €"], 0),
    ("10% off for friends", "en", "- Garden: 4 x $280\n- 10% off for friends\n", ["$1,008"], 0),
    ("2½ hours", "en", "- Labour: 2½ hours x $48\n- Parts: $17.40\n", ["$137.40"], 0),
    ("2 h 30", "en", "- Labour: 2 hours 30 minutes at $48 an hour\n- Parts: $17.40\n", ["$137.40"], 0),
    ("refund", "en", "- Weekly clean: 4 x $85\n- Window clean: $120.50\n- Late fee: $15\n- Refund for missed visit: $42.50\n- Credit from February: $30\n", ["$403.00"], 1),
    ("installation", "en", "- Air conditioner: $1,200\n- Installation: $400\n- Travel: $50\n- Deposit paid: $300\n", ["$1,650", "$1,350"], 0),
    ("instalación", "es", "- Aire: 1.200 €\n- Instalación: 400 €\n- Instalar puerta: 50 €\n", ["1.650 €"], 0),
    ("installation fr", "fr", "- Clim : 1 200 €\n- Installation électrique : 400 €\n", ["1 600 €"], 0),
    ("instalação", "pt", "- Ar: 1.200 €\n- Instalação: 400 €\n- Porta de entrada: 400 €\n", ["2.000 €"], 0),
    ("installments", "en", "- Sofa: $900\n- First instalment: $300\n- Second instalment: $600\n", ["$900"], 0),
    ("bayaran penghantaran", "ms", "- Kek: 3 x RM 60\n- Bayaran penghantaran: RM 15\n", ["RM 195"], 0),
    ("entradas", "es", "- Entradas: 25 x 8 €\n- Guía: 60 €\n", ["260 €"], 0),
    ("yoga", "en", "- Advanced yoga course: $300\n- Balance training: $80\n- Mat: $10\n", ["$390"], 0),
    ("tax return", "en", "- Tax return: $300\n- Bookkeeping: 4 hours x $40\n", ["$460"], 0),
    ("payment page", "en", "- Payment page: $400\n- Contact form: $100\n", ["$500"], 0),
    ("zaliczka", "pl", "tax: VAT 23%\n- Wymiana baterii: 2 x 180 zł\n- Montaż kabiny: 1 x 950 zł\n- Robocizna: 6 godz. x 120 zł\n- Dojazd: 60 zł\n- Zaliczka zapłacona: 500 zł\n", ["2 090,00 zł", "480,70 zł", "2 570,70 zł", "2 070,70 zł"], 0),
    ("bei'ane half space", 'fa', '- تعویض شیر: ۲ × ۸۰۰٬۰۰۰ تومان\n- لوله\u200cکشی: ۳٬۰۰۰٬۰۰۰ تومان\n- بیعانه پرداخت\u200cشده: ۱٬۰۰۰٬۰۰۰ تومان\n', ['۴٬۶۰۰٬۰۰۰ تومان', '۳٬۶۰۰٬۰۰۰ تومان'], 0),
    ("pish", "fa", "- تعویض شیر: ۲ × ۸۰۰٬۰۰۰ تومان\n- لوله\u200cکشی: ۳٬۰۰۰٬۰۰۰ تومان\n- پیش\u200cپرداخت دریافت شد: ۱٬۰۰۰٬۰۰۰ تومان\n", ["۳٬۶۰۰٬۰۰۰ تومان"], 0),
    ("invoice number", "en", "- To: Anna Roe, 4 High Street, Leeds\n- Invoice number: 2041\n- Customer: 5512\n- Bank account: 12345678\n- Sort code: 203040\n- Doors: 2 x $200\n- Fitting: 4 hours x $35\n", ["$540"], 0),
    ("phone in bill", "en", "- To: Anna Roe, 4 High Street, Leeds\n- Phone: 0113 496 0123\n- Doors: 2 x $200\n- Fitting: 4 hours x $35\n", ["$540"], 0),
    ("phone de", "de", "- Telefon: 0151 234 56789\n- Türen: 2 x 200 €\n- Montage: 4 Stunden x 35 €\n", ["540 €"], 0),
    ("urdu", "ur", "- دروازہ لگانا: 2 x 200 روپے\n- ترسیل: 100 روپے\n- پیشگی ادائیگی: 300 روپے\n", ["500 روپے"], 0),
    ("no currency", "en", "- Invoice number: 2041\n- Doors: 400\n- Fitting: 140\n", ["540"], 0),
    ("unnamed", "en", "- 3 doors x $200\n- Paint $85\n", ["$685"], 0),
    ("unclear", "en", "- Doors: 2 x $200\n- Paint: between $80 and $120\n", ["$400"], 1),
    ("euro first fr", "fr", "- Table : €1 450\n- Chaises : 6 x €125\n- Livraison : €80\n", ["2 280 €"], 0),
    ("extras in a quote", "en", "## Work\n- Doors: 2 x $200\n- Paint: $80\n## Extras\n- Lights: $50\n", ["$530"], 0),
    ("balance brought forward", "en", "- Cleaning: 4 x $80\n- Balance brought forward: $60\n", ["$380"], 0),
)
# How people name money that came in, money that is only asked for, and money that is taken off.
CAME_IN = (
    ("pl", "Wpłacona zaliczka"), ("pl", "Zadatek wpłacony"), ("fr", "Avance reçue"), ("nl", "Betaalde aanbetaling"), ("tr", "Alınan depozito"), ("ru", "Задаток получен"),
    ("ru", "Внесённый аванс"), ("ms", "Wang pendahuluan diterima"), ("vi", "Đã đặt cọc"), ("vi", "Đã thanh toán trước"), ("zh", "已付定金"), ("ja", "内金（入金済み）"), ("ko", "선금 입금 완료"),
    ("ko", "계약금 지불 완료"), ("hi", "एडवांस मिला"), ("ar", "تم دفع عربون"), ("he", "מקדמה ששולמה"), ("de", "Geleistete Anzahlung"), ("de", "Anzahlung erhalten am 3. März"),
    ("it", "Acconto versato"), ("tr", "Ödenen kapora"), ("fa", "پیش‌پرداخت پرداخت‌شده"), ("pt", "Sinal pago"), ("id", "DP dibayar"), ("en", "Already paid"), ("en", "Paid on 2 April"),
    ("en", "Payment received"), ("ur", "پیشگی ادا شدہ"),
)
ASKED = (
    ("pl", "Zaliczka"), ("fr", "Arrhes"), ("nl", "Voorschot"), ("tr", "Depozito"), ("ru", "Задаток"), ("ms", "Wang pendahuluan"), ("zh", "预付款"), ("ja", "手付金"), ("he", "מקדמה"),
    ("en", "Deposit to be paid on Friday"), ("en", "Deposit, not yet paid"),
)
TAKEN_OFF = (
    ("fr", "Réduction"), ("de", "Ermäßigung"), ("de", "Skonto"), ("pl", "Zniżka"), ("he", "הנחה"), ("vi", "Chiết khấu"), ("ja", "値引き"), ("it", "Sconto"), ("es", "Rebaja"), ("nl", "Korting"),
    ("tr", "İndirim"), ("ru", "Скидка"), ("fa", "تخفیف"), ("ar", "خصم"), ("hi", "छूट"), ("zh", "折扣"), ("ko", "할인"), ("ms", "Diskaun"), ("id", "Diskon"), ("pt", "Desconto"), ("ur", "رعایت"),
)
SIGNS = {"tr": "₺", "ru": "₽", "ms": "RM", "vi": "₫", "zh": "¥", "ja": "¥", "ko": "₩", "hi": "₹", "he": "₪", "id": "Rp", "ur": "₨"}


def made(notes, language="en"):
    """The page, and what the command would say about it."""
    top = [line for line in notes.split("\n") if line.startswith("tax:") and notes.startswith("tax:")]
    rest = "\n".join(line for line in notes.split("\n") if line not in top)
    content, maker = facts.content_of(facts.read_facts("\n".join([*top, "name: Ana", "# Bill for the work", rest])), "invoice", language)
    page = render_starter(content, Path("."))
    return page, [*maker.remarks, *(note for note in page.notes if note not in page.hints)], maker.tips


def below(page):
    """The amounts at the foot of the first table."""
    foot = re.search(r"<tfoot.*?</tfoot>", page.html, re.DOTALL)
    cells = re.findall(r"<td.*?</td>", foot[0], re.DOTALL) if foot else []
    return [text for text in (re.sub(r"[\u00a0\u202f]", " ", unescape(re.sub(r"<[^>]+>", "", cell))).lstrip("−") for cell in cells) if text]


class BillTests(unittest.TestCase):
    def test_every_bill_comes_to_the_right_sum(self):
        for name, language, notes, wanted, mistakes in BILLS:
            with self.subTest(name):
                page, wrong, _ = made(notes, language)
                amounts = below(page)
                self.assertEqual([amount for amount in wanted if amount not in amounts], [], amounts)
                self.assertEqual(bool(amounts), bool(wanted))
                self.assertEqual(len(wrong), mistakes, wrong)

    def test_the_bills_that_reviewers_found_wrong(self):
        for name, language, notes, wanted, mistakes in FOUND:
            with self.subTest(name):
                page, wrong, _ = made(notes, language)
                amounts = below(page)
                self.assertEqual([amount for amount in wanted if amount not in amounts], [], amounts)
                self.assertEqual(amounts[-1], wanted[-1])
                self.assertEqual(len(wrong), mistakes, wrong)

    def test_a_deposit_and_a_discount_are_known_in_every_language_with_labels(self):
        for line, last in ((CAME_IN, "400"), (ASKED, "500"), (TAKEN_OFF, "450")):
            for language, name in line:
                sign = SIGNS.get(language, "$")
                with self.subTest(language=language, name=name):
                    page, wrong, _ = made(f"- Doors: 2 x {sign}200\n- Transport: {sign}100\n- {name}: {'10%' if last == '450' else sign + '100'}\n", language)
                    self.assertEqual((below(page)[-1], wrong), (sign + last, []))

    def test_words_that_only_begin_like_a_payment_are_work(self):
        for name in ("Installation", "Install sink", "Advanced yoga course", "Balance training", "Balance bike", "Payment page", "Extra hours", "Paid parking", "Credit check", "Refund policy page"):
            with self.subTest(name):
                self.assertEqual(below(made(f"- Doors: 2 x $200\n- {name}: $100\n")[0]), ["$500"])

    def test_what_the_command_proposes_settles_the_question(self):
        """A small model does what a Fix says. If that brought up another one, it would go round in circles."""
        asked = 0
        for line in ("Deposit box: $120", "Less salt butter: $40", "Late fee: $25", "Gift voucher: $20", "Advance booking tool: $90", "Wedding balance: $75", "Saal bezahlt: $50", "Hosting: $20 a month", "Lights (optional): $80", "Deposit: $300",
                     "Not included: new door, about $180", "Early bird offer: $30", "Refund for missed visit: $42.50"):
            _, wrong, tips = made(f"- Doors: 3 x $200\n- Fitting: $180\n- {line}\n")
            for proposed in re.findall(r'(?:write|as) "([^"]+: [^"]*\d[^"]*)"', " ".join([*wrong, *tips])):
                with self.subTest(line=line, proposed=proposed):
                    asked += 1
                    self.assertEqual(made(f"- Doors: 3 x $200\n- Fitting: $180\n- {proposed}\n")[1], [])
        self.assertGreaterEqual(asked, 10)

    def test_no_price_is_left_out_in_silence(self):
        _, wrong, tips = made("- Doors: $400\n- Paint: $80 or $90\n- Purity: 99%\n- The lift costs about $30 to $40\n")
        self.assertIn("Paint: $80 or $90", str(wrong))
        self.assertIn("Purity: 99%", str(wrong))
        self.assertIn("The lift costs", str(tips))
        self.assertIn("no total", str(made("- To: Ana\n- Painting: to be agreed\n")[2]))
        self.assertIn("stands among the work", str(made("| Item | Amount |\n|---|---|\n| Chairs | $20 |\n| Deposit | $15 |\n")[1]))
        self.assertIn("no total", str(made("| Item | Quantity | Price |\n|---|---|---|\n| Chairs | 4 | $20 |\n| Tables | 2 | $ |\n| Lamps | 3 | $ |\n")[2]))

    def test_a_table_without_the_names_of_its_columns(self):
        page, wrong, _ = made("| Doors | 3 | $200 |\n| Handles | 6 | $10 |\n")
        self.assertEqual((below(page), wrong), (["$660"], []))

    def test_the_words_of_the_guide_are_written_in_the_language_of_the_bill(self):
        html = made("- To: Frau Lang, Ulm\n\n## Arbeiten\n- Wände: 3 x 200 €\n- Deposit paid: 300 €\n", "de")[0].html
        self.assertIn("Anzahlung erhalten", html)
        self.assertNotIn("Deposit paid", html)
        self.assertNotIn(">To<", html)

    def test_work_that_cannot_be_counted_is_named(self):
        self.assertIn("Hosting: $20 a month", str(made("- Website: $900\n- Hosting: $20 a month\n")[2]))
        self.assertIn("no price", str(made("- Doors: $400\n- Handles: $60\n- Shipping: [cost]\n")[2]))
        self.assertIn("optional", str(made("- Doors: $400\n- Handles: $60\n- Lights (optional): $80\n")[2]))

    def test_the_box_beside_the_title_shows_what_is_left_to_pay(self):
        html = made("- Suit: $90\n- Shirts: $40\n- Deposit paid: $50\n")[0].html
        self.assertRegex(html, r"<dt>Still to pay</dt><dd[^>]*>\$80<")

    def test_a_deposit_that_is_only_asked_for_stands_below_the_bill(self):
        html = made("- Painting: $2,000\n- Deposit (50%): $1,000\n- Balance on completion: $1,000\n")[0].html
        self.assertLess(html.index("</table>"), html.index("Balance on completion"))

    def test_a_headline_with_another_sum_is_a_mistake(self):
        for title, mistakes in (("Doors for $780", 0), ("Doors for $870", 1), ("Doors, in 3 days", 0), ("Doors from $180", 0)):
            _, maker = facts.content_of(facts.read_facts(f"# {title}\n- Doors: 3 x $200\n- Fitting: $180\n"), "invoice", "en")
            self.assertEqual(len(maker.remarks), mistakes, title)


class DiscountTests(unittest.TestCase):
    """What an independent review found on 24 December 2026: with a discount in the notes, 6 of 10 bills had a wrong total."""

    def test_every_discount_is_taken_off_or_asked_about(self):
        cases = re.split(r"(?m)^=== ", (Path(__file__).parent / "fixtures" / "starter-discounts.txt").read_text(encoding="utf-8"))[2:]
        self.assertGreater(len(cases), 80)
        for case in cases:
            head, notes = case.split("\n", 1)
            name, kind, sums, mistakes = (part.strip() for part in head.split("|"))
            with self.subTest(name):
                read = facts.read_facts(notes)
                content, maker = facts.content_of(read, kind, facts._language(read))
                page = render_starter(content, Path("."))
                self.assertEqual("; ".join(facts._worked_out(page.html)), sums)
                self.assertEqual(len([*maker.remarks, *(note for note in page.notes if note not in page.hints)]), int(mistakes))

    def test_the_line_that_the_page_adds_is_told(self):
        page, wrong, tips = made("- Table: £340\n- Chairs: 6 x £55, 10% off\n")
        self.assertIn("−£33", page.html)
        self.assertEqual(wrong, [])
        self.assertIn('takes 10% off "Chairs: £330", which leaves £297', str(tips))

    def test_a_discount_that_only_a_sentence_names_is_a_mistake(self):
        _, wrong, _ = made("You get 10% off the chairs.\n\n- Table: £340\n- Chairs: 6 x £55\n")
        self.assertIn('Write "- Discount: 10%"', str(wrong))

    def test_a_discount_on_a_condition_is_named_and_not_taken_off(self):
        page, wrong, tips = made("Pay within 7 days and take 5% off.\n\n- Table: £340\n- Chairs: 6 x £55\n")
        self.assertEqual((below(page), wrong), (["£670"], []))
        self.assertIn("only in a certain case", str(tips))

    def test_another_total_in_a_sentence_is_told(self):
        self.assertIn("a sentence names £700, and the lines add up to £670", str(made("The total is £700.\n\n- Table: £340\n- Chairs: 6 x £55\n")[2]))

    def test_a_bill_without_tax_says_nothing_about_it(self):
        for said in ("none", "no", "0", "0%", "keine"):
            with self.subTest(said):
                page, wrong, _ = made(f"tax: {said}\n- Table: £340\n- Chairs: 6 x £55\n")
                self.assertEqual((below(page)[-1], wrong), ("£670", []))
        self.assertIn("the school is exempt", made("tax: No sales tax, the school is exempt\n- Table: £340\n- Chairs: 6 x £55\n")[0].html)

    def test_the_word_discount_is_written_in_the_language_of_the_bill(self):
        html = made("- Mesa: 340 €\n- Sillas: 6 x 55 €\n- Sillas discount: 10%\n", "es")[0].html
        self.assertIn("Descuento", html)
        self.assertNotIn("discount", html.split("<main")[1])


class OtherMoneyTests(unittest.TestCase):
    """A finding of the review of pull request 6: €100 was taken off $500, and $400 was left."""

    def bill(self, lines, language="en"):
        made, maker = facts.content_of(facts.read_facts(f"# Quote 12\n- To: Ann Lee\n{lines}\n"), "invoice", language)
        text = re.sub(r"<[^>]+>", " ", render_starter(made, ".").html.split("</head>")[1])
        return " ".join(text.split()), maker

    def test_a_payment_in_another_currency_is_not_taken_off(self):
        for work, paid in (("$500", "€100"), ("500 €", "CHF 100"), ("₹5,000", "$20"), ("CA$500", "US$100"), ("500 zł", "100 €"), ("۵۰۰٬۰۰۰ تومان", "$10")):
            shown, maker = self.bill(f"- Work: {work}\n- Deposit paid: {paid}")
            self.assertIn(f"Deposit paid {paid}", shown)
            self.assertNotIn("Still to pay", shown, (work, paid))
            self.assertTrue(any("another currency" in fix for fix in maker.remarks), (work, paid))

    def test_the_same_money_in_another_form_is_taken_off(self):
        for work, paid, left in (("$500", "USD 100", "$400"), ("500 €", "100 EUR", "400 €"), ("300 zł", "100 PLN", "200 zł"), ("CHF 500", "CHF 100 on 3 May", "CHF 400")):
            shown, maker = self.bill(f"- Work: {work}\n- Deposit paid: {paid}")
            self.assertIn(f"Still to pay {left}", shown)
            self.assertEqual(maker.remarks, [])

    def test_the_worth_that_the_notes_give_is_taken_off(self):
        shown, maker = self.bill("- Work: $500\n- Deposit paid: €100 ($108)")
        self.assertIn("Deposit paid (€100) −$108 Still to pay $392", shown)
        self.assertEqual(maker.remarks, [])

    def test_the_worth_is_read_whole_and_only_where_it_is_said(self):
        """What a tester found in the first repair: "060 €" for "1 060 €", and a rate of $1.08 taken for the payment."""
        for work, paid, left in (("5 000 €", "1 000 CHF (1 060 €)", "3 940 €"), ("45 000 kr", "1 000 € (11 200 kr)", "33 800 kr"), ("500 zł", "100 € (430 zł)", "70 zł"), ("50,000円", "$100 (15,000円)", "35,000円"),
                                 ("$500", "€100 (about $108)", "$392"), ("$500", "€100 (3 May 2027, bank transfer, $108)", "$392")):
            shown, maker = self.bill(f"- Work: {work}\n- Deposit paid: {paid}")
            self.assertIn(f"Still to pay {left}", shown)
            self.assertEqual(maker.remarks, [], (work, paid))
        self.assertIn("(€100, 3 May 2027, bank transfer) −$108", shown)
        for remark in ("rate $1.08", "€1 = $1.08", "card fee $3", "20% of $500", "of the $500", "$392 left", "leaves $392 to pay", "agreed deposit was $150", "first of 3 payments, $150 each"):
            shown, maker = self.bill(f"- Garden work: $500\n- Deposit paid: €100 ({remark})")
            self.assertNotIn("Still to pay", shown, remark)
            self.assertIn("another currency", maker.remarks[0], remark)

    def test_one_currency_written_in_two_ways_is_one(self):
        for work, paid, left in (("Rs 12,000", "PKR 5,000", "Rs 7,000"), ("KD 500", "100 dinars", "KD 400"), ("500 MAD", "100 DH", "400 MAD"), ("CAD 9,000", "$1,500", "CAD 7,500"), ("S$500", "$100", "S$400"), ("5 000 kr", "1 000 SEK", "4 000 kr")):
            shown, maker = self.bill(f"- Work: {work}\n- Deposit paid: {paid}")
            self.assertIn(f"Still to pay {left}", shown)
            self.assertEqual(maker.remarks, [], (work, paid))

    def test_the_currency_may_stand_in_the_heading_of_the_column(self):
        for heading, paid in (("Amount ($)", "€100"), ("Amount (USD)", "€100"), ("Amount (in €)", "$100"), ("Amount ($ thousand)", "$100")):
            notes = f"\n| Item | {heading} |\n|---|---|\n| Doors | 300 |\n| Fitting | 200 |\n\n- Deposit paid: {{}}"
            shown, maker = self.bill(notes.format(paid))
            self.assertNotIn("Still to pay", shown, heading)
            self.assertTrue(any("another currency" in fix for fix in maker.remarks), heading)
        shown = self.bill("\n## Work\n| Item | Amount |\n|---|---|\n| Doors | $300 |\n\n## Material\n| Item | Price | Amount |\n|---|---|---|\n| Wood | $50 | $100 |\n| Deposit paid | $20 | €100 |")[0]
        self.assertNotIn("Still to pay", shown, "another column says something else than the worth")
        self.assertIn("Still to pay 400", self.bill("\n| Item | Amount ($) |\n|---|---|\n| Doors | 300 |\n| Fitting | 200 |\n\n- Deposit paid: $100")[0])
        page = render_starter({"language": "en", "page": "invoice", "title": "Quote", "sections": [{"type": "table", "columns": ["Item", "Amount ($)"], "rows": [["Doors", "300"], ["Fitting", "200"]], "sum": "Amount ($)", "paid": [["Deposit", "€100"]]}]}, ".")
        self.assertTrue(any("another currency" in note for note in page.notes))

    def test_a_balance_that_the_page_does_not_show_is_named(self):
        self.assertIn("Still to pay $392", self.bill("- Amount due: $392\n- Work: $500\n- Deposit paid: €100\n- Still to pay: $392")[0])
        for line in ("Still to pay: €360", "Still to pay: $700", "Balance due on completion: $392"):
            shown, maker = self.bill(f"- Work: $500\n- Deposit paid: €100\n- {line}")
            self.assertTrue(any(line in fix for fix in maker.remarks), line)

    def test_what_is_left_to_pay_may_be_said_in_the_notes(self):
        shown, maker = self.bill("- Work: $500\n- Deposit paid: €100\n- Still to pay: $392")
        self.assertIn("Total $500 Deposit paid €100 Still to pay $392", shown)
        self.assertEqual(maker.remarks, [])
        self.assertIn("as the notes say it", " ".join(maker.tips))

    def test_one_payment_in_other_money_leaves_the_rest_open_too(self):
        shown, maker = self.bill("- Work: $500\n\n## Payments received\n- Bank transfer: €100\n- Cash: $50")
        self.assertIn("Bank transfer €100 Cash $50", shown)
        self.assertNotIn("Still to pay", shown)

    def test_a_table_written_as_data_is_checked_as_well(self):
        table = {"type": "table", "columns": ["Item", "Amount"], "rows": [["Doors", "$300"], ["Fitting", "$200"]], "sum": "Amount"}
        for paid, noted in (("€100", True), ("100 pounds", True), ("$100", False)):
            page = render_starter({"language": "en", "page": "invoice", "title": "Quote", "sections": [{**table, "paid": [["Deposit", paid]]}]}, ".")
            self.assertEqual(any("another currency" in note for note in page.notes), noted, paid)
            self.assertEqual("$400" in page.html, not noted, paid)


if __name__ == "__main__":
    unittest.main()
