"""What the name of a line says on a bill: work, a payment, what is left to pay, a total, a tax or a discount.

"Deposit paid" is money that came in, and "Deposit box" is something that was sold. One word cannot tell, so a name is read
word by word: it means money only when every word of it does, or when it goes on as in "Deposit for the hall". What stays
unclear is work, and ``Name.unsure`` says so, because a line that is counted wrongly in silence costs somebody money.

- ``judge(name, rest) -> Name``: the kind of a line and why nobody can be sure.
- ``beside_costs(name)``, ``is_budget(name)``, ``is_left(name)``: what stands beside a list of costs and is none of them.
- ``each(text)``, ``is_rate(unit)``: "per hour", "je 35 €", "each": a price for one.
- ``reduction(text)``: "10% off", "mit 20 % Rabatt", "diskaun 10%", with what stands before and behind it.
"""

import re

from template_starter_figures import INCLUDED, TAX, is_discount, plain_digits


# Every word stands under what it means. The letters are used in the patterns below.
_WORDS = {
    # Money that is paid before the work. These words mean nothing else on a bill.
    "d": "deposit, deposits, down payment, down payments, downpayment, retainer, prepayment, pre payment, part payment, partial payment, advance payment, anzahlung, anzahlungen, vorauszahlung, vorkasse, abschlag, abschlagszahlung, teilzahlung, acompte, acomptes, arrhes"
         ", anticipo, anticipos, adelanto, paga y señal, seña, acconto, caparra, adiantamento, pagamento adiantado, aanbetaling, voorschot, vooruitbetaling, zaliczka, zaliczki, zaliczkę, zadatek, zadatku, przedpłata, kapora, peşinat, ön ödeme, avans"
         ", uang muka, dp, panjar, cengkeram, wang pendahuluan, pendahuluan, bayaran pendahuluan, cọc, tiền cọc, đặt cọc, tiền đặt cọc, tạm ứng, аванс, авансы, предоплата, предоплаты, предоплату, задаток, завдаток, передоплата, handpenning, förskott, förskottsbetalning, forskud, depositum, forskudd, záloha, zálohy, ennakkomaksu, ennakko, előleg, foglaló, predujam, akontacija, arvună"
         ", پیش پرداخت, پیش قسط, بیعانه, علی الحساب, ودیعه, پیشگی, ایڈوانس, بیعانہ, عربون, العربون, دفعة مقدمة, الدفعة المقدمة, دفعة أولى, الدفعة الأولى, سلفة, अग्रिम, अग्रिम राशि, अग्रिम भुगतान, एडवांस, बयाना, पेशगी, מקדמה, 定金, 订金, 訂金, 预付款, 預付款, 预付, 預付, 首付, 首付款, 前金, 前払い, 前払い金, 内金, 手付金, 頭金, 선금, 계약금, 착수금, 선불, 선불금",
    # Money that is given back later.
    "r": "security deposit, refundable deposit, damage deposit, breakage deposit, key deposit, kaution, mietkaution, schlüsselkaution, dépôt de garantie, caution, fianza, cauzione, deposito cauzionale, caução, borg, borgsom, waarborgsom, kaucja, kaucję, depozito, uang jaminan, jaminan, wang cagaran, cagaran, deposit cagaran, залог, депозит, kauce, kaucia, tiền thế chân, "
         "ودیعه برگشتی, تأمين, التأمين, सुरक्षा राशि, 押金, 保证金, 敷金, 保証金, 보증금",
    # Payments. Any of these words may also name a thing, such as a payment page.
    "p": "payment, payments, instalment, instalments, installment, installments, first half, second half, other half, retention, pago, pagos, cuota, cuotas, primer pago, segundo pago, paiement, paiements, versement, versements, règlement, échéance, première moitié, deuxième moitié"
         ", zahlung, zahlungen, schlusszahlung, erste hälfte, zweite hälfte, pagamento, pagamenti, pagamentos, versamento, versamenti, parcela, parcelas, primera mitad, segunda mitad, prima metà, seconda metà, primeira metade, segunda metade, betaling, betalingen, termijn, eerste helft, tweede helft, płatność, płatności, wpłata, wpłaty, ödeme, ödemesi, ödemeler, taksit"
         ", bayaran, pembayaran, ansuran, angsuran, cicilan, оплата, платёж, платеж, платежи, взнос, thanh toán, kỳ thanh toán, betalning, delbetalning, betaling, platba, platby, maksu, fizetés, plată"
         ", پرداخت, قسط, قسط اول, قسط دوم, نصف, الدفع, دفعة, الدفعة, النصف, भुगतान, किस्त, ادائیگی, תשלום, תשלומים, 付款, 首期, 二期, 支払い, 支払, お支払い, 結제, 결제, 지불, 납부, 중도금, 분할금",
    # These name a thing as often as a payment: a traffic light, a front door, half a day.
    "a": "advance, advances, half, señal, depósito, entrada, avance, moitié, rate, raten, hälfte, rata, sinal, metà, metade, mitad, helft, połowa, yarısı, separuh, setengah, половина, một nửa",
    # Money that came in.
    "g": "paid, prepaid, pre paid, paid up front, paid upfront, received, settled, cleared, already paid, bezahlt, gezahlt, angezahlt, erhalten, geleistet, geleistete, eingegangen, überwiesen, beglichen, payé, payée, payés, payées, versé, versée, versés, versées, réglé, réglée, reçu, reçue, reçus, reçues, encaissé, encaissée"
         ", payment on account, pagado, pagada, pagados, pagadas, recibido, recibida, recibidos, recibidas, abonado, abonada, abono, pago a cuenta, entrega a cuenta, entregado a cuenta, a cuenta, pagato, pagata, pagati, pagate, versato, versata, ricevuto, ricevuta, ricevuti, incassato, incassata, saldato, recebido, recebida, recebidos"
         ", betaald, betaalde, voldaan, ontvangen, zapłacono, zapłacona, zapłacony, zapłacone, wpłacono, wpłacona, wpłacony, wpłacone, otrzymano, otrzymana, otrzymane, opłacono, opłacona, uiszczono, ödendi, ödenen, ödenmiş, alındı, alınan, alınmış, yatırıldı, yatırılan, tahsil edildi"
         ", dibayar, dibayarkan, diterima, lunas, sudah dibayar, sudah masuk, sudah diterima, masuk, telah dibayar, dah bayar, sudah bayar, telah bayar, оплачено, оплачен, оплачена, получено, получен, получена, внесено, внесён, внесен, внесена, уплачено, выплачено, поступило, сплачено, отримано"
         ", đã thanh toán, đã trả, đã đặt cọc, đã cọc, đã nhận, đã nộp, trả trước, betalt, betald, betalat, inbetalt, inbetald, modtaget, mottaget, mottatt, zaplaceno, zaplacena, uhradené, uhrazeno, přijato, prijaté, zaplatené, maksettu, saatu, fizetve, befizetve, kifizetve, plaćeno, plačano, primljeno, plătit, primit, achitat, платено, получено"
         ", پرداخت شده, پرداخت شد, پرداختی, دریافت شده, دریافت شد, دریافتی, واریز شده, واریز شد, واریزی, تسویه شده, مدفوع, مدفوعة, المدفوع, المدفوعة, تم دفع, تم الدفع, دفع, مستلم, مستلمة, المستلم, المستلمة, استلمنا, واصل"
         ", भुगतान किया, भुगतान हो गया, भुगतान हुआ, भुगतान प्राप्त, भुगतान मिला, प्राप्त, प्राप्त हुआ, प्राप्त राशि, मिला, मिली, मिले, मिल गया, मिल चुका, मिल चुकी, दिया, दी, दिया गया, जमा, जमा किया, चुकाया, ادا شدہ, وصول, وصول شدہ, موصول, שולם, שולמה, התקבל, התקבלה"
         ", 已付, 已付款, 已支付, 已收, 已收款, 已收到, 已缴, 付清, 已付清, 入金済み, 入金済, 支払い済み, 支払済み, 支払い済, 支払済, お支払い済み, 受領済み, 受領済, 領収済み, 入金, 완료, 입금, 입금 완료, 입금완료, 입금됨, 납부 완료, 결제 완료, 결제완료, 지불 완료, 지불함, 이미 지불, 이미 납부, 받음, 받았음, 받은 금액, 수령",
    # What is still to be paid.
    "u": "due, to pay, to be paid, yet to pay, not paid, not yet paid, unpaid, payable, owed, owing, you owe, we owe, please pay, pay, outstanding, remaining, remainder, left, left to pay, left over, balance, balances, open, still open, rest, to come, zu zahlen, zu bezahlen, noch zu zahlen, noch zu bezahlen, noch offen, offen, offener, offene, fällig, fälliger, nicht bezahlt, unbezahlt"
         ", bitte überweisen, bitte zahlen, zu überweisen, zu zahlender, verbleibend, verbleibender, verbleibt, bleibt, bleiben, es bleiben, es bleibt, übrig, restbetrag, restsumme, restzahlung, zahlbetrag, à payer, à régler, reste, restant, restante, solde, dû, due, dus, impayé, à verser, reste à payer, reste à régler"
         ", por pagar, a pagar, a abonar, pendiente, pendiente de pago, pendiente de abonar, pendientes, resta, resto, restan, queda, quedan, falta, falta por pagar, adeudado, saldo, da pagare, da saldare, dovuto, dovuta, rimanente, rimane, rimangono, restano, residuo, residua, ancora da pagare, falta pagar, resta pagar, a liquidar, devido, devedor, em aberto, em falta"
         ", te betalen, te voldoen, openstaand, openstaande, open, resterend, resterende, restbedrag, restant, over, do zapłaty, należność, należności, pozostało, pozostaje, pozostała, pozostałe, zostało, zostaje, reszta, dopłata, do dopłaty, do uregulowania, nieopłacone, ödenecek, kalan, kalır, bakiye, borç, ödenmedi, ödenmemiş, ödenmesi gereken"
         ", sisa, kekurangan, kurang bayar, kurang, pelunasan, belum dibayar, belum bayar, belum lunas, harus dibayar, yang harus dibayar, perlu dibayar, yang perlu dibayar, mesti dibayar, yang mesti dibayar, wajib dibayar, dibayar lagi, tertunggak, baki, lebihan, tagihan, "
         "к оплате, к доплате, доплата, осталось, осталось оплатить, осталось заплатить, остаток, остаётся, остается, долг, не оплачено, до сплати, залишок, залишилось, còn lại, còn phải trả, phải trả, cần thanh toán, cần trả, còn nợ, còn thiếu, còn, chưa thanh toán, chưa trả, còn dư, dư"
         ", att betala, kvar, kvar att betala, återstår, återstående, at betale, tilbage, resterer, rest, å betale, gjenstår, gjenstående, k úhradě, k zaplacení, zbývá, zbývající, doplatek, zostáva, zostatok, na úhradu, maksettava, jäljellä, maksamatta, fizetendő, hátralék, hátralévő, marad, za platiti, preostalo, za plačilo, ostane, de plată, rămas, rămâne, за плащане, остава, остатък"
         ", مانده, باقی, باقی مانده, باقیمانده, قابل پرداخت, بدهی, تسویه, مانده حساب, پرداخت نشده, باقی ماندہ, بقایا, واجب الادا, المتبقي, متبقي, متبقية, الباقي, باقي, المستحق, المستحقة, مستحق, المطلوب, المطلوب دفعه, مطلوب, للدفع, غير مدفوع, الرصيد, رصيد, الرصيد المتبقي, يتبقى"
         ", शेष, बाकी, बकाया, देय, भुगतान योग्य, चुकाना है, देना है, देने हैं, लंबित, לתשלום, יתרה, יתרה לתשלום, נותר, 应付, 應付, 应付款, 尚需支付, 还需支付, 还需付, 还需, 待付, 待付款, 未付, 未付款, 未支付, 余款, 尾款, 余额, 餘額, 剩余, 剩餘, 剩下, 还剩, 欠款, 结余, 残金, 残額, 残り, 残高, 請求額, 請求金額, 請求, 差引, お支払い残額, 未払い, 未入金"
         ", 잔금, 잔액, 남은, 남은 돈, 남음, 미납, 미납금, 미지급, 미지불, 청구, 청구액, 지불할, 납부할, 결제할, 내야 할",
    # Sums.
    "t": "total, totals, sum, sums, subtotal, sub total, grand total, overall, altogether, all together, in all, in total, all in, summe, summen, gesamt, insgesamt, gesamtsumme, gesamtbetrag, gesamtpreis, gesamtkosten, endsumme, endbetrag, endpreis, zwischensumme, rechnungssumme, zusammen"
         ", totaux, sous total, somme, sommes, en tout, au total, général, totales, suma, sumas, en total, cuenta total, general, totale, totali, subtotale, somma, complessivo, complessiva, generale, in totale, in tutto"
         ", soma, geral, no total, ao todo, totaal, subtotaal, totaalbedrag, totaalprijs, eindbedrag, som, samen, bij elkaar, in totaal, razem, łącznie, ogółem, suma, całkowity, całkowita, całość, łączna, łączny, suma częściowa"
         ", toplam, ara toplam, genel, genel toplam, hepsi, jumlah, jumlah kecil, jumlah besar, subjumlah, subtotal, total, keseluruhan, semua, итого, всего, сумма, суммы, итог, итоги, подытог, общая, общий, общее, разом, усього, сума, загалом"
         ", tổng, tổng cộng, tổng số, tổng tiền, cộng, tạm tính, thành tiền, summa, totalt, sammanlagt, delsumma, i alt, ialt, samlet, sum, til sammen, celkem, dohromady, mezisoučet, součet, cena celkem, spolu, súčet, yhteensä, välisumma, loppusumma, összesen, végösszeg, részösszeg, ukupno, sveukupno, međuzbroj, skupaj, vmesna vsota"
         ", общо, всичко, междинна сума, сума, kokku, iš viso, kopā, σύνολο, μερικό σύνολο, jumla, kabuuan, kabuuang halaga"
         ", جمع, جمع کل, جمع جزء, مجموع, کل, کل هزینه, هزینه کل, مبلغ کل, نهایی, مجموعی, کل رقم, المجموع, مجموع, المجموع الكلي, المجموع الفرعي, الإجمالي, إجمالي, اجمالي, الاجمالي, الكلي, الفرعي, الإجمالية"
         ", कुल, कुल योग, योग, उप योग, उपयोग, जोड़, סך הכל, סהכ, סך, סכום ביניים, 合计, 合計, 总计, 總計, 共计, 总共, 总额, 总价, 总金额, 小计, 小計, 总, 总和, 総計, 総額, お支払い額, お支払額, お支払い金額, お支払金額, 計, 합계, 총계, 총액, 총합계, 소계, 총, 합산",
    # These are the name of a sum or of a thing with one price, so only the amount tells.
    "m": "amount, amounts, figure, price, prices, cost, costs, bill, invoice, value, rechnungsbetrag, rechnung, betrag, beträge, preis, kosten, montant, montants, prix, coût, coûts, facture, addition, importe, importes, monto, precio, coste, costo, factura, cuenta, importo, prezzo, conto, fattura, valor, preço, custo, conta, fatura, bedrag, factuurbedrag, factuur, prijs, kwota, cena, koszt, koszty, wartość, faktura, tutar, tutarı, fiyat, bedel, ücret, harga, kos, biaya, nilai, amaun, besar, bayar, стоимость, цена, счёт, счет, tiền, giá, belopp, pris, beløb, beløp, částka, čiastka, hinta, összeg, iznos, cijena, znesek, هزینه, مبلغ, قیمت, فاکتور, رقم, المبلغ, التكلفة, تكلفة, السعر, الفاتورة, الثمن, राशि, खर्च, कीमत, मूल्य, रकम, बिल, סכום, 金额, 金額, 代金, 費用, 금액, 비용, 가격, số tiền, chi phí, hóa đơn",
    # Before and after tax.
    "n": "net, gross, taxable, before tax, before taxes, after tax, after taxes, pre tax, netto, brutto, nettobetrag, bruttobetrag, nettosumme, bruttosumme, nettopreis, bruttopreis, ht, ttc, hors taxe, hors taxes, toutes taxes comprises, base imponible, imponible, neto, bruto, imponibile, base imponibile, lordo, base tributável, base de cálculo, líquido, ilíquido, chưa thuế, sau thuế, trước thuế, có thuế, gồm thuế"
         ", bersih, kasar, sebelum pajak, setelah pajak, termasuk pajak, sebelum cukai, selepas cukai, خالص, ناخالص, قبل از مالیات, بعد از مالیات, پیش از مالیات, با مالیات, بدون مالیات, الصافي, صافي, قبل الضريبة, بعد الضريبة, شامل الضريبة, غير شامل الضريبة, कर से पहले, कर सहित, 不含税, 含税, 税前, 税后, 税抜, 税抜き, 税別, 税込, 税込み, 税引前, 공급가액, 공급가, 세전, 세후, 부가세 별도, 부가세 포함, bez daně, s daní, bez dph, s dph, uten mva, inkl mva, ekskl mva, uden moms, med moms",
    "i": "incl, inc, including, included, includes, inclusive, contains, contained, with, inkl, inklusive, einschließlich, enthalten, enthaltene, enthaltener, darin enthalten, darin, mit, compris, comprise, incluse, inclus, avec, y compris, incluido, incluida, incluidos, incluye, con, incluso, inclusa, compreso, compresa, inclusive, incluído, incluída, com, inclusief, met, inbegrepen, zawiera, wliczony, zawarty, z, dahil, içinde"
         ", termasuk, sudah termasuk, dengan, в том числе, включая, с, đã bao gồm, bao gồm, شامل, با, با احتساب, شاملة, يشمل, متضمن, सहित, शामिल, 含, 已含, 内含, 包含, 其中, 込み, 込, うち, 포함, 포함된",
    "e": "excl, ex, excluding, exclusive, without, exkl, exklusive, ohne, zzgl, zuzüglich, plus, hors, sans, sin, senza, sem, exclusief, exclusief, zonder, bez, hariç, belum termasuk, tanpa, без, chưa bao gồm, chưa, بدون, دون, बिना, 不含, 未含, 抜き, 別途, 별도, 제외",
    "x": "vat, tax, taxes, sales tax, gst, hst, pst, sst, iva, tva, mwst, ust, mehrwertsteuer, umsatzsteuer, steuer, btw, moms, mva, kdv, vergi, ppn, cukai, pajak, ндс, пдв, ддс, igv, icms, iss, impuesto, impuestos, imposto, impostos, taxe, taxes, imposta, belasting, podatek, dph, áfa, alv, pdv, ddv, thuế, thuế vat, thuế gtgt, مالیات, ارزش افزوده, مالیات بر ارزش افزوده, ضريبة, الضريبة, ضريبة القيمة المضافة, القيمة المضافة, कर, जीएसटी, מעמ, 税, 税费, 税额, 增值税, 消費税, 税金, 부가세, 부가가치세, 세금",
    # What is taken off, and what may be taken off or sold.
    "o": "九折, 八折, 七折, 六折, 五折, 九五折, 八五折, 七五折, 打折, discount, discounts, off, rebate, reduction, deduction, less, minus, goodwill, rabatt, nachlass, preisnachlass, ermäßigung, abzug, abzüglich, abzgl, gutschrift, erstattung, rückerstattung, rückzahlung, remise, réduction, rabais, moins, avoir, geste commercial, remboursement, descuento, descuentos, rebaja, reducción, bonificación, menos, devolución, reembolso, nota de crédito, abatimento, desconto, redução, estorno"
         ", sconto, riduzione, meno, abbuono, buono sconto, rimborso, nota di credito, korting, minus, af, terugbetaling, creditnota, tegoed, rabat, rabatu, zniżka, zniżki, upust, zwrot, korekta, indirim, indirimi, iskonto, iade, eksi, diskon, potongan, potongan harga, diskaun, tolak, pengembalian, pengembalian uang, bayaran balik, скидка, скидки, скидку, возврат, минус, знижка, повернення, giảm giá, giảm, chiết khấu, trừ, hoàn tiền"
         ", avdrag, återbetalning, fradrag, tilbagebetaling, avslag, refusjon, sleva, vratka, zľava, alennus, hyvitys, kedvezmény, visszatérítés, popust, povrat, reducere, rambursare, отстъпка, تخفیف, کسر, برگشت, بازگشت وجه, استرداد, رعایت, ڈسکاؤنٹ, خصم, الخصم, حسم, استرجاع, छूट, रियायत, वापसी, धनवापसी, कटौती, הנחה, החזר, זיכוי, 优惠, 折扣, 减免, 减, 退款, 折让, 割引, 値引き, 値引, 返金, 할인, 환불, 공제, 에누리, refund, refunds, credit, credit note",
    "c": "voucher, vouchers, coupon, coupons, gift voucher, gift card, gutschein, gutscheine, geschenkgutschein, coupon, bon, bon d'achat, bon de réduction, chèque cadeau, cupón, cupones, vale, buono, cupom, voucher, tegoedbon, cadeaubon, waardebon, kupon, bon podarunkowy, hediye çeki, çek, baucar, купон, сертификат, phiếu giảm giá, phiếu mua hàng, presentkort, gavekort, dárkový poukaz, poukaz, کوپن, کارت هدیه, قسيمة, कूपन, 优惠券, 代金券, クーポン, 商品券, 쿠폰, 상품권",
    # Money there is to spend.
    "b": "budget, we have, money we have, available, to spend, bajet, anggaran, uang yang ada, presupuesto, tenemos, disponible, orçamento, temos, disponível, bütçe, bütçemiz, elimizde, verfügbar, wir haben, vorhanden, budżet, mamy, do dyspozycji, begroting, beschikbaar, we hebben, disponibile, abbiamo, nous avons, бюджет, есть, у нас есть, доступно, ngân sách, có, rozpočet, máme, budsjett, budjetti, költségvetés, keret, proračun, buget"
         ", بودجه, بودجه ما, موجودی, بجٹ, ميزانية, الميزانية, لدينا, बजट, हमारे पास, תקציב, 预算, 預算, 予算, 예산",
    # Prepositions that say when or by whom, and those that say of what.
    "w": "on, at, by, before, after, when, upon, until, till, from, via, in, with, to, now, today, bei, vor, nach, am, bis, vom, ab, zum, beim, per, sofort, jetzt, heute, à, au, avant, après, le, lors de, dès, par, en, al, antes, después, el, hasta, cuando, hoy, ahora, alla, entro, prima, dopo, all, su, oggi, até, depois, no, na, em, ao, bij, voor, tegen, op, tot, vooraf, nu, przy, przed, po, do, w, teraz, saat, semasa, sebelum, selepas, setelah, ketika, pada, sekarang, untuk, saat pesan"
         ", при, до, после, в, сейчас, сегодня, khi, trước, sau, lúc, ngay, bây giờ, vid, före, efter, ved, før, etter, při, po, před, هنگام, قبل, بعد, تا, در, از, الآن, عند, حتى, في, पर, पहले, बाद, अभी",
    "q": "of, for, de, du, des, der, del, della, dei, delle, dello, dell, di, von, des, für, para, por, pour, do, da, dos, das, van, dla, za, bagi, dari, için, для, за, от, cho, của, برای, از, لـ, ل, من, का, की, के, के लिए, の, 的, 用, 의",
    # Words that change nothing.
    "f": "our, my, unser, unsere, unseres, mein, notre, nos, mon, ma, nuestro, nuestra, mi, nosso, nossa, meu, nostro, nostra, onze, ons, mijn, nasz, nasza, bizim, kami, kita, saya, наш, наша, наше, мой, ما, من, हमारा, the, a, an, your, our, my, my, you, we, us, i, it, is, are, has, have, been, this, that, and, or, so, far, still, already, yet, only, final, first, second, third, fourth, fifth, last, next, initial, part, partial, full, whole, entire, new, now, up front, upfront, thanks, thank, cash, card, cheque, by check, by cheque, bank, transfer, bank transfer, paypal, account, order, client, customer, date, online, money, extra, required, needed, requested"
         ", die, das, den, dem, ein, eine, einen, sie, wir, ihr, ihre, noch, bereits, schon, erste, erster, zweite, dritte, letzte, und, bar, karte, überweisung, bankeinzug, konto, auftrag, dankend, ist, sind, la, les, l, un, une, il, elle, vous, nous, notre, votre, déjà, encore, premier, première, deuxième, second, seconde, dernier, final, finale, et, espèces, carte, virement, chèque, est, sera"
         ", los, las, lo, una, uno, su, nos, nuestro, nuestra, ya, aún, todavía, primer, primera, segundo, segunda, último, última, y, efectivo, tarjeta, transferencia, es, son, ser, i, gli, lo, già, primo, prima, secondo, seconda, ultimo, contanti, carta, bonifico, e, o, os, as, um, uma, já, ainda, primeiro, primeira, último, dinheiro, cartão, transferência, pix, você, het, een, de, je, jij, u, wij, nog, al, reeds, eerste, tweede, laatste, contant, pin, overschrijving"
         ", i, już, jeszcze, pierwsza, pierwszy, druga, drugi, ostatnia, gotówką, gotówka, przelew, przelewem, kartą, bu, bir, ilk, son, ikinci, nakit, kart, havale, peşin, zaten, henüz, elde, yang, ini, itu, sudah, telah, dah, belum, masih, lagi, pertama, kedua, akhir, terakhir, tunai, kad, kartu, transfer, pemindahan, uang, wang, harus, perlu, dan, ada, tinggal"
         ", уже, ещё, еще, первый, первая, второй, вторая, последний, и, наличными, картой, перевод, переводом, это, đã, này, lần, đầu, cuối, tiền mặt, chuyển khoản, bạn, và, số, redan, första, andra, sista, kontant, allerede, første, anden, siste, již, první, druhá, poslední, hotově, kaikki"
         ", ما, شما, این, اول, دوم, آخر, نقدی, نقد, کارت, حواله, قبلا, قبلاً, هنوز, و, را, است, ها, هذا, هذه, الأول, الأولى, الثاني, الثانية, الأخير, نقدا, نقدًا, تحويل, و, تم, قد, है, हैं, हो, चुका, गया, पहला, पहली, दूसरी, अंतिम, नकद, और, को, में, אתה, שלך, 您, 我们, 本次, 本, 现金, 转账, 已, 还, 款, 了, お, ご, 様, 済み, 済, 現金, 振込, 今回, 前回, が, は, を, に, 이미, 현금, 카드, 이번, 은, 는, 이, 가, 을, 를"
         ", jan, january, feb, february, mar, march, apr, april, may, jun, june, jul, july, aug, august, sep, sept, september, oct, october, nov, november, dec, december, monday, tuesday, wednesday, thursday, friday, saturday, sunday, mon, tue, wed, thu, fri, sat, sun, januar, februar, märz, mai, juni, juli, oktober, dezember, montag, dienstag, mittwoch, donnerstag, freitag, samstag, sonntag, janvier, février, mars, avril, juin, juillet, août, septembre, octobre, novembre, décembre"
         ", enero, febrero, marzo, abril, mayo, junio, julio, agosto, septiembre, octubre, noviembre, diciembre, gennaio, febbraio, aprile, maggio, giugno, luglio, settembre, ottobre, dicembre, janeiro, fevereiro, março, maio, junho, julho, setembro, outubro, novembro, dezembro, januari, februari, maart, mei, augustus, stycznia, lutego, marca, kwietnia, maja, czerwca, lipca, sierpnia, września, października, listopada, grudnia, ocak, şubat, mart, nisan, mayıs, haziran, temmuz, ağustos, eylül, ekim, kasım, aralık"
         ", mac, ogos, disember, agustus, desember, maret, января, февраля, марта, апреля, мая, июня, июля, августа, сентября, октября, ноября, декабря, st, nd, rd, th, no, nr, percent, prozent, persen, peratus, درصد, प्रतिशत, день, week, weeks, day, days, month, months, 月, 日, 年, 월, 일",
}
_EAST = r"\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af"
_WORD = re.compile(rf"[{_EAST}]|(?:(?![{_EAST}])(?:[^\W\d_]|[\u0900-\u0963\u064b-\u0652\u0301]))+")
_MEANING = {}
for _code, _words in _WORDS.items():
    for _word in _words.split(","):
        _MEANING.setdefault("".join(_WORD.findall(_word)).casefold(), _code)
