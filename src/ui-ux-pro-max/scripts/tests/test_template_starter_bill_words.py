"""Tests for the words on a bill: what the name of a line says in twenty languages. The lines come from a review that tried to break the first version."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from template_starter_bill_words import beside_costs, codes, conditional, each, is_budget, is_left, is_rate, judge
from template_starter_notes import split_name

# What is to be paid, in all or still.
SUMS = {
    "en": "Total: $150 | Total due: $150 | Amount due: $150 | Balance due: $150 | Grand total: $150 | Invoice total: $150 | Outstanding: $150"
          " | Amount outstanding: $150 | To pay: $150 | Please pay: $150 | Sum: $150 | Final price: $150 | Total price: $150 | Total cost: $150 | Amount owed: $150"
          " | You owe: $150 | Total to pay: $150 | In total: $150 | All together: $150 | Overall cost: $150 | Remaining balance: $150 | Total amount: $150",
    "de": "Summe: 150 € | Gesamt: 150 € | Gesamtsumme: 150 € | Gesamtbetrag: 150 € | Rechnungsbetrag: 150 € | Endbetrag: 150 € | Zu zahlen: 150 €"
          " | Zu zahlender Betrag: 150 € | Offener Betrag: 150 € | Noch offen: 150 € | Restbetrag: 150 € | Insgesamt: 150 € | Endsumme: 150 € | Gesamtpreis: 150 €"
          " | Gesamtkosten: 150 € | Zahlbetrag: 150 € | Betrag: 150 € | Bitte überweisen: 150 € | Fälliger Betrag: 150 €",
    "fr": "Total: 150 € | Total à payer: 150 € | Montant total: 150 € | Montant dû: 150 € | Somme due: 150 € | Net à payer: 150 € | À payer: 150 € | Reste dû: 150 €"
          " | Solde: 150 € | Solde à payer: 150 € | Total général: 150 € | Prix total: 150 € | Coût total: 150 € | Total TTC: 150 € | En tout: 150 €",
    "es": "Total: 150 € | Total a pagar: 150 € | Importe total: 150 € | A pagar: 150 € | Saldo pendiente: 150 € | Monto total: 150 € | Precio total: 150 €"
          " | Pendiente: 150 € | Pendiente de pago: 150 € | Suma: 150 € | En total: 150 € | Total general: 150 € | Coste total: 150 € | Por pagar: 150 €"
          " | Resta por pagar: 150 €",
    "it": "Totale: 150 € | Totale da pagare: 150 € | Da pagare: 150 € | Importo totale: 150 € | Saldo: 150 € | Saldo da pagare: 150 € | Prezzo totale: 150 €"
          " | Totale complessivo: 150 € | Costo totale: 150 € | Importo dovuto: 150 € | Totale fattura: 150 € | In totale: 150 €",
    "pt": "Total: 150 € | Total a pagar: 150 € | Valor total: 150 € | A pagar: 150 € | Saldo: 150 € | Saldo a pagar: 150 € | Preço total: 150 € | Total geral: 150 €"
          " | Valor a pagar: 150 € | Falta pagar: 150 € | Custo total: 150 € | Soma: 150 € | Restante: 150 €",
    "nl": "Totaal: € 150 | Te betalen: € 150 | Totaalbedrag: € 150 | Totaal te betalen: € 150 | Factuurbedrag: € 150 | Openstaand bedrag: € 150 | Openstaand: € 150"
          " | Eindbedrag: € 150 | Nog te betalen: € 150 | Totaalprijs: € 150 | Totale kosten: € 150 | Samen: € 150",
    "pl": "Razem: 150 zł | Suma: 150 zł | Do zapłaty: 150 zł | Łącznie: 150 zł | Kwota do zapłaty: 150 zł | Pozostało do zapłaty: 150 zł | Razem do zapłaty: 150 zł"
          " | Całkowity koszt: 150 zł | Ogółem: 150 zł | Należność: 150 zł",
    "tr": "Toplam: 150 TL | Genel toplam: 150 TL | Ödenecek tutar: 150 TL | Toplam tutar: 150 TL | Kalan: 150 TL | Kalan tutar: 150 TL | Kalan borç: 150 TL"
          " | Ödenecek: 150 TL | Toplam fiyat: 150 TL | Bakiye: 150 TL",
    "id": "Total: Rp 150.000 | Jumlah: Rp 150.000 | Total bayar: Rp 150.000 | Total biaya: Rp 150.000 | Sisa: Rp 150.000 | Sisa pembayaran: Rp 150.000"
          " | Sisa tagihan: Rp 150.000 | Sisa yang harus dibayar: Rp 150.000 | Yang harus dibayar: Rp 150.000 | Total tagihan: Rp 150.000 | Jumlah total: Rp 150.000"
          " | Kekurangan: Rp 150.000 | Total harga: Rp 150.000",
    "ms": "Jumlah: RM150 | Jumlah perlu dibayar: RM150 | Jumlah keseluruhan: RM150 | Baki: RM150 | Baki perlu dibayar: RM150 | Jumlah besar: RM150"
          " | Jumlah bayaran: RM150 | Perlu dibayar: RM150 | Harga keseluruhan: RM150 | Baki bayaran: RM150 | Total: RM150",
    "ru": "Итого: 150 руб. | Всего: 150 руб. | Сумма: 150 руб. | К оплате: 150 руб. | Итого к оплате: 150 руб. | Общая сумма: 150 руб. | Осталось оплатить: 150 руб."
          " | Остаток: 150 руб. | Сумма к оплате: 150 руб. | Общая стоимость: 150 руб. | Осталось: 150 руб.",
    "fa": "جمع: 150 هزار تومان | جمع کل: 150 هزار تومان | مجموع: 150 هزار تومان | مبلغ قابل پرداخت: 150 هزار تومان | قابل پرداخت: 150 هزار تومان"
          " | باقی‌مانده: 150 هزار تومان | مانده: 150 هزار تومان | مبلغ کل: 150 هزار تومان | مانده حساب: 150 هزار تومان | هزینه کل: 150 هزار تومان"
          " | کل هزینه: 150 هزار تومان",
    "ar": "المجموع: 150 ريال | الإجمالي: 150 ريال | المبلغ المستحق: 150 ريال | المبلغ الإجمالي: 150 ريال | المتبقي: 150 ريال | المبلغ المتبقي: 150 ريال"
          " | الباقي: 150 ريال | المجموع الكلي: 150 ريال | المطلوب دفعه: 150 ريال | التكلفة الإجمالية: 150 ريال",
    "hi": "कुल: ₹150 | कुल राशि: ₹150 | कुल योग: ₹150 | देय राशि: ₹150 | बाकी: ₹150 | बाकी राशि: ₹150 | शेष राशि: ₹150 | कुल देय: ₹150 | भुगतान योग्य राशि: ₹150"
          " | कुल खर्च: ₹150",
    "zh": "合计: 150元 | 总计: 150元 | 总价: 150元 | 应付: 150元 | 应付金额: 150元 | 总共: 150元 | 余额: 150元 | 还需支付: 150元 | 尾款: 150元 | 总额: 150元 | 共计: 150元 | 待付: 150元",
    "ja": "合計: 150円 | 合計金額: 150円 | 総額: 150円 | お支払い額: 150円 | 請求額: 150円 | ご請求金額: 150円 | 残金: 150円 | 残額: 150円 | お支払い合計: 150円 | 税込合計: 150円 | お支払い金額: 150円",
    "ko": "합계: 150원 | 총액: 150원 | 총 금액: 150원 | 총합계: 150원 | 결제 금액: 150원 | 잔금: 150원 | 남은 금액: 150원 | 청구 금액: 150원 | 지불할 금액: 150원 | 총 비용: 150원",
    "vi": "Tổng: 150.000đ | Tổng cộng: 150.000đ | Tổng tiền: 150.000đ | Thành tiền: 150.000đ | Còn lại: 150.000đ | Còn phải trả: 150.000đ | Cần thanh toán: 150.000đ"
          " | Phải trả: 150.000đ | Số tiền còn lại: 150.000đ | Tổng chi phí: 150.000đ",
}
# Money that came in already.
CAME_IN = {
    "en": "Deposit paid: $40 | Paid: $40 | Already paid: $40 | Paid by card: $40 | Paid in cash: $40 | Paid on 3 May: $40 | Deposit: $40 paid | Deposit: $40 (paid)"
          " | Deposit: $40, already paid | Deposit received: $40 | Payment received: $40 | Down payment paid: $40 | Less deposit: $40 | Advance paid: $40"
          " | Paid up front: $40 | First payment: $40 received | You already paid: $40 | Deposit: -$40 | Received with thanks: $40 | Prepaid: $40"
          " | Paid deposit: $40 | Payment on account: $40 | Deposit: $40 paid in May | Deposit already paid: $40 | Minus deposit: $40 | Bank transfer on 3 May: -$40",
    "de": "Anzahlung: 40 € bezahlt | Anzahlung bezahlt: 40 € | Anzahlung bereits bezahlt: 40 € | Anzahlung geleistet: 40 € | Schon bezahlt: 40 € | Bezahlt: 40 €"
          " | Bereits gezahlt: 40 € | Abzüglich Anzahlung: 40 € | Anzahlung erhalten am 3. Mai: 40 € | Bar bezahlt: 40 € | Teilzahlung erhalten: 40 €"
          " | Angezahlt: 40 € | Vorauszahlung erhalten: 40 € | Zahlung erhalten: 40 € | Anzahlung: -40 € | Bereits überwiesen: 40 €",
    "fr": "Acompte payé: 40 € | Acompte reçu: 40 € | Acompte: 40 € déjà versé | Déjà réglé: 40 € | Déjà payé: 40 € | Payé: 40 € | Avance versée: 40 €"
          " | Acompte: 40 € payé le 3 mai | Moins acompte: 40 € | Payé en espèces: 40 € | Arrhes: 40 € versées",
    "es": "Anticipo pagado: 40 € | Seña: 40 € pagada | Ya pagado: 40 € | Pago a cuenta: 40 € | Entrega a cuenta: 40 € | Adelanto recibido: 40 €"
          " | Anticipo recibido: 40 € | Pagado en efectivo: 40 € | Abonado: 40 € | Señal ya pagada: 40 € | Anticipo: 40 € ya pagado",
    "it": "Acconto pagato: 40 € | Acconto ricevuto: 40 € | Caparra versata: 40 € | Acconto: 40 € già versato | Pagato: 40 € | Anticipo versato: 40 €"
          " | Caparra: 40 € pagata",
    "pt": "Sinal: 40 € já pago | Entrada paga: 40 € | Adiantamento recebido: 40 € | Pago: 40 € | Valor já pago: 40 € | Entrada: 40 € paga",
    "nl": "Aanbetaling betaald: € 40 | Aanbetaling: € 40 al betaald | Reeds betaald: € 40 | Voorschot betaald: € 40 | Betaald: € 40 | Aanbetaling voldaan: € 40",
    "pl": "Zapłacono: 40 zł | Zaliczka: 40 zł zapłacona | Wpłacona zaliczka: 40 zł | Już zapłacono: 40 zł | Zadatek wpłacony: 40 zł",
    "tr": "Kapora: 40 TL ödendi | Ödendi: 40 TL | Peşin ödendi: 40 TL | Alınan kapora: 40 TL | Ödenen kapora: 40 TL",
    "id": "DP: Rp 40.000 sudah dibayar | Sudah dibayar: Rp 40.000 | Uang muka dibayar: Rp 40.000 | DP sudah masuk: Rp 40.000 | Telah dibayar: Rp 40.000",
    "ms": "Sudah dibayar: RM40 | Deposit telah dibayar: RM40 | Wang pendahuluan dibayar: RM40 | Deposit diterima: RM40",
    "ru": "Предоплата: 40 руб., внесена | Оплачено: 40 руб. | Аванс получен: 40 руб. | Внесён аванс: 40 руб. | Предоплата получена: 40 руб."
          " | Задаток внесён: 40 руб.",
    "fa": "پرداخت شده: 40 هزار تومان | بیعانه دریافت شد: 40 هزار تومان | پیش‌پرداخت دریافت شده: 40 هزار تومان | بیعانه: 40 هزار تومان پرداخت شد"
          " | قبلا پرداخت شده: 40 هزار تومان",
    "ar": "المدفوع: 40 ريال | تم دفع: 40 ريال | عربون مدفوع: 40 ريال | الدفعة الأولى المستلمة: 40 ريال | عربون: 40 ريال مدفوع",
    "hi": "अग्रिम मिला: ₹40 | भुगतान किया: ₹40 | एडवांस दिया: ₹40 | जमा राशि मिली: ₹40 | अग्रिम: ₹40 मिल चुका",
    "zh": "已付: 40元 | 定金已付: 40元 | 已收定金: 40元 | 预付款: 40元（已付） | 已支付: 40元",
    "ja": "前金: 40円 入金済み | 内金（支払い済み）: 40円 | お支払い済み: 40円 | 手付金: 40円 受領済み | 入金済み: 40円 | 前金入金済み: 40円",
    "ko": "선금 입금 완료: 40원 | 이미 지불: 40원 | 계약금: 40원 입금 완료 | 납부 완료: 40원 | 선불금 받음: 40원",
    "vi": "Đã trả: 40.000đ | Đã cọc: 40.000đ | Tiền cọc đã nhận: 40.000đ | Đặt cọc: 40.000đ (đã trả) | Đã thanh toán: 40.000đ",
}
# Money that is taken off.
TAKEN_OFF = {
    "en": "Discount: $10 | $10 off | Discount: $10 off | Loyalty discount: $10 | Coupon: -$10 | Minus discount: $10 | Reduction: $10"
          " | Friends and family discount: $10 | Goodwill credit: $10 | Refund: $10 | Refund for the returned handle: $10 | Rebate: $10 | Discount on the walls: 10%"
          " | 10% off the walls | Walls and ceiling discount: 10% | Discount (walls only): 10% | Discount: 10% on the walls and ceiling | Discount: 10%"
          " | 10% discount | 10% off | Less 10% | Discount of 10% | Senior discount (10%) | 10% off for regular customers | Discount: -10% | Discount 10%: -$15"
          " | 10% discount: $15 | Discount (10%): $15",
    "de": "Rabatt: 10 € | Nachlass: 10 € | Preisnachlass: 10 € | Gutschrift: 10 € | Rückerstattung: 10 € | Abzug: 10 € | Rabatt auf Wände und Decke: 10 %"
          " | 10 % Rabatt auf Wände und Decke | 10 % Rabatt | Stammkundenrabatt: 10 % | Rabatt 10 %: -15 € | Abzüglich 10 % Rabatt | Treuerabatt 10 %: 15 €"
          " | Nachlass: 10%",
    "fr": "Remise: 10 € | Réduction: 10 € | Rabais: 10 € | Remboursement: 10 € | Avoir: 10 € | Geste commercial: 10 € | Remise de 10 % | Réduction: 10 %"
          " | 10 % de remise | Remise 10 %: -15 €",
    "es": "Rebaja: 10 € | Descuento: 10 € | Devolución: 10 € | Descuento por amistad: 10 € | 10% de descuento | Descuento del 10% | Descuento 10%: 15 €",
    "it": "Sconto: 10 € | Buono sconto: 10 € | Rimborso: 10 € | Sconto del 10% | 10% di sconto",
    "pt": "Desconto: 10 € | Reembolso: 10 € | 10% de desconto | Desconto de 10%",
    "nl": "Korting: € 10 | Terugbetaling: € 10 | 10% korting | Korting van 10%",
    "pl": "Rabat: 10 zł | Zniżka: 10 zł | Zwrot: 10 zł | 10% rabatu | Zniżka 10%",
    "tr": "İndirim: 10 TL | İade: 10 TL | %10 indirim | İndirim: 10%",
    "id": "Diskon: Rp 10.000 | Potongan: Rp 10.000 | Pengembalian: Rp 10.000 | Diskon 10%",
    "ms": "Potongan harga: RM10 | Bayaran balik: RM10 | Diskaun 10%",
    "ru": "Скидка: 10 руб. | Возврат: 10 руб. | Скидка 10%",
    "fa": "تخفیف: 10 هزار تومان | ۱۰٪ تخفیف | تخفیف ۱۰ درصد",
    "ar": "خصم: 10 ريال | خصم 10%",
    "hi": "छूट: ₹10 | छूट: 10% | 10% छूट",
    "zh": "优惠: 10元 | 折扣: 10元 | 退款: 10元 | 九折优惠 | 折扣: 10%",
    "ja": "値引き: 10円 | 割引: 10円 | 返金: 10円 | 割引: 10%",
    "ko": "할인: 10원 | 환불: 10원 | 할인: 10%",
    "vi": "Giảm giá: 10.000đ | Hoàn tiền: 10.000đ | Giảm giá 10%",
}
# Work, although a word of it may mean money.
WORK = {
    "en": "Installation: $40 | Balance wheel: $40 | Wheel balancing: $40 | Netting: $40 | Mosquito net: $40 | Credit card reader: $40 | Total station rental: $40"
          " | Discount sign: $40 | Tax return: $40 | Paid parking: $40 | Budget report: $40 | Prepaid SIM card: $40 | Advance booking fee: $40"
          " | Refund handling: $40 | Total clean: $40 | Offset printing: $40 | Rest room cleaning: $40 | Extra coat: $40 | Down pipe: $40"
          " | Down jacket cleaning: $40 | Sum pump: $40 | Free-standing shelf: $40 | Option pack: $40 | Parking paid by us: $40 | Tip: $40 | Off-road tyres: $40"
          " | Monthly report: $40 | Per diem: $40 | VAT return: $40 | Subtotal sheet setup: $40 | Left door: $40 | Left side: $40 | Remaining wallpaper removal: $40"
          " | Reduction valve: $40 | Credit check: $40 | Payment terminal: $40 | Bank transfer fee: $40 | Returns handling: $40 | Deductible waiver: $40"
          " | Gross weight check: $40 | Coupon printing: $40 | Final cleaning: $40 | Labour: $40 | Extras: $40",
    "de": "Installation: 40 € | Restaurierung: 40 € | Resteessen: 40 € | Netz: 40 € | Netto-Regal: 40 € | Gutscheinkarten drucken: 40 € | Steuerberatung: 40 €"
          " | Steuergerät: 40 € | Abzugshaube: 40 € | Bilanz: 40 € | Pfand: 40 € | Trinkgeld: 40 € | Rabattmarken: 40 € | Summer einbauen: 40 €"
          " | Kreditkartenleser: 40 € | Anzahlungsrechnung schreiben: 40 € | Rest der Tapete entfernen: 40 € | Übrige Türen: 40 € | Abschlagsbeton: 40 €"
          " | Freilegen der Wand: 40 €",
    "fr": "Installation : 40 € | Reste du mur : 40 € | Solde de tout compte : 40 € | Filet : 40 € | Remise en état : 40 € | Remise à neuf : 40 € | Bilan : 40 €"
          " | Net du jardin : 40 € | Déclaration de TVA : 40 € | Nettoyage : 40 € | Hors-d'œuvre : 40 € | Taxe de séjour : 40 €",
    "es": "Instalación: 40 € | Restauración: 40 € | Red: 40 € | Señalización: 40 € | Resto de la pared: 40 € | Impuesto municipal: 40 € | Propina: 40 €"
          " | Balance de ruedas: 40 €",
    "it": "Installazione: 40 € | Restauro: 40 € | Rete: 40 € | Saldo dei tubi: 40 € | Saldatura: 40 €",
    "pt": "Instalação: 40 € | Sinalização: 40 € | Rede: 40 € | Restauro: 40 €",
    "nl": "Installatie: € 40 | Overkapping: € 40 | Restauratie: € 40 | Over de muur: € 40",
    "pl": "Instalacja: 40 zł | Siatka: 40 zł | Zwrotnica: 40 zł",
    "tr": "Kurulum: 40 TL | Kalan duvar: 40 TL",
    "id": "Instalasi: Rp 40.000 | Bak air: Rp 40.000 | Jaring: Rp 40.000 | Sisa cat: Rp 40.000",
    "ms": "Pemasangan: RM40 | Baki dinding: RM40",
    "ru": "Установка: 40 руб. | Остатки обоев: 40 руб. | Сетка: 40 руб.",
    "fa": "نصب: 40 هزار تومان | مالیات شهرداری: 40 هزار تومان",
    "ar": "التركيب: 40 ريال | باقي الجدار: 40 ريال",
    "zh": "安装: 40元 | 保险箱: 40元",
    "ja": "取り付け: 40円 | 残りの壁: 40円",
}
# What stands beside the sum: later payments, conditions, budgets, included tax.
BESIDE = {
    "en": "Late fee: $40 after 30 days | Late fee: $40 if not paid by 1 June | Extra hour: $40 if needed | If you cancel: $40"
          " | Cancellation fee: $40 within 24 hours | Early payment discount: 2% within 10 days | Discount: 5% if paid in cash"
          " | 5% discount if you pay within 7 days | Optional extra coat: $40 | Extra coat (if wanted): $40 | Second coat, optional: $40"
          " | Not included: $40 for the skip | Not included: skip hire, about $40 | Usual price: $200 | Normally: $200 | Instead of: $200 | You save: $40"
          " | Hourly rate: $40 | Deposit: $40 due today | Deposit: $40 due on 1 May | Deposit needed: $40 | Deposit to pay now: $40 | Down payment: $40"
          " | Advance: $40 before we start | Holding deposit: $40 | Refundable deposit: $40 | Security deposit: $40 | Deposit: $40 | Deposit: 30%"
          " | Deposit: 30% ($45) | Pay $75 now and $75 when done | Due now: $75 | Due on completion: $75 | First half now: $75 | Second half on completion: $75"
          " | Budget: $500 | Of which materials: $40 | Including materials: $40 | VAT included: $25 | Includes VAT of $25",
    "de": "Verzugsgebühr: 40 € nach 30 Tagen | Skonto: 2 % innerhalb von 10 Tagen | Bei Zahlung in 7 Tagen: 3 % Skonto | 2 % Skonto bei Zahlung in 10 Tagen"
          " | Jede weitere Stunde: 40 € | Auf Wunsch zweiter Anstrich: 40 € | Zweiter Anstrich (optional): 40 € | Zweiter Anstrich (auf Wunsch): 40 €"
          " | Kaution: 40 € | Anzahlung: 40 € fällig bei Auftrag | Anzahlung: 30 % | Stornogebühr: 40 € bei Absage | Statt: 200 € | Sie sparen: 40 €"
          " | Davon Material: 40 € | Enthaltene MwSt.: 24 € | Darin enthalten 19 % MwSt.: 24 € | Inkl. MwSt.: 24 € | Nicht enthalten: Gerüst, ca. 40 €",
    "fr": "Acompte à verser : 40 € | Escompte : 2 % sous 10 jours | Heure supplémentaire : 40 € | En option : deuxième couche 40 €"
          " | Deuxième couche (en option) : 40 € | Dont TVA : 25 € | Caution : 40 €",
    "es": "Hora extra: 40 € | Opcional: 40 € segunda mano | Segunda mano (opcional): 40 € | Anticipo: 40 € para reservar | Señal: 40 € | Fianza: 40 €"
          " | Anticipo del 30% | IVA incluido: 26 €",
    "it": "Seconda mano (facoltativa): 40 € | Caparra: 40 € | Acconto: 40 € alla conferma | Cauzione: 40 € | Acconto: 30%",
    "pt": "Segunda demão (opcional): 40 € | Sinal: 40 € para reservar | Caução: 40 €",
    "nl": "Tweede laag (optioneel): € 40 | Aanbetaling: € 40 vooraf | Borg: € 40",
    "pl": "Druga warstwa (opcjonalnie): 40 zł | Zaliczka: 40 zł przy zamówieniu | Kaucja: 40 zł",
    "tr": "İkinci kat (isteğe bağlı): 40 TL | Kapora: 40 TL | Depozito: 40 TL",
    "id": "Lapisan kedua (opsional): Rp 40.000 | DP: Rp 40.000 saat pesan | Uang jaminan: Rp 40.000",
    "ms": "Lapisan kedua (pilihan): RM40 | Wang cagaran: RM40",
    "ru": "Второй слой (по желанию): 40 руб. | Предоплата: 40 руб. | Залог: 40 руб.",
    "fa": "لایه دوم (اختیاری): 40 هزار تومان | بیعانه: 40 هزار تومان",
    "ar": "طبقة ثانية (اختياري): 40 ريال | عربون: 40 ريال",
    "zh": "第二遍（可选）: 40元 | 定金: 40元 | 押金: 40元",
    "ja": "二度塗り（オプション）: 40円 | 前金: 40円",
    "ko": "두 번째 칠(선택): 40원 | 계약금: 40원",
    "vi": "Lớp thứ hai (tùy chọn): 40.000đ | Đặt cọc: 40.000đ",
}


class NameTests(unittest.TestCase):
    def lines(self, table):
        for language, lines in table.items():
            for line in lines.split(" | "):
                name, rest = split_name(line)
                with self.subTest(language=language, line=line):
                    yield judge(name or rest, rest if name else "", language)

    def test_every_name_says_what_the_line_is(self):
        for table, kinds in ((SUMS, ("sum", "due", "net")), (CAME_IN, ("paid",)), (TAKEN_OFF, ("off",)), (WORK, ("work",)), (BESIDE, ("beside", "aside", "within", "due"))):
            for said in self.lines(table):
                self.assertIn(said.kind, kinds)

    def test_a_name_with_two_meanings_is_asked_about(self):
        for name, unsure in (("Deposit box", "payment"), ("Voucher", "voucher"), ("Late fee", "penalty"), ("Less salt butter", "off")):
            self.assertEqual(judge(name, "$40").unsure, unsure, name)
        for name in ("Doors", "Installation", "Paid parking", "Balance training", "Hallway"):
            self.assertEqual((judge(name, "$40").kind, judge(name, "$40").unsure), ("work", ""), name)

    def test_a_word_before_the_name_says_that_it_is_taken_off(self):
        self.assertEqual((judge("Less member discount", "$20").kind, judge("Less deposit", "$20").kind, judge("Less deposit", "$20").unsure), ("off", "paid", ""))

    def test_what_stands_beside_a_list_of_costs(self):
        for name in ("Budget", "Unser Budget", "Notre budget", "Nuestro presupuesto", "Anggaran kami"):
            self.assertTrue(is_budget(name), name)
        for name in ("Left", "Es bleiben", "Restbudget", "Nos queda", "Sobram", "Blijft over", "Осталось", "می‌ماند", "余り"):
            self.assertTrue(is_left(name), name)
        for name in ("Hall", "Paid parking", "Budget hotel", "Left luggage", "Total"):
            self.assertFalse(is_budget(name) or is_left(name) or beside_costs(name), name)
        self.assertTrue(beside_costs("Already paid"))

    def test_a_price_for_one(self):
        self.assertTrue(is_rate("per hour") and is_rate("each") and is_rate("pro Stunde"))
        self.assertFalse(is_rate("for 3 nights"))
        self.assertEqual(each("je 35 €"), ("je", "35 €"))
        self.assertEqual(each("35 €"), ("", "35 €"))

    def test_a_discount_on_a_condition(self):
        for language, said in (("en", "5% off if paid within 7 days"), ("en", "3% for cash payment"), ("de", "Bei sofortiger Zahlung 3 % Nachlass"), ("de", "3 % Skonto, wenn Sie bar zahlen"), ("es", "5% de descuento si paga en efectivo"), ("fr", "5 % de remise si vous payez comptant"),
                               ("pt", "5% de desconto se pagar em dinheiro"), ("tr", "Peşin öderseniz %5 indirim"), ("hi", "नकद देने पर 5% छूट"), ("ja", "現金払いなら5%割引")):
            self.assertTrue(conditional(said, language), said)
        for language, said in (("en", "You get 10% off everything"), ("de", "Als Stammkundin erhalten Sie 5 % Rabatt"), ("es", "10% de descuento en las sillas")):
            self.assertFalse(conditional(said, language), said)

    def test_a_word_nobody_knows_is_marked(self):
        self.assertEqual((codes("Deposit"), codes("Deposit box")[-1]), ("d", "?"))


if __name__ == "__main__":
    unittest.main()
