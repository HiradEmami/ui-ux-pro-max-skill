"""The finished example of every starter page in Malay. See ``template_starter_examples``."""


EXAMPLES_MS = {
    "business": {
        "site": {"name": "[nama anda]", "button": {"label": "Hubungi kami", "link": "#contact"}, "footer": "[nama anda], [bandar]"},
        "title": "Pulang lewat? Kucing anda tetap makan tepat pada masanya.",
        "text": "Seorang penjaga yang sama setiap kali, dan sekeping gambar selepas setiap lawatan.",
        "buttons": [{"label": "Tempah lawatan pertama, percuma", "link": "#contact"}, {"label": "Lihat harga", "link": "#prices"}],
        "note": "Tiada kontrak. Berhenti bila-bila masa.",
        "sections": [
            {"type": "prices", "menu": "Harga", "title": "Tiga pilihan, harga yang jelas", "items": [
                {"title": "Lawatan ringkas", "price": "[harga]", "unit": "30 minit", "text": "Makanan, air bersih dan bekas pasir yang dicuci.", "icon": "clock"},
                {"title": "Lawatan penuh", "price": "[harga]", "unit": "1 jam", "text": "Semua dalam lawatan ringkas, serta masa untuk bermain dan menyikat bulu.", "strong": True, "badge": "Paling lama"},
                {"title": "Jaga semasa cuti", "price": "[harga]", "unit": "sehari", "text": "Dua lawatan sehari sepanjang anda tiada di rumah.", "icon": "home"}]},
            {"type": "steps", "menu": "Caranya", "title": "Cara bermula", "items": [
                {"title": "Kita berjumpa, percuma", "text": "Kami datang ke rumah, berkenalan dengan kucing anda dan bertanya tentang kesihatan, makanan dan tabiatnya."},
                {"title": "Cuba satu lawatan", "text": "Anda masih di rumah, jadi kucing anda tidak terkejut."},
                {"title": "Anda pilih harinya", "text": "Beritahu kami selewat-lewatnya malam sebelumnya jika hari berubah."}]},
            {"type": "questions", "menu": "Soalan", "title": "Soalan lazim", "items": [
                ["Bagaimana kalau kucing saya sakit?", "Kami terus menelefon anda, dan membawanya ke klinik pilihan anda jika anda setuju."],
                ["Siapa yang simpan kunci saya?", "Hanya penjaga anda sendiri. Kunci ditanda dengan nombor, bukan alamat anda."]]},
            {"type": "contact", "menu": "Hubungi", "title": "Ceritakan tentang kucing anda", "text": "Nama, umur dan hari yang anda perlukan sudah cukup untuk bermula.",
             "button": {"label": "Hantar mesej", "link": "[e-mel]"},
             "items": [["Telefon", "[telefon]"], ["Kawasan", "[taman atau bandar yang anda liputi]"], ["Waktu", "[hari dan masa]"]]},
        ],
    },
    "product": {
        "site": {"name": "[nama produk]", "footer": "[nama produk]"},
        "title": "Tahu apa yang ada dalam peti sejuk sebelum membeli-belah",
        "text": "Imbas resit sekali sahaja. Aplikasi menyimpan senarainya, memberi amaran tiga hari sebelum makanan rosak, dan mencadangkan hidangan daripada apa yang tinggal.",
        "buttons": [{"label": "Jadi penguji pertama", "link": "#contact"}, {"label": "Lihat caranya", "link": "#steps"}],
        "sections": [
            {"type": "cards", "menu": "Ciri", "title": "Kurang membazir, kurang pening kepala", "items": [
                {"title": "Satu gambar, semua barang", "text": "Ambil gambar resit. Tidak perlu menaip.", "icon": "camera"},
                {"title": "Amaran tepat pada masanya", "text": "Tiga hari sebelum tarikh luput, anda menerima satu mesej pendek.", "icon": "clock"},
                {"title": "Masak daripada lebihan", "text": "Pilih dua bahan yang perlu dihabiskan, dan dapatkan resepinya.", "icon": "cup"}]},
            {"type": "steps", "menu": "Caranya", "title": "Siap dalam dua minit", "items": [
                {"title": "Imbas resit hari ini", "text": "Aplikasi membaca setiap barang dan menganggar berapa lama ia tahan."},
                {"title": "Betulkan yang salah", "text": "Ketik satu barang untuk mengubahnya. Aplikasi akan ingat untuk kali seterusnya."},
                {"title": "Masak, tanda, siap", "text": "Apa yang sudah digunakan hilang sendiri daripada senarai."}]},
            {"type": "compare", "menu": "Perbandingan", "title": "Kenapa tidak guna kertas sahaja?", "columns": ["Aplikasi ini", "Senarai kertas", "Ingatan"], "pick": "Aplikasi ini", "rows": [
                ["Tahu apa yang anda beli", True, "Kalau ditulis", False], ["Beri amaran sebelum luput", True, False, False], ["Boleh tanpa telefon", False, True, True]]},
            {"type": "questions", "title": "Soalan yang selalu ditanya", "items": [
                ["Berapa harganya?", "[harga atau percuma]"],
                ["Di mana senarai saya disimpan?", "Dalam telefon anda. Tiada apa yang dikongsi kecuali anda sendiri yang berkongsi."]]},
            {"type": "contact", "title": "Cuba sebelum orang lain", "text": "Kami buka kepada kumpulan kecil dahulu dan membaca setiap maklum balas.",
             "button": {"label": "Minta jemputan", "link": "[e-mel]"}, "items": [["Berfungsi pada", "[telefon atau pelayar]"], ["Dibuka", "[tarikh]"]]},
        ],
    },
    "numbers": {
        "site": {"name": "Kedai Roti Aminah", "date": "9 hingga 15 Mac"},
        "title": "Minggu yang baik: jualan naik 8%, berkat hari Sabtu",
        "text": "Hari Sabtu sahaja membawa hampir satu perempat jualan minggu ini. Hanya roti rai yang turun.",
        "sections": [
            {"type": "numbers", "items": [
                {"label": "Jualan", "value": "RM4,860", "change": "Naik 8% berbanding minggu lepas", "trend": "good"},
                {"label": "Pesanan", "value": "312", "change": "Bertambah 21 berbanding minggu lepas", "trend": "good"},
                {"label": "Purata setiap pesanan", "value": "RM15.58", "change": "Lebih kurang sama"},
                {"label": "Roti tidak terjual", "value": "46", "change": "Bertambah 12 berbanding minggu lepas", "trend": "bad"}]},
            {"type": "chart", "title": "Jualan mengikut hari", "text": "Jumaat dan Sabtu menyumbang jualan paling banyak.", "kind": "columns", "unit": "RM", "highlight": "Sab", "total": True,
             "points": [["Isn", 480], ["Sel", 520], ["Rab", 610], ["Kha", 640], ["Jum", 890], ["Sab", 1120], ["Ahd", 600]]},
            {"type": "table", "title": "Empat barang minggu ini", "columns": ["Barang", "Terjual", "Jualan"], "bar": "Jualan", "rows": [
                ["Roti putih", 96, "RM768"], ["Roti gulung kayu manis", 142, "RM568"], ["Kek hari jadi", 11, "RM495"], ["Roti rai", 14, "RM98"]]},
            {"type": "points", "title": "Langkah seterusnya", "items": [
                "Bakar 20 lagi roti putih pada hari Sabtu. Semuanya habis sebelum pukul 11.", "Bakar roti rai dua hari seminggu sahaja, dan tanya siapa yang masih mahu.", "Cuba tawaran kopi dan roti pada hari Isnin, hari yang paling lengang."]},
            {"type": "chart", "title": "Dari mana pesanan datang", "kind": "share", "points": [["Di kedai", 214], ["Telefon", 61], ["Dalam talian", 37]]},
        ],
    },
    "report": {
        "site": {"name": "Pasukan sokongan", "date": "Suku ketiga", "footer": "Angka daripada sistem tiket. Peratusan dibundarkan."},
        "title": "Kami menjawab 27% lebih banyak tiket, dan masa menunggu tinggal separuh",
        "text": "Jawapan pertama kini mengambil 4 jam, bukan 9 jam. Halaman bantuan yang baharu menjawab soalan mudah, jadi ada masa untuk soalan yang sukar.",
        "sections": [
            {"type": "numbers", "items": [
                {"label": "Tiket dijawab", "value": "1,240", "change": "Naik 260 berbanding suku lepas", "trend": "good"},
                {"label": "Jawapan pertama", "value": "4 jam", "change": "5 jam lebih cepat", "trend": "good"},
                {"label": "Berpuas hati", "value": "91%", "change": "Tidak diukur sebelum ini"}]},
            {"type": "chart", "title": "Lebih banyak kerja, lebih cepat dijawab", "text": "Kedua-duanya bertambah baik serentak. Biasanya lebih banyak tiket bermakna jawapan lebih lambat.", "kind": "before-after",
             "series": ["Suku lepas", "Suku ini"], "points": [["Tiket dijawab", 980, 1240], ["Jam sebelum jawapan pertama", 9, 4]]},
            {"type": "text", "title": "Kenapa ia berjaya", "text": [
                "Pada bulan Julai kami menulis halaman bantuan untuk sepuluh soalan yang paling kerap. Pada bulan Ogos soalan itu berkurang satu pertiga.",
                "Masa itu digunakan untuk tiket tentang bayaran, yang memerlukan seorang petugas dan dahulu paling lama menunggu."]},
            {"type": "table", "title": "Jawapan pertama mengikut topik", "columns": ["Topik", "Tiket", "Jawapan pertama", "Status"], "states": {"Lambat": "bad", "Semakin baik": "warn", "Baik": "good"}, "rows": [
                ["Bayaran", 310, "7 jam", "Semakin baik"], ["Peranti rosak", 144, "11 jam", "Lambat"], ["Penghantaran", 402, "2 jam", "Baik"]]},
            {"type": "note", "title": "Mohon keputusan sebelum [tarikh]", "tone": "info", "text": "Bolehkah seorang petugas berpindah ke bahagian pembaikan peranti selama dua bulan? Itulah satu-satunya topik yang masih lambat."},
        ],
    },
    "explainer": {
        "site": {"name": "[subjek atau kelas]"},
        "title": "Air yang anda minum hari ini mungkin pernah menjadi awan",
        "text": "Air tidak pernah habis dan tidak pernah diam. Ia bergerak antara laut, langit dan daratan, berulang-ulang kali.",
        "sections": [
            {"type": "diagram", "title": "Perjalanan dalam empat langkah", "shape": "cycle", "picture": "water", "items": [
                {"title": "Sejatan", "text": "Matahari memanaskan laut, dan air naik sebagai wap."}, {"title": "Pemeluwapan", "text": "Di atas sana sejuk. Wap menjadi titisan halus: awan."},
                {"title": "Hujan", "text": "Titisan bergabung, menjadi berat lalu jatuh."}, {"title": "Kembali ke laut", "text": "Sungai dan air bawah tanah membawa air pulang."}]},
            {"type": "big", "value": "97%", "text": "daripada air di Bumi adalah masin. Sebab itulah air tawar yang sedikit itu sangat berharga."},
            {"type": "steps", "title": "Lihat sendiri dalam sepuluh minit", "text": "Anda perlukan mangkuk, air suam, plastik pembungkus dan beberapa ketul ais.", "items": [
                {"title": "Tuang air suam ke dalam mangkuk", "text": "Setinggi dua jari sudah cukup."}, {"title": "Tutup dengan plastik dan letak ais di atasnya", "text": "Mangkuk ialah laut, plastik ialah langit yang sejuk."},
                {"title": "Tunggu dan lihat di bawahnya", "text": "Titisan kecil terbentuk lalu jatuh. Anda telah membuat hujan."}]},
            {"type": "questions", "title": "Anda mungkin tertanya-tanya", "items": [
                ["Kenapa hujan tidak masin?", "Hanya air yang menjadi wap. Garam tidak tersejat, jadi ia tertinggal di laut."], ["Berapa lama setitis air mengembara?", "Kira-kira sembilan hari di udara, tetapi beribu-ribu tahun jika ia terperangkap dalam lapisan ais yang tebal."]]},
        ],
    },
    "project": {
        "site": {"name": "[nama anda], [kelas]", "date": "[tarikh]"},
        "title": "Adakah tumbuhan tumbuh lebih cepat dengan muzik?",
        "text": "Jawapan ringkas: tidak dalam ujian kami. Selepas tiga minggu, tinggi tumbuhan dengan muzik dan tanpa muzik hampir sama.",
        "sections": [
            {"type": "steps", "title": "Apa yang kami buat", "items": [
                {"title": "Menanam dua belas biji kacang", "text": "Tanah yang sama, pasu yang sama, tingkap yang sama."}, {"title": "Memainkan muzik untuk enam pasu", "text": "Dua jam setiap malam. Selama itu, enam lagi dialihkan ke bilik yang senyap."},
                {"title": "Mengukur setiap tiga hari", "text": "Sentiasa pada masa yang sama, dengan pembaris yang sama."}]},
            {"type": "chart", "title": "Tinggi purata", "text": "Kedua-dua garis kekal rapat dari mula hingga akhir.", "kind": "line", "unit": "cm", "series": ["Tanpa muzik", "Dengan muzik"],
             "points": [["Hari 3", 1.2, 1.1], ["Hari 6", 3.4, 3.6], ["Hari 9", 6.1, 6.0], ["Hari 12", 9.2, 9.5], ["Hari 15", 12.0, 12.4], ["Hari 18", 14.6, 14.9], ["Hari 21", 16.8, 17.1]]},
            {"type": "big", "value": "0.3 cm", "text": "sahaja beza antara dua kumpulan selepas 21 hari. Itu kurang daripada beza antara dua tumbuhan dalam kumpulan yang sama."},
            {"type": "text", "title": "Apa yang kami pelajari", "text": ["Cahaya dan air jauh lebih penting daripada bunyi. Satu tumbuhan di hujung tingkap yang kurang cahaya kekal kecil, walaupun diberi muzik.", "Lain kali kami akan menggunakan lebih banyak tumbuhan, kerana dua belas tidak banyak."]},
            {"type": "points", "title": "Dari mana kami mendapat maklumat", "items": ["[buku atau laman web]", "[siapa yang membantu anda]"]},
        ],
    },
    "compare": {
        "site": {"name": "[untuk siapa]", "date": "[tarikh]"},
        "title": "Pilih basikal: paling jimat dan paling cepat untuk 5 km",
        "text": "Kami membandingkan tiga cara pergi kerja setiap hari. Bas hanya lebih baik apabila hujan lebat.",
        "sections": [
            {"type": "compare", "title": "Perbandingan sepintas lalu", "columns": ["Basikal", "Bas", "Kereta"], "pick": "Basikal", "rows": [
                ["Kos sebulan", "RM10", "RM50", "RM400"], ["Dari pintu ke pintu", "20 minit", "35 minit", "25 minit"], ["Tidak basah ketika hujan", False, True, True], ["Tidak perlu cari parkir", True, True, False], ["Dapat bersenam sekali", True, False, False]]},
            {"type": "chart", "title": "Kos dalam setahun", "kind": "bars", "unit": "RM", "highlight": "Basikal", "points": [["Basikal", 120], ["Bas", 600], ["Kereta", 4800]]},
            {"type": "cards", "title": "Pilih yang ini jika", "items": [
                {"title": "Basikal", "text": "Anda tinggal dalam lingkungan 7 km dan ada tempat selamat untuk menguncinya."}, {"title": "Bas", "text": "Anda mahu membaca dalam perjalanan, atau tempat anda kerap hujan."}, {"title": "Kereta", "text": "Anda membawa barang berat atau menghantar orang lain."}]},
            {"type": "note", "title": "Apa yang tidak dapat kami semak", "tone": "warn", "text": "Kos pembaikan hanyalah anggaran. Tanya harga di [kedai basikal] sebelum membuat keputusan."},
        ],
    },
    "person": {
        "title": "[Nama anda]",
        "role": "Jururawat yang suka syif malam",
        "text": "Jururawat sejak 2017, dan di jabatan kecemasan sejak 2021. Saya tetap tenang ketika sibuk, dan saya menerangkan sesuatu sehingga orang faham.",
        "buttons": [{"label": "Tulis kepada saya", "link": "[e-mel]"}],
        "sections": [
            {"type": "timeline", "title": "Pengalaman kerja", "items": [
                {"when": "2021 hingga kini", "title": "Jururawat kanan, jabatan kecemasan", "place": "[hospital]", "points": ["Mengetuai pasukan malam seramai enam orang", "Menyediakan senarai semak untuk rakan sekerja baharu pada bulan pertama"]},
                {"when": "2017 hingga 2021", "title": "Jururawat, wad kanak-kanak", "place": "[hospital]", "points": ["Menjaga lapan katil", "Mengajar ibu bapa memberi ubat di rumah"]}]},
            {"type": "timeline", "title": "Pendidikan", "items": [{"when": "2014 hingga 2017", "title": "Diploma kejururawatan", "place": "[kolej]"}]},
            {"type": "quote", "text": "[Satu ayat yang ditulis orang tentang kerja anda]", "name": "[nama]", "role": "[jawatannya]"},
            {"type": "tags", "title": "Kemahiran", "items": ["Triaj", "Rawatan luka", "Melatih rakan sekerja", "Tenang melayan panggilan"]},
            {"type": "facts", "title": "Bahasa", "items": [["Bahasa Melayu", "Bahasa ibunda"], ["Bahasa Inggeris", "Boleh bertutur untuk urusan kerja"]]},
            {"type": "contact", "title": "Hubungi", "items": [["E-mel", "[e-mel]"], ["Telefon", "[telefon]"], ["Bandar", "[bandar]"]]},
        ],
    },
    "invitation": {
        "eyebrow": "Anda dijemput",
        "title": "Aina genap tujuh tahun!",
        "text": "Jom raikan bersama kek, permainan dan cari harta karun di taman.",
        "sections": [
            {"type": "facts", "items": [["Bila", "[hari dan masa]"], ["Di mana", "[alamat]"], ["Bawa", "Kasut untuk bermain di taman"]]},
            {"type": "timeline", "title": "Atur cara", "items": [["3.00 petang", "Ketibaan tetamu dan air limau"], ["3.30 petang", "Cari harta karun"], ["4.30 petang", "Potong kek"], ["6.00 petang", "Bersurai"]]},
            {"type": "contact", "title": "Boleh datang?", "text": "Tolong beritahu kami sebelum [tarikh], dan nyatakan jika ada makanan yang tidak boleh dimakan oleh anak anda.", "button": {"label": "Sahkan kehadiran", "link": "[telefon atau e-mel]"}},
        ],
    },
    "trip": {
        "site": {"name": "[siapa yang pergi]", "date": "[tarikh]"},
        "title": "Tiga hari santai di Pulau Pinang",
        "text": "Satu kawasan sehari, berjalan kaki atau naik bas, dan ada masa untuk duduk berehat.",
        "sections": [
            {"type": "facts", "items": [["Menginap", "[hotel atau alamat]"], ["Tiba", "[penerbangan atau bas]"], ["Bajet", "[jumlah] sehari"]]},
            {"type": "timeline", "title": "Jadual setiap hari", "items": [
                {"when": "Jumaat", "title": "Bandar lama George Town", "text": "Berjalan pada waktu pagi, sebelum panas. Makan tengah hari di gerai.", "points": ["Lukisan dinding di Lebuh Armenian", "Jeti lama di tepi laut sebelum senja"]},
                {"when": "Sabtu", "title": "Naik ke Bukit Bendera", "text": "Naik kereta api bukit pada awal pagi. Di atas lebih sejuk, dan nampak seluruh bandar.", "points": ["Beli tiket dalam talian, barisannya panjang"]},
                {"when": "Ahad", "title": "Pagi di tepi laut", "text": "Bas 101 pergi ke Batu Ferringhi. Duduk di sebelah kanan untuk melihat laut.", "points": ["Bawa tuala", "Balik sebelum pukul empat untuk perjalanan pulang"]}]},
            {"type": "checklist", "title": "Bawa ini", "items": ["Kad pengenalan atau pasport", "Kasut yang selesa untuk berjalan", "Payung atau baju hujan nipis", "Kad bank dan sedikit wang tunai"]},
            {"type": "note", "title": "Kalau hujan", "text": "Ganti rancangan hari Sabtu dengan muzium di George Town. Kering, tenang dan dekat dengan gerai makan."},
        ],
    },
    "recipe": {
        "site": {"name": "[resepi siapa]"},
        "eyebrow": "Untuk 4 orang, siap dalam 35 minit",
        "title": "Sup dal merah yang rasanya macam dimasak sehari suntuk",
        "text": "Murah, mengenyangkan dan dimasak dalam satu periuk. Rahsianya perahan lemon pada akhir masakan.",
        "sections": [
            {"type": "checklist", "title": "Bahan-bahan", "items": ["250 g dal merah", "1 biji bawang besar", "2 batang lobak merah", "2 sudu besar pes tomato", "1 sudu teh jintan putih", "1.2 liter air atau stok", "1 biji lemon", "Minyak dan garam"]},
            {"type": "steps", "title": "Cara memasak", "items": [
                {"title": "Tumis bawang perlahan-lahan", "text": "Sepuluh minit dengan api kecil, sehingga kuning keemasan. Dari sinilah datangnya rasa sup ini."},
                {"title": "Masukkan jintan dan pes tomato", "text": "Kacau selama satu minit, sehingga naik bau."}, {"title": "Masukkan dal, lobak merah dan air", "text": "Biarkan mendidih, kemudian masak dengan api kecil selama 20 minit."},
                {"title": "Kisar, kemudian perah lemon", "text": "Rasa dahulu dan masukkan garam paling akhir."}]},
            {"type": "note", "title": "Tahan beberapa hari", "tone": "good", "text": "Tiga hari di dalam peti sejuk, tiga bulan di dalam penyejuk beku. Tambah sedikit air apabila memanaskannya semula."},
        ],
    },
    "plan": {
        "site": {"name": "[pasukan atau projek]", "date": "[tarikh]"},
        "title": "Kita berpindah pada 14 Jun, dan tiga kerja belum siap",
        "text": "Pejabat lama masih milik kita sehingga akhir bulan, jadi tidak semuanya perlu sempurna pada hari pertama.",
        "sections": [
            {"type": "table", "title": "Siapa buat apa", "columns": ["Kerja", "Siapa", "Sebelum", "Status"], "states": {"Siap": "good", "Sedang berjalan": "warn", "Belum mula": "open"}, "rows": [
                ["Tempah lori", "Amir", "2 Jun", "Siap"], ["Internet di pejabat baharu", "Siti", "9 Jun", "Sedang berjalan"], ["Label untuk setiap meja", "Wei Ming", "10 Jun", "Belum mula"], ["Beritahu pelanggan", "Priya", "12 Jun", "Belum mula"]]},
            {"type": "points", "title": "Apa yang kita putuskan", "items": ["Kita bawa separuh daripada rak sahaja.", "Setiap orang mengemas mejanya sendiri.", "Telefon dipindahkan paling akhir, supaya pelanggan sentiasa dapat menghubungi kita."]},
            {"type": "timeline", "title": "Pada hari itu", "items": [["8.00 pagi", "Muatkan lori", "Barang berat dahulu."], ["11.00 pagi", "Bertolak", "Amir memandu, Siti membuka pintu."], ["1.00 tengah hari", "Makan tengah hari bersama"], ["2.00 petang", "Pasang meja dan internet"]]},
            {"type": "note", "title": "Belum diputuskan", "tone": "warn", "text": "Siapa mendapat bilik yang bertingkap? Mohon jawab sebelum [tarikh]."},
        ],
    },
    "menu": {
        "site": {"name": "[kedai anda]", "date": "[hari dan waktu]"},
        "title": "Sup panas waktu tengah hari, kuih selagi ada",
        "text": "Semuanya dimasak di dapur kami sendiri, setiap pagi. Tanyalah kami apa bahannya.",
        "sections": [
            {"type": "menu", "title": "Makan tengah hari", "items": [
                {"title": "Sup hari ini", "price": "[harga]", "text": "Dengan roti panas dan mentega."}, {"title": "Mi goreng sayur", "price": "[harga]", "text": "Tauhu, sawi dan taugeh.", "badge": "Vegetarian"},
                {"title": "Nasi lemak", "price": "[harga]", "text": "Sambal, telur rebus, timun dan ikan bilis."}, {"title": "Nasi ayam panggang", "price": "[harga]", "text": "Dengan sup dan sos cili."}]},
            {"type": "menu", "title": "Yang manis", "items": [{"title": "Seri muka", "price": "[harga]", "text": "Pulut, pandan dan santan."}, {"title": "Kek lobak merah", "price": "[harga]", "text": "Resepi kami yang paling lama."}]},
            {"type": "menu", "title": "Minuman", "items": [{"title": "Teh tarik", "price": "[harga]"}, {"title": "Kopi", "price": "[harga]"}]},
            {"type": "contact", "title": "Singgah, atau pesan dahulu", "button": {"label": "Telefon untuk memesan", "link": "[telefon]"}, "items": [["Alamat", "[alamat]"], ["Telefon", "[telefon]"]]},
        ],
    },
    "invoice": {
        "site": {"name": "[nama atau perniagaan anda]", "date": "[tarikh invois]"},
        "title": "Invois [nombor]",
        "text": "Kerja taman pada bulan April.",
        "note": "Mohon bayar sebelum [tarikh].",
        "sections": [
            {"type": "facts", "items": [["Kepada", "[nama dan alamat pelanggan]"], ["Daripada", "[alamat anda]"], ["Nombor cukai", "[jika ada]"]]},
            {"type": "table", "columns": ["Kerja", "Jam", "Kadar sejam", "Jumlah"], "sum": "Jumlah", "rows": [
                ["Memangkas pokok pagar", 6, "RM25", "RM150"], ["Menanam empat pokok limau", 4, "RM25", "RM100"], ["Pokok dan tanah", "", "", "RM86"]]},
            {"type": "facts", "title": "Cara membayar", "items": [["Pindahan bank", "[nama dan nombor akaun]"], ["Rujukan bayaran", "[nombor]"]]},
            {"type": "note", "title": "Terima kasih", "text": "Siram pokok dua kali seminggu jika tiada hujan. Telefon saya jika daunnya menjadi perang: [telefon]."},
        ],
    },
    "links": {
        "title": "[nama atau kedai anda]",
        "text": "Lilin buatan tangan dari dapur kecil. Haruman baharu setiap bulan.",
        "sections": [
            {"type": "links", "items": [
                {"title": "Lihat apa yang ada", "link": "[alamat kedai anda]", "text": "Sedia dihantar minggu ini", "icon": "cart"}, {"title": "Pesan melalui mesej", "link": "[telefon]", "icon": "chat"},
                {"title": "Gambar hasil terbaharu", "link": "[alamat gambar anda]", "icon": "camera"}, {"title": "Jumpa kami di pasar", "link": "#facts", "icon": "pin"}]},
            {"type": "facts", "items": [["Pasar seterusnya", "[tempat dan hari]"], ["Kami hantar ke", "[tempat penghantaran]"]]},
        ],
    },
    "quiz": {
        "site": {"name": "[kelas atau kumpulan]"},
        "title": "Sejauh mana anda kenal sistem suria?",
        "text": "Lima soalan, dua minit. Ketik satu jawapan dan anda terus nampak sama ada ia betul.",
        "sections": [
            {"type": "quiz", "items": [
                {"question": "Planet manakah yang paling dekat dengan Matahari?", "options": ["Zuhrah", "Utarid", "Marikh"], "answer": "Utarid", "why": "Setahun di sana hanya 88 hari."},
                {"question": "Planet manakah yang paling panas?", "options": ["Utarid", "Zuhrah", "Musytari"], "answer": "Zuhrah", "why": "Udaranya yang tebal memerangkap haba, seperti selimut."},
                {"question": "Berapa lamakah masa untuk cahaya Matahari sampai ke Bumi?", "options": ["8 saat", "8 minit", "8 jam"], "answer": "8 minit", "why": "Jadi anda melihat Matahari seperti keadaannya lapan minit yang lalu."},
                {"question": "Planet manakah yang boleh terapung dalam tab mandi gergasi?", "options": ["Zuhal", "Bumi", "Marikh"], "answer": "Zuhal", "why": "Sebahagian besarnya gas, dan ia kurang tumpat daripada air."},
                {"question": "Apakah tompok merah pada Musytari?", "options": ["Laut", "Gunung", "Ribut"], "answer": "Ribut", "why": "Ia lebih lebar daripada Bumi dan sudah bertiup sekurang-kurangnya 150 tahun."}]},
            {"type": "note", "title": "Betul tiga atau lebih?", "tone": "good", "text": "Syabas. Sekarang tanya seseorang di rumah dan bandingkan."},
        ],
    },
    "memorial": {
        "eyebrow": "Dalam kenangan",
        "title": "[Nama penuh]",
        "text": "[Tahun lahir] hingga [tahun meninggal dunia]. Beliau membaiki setiap basikal di jalan kami, dan tidak pernah mahu menerima bayaran.",
        "sections": [
            {"type": "facts", "items": [["Penghormatan terakhir", "[hari dan masa]"], ["Tempat", "[nama tempat dan alamat]"], ["Pengebumian", "[hari, masa dan tempat]"], ["Sumbangan", "[badan amal pilihan keluarga, jika ada]"]]},
            {"type": "text", "title": "Yang akan kami rindui", "text": ["Siulan di tangga, lama sebelum pintu dibuka.", "Ucapan selamat jalan yang selalu dua kali: sekali di meja, sekali lagi di pintu pagar."]},
            {"type": "contact", "title": "Kongsikan kenangan anda", "text": "Jika anda tidak dapat hadir, beberapa baris kenangan amat bermakna bagi kami.", "button": {"label": "Tulis kepada keluarga", "link": "[e-mel atau telefon]"}},
        ],
    },
    "notice": {
        "eyebrow": "Sila ambil perhatian",
        "title": "Tiada bekalan air pada hari Khamis, 9 pagi hingga 12 tengah hari",
        "text": "Sebatang paip utama perlu ditukar. Seluruh bangunan terlibat.",
        "sections": [
            {"type": "facts", "items": [["Bila", "[tarikh], 9.00 pagi hingga 12.00 tengah hari"], ["Di mana", "[alamat], semua tingkat"], ["Dilaksanakan oleh", "[syarikat]"]]},
            {"type": "steps", "title": "Sila buat persediaan ini dahulu", "items": [
                {"title": "Tadah sebotol dan sebaldi air", "text": "Untuk minum, memasak dan tandas."}, {"title": "Matikan mesin basuh", "text": "Mesin yang berjalan tanpa air boleh rosak."},
                {"title": "Tutup semua paip", "text": "Supaya rumah tidak banjir apabila bekalan air pulih."}]},
            {"type": "note", "title": "Apabila bekalan air pulih", "text": "Biarkan paip air sejuk terbuka selama dua minit. Air yang keruh pada mulanya adalah biasa."},
            {"type": "contact", "title": "Ada soalan?", "text": "Telefon pada bila-bila masa sepanjang hari.", "items": [["Pengurus bangunan", "[nama dan telefon]"]]},
        ],
    },
    "notice/lost": {
        "eyebrow": "Hilang sejak [hari]",
        "caption": "[Letakkan gambar yang jelas di sini]",
        "title": "Ada nampak Oyen?",
        "text": "Oyen sedikit pemalu, dan datang apabila mendengar bunyi bekas makanan.",
        "buttons": [{"label": "Telefon sekarang", "link": "[telefon]"}],
        "sections": [
            {"type": "facts", "items": [["Telefon, siang atau malam", "[telefon]"], ["Kali terakhir dilihat", "[jalan dan masa]"], ["Rupa", "[warna, saiz, tanda khas]"], ["Kolar", "[warna, atau tiada]"], ["Ganjaran", "[jika ada]"]]},
            {"type": "steps", "title": "Jika anda nampak Oyen", "items": [
                {"title": "Jangan kejar", "text": "Oyen takut dikejar. Duduk dan panggil perlahan-lahan."}, {"title": "Ambil gambar", "text": "Supaya kami tahu dengan pasti."},
                {"title": "Terus telefon kami", "text": "Walaupun malam, dan walaupun anda tidak pasti."}]},
        ],
    },
    "business/place": {
        "site": {"name": "[nama kedai]", "button": {"label": "Cari kami", "link": "#contact"}, "footer": "[nama kedai], [alamat]"},
        "title": "Roti panas pukul tujuh, dan kopi pun sudah siap",
        "text": "Kedai kecil empat meja di hujung jalan, diusahakan oleh keluarga kami sejak [tahun].",
        "buttons": [{"label": "Waktu buka", "link": "#contact"}, {"label": "Lihat menu", "link": "#menu"}],
        "sections": [
            {"type": "menu", "menu": "Menu", "title": "Dibuat di sini setiap pagi", "items": [
                {"title": "Roti bakar kaya", "price": "[harga]", "text": "Kaya dimasak sendiri."}, {"title": "Nasi lemak bungkus", "price": "[harga]", "text": "Selalunya habis sebelum pukul sepuluh."},
                {"title": "Kuih hari ini", "price": "[harga]", "text": "Lain setiap hari. Tanya di kaunter."}, {"title": "Kopi O", "price": "[harga]", "text": "Panas atau ais."}]},
            {"type": "cards", "menu": "Kenapa kami", "title": "Kenapa orang datang lagi", "items": [
                {"title": "Dimasak di depan anda", "text": "Dapur terletak di belakang kaunter. Marilah lihat.", "icon": "home"},
                {"title": "Tiada yang dibazirkan", "text": "Roti semalam dijual separuh harga.", "icon": "leaf"},
                {"title": "Kami simpankan untuk anda", "text": "Telefon sebelum pukul sepuluh, dan bayar apabila sampai.", "icon": "phone"}]},
            {"type": "quote", "text": "[Satu ayat yang dikatakan pelanggan tentang anda]", "name": "[nama]", "role": "[bagaimana mereka mengenali anda]"},
            {"type": "contact", "menu": "Lokasi", "title": "Singgah, atau telefon dahulu", "text": "Pada hari Sabtu, selepas pukul sebelas lebih lengang.",
             "button": {"label": "Tunjuk jalan", "link": "[pautan peta]"},
             "items": [["Alamat", "[alamat]"], ["Buka", "[hari dan waktu]"], ["Telefon", "[telefon]"]]},
        ],
    },
    "business/lessons": {
        "site": {"name": "[nama anda]", "button": {"label": "Tanya soalan", "link": "#contact"}, "footer": "[nama anda], [bandar]"},
        "title": "Mainkan lagu pertama anda dalam empat minggu",
        "text": "Kelas gitar mengikut rentak anda, di rumah atau dalam talian. Anda tidak perlu pandai membaca not muzik dahulu.",
        "buttons": [{"label": "Tempah kelas pertama", "link": "#contact"}, {"label": "Lihat harga", "link": "#prices"}],
        "sections": [
            {"type": "steps", "menu": "Caranya", "title": "Bulan pertama anda", "items": [
                {"title": "Minggu 1: tiga kord", "text": "Beratus-ratus lagu hanya memerlukan tiga kord ini."}, {"title": "Minggu 2: rentak", "text": "Kaki mengetuk, tangan mengikut."},
                {"title": "Minggu 3: menukar kord", "text": "Perlahan-lahan dan tanpa berhenti. Inilah minggu yang paling sukar."}, {"title": "Minggu 4: satu lagu penuh", "text": "Anda sendiri yang memilih lagunya."}]},
            {"type": "prices", "menu": "Harga", "title": "Bayar untuk satu kelas, atau lima", "items": [
                {"title": "Kelas pertama", "price": "[harga atau percuma]", "unit": "30 minit", "text": "Kita berkenalan dan tentukan di mana hendak bermula.", "icon": "chat"},
                {"title": "Lima kelas", "price": "[harga]", "unit": "5 x 45 minit", "text": "Hari dan masa yang tetap setiap minggu, khas untuk anda.", "strong": True, "badge": "Lebih jimat bagi setiap kelas"},
                {"title": "Satu kelas", "price": "[harga]", "unit": "45 minit", "text": "Bila-bila masa, tanpa ikatan.", "icon": "calendar"}]},
            {"type": "people", "menu": "Guru", "title": "Guru anda", "items": [{"name": "[Nama anda]", "role": "[apa yang anda pelajari, atau berapa lama anda mengajar]", "text": "[Satu ayat tentang sebab anda mengajar.]"}]},
            {"type": "questions", "menu": "Soalan", "title": "Sebelum bermula", "items": [
                ["Adakah saya terlalu tua untuk mula?", "Tidak. Berlatih setengah jam, tiga kali seminggu, lebih penting daripada umur."],
                ["Apa yang saya perlukan?", "Sebuah gitar enam tali. Untuk bulan pertama, anda boleh meminjam gitar saya."]]},
            {"type": "contact", "menu": "Hubungi", "title": "Lagu apa yang anda mahu mainkan?", "text": "Tulis nama lagu dan hari yang sesuai untuk anda.",
             "button": {"label": "Hantar mesej", "link": "[e-mel]"}, "items": [["Telefon", "[telefon]"], ["Tempat", "[bandar, atau dalam talian]"]]},
        ],
    },
    "invitation/wedding": {
        "eyebrow": "Majlis perkahwinan kami",
        "title": "[Nama] dan [nama]",
        "text": "Dengan penuh kesyukuran, kami menjemput Tuan/Puan sekeluarga untuk meraikan hari bahagia kami.",
        "sections": [
            {"type": "facts", "items": [["Bila", "[hari dan masa]"], ["Di mana", "[nama tempat dan alamat]"], ["Pakaian", "Apa sahaja yang kemas dan selesa"]]},
            {"type": "timeline", "title": "Atur cara majlis", "items": [["10.00 pagi", "Akad nikah"], ["12.00 tengah hari", "Jamuan makan"], ["1.00 tengah hari", "Ketibaan pengantin"], ["2.30 petang", "Bergambar bersama tetamu"]]},
            {"type": "questions", "title": "Untuk makluman tetamu", "items": [["Boleh saya bawa anak-anak?", "Sudah tentu. Beritahu kami berapa orang yang datang."], ["Apa hadiah yang sesuai?", "[jawapan anda]"]]},
            {"type": "contact", "title": "Dapatkah Tuan/Puan hadir?", "text": "Mohon maklumkan sebelum [tarikh], dan nyatakan jika ada makanan yang tidak boleh dimakan.", "button": {"label": "Sahkan kehadiran", "link": "[telefon atau e-mel]"}},
        ],
    },
    "invitation/event": {
        "eyebrow": "Percuma dan terbuka kepada semua",
        "title": "Jangan buang, jom kita baiki bersama",
        "text": "Bawa lampu, kerusi atau basikal yang rosak. Kita duduk bersama dan membaikinya.",
        "sections": [
            {"type": "facts", "items": [["Bila", "[hari dan masa]"], ["Di mana", "[alamat]"], ["Bawa", "Satu barang yang rosak, dengan semua bahagiannya"]]},
            {"type": "timeline", "title": "Atur cara", "items": [["5.00 petang", "Pintu dibuka, teh sudah siap"], ["5.30 petang", "Siapa pandai membaiki apa"], ["6.00 petang", "Meja pembaikan dan sudut jahitan"], ["8.00 malam", "Kita mengemas bersama"]]},
            {"type": "contact", "title": "Jom datang", "text": "Tidak perlu mendaftar. Jika anda pandai membaiki barang dan mahu membantu, tulis kepada kami sebelum [tarikh].", "button": {"label": "Saya mahu membantu", "link": "[e-mel atau telefon]"}},
        ],
    },
}