# Words with many endings, where no entry fits.
_STEMS = (
    ("g", re.compile(r"вн[её]с[её]н\w*|получен\w*|[оу]плачен\w*|сплачен\w*|отриман\w*|za?płacon\w*|wpłacon\w*|otrzyman\w*|opłacon\w*|(?:in)?betal[dt]\w*|mottag\w*|zaplacen\w*|přijat\w*|plătit\w*|primit\w*|befizet\w*|ש?שולמ\w*|(?:an|ein|voraus)?gezahlt\w*|bezahlt\w*|erhalten\w*|geleistet\w*|eingegangen\w*")),
    ("d", re.compile(r"\w*anzahlung(?:en)?|аванс\w*|задат\w+|завдат\w+|пр?едоплат\w*|zaliczk\w+|depozyt\w*")),
    ("o", re.compile(r"\w*rabatt|\w*korting|rabat\w{0,3}|скидк\w*|знижк\w*|zniżk\w*|indirim\w{0,2}")),
)
_LONGEST = 8       # words in the longest entry, or signs in a language that writes without spaces


def codes(name, language=""):
    """The meanings of the words of a name as one string of letters, with ? for a word that has nothing to do with paying."""
    words, found, place = [word.casefold().replace("\u0307", "") for word in _WORD.findall(name)], [], 0
    while place < len(words):
        for end in range(min(place + _LONGEST, len(words)), place, -1):
            code = _MEANING.get("".join(words[place:end]))
            if code:
                break
        if language[:2] == "pt" and end == place + 1 and re.fullmatch("pag[oa]s?", words[place]):       # "Segundo pago" is a payment in Spain, and in Portugal "pago" is paid
            code = "g"
        found.append(code or next((code for code, stem in _STEMS if stem.fullmatch(words[place])), "?"))
        place = end
    return "".join(found)


# A percentage with the word that takes it off, on either side: "10% off", "less 10%", "remise de 10 %", "%10 indirimli".
_OFF = "|".join([*sorted(map(re.escape, filter(None, _WORDS["o"].split(", "))), key=len, reverse=True), r"\w*rabatt\w{0,2}", r"\w*korting", r"rabat\w{0,3}", r"скидк\w*", r"знижк\w*", r"zniżk\w*", r"indirim\w{0,3}",
                 r"discounted|reduced|cheaper|reduziert|ermäßigt|günstiger|rebajad[oa]s?|réduit\w*|scontat[oaie]|zľav\w*|slev\w*|zlev\w*|تخفیفی"])
SHARE = r"(?:\d+(?:[.,٫]\d+)?\s*(?:[%٪]|(?:per ?cent|prozent|por ?cien(?:to)?|por ?cento|pour ?cent|per ?cento|procent|persen|peratus|процент\w*)\b|درصد|بالمئة|بالمائة|प्रतिशत|فیصد)|[%٪]\s*\d+(?:[.,٫]\d+)?)"
_LINK = r"(?:(?:with|after|at|by|a|an|the|our|your|now|mit|nach|einem|dem|unserem|con|después de|tras|un|una|el|del|avec|après|une|la|com|depois de|um|dopo|met|na|een|po|z|med|efter|dengan|selepas|setelah|со|с|после|ile|sonra|với|sau|با|بعد از|پس از|بعد|مع)\s+)"
_REDUCED = re.compile(rf"(?<![^\W\d_])(?P<lead>{_LINK}{{0,3}})(?:(?P<first>{_OFF})(?![^\W\d_])(?:[\s:,(]*(?:(?:of|de|von|di|da|van|på|sebanyak|sebesar|um|by)\s+)?)|(?P<minus>[-−–]\s?))?(?P<share>{SHARE})(?:\s*(?:(?:de|di|d['’]|of|ein|the)\s*)?(?P<last>{_OFF})(?![^\W\d_]))?", re.IGNORECASE)
_DONE = re.compile(r"\b(?:after|already|nach|bereits|schon|après|déjà|después|tras|ya|dopo|già|depois|já|na|al|reeds|po|już|efter|selepas|setelah|sudah|telah|после|уже|sonra|sau|đã)\b|بعد|پس از|قبلا|بالفعل|के बाद|पहले से", re.IGNORECASE)


_LESS = re.compile(r"less|off|minus|abzüglich|abzgl|moins|menos|meno|tolak|минус|منهای|ناقص", re.IGNORECASE)


class Reduction:
    """A percentage that is taken off, and the words around it. ``done`` says that the price beside it holds it already."""

    def __init__(self, text, found):
        self.share, self.words = found["share"], text[found.start():found.end()].strip(" ,;:(-–—")
        self.percent = float(re.search(r"\d+(?:[.,٫]\d+)?", plain_digits(self.share))[0].replace(",", ".").replace("٫", "."))
        self.before, self.behind = text[:found.start()].rstrip(), text[found.end():].lstrip()
        self.noun = bool(found["first"]) and not _LESS.fullmatch(found["first"]) and bool(re.search(r"[^\W\d_]\Z", self.before)) and not found["lead"]       # "Chairs discount 10%"
        self.done = bool(_DONE.search(found["lead"]) or _DONE.search(self.behind[:24]) or INCLUDED.search(text))

    def rest(self):
        """The text without the reduction."""
        before, behind = self.before.rstrip(" ,;،؛(–—-"), self.behind
        if self.before.endswith("(") and behind.startswith(")"):
            behind = behind[1:]
        elif self.before.count("(") > self.before.count(")") and before.count("(") == before.count(")"):       # "(10% off, six of them)"
            before += " ("
        return re.sub(r"\(\s*[,;]?\s*\)", "", f"{before}{'' if not behind or re.match(r'[:,;،؛).]', behind) else ' '}{behind}").strip(" ,;،؛")


def reduction(text):
    """Find "10% off" and the like in a text. None when a percentage is a tax, a deposit or part of a name."""
    for found in _REDUCED.finditer(plain_digits(text)):
        if (found["first"] or found["last"] or found["minus"]) and 0 < float(re.search(r"\d+(?:[.,٫]\d+)?", found["share"])[0].replace(",", ".").replace("٫", ".")) < 100:
            return Reduction(text, found)
    return None


_BY = re.compile(r"\bbei (?:\w+er |vor)?(?:zahlung|barzahlung|vorkasse|abholung|abnahme)\b|\b(?:for|with) (?:cash|prompt|early|immediate) payment\b|\bpour (?:un |tout )?(?:paiement|règlement) (?:comptant|immédiat|anticipé)|\bpor (?:pago|pagar) (?:al contado|en efectivo|anticipado)|\bfor cash\b|\b(?:si|se)\s+(?:(?:vous|usted|lei|você|o cliente)\s+)?(?:pag|pay|règl|sald|abon)\w*|\w+s[ea]n[iı]z\b|\bpagando\b|\bpagamento (?:à vista|immediato|in contanti)|(?:देने|करने|भुगतान) पर|現金(?:払い)?(?:なら|で)", re.IGNORECASE)


def conditional(text, language=""):
    """Say whether a discount in a sentence holds only for somebody who pays early or in a certain way."""
    text = text if language[:2] == "nl" else re.sub(r"\bals\b", " ", text, flags=re.IGNORECASE)       # "Als Stammkundin" is no condition in German
    return any(pattern.search(text) for pattern in (_IF, _WITHIN, _EARLY, _BY))


# What a line says about the bill without being a part of it. Each kind has its reason, which the message to the author names.
_BESIDE = [
    ("it is a price nobody pays here", re.compile(
        r"\W*(?:(?:usual|usually|normal|normally|regular|regularly|list|original|old|full)(?: price| rate| cost)?\W*\Z|(?:instead of|was|before)\W*\Z|you save|(?:your )?savings?\W*\Z|(?:normalpreis|listenpreis|regulärer preis|statt|normalerweise|sie sparen|ihre ersparnis|ersparnis)\W*\Z"
        r"|(?:prix (?:normal|habituel|public)|au lieu de|vous économisez|économie)\W*\Z|(?:precio (?:normal|habitual)|en lugar de|en vez de|antes|(?:usted )?ahorra|ahorro)\W*\Z|(?:prezzo (?:normale|di listino)|invece di|risparmi[oa]?)\W*\Z|(?:preço normal|em vez de|economia|você economiza)\W*\Z"
        r"|(?:normale prijs|in plaats van|u bespaart)\W*\Z|(?:cena regularna|zamiast|oszczędzasz)\W*\Z|(?:normal fiyat|yerine|kazancınız)\W*\Z|(?:harga (?:normal|biasa|asal)|hemat|jimat|anda (?:jimat|hemat))\W*\Z|(?:обычная цена|вместо|вы экономите|экономия)\W*\Z"
        r"|(?:قیمت (?:عادی|اصلی)|به جای|صرفه جویی)\W*\Z|(?:السعر (?:الأصلي|العادي)|بدلا من|توفير)\W*\Z|(?:原价|平时价|节省)|(?:通常価格|定価)|(?:정가|원가|절약))", re.IGNORECASE)),
    ("the notes say that it is not included", re.compile(
        r"\W*(?:not (?:yet )?(?:included|in the price|part of)|excluded|does not include|nicht (?:enthalten|inbegriffen|inklusive|im preis)|non (?:inclus|compris)\w*|no (?:incluid[oa]s?|incluye)|non (?:inclus|compres)\w*|não (?:incluíd[oa]s?|inclui)|niet (?:inbegrepen|inclusief)|nie (?:zawiera|obejmuje|wliczon\w*)|dahil değil|fiyata dahil değil"
        r"|(?:tidak|belum) termasuk|не (?:включено|входит|включая)|không bao gồm|chưa bao gồm|ingår (?:inte|ej)|ikke inkluderet|شامل نیست|شامل نمی|غير (?:شامل|مشمول)|शामिल नहीं|不包括|不包含|含まれ(?:ない|ません)|別途|불포함|미포함)", re.IGNORECASE)),
    ("it is a part of the amounts above", re.compile(
        r"\W*(?:of (?:which|that)|thereof|including|incl\.?|davon|darin|dont|de (?:los|las) cuales|incluye|di cui|dos quais|waarvan|w tym|bunun|termasuk|di antaranya|в том числе|из них|trong đó|varav|heraf|hvorav|z toho|از این مبلغ|منها|इसमें से|其中|うち|이 중)\b(?=.*\w)", re.IGNORECASE)),
]
# A fee that somebody pays only when something happens, or that is charged now. Only the author knows.
_PENALTY = re.compile(
    r"\b(?:late (?:payment )?(?:fee|charge|penalty|interest)s?|penalty(?: fee)?|cancell?ation (?:fee|charge)s?|no[- ]show(?: fee)?|reminder fee|verzugs\w+|mahngebühr(?:en)?|storno\w*|pénalités? de retard|frais d['’ ]annulation|recargo por (?:mora|retraso)|penali(?:zación|tà|dade)\w*|(?:gastos|cargo) de cancelación|mora|multa|penale"
    r"|(?:taxa|multa) de cancelamento|boete|aanmaningskosten|annuleringskosten|kara umowna|opłata za (?:opóźnienie|anulowanie)|odsetki|gecikme (?:ücreti|faizi|cezası)|iptal ücreti|denda(?: keterlambatan)?|caj lewat(?: bayar)?|пеня|штраф|неустойка|phí (?:trễ hạn|hủy))\b|جریمه|دیرکرد|غرامة|विलंब शुल्क|滞纳金|違約金|違约金|延滞|キャンセル料|연체료|위약금|취소 수수료", re.IGNORECASE)
_IF = re.compile(
    r"\b(?:if|unless|in case|when paid|only when|falls|wenn|sofern|bei (?:bedarf|absage|storno\w*|verzug|zahlung|barzahlung)|en cas|s['’]il|jika|kalau|apabila|sekiranya|если|при (?:отмене|оплате|просрочке)|eğer|halinde|durumunda|nếu|jeśli|w razie|indien|om du|hvis|pokud|jos)\b"
    r"|(?:\A|[,;(]\s*|\d\S*\s+(?:€\s+)?)(?:si|se|als)\s|اگر|در صورت|إذا|في حال|यदि|अगर|如果|若|如需|場合|もし|만약|시(?=\W*\Z)", re.IGNORECASE)
_WITHIN = re.compile(r"\b(?:within|innerhalb|innert|binnen|sous|dans les|dentro de|en (?:los )?\d+ días|entro|em até|w ciągu|içinde|dalam(?: tempoh| waktu)?|в течение|trong vòng|inom|inden)\b|ظرف|طی|خلال|के भीतर|以内|내에|이내", re.IGNORECASE)
_AFTER = re.compile(r"\b(?:after|nach|après|después de|tras|dopo|após|depois de|na|po|sonra|setelah|selepas|после|sau|per (?:day|week|month)|pro (?:tag|woche)|par jour)\b|بعد|के बाद|之后|後|후", re.IGNORECASE)
_EARLY = re.compile(r"\b(?:early[- ](?:payment|bird)|prompt[- ]payment|cash discount|skonto|escompte|pronto pago|pronta cassa|pagamento (?:antecipado|anticipato)|contant\w*|betalingskorting|erken ödeme|bayaran awal|раннюю оплату|kassarabatt|kontantrabat)\b|زودهنگام|الدفع المبكر|提前付款|早期支払", re.IGNORECASE)
_ON_TOP = re.compile(r"\W*(?:plus|add|zzgl|zuzüglich|más|più|mais|en sus|artı|ditambah|плюс|cộng)\b|\+", re.IGNORECASE)
_SKONTO = re.compile(r"\W*(?:skonto|escompte|cash discount)\b", re.IGNORECASE)       # these are often given at once as well
_OF = re.compile(r"\A\W*\w+\s+(?:de|du|des|del|della|dei|delle|dello|di|do|da|dos|das)\s", re.IGNORECASE)
# "Extra hours" are work that was done; only what somebody may still choose stays out of the sum.
OPTIONAL = re.compile(
    r"\b(?:optional(?:ly|e[rsn]?)?|options|en option|as an option|if (?:you )?(?:like|want(?:ed)?|needed|required|desired)|on request|auf wunsch|nach wunsch|bei bedarf|alternativ\w*|optionnel(?:le)?s?|au choix|si besoin|opcional(?:es|nie)?|si (?:lo )?(?:desea|quiere)|facoltativ[oaie]|a richiesta|opzionale|opcionais|a pedido"
    r"|optioneel|optionele|op verzoek|naar wens|opcjonaln\w*|na życzenie|do wyboru|opsional|pilihan(?=\W*\Z|\s*[:)])|jika (?:perlu|mau)|kalau mahu|isteğe bağlı|opsiyonel|дополнительно|по желанию|опционально|tùy chọn|valfri\w*|valgfri\w*|volitelně|valinnainen|választható)\b"
    r"|\A\W*options?\W*(?:\Z|[A-Z\d]\b)|\(\s*options?\s*\)|\boption\W*\Z|اختیاری|دلخواه|در صورت تمایل|اختياري|वैकल्पिक|可选|選択|オプション|선택", re.IGNORECASE)
_RATES = re.compile(
    r"\W*(?:(?:hourly|daily|day|our|my|your|standard|normal) )*rates?\W*\Z|\W*(?:hourly|daily)\W*\Z|\W*(?:extra|additional|further|each (?:extra|additional|further)|every (?:extra|additional|further)|overtime|jede weitere|weitere|zusätzliche) (?:hour|day|stunde|person|tag)\W*\Z"
    r"|\W*(?:stundensatz|tagessatz|stundenlohn|tarifa(?: por hora)?|precio por hora|hora extra|tarif(?: horaire)?|taux horaire|heure supplémentaire|tariffa(?: oraria)?|ora extra|valor (?:da|por) hora|uurtarief|extra uur|stawka(?: godzinowa)?|saat ücreti|ek saat|tarif per jam|kadar sejam|ücret|ставка|дополнительный час|giá mỗi giờ)\W*\Z|\W*(?:نرخ|دستمزد ساعتی|أجر الساعة|سعر الساعة)\W*\Z", re.IGNORECASE)
_MORE = re.compile(
    r"\b(?:surcharge|service(?: charge| fee)?|gratuity|tips?|mark-?up|handling|supplement|zuschlag|\w+zuschlag|aufschlag|bedienung|trinkgeld|supplément|majoration|pourboire|recargo|propina|suplemento|servicio|maggiorazione|supplemento|mancia|servizio|acréscimo|sobretaxa|gorjeta|serviço|toeslag|fooi|dopłata|narzut|napiwek|ek ücret|zam|bahşiş|servis|biaya (?:layanan|tambahan)|caj (?:perkhidmatan|tambahan)|tambahan"
    r"|наценка|надбавка|чаевые|обслуживание|phụ (?:phí|thu)|phí (?:dịch vụ|phục vụ))\b|سرویس|انعام|کارمزد|رسوم الخدمة|خدمة|सेवा शुल्क|服务费|サービス料|手数料|봉사료|서비스", re.IGNORECASE)
# Who gets a discount. "Family discount" is one on the whole bill, also when a line of it is called "Family portrait".
_WHO = re.compile(r"(?:friends?|famil\w*|school|schul\w*|student\w*|senior\w*|members?|mitglied\w*|loyal\w*|neighbou?rs?|regular|customers?|kunden?|stamm\w*|staff|early|bird|christmas|winter|summer|spring|autumn|holiday|weekend|first|new|time|special|volume|quantity|bulk|mengen\w*|treue\w*|amis?|amistad|fidélité|clients?|clientes?|family|teachers?|nurses?|club|online|cash|web|launch|season\w*|package|bundle|combo)", re.IGNORECASE)


class Name:
    """What a line is. ``kind``: work, paid, due, sum, net, within, off, more, tax, aside or beside. ``why`` says why it stays out of the sum, ``unsure`` what else it may be."""

    def __init__(self, kind, why="", unsure=""):
        self.kind, self.why, self.unsure = kind, why, unsure


def judge(name, rest="", language=""):
    """Say what a line of a bill is, from its name and what stands behind it."""
    said = _judge(name, rest, language)
    if said.unsure and re.match(r"[^\w%]*[-−–][^\w%]*\d", plain_digits(rest)):       # the minus sign answers the question
        return Name({"payment": "paid", "due": "paid", "off": "off"}.get(said.unsure, said.kind))
    return said


def _judge(name, rest, language):
    plain = plain_digits(rest)
    bare = re.sub(r"[(（][^()（）]*[)）]", " ", name).strip() or name
    whole, said = f"{name} {rest}", codes(bare, language)
    core, closed = said.replace("f", ""), "?" not in said
    weak = "m" in core and not set(core) - set("mwq")
    core = core.replace("m", "t")
    behind = codes(re.sub(r"\d", " ", name[len(bare):] if name.startswith(bare) else "") + " " + rest, language)
    minus = bool(re.match(r"[^\w%]*[-−–][^\w%]*\d", plain))
    percent = bool(re.search(r"\d\s*[%٪]|[%٪]\s*\d", plain_digits(whole)))
    tax = TAX.search(bare)
    minus_word = re.match(r"\W*(?:less|minus|abzüglich|abzgl|moins|menos|meno|tolak|минус)\b", bare, re.IGNORECASE)
    off = is_discount(bare) and not (minus_word and not closed and not is_discount(bare[minus_word.end():])) or re.match("f*oq", said) or closed and bool(re.search("[oc]", core)) and not re.search("[dpa]", core) or percent and "o" in core and not tax

    if off and not minus and re.match(r"f*[tnm][^wio]*[wif]+o", said):       # "Total after discount" is a sum, and "Total discount" is not
        return Name("sum")
    maybe = _WITHIN.search(whole) or _IF.search(whole)
    if off and (_EARLY.search(whole) and (maybe or not _SKONTO.match(bare)) or percent and maybe):
        return Name("beside", "it holds only for somebody who pays early or in a certain way")
    if _PENALTY.search(bare) and not off:
        if _IF.search(whole) or _WITHIN.search(whole) or _AFTER.search(whole):
            return Name("beside", "it is paid only when that happens")
        return Name("work", unsure="penalty")
    if _IF.search(whole) and not minus and "g" not in core + behind:
        return Name("beside", "it is paid only when that happens")
    for why, pattern in _BESIDE:
        if pattern.match(bare) and not (why.startswith("it is a part") and ("t" in core or minus)):
            return Name("within" if tax else "beside", why)
    if closed and "b" in core and not set(core) & set("dpgut"):
        return Name("beside", "it is what there is to spend")
    if OPTIONAL.search(whole):
        return Name("beside", "it is optional")
    if re.search(r"\d\S*\s+(?:\S\s+)?extra\W*\Z", plain, re.IGNORECASE):       # "Weekend visits: $40 extra"
        return Name("work", unsure="penalty")

    if tax or closed and "x" in core:
        if re.search("[t]", core):
            return Name("sum")
        if percent and _ON_TOP.match(bare):
            return Name("tax")
        if "i" in core or "e" in core or "n" in core:
            return Name("within" if "i" in core else "net")
        if closed or percent:
            return Name("tax")
    if closed and "n" in core and not re.search("[dpaguo]", core):
        return Name("sum" if "t" in said else "net")

    paying = re.search("[dpa]", core)
    if "r" in core and (closed or core[0] == "r") and "g" not in core + behind:
        return Name("aside", "it is given back later")
    if "g" in core:
        if closed or re.match("g[wq]", said) or "d" in core and re.search("g[wq]*\\Z", core):
            return Name("paid")
        if re.search("g[wq]*\\Z", core) and core[0] != "g" and not re.search(r"\bby (?:us|me)\b", bare, re.IGNORECASE):       # "Sarah paid", "Saal bezahlt"
            return Name("paid", unsure="" if minus else "paid")
    if closed and weak:
        return Name("net")
    if closed and "t" in core and not re.search("[da]", core) and "o" not in core:       # "Payment amount" is as much a sum as "Amount due"
        return Name("due" if "u" in core else "sum")
    if paying and (closed or core[-1] == "d") or re.match("f*[dpa]f*w|f*[dp]f*q", said):
        if "g" in behind or minus or core[0] == "o" and "d" in core:       # "Less deposit"
            return Name("paid")
        if re.search(r"\b(?:on|vom|from|du|del|dal|van|от|z)\W*\d(?!\d*[.,]?\d*\s?[%٪])", plain_digits(name), re.IGNORECASE):       # "Anzahlung vom 3. Mai"
            return Name("paid", unsure="paid")
        return Name("due" if "u" in core and "d" not in core else "aside")
    if closed and minus and not set(core) - set("wq"):       # "Bank transfer: -$40"
        return Name("paid")
    if closed and "u" in core:
        return Name("due")
    if re.match("f*uf*w", said):       # "Balance on completion", "Rest nach Abschluss"
        return Name("due")
    if off and re.match(r"f*oqf*\?", said) and _OF.search(bare) and not minus and not percent and goal(bare):       # "Réduction du bruit", "Remise des clés"
        return Name("work", unsure="off")
    if off:
        return Name("off", unsure="early" if _EARLY.search(bare) else "voucher" if "c" in core and "o" not in core and not minus else "")
    if percent and _MORE.search(bare):
        return Name("more")
    if _RATES.match(bare):
        return Name("aside", "it is a price for one")
    if re.search("d|^aq", core):       # "Deposit box" may be sold, and "Deposit hall" may be a payment
        return Name("work", unsure="payment")
    if minus_word:
        return Name("work", unsure="off")
    if core[-1:] == "u" and len(core) > 1 and re.search(r"\b(?:due|to pay|owed|outstanding|balance|restbetrag|restzahlung|à payer|pendiente|saldo|solde)\W*\Z", bare, re.IGNORECASE):       # "Wedding balance"
        return Name("work", unsure="due")
    return Name("work")


# "5% off the whole order" and "auf alles" are for everything.
_ALL = re.compile(r"(?:all\w*|everything|whole|entire|complete|order|total|bill|invoice|quote|work|job|rest|because|ganz\w*|gesamt\w*|auftrag|bestellung|rechnung\w*|weil|todo|toda|todos|todas|pedido|presupuesto|factura|porque|tout\w*|ensemble|commande|devis|parce|tutto|tutta|ordine|preventivo|perché|tudo|encomenda|orçamento|alles|bestelling|omdat"
                  r"|semua|seluruh|keseluruhan|pesanan|tempahan|kerana|karena|sebab|auf|off|the|and|und|con|los|las|les|des|for|your|our|per|bei|sur|del|der|die|das|den|dem|wszystko|całość|zamówienie|весь|всё|все|заказ|hepsi|tüm|tümü|sipariş|tất|cả|همه|کل|سفارش|الكل|كل|الطلب|सभी|पूरे)", re.IGNORECASE)


def goal(name):
    """The words that say what a discount is for: "Logo" in "Logo discount", nothing in "Family discount"."""
    words = [word for word in re.findall(rf"[{_EAST}]{{2,}}|[^\W\d_]{{3,}}", name) if set(codes(word)) == {"?"} and not _ALL.fullmatch(word)]
    return "" if any(_WHO.fullmatch(word) for word in words) else " ".join(words)


# Lists of costs ---------------------------------------------------------------------------------------------

_LEFT_WORDS = re.compile(
    r"\W*(?:(?:still|money|what is|we have|we['’]ve got|noch|nog|es|il|nos|ci|encore|ancora|ainda|masih|ещё|còn|jeszcze|elde|bajet|budget|sisa|uang|wang|under) )*"
    r"(?:left(?: over)?|spare|remaining|remainder|over|free|unspent|under budget|reserve|buffer|cushion|übrig|rest|restbudget|bleib(?:t|en)(?: übrig)?|frei|puffer|reserve|reste|restant|marge|quedan?|sobra[nm]?|sobrante|resto|restante|restan?|restano|rimane|rimangono|avanza|avanzo|avanzano|restam|blijft over|resterend"
    r"|zostaje|zostało|pozostaje|pozostało|reszta|zapas|kalan|kalır|artan|sisa(?: (?:uang|anggaran|budget))?|masih ada|baki(?: bajet)?|lebihan|tinggal|осталось|остаток|остаётся|остается|запас|còn(?: lại| dư)?|dư|kvar|tilbage|igjen|zbývá|zbude|zostáva|jäljellä|marad|preostaje|ostaje|rămân|остава)\W*\Z"
    r"|\W*(?:باقی|مانده|باقی[ \u200c]?مانده|می[ \u200c]?ماند|اضافه|المتبقي|الباقي|يتبقى|متبقي|बाकी|शेष|बचे|बचा(?: हुआ)?|बचत|剩余|剩下|结余|还剩|残り|残金|残額|余り|남은 돈|남음|잔액|남은 금액|نچ گئے)\W*\Z", re.IGNORECASE)


def is_budget(name):
    """Say whether a line in a list of costs says what there is to spend."""
    said = codes(name).replace("f", "")
    return "b" in said and not set(said) & set("?gdp") and not is_left(name)


def is_left(name):
    """Say whether a line says what remains of the money."""
    return bool(_LEFT_WORDS.match(name))


def beside_costs(name):
    """Say whether a line in a list of costs is none: "Already paid", "Still to pay", "Left". But "Paid parking" is a cost."""
    said = codes(name)
    core = said.replace("f", "")
    if core in ("t", "m", "p", "d", "") or "?" in core and not re.match("[gu]f*w", said) or re.fullmatch("[tmqwn]*", core):
        return False
    return bool(re.search("[gu]", core)) or is_left(name)


# Prices for one ---------------------------------------------------------------------------------------------

_ONE = (r"(?:(?:an?|per|every|each|ea|apiece|piece|pro|je|pr\.?|par|por|cada|c/u|al|alla?|la|le|il|à|setiap|tiap|mỗi|за|в|на|na|za)\b|(?:de )?l['’]|all['’]|chacune?s?|pièce|ciascun[oa]|cadaun[oa]|se(?:biji|buah|orang|jam|hari|minggu|bulan|unit|meter|batang|helai|keping|pasang|tahun)\b|satu\b|tanesi|adedi|adet başı|saat(?:i|lik)|gün(?:ü|lük|lüğü)|ay(?:lık|lığı|da|ı)\b|yıllık|kişi başı|stuk\b"
        r"|hourly|daily|weekly|monthly|yearly|annually|a (?:month|week|year)|mensuel\w*|mensual\w*|monatlich|mtl\b|im (?:monat|jahr|quartal)|jährlich|wöchentlich|täglich|mensa(?:l|is)|mensil[ei]|maandelijks|jaarlijks|miesięcznie|rocznie|tygodniowo|ежемесячно|ежегодно|anuale?s?|annuel\w*|annuo|một (?:cái|chiếc|giờ|tháng|ngày)|styck\b|st\b|stk\b|kus\b|kpl\b|db\b|kom\b|bucata\b"
        r"|هر|در|برای هر|فی|دانه|عددی|نفری|ساعتی|متری|روزی|روزانه|هفته‌?ای|ماهی|ماهانه|ماهیانه|سالی|سالانه|لكل|للـ?|في ال|شهري|سنوي|प्रति|हर|每|毎|月額|年額|개당|시간당|월(?=\s*\d)|월\b)")
_RATE = re.compile(rf"\A(?:/|{_ONE})", re.IGNORECASE)
_BEFORE = re.compile(r"\A\s*(?:@|(?:zu )?je\b|à\b|a\b|at\b|(?:for |per |pro )?each(?: at| for)?:?\s|po\b|по\b|tanesi|adedi|saat(?:i|lik)|gün(?:ü|lük|lüğü)|ay(?:lık|lığı|da)\b|yıllık|monthly\b|yearly\b|weekly\b|hourly\b|daily\b|monatlich|jährlich|im (?:monat|jahr|quartal)|هر (?:کدام|یک|عدد|ساعت|ماه)|برای هر|دانه[ \u200c]?ای|عددی|نفری|ساعتی|روزی|ماهی|ماهانه|لكل|प्रति|हर"
                     r"|每[\u3400-\u9fff]{0,3}|毎[\u3400-\u9fff]{0,2}|1[\u3040-\u30ff\u3400-\u9fff]{1,2}|月額|年額|개당|시간당|1[\uac00-\ud7af]{1,2}당|월\s?(?=\d))\s*(?=\D{0,4}\d)", re.IGNORECASE)
_AGAIN = re.compile(r"month|year|week|quarter|monat|jahr|woche|quartal|mtl|jährl|wöchentl|mois|mensuel|annuel|\ban\b(?!\s\w)|semaine|mes(?:\b|e)|mensual|mensil|mensa|año|anual|anno|annuo|semana|settimana|mês|ano\b|maand|jaar|miesi|roczn|rok|tygod|bulan|tahun|minggu|\bay(?:l|d|ı|\b)|yıl|hafta|месяц|месяч|год|недел|tháng|năm|tuần|ماه|سال|هفته|شهر|سنو|سنة|أسبوع|महीन|साल|हफ्त|माह|月|年|周|週|월|년|주", re.IGNORECASE)


def is_rate(unit):
    """Say whether words behind an amount make it a price for one: "per hour", "each". But "for 3 nights" does not."""
    return bool(_RATE.match(unit))


def each(text):
    """Take a word such as "je", "each" or "monthly" away that stands before an amount. Returns (word, the rest)."""
    found = _BEFORE.match(plain_digits(text))
    return (text[:found.end()].strip(), text[found.end():]) if found else ("", text)


def comes_again(text):
    """Say whether a price is paid again and again, such as every month."""
    return bool(_AGAIN.search(text))
