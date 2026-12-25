"""The finished example of every starter page, in English, Persian and Malay.

A small model copies good content better than it follows rules about good content, so each example shows what to
aim for: a headline that says the point, short sections, one clear next step. Facts that only the person can know
(prices, names, addresses, phone numbers) are in [brackets], so that nobody invents them.

``EXAMPLES[name][language]`` is plain content for ``template_starter.render_starter``. The name is a kind of page, or
a kind and a variant such as ``invitation/wedding`` for a subject that needs other words.
"""

from template_starter_examples_fa import EXAMPLES_FA
from template_starter_examples_ms import EXAMPLES_MS


_EN = {
    "business": {
        "site": {"name": "[your name]", "button": {"label": "Call us", "link": "#contact"}, "footer": "[your name], [town]"},
        "title": "Home late? Your dog still gets a walk.",
        "text": "Small groups, one regular walker, and a photo after every walk.",
        "buttons": [{"label": "Book a free first visit", "link": "#contact"}, {"label": "See prices", "link": "#prices"}],
        "note": "No contract. Stop whenever you like.",
        "sections": [
            {"type": "prices", "menu": "Prices", "title": "Three choices, simple prices", "items": [
                {"title": "Quick stretch", "price": "[price]", "unit": "30 minutes", "text": "Once round the park. Good for puppies and older dogs.", "icon": "clock"},
                {"title": "Group walk", "price": "[price]", "unit": "1 hour", "text": "Up to four dogs of a similar size, off to the woods.", "strong": True, "badge": "Longest walk"},
                {"title": "Home visit", "price": "[price]", "unit": "30 minutes", "text": "Food, fresh water and a play while you are away.", "icon": "home"}]},
            {"type": "steps", "menu": "How it works", "title": "How it works", "items": [
                {"title": "We meet, for free", "text": "We come to you, meet your dog and ask about health, food and habits."},
                {"title": "We try one walk", "text": "Just your dog and one walker, so there are no surprises in the group."},
                {"title": "You pick your days", "text": "Tell us by the evening before if a day changes."}]},
            {"type": "questions", "menu": "Questions", "title": "Good to know", "items": [
                ["What happens when it rains?", "We walk in the rain and dry your dog before we leave. In a storm we stay near your home."],
                ["Who has my key?", "Only your own walker. Keys carry a number, never your address."]]},
            {"type": "contact", "menu": "Contact", "title": "Tell us about your dog", "text": "Name, breed and the days you need are enough to start.",
             "button": {"label": "Send us a message", "link": "[email]"},
             "items": [["Phone", "[phone]"], ["Area", "[streets or towns you cover]"], ["Hours", "[days and times]"]]},
        ],
    },
    "product": {
        "site": {"name": "[product name]", "footer": "[product name]"},
        "title": "Know what is in your fridge before you shop",
        "text": "Scan the receipt once. The app keeps the list, warns you three days before food goes off, and suggests a dinner from what is left.",
        "buttons": [{"label": "Join the first testers", "link": "#contact"}, {"label": "See how it works", "link": "#steps"}],
        "sections": [
            {"type": "cards", "menu": "Features", "title": "Less waste, less thinking", "items": [
                {"title": "One photo, whole list", "text": "Take a picture of the receipt. No typing.", "icon": "camera"},
                {"title": "A warning in time", "text": "Three days before the date, you get one short message.", "icon": "clock"},
                {"title": "Dinner from leftovers", "text": "Pick two things that must go, and get a meal that uses them.", "icon": "cup"}]},
            {"type": "steps", "menu": "How it works", "title": "Ready in two minutes", "items": [
                {"title": "Scan today's receipt", "text": "The app reads the items and guesses how long each one keeps."},
                {"title": "Correct what is wrong", "text": "Tap an item to change it. The app remembers it for next time."},
                {"title": "Cook, tick off, done", "text": "What you use leaves the list by itself."}]},
            {"type": "compare", "menu": "Compare", "title": "Why not just a paper list?", "columns": ["This app", "Paper list", "Memory"], "pick": "This app", "rows": [
                ["Knows what you bought", True, "If you write it", False], ["Warns before the date", True, False, False], ["Works without a phone", False, True, True]]},
            {"type": "questions", "title": "Questions people ask", "items": [
                ["What does it cost?", "[price or free]"],
                ["Where is my shopping stored?", "On your phone. Nothing is shared unless you share it."]]},
            {"type": "contact", "title": "Try it before everyone else", "text": "We open it to small groups first and read every answer.",
             "button": {"label": "Ask for an invitation", "link": "[email]"}, "items": [["Works on", "[phones or browsers]"], ["Opens", "[date]"]]},
        ],
    },
    "numbers": {
        "site": {"name": "Rosa's Bakery", "date": "9 to 15 March"},
        "title": "A good week: sales up 8%, and Saturday did it",
        "text": "Saturday alone brought in almost a quarter of the week. Rye bread is the one thing that fell.",
        "sections": [
            {"type": "numbers", "items": [
                {"label": "Sales", "value": "$4,860", "change": "8% more than last week", "trend": "good"},
                {"label": "Orders", "value": "312", "change": "21 more than last week", "trend": "good"},
                {"label": "Average order", "value": "$15.58", "change": "About the same"},
                {"label": "Bread left over", "value": "46", "change": "12 more than last week", "trend": "bad"}]},
            {"type": "chart", "title": "Sales by day", "text": "Friday and Saturday carry the week.", "kind": "columns", "unit": "$", "highlight": "Sat", "total": True,
             "points": [["Mon", 480], ["Tue", 520], ["Wed", 610], ["Thu", 640], ["Fri", 890], ["Sat", 1120], ["Sun", 600]]},
            {"type": "table", "title": "Four products this week", "columns": ["Product", "Sold", "Sales"], "bar": "Sales", "rows": [
                ["Sourdough loaf", 96, "$768"], ["Cinnamon roll", 142, "$568"], ["Birthday cake", 11, "$495"], ["Rye bread", 14, "$98"]]},
            {"type": "points", "title": "What to do next", "items": [
                "Bake 20 more sourdough loaves on Saturday. They were gone by 11.", "Bake rye bread on two days only, and ask who still wants it.", "Try a coffee and roll offer on Monday, the quietest day."]},
            {"type": "chart", "title": "Where orders came from", "kind": "share", "points": [["In the shop", 214], ["Phone", 61], ["Online", 37]]},
        ],
    },
    "report": {
        "site": {"name": "Support team", "date": "Third quarter", "footer": "Figures from the ticket system. Percentages are rounded."},
        "title": "We answered 27% more tickets, and people waited half as long",
        "text": "The first reply now takes 4 hours instead of 9. The new help pages took over the simple questions, which left time for the hard ones.",
        "sections": [
            {"type": "numbers", "items": [
                {"label": "Tickets answered", "value": "1,240", "change": "260 more than last quarter", "trend": "good"},
                {"label": "First reply", "value": "4 hours", "change": "5 hours faster", "trend": "good"},
                {"label": "Satisfied", "value": "91%", "change": "Not measured before"}]},
            {"type": "chart", "title": "More work, shorter waits", "text": "Both moved in the right direction at the same time. Usually more tickets mean slower replies.", "kind": "before-after",
             "series": ["Last quarter", "This quarter"], "points": [["Tickets answered", 980, 1240], ["Hours to the first reply", 9, 4]]},
            {"type": "text", "title": "Why it worked", "text": [
                "In July we wrote help pages for the ten questions we got most. In August those questions fell by a third.",
                "The time went into tickets about payments, which need a person and used to wait the longest."]},
            {"type": "table", "title": "First reply by topic", "columns": ["Topic", "Tickets", "First reply", "State"], "states": {"Slow": "bad", "Getting better": "warn", "Fine": "good"}, "rows": [
                ["Payments", 310, "7 hours", "Getting better"], ["Broken devices", 144, "11 hours", "Slow"], ["Delivery", 402, "2 hours", "Fine"]]},
            {"type": "note", "title": "Please decide by [date]", "tone": "info", "text": "Can one person move to device repairs for two months? That is the only topic that is still slow."},
        ],
    },
    "explainer": {
        "site": {"name": "[subject or class]"},
        "title": "The water you drink today may once have been a cloud",
        "text": "Water never runs out and never stays put. It travels between the sea, the sky and the land, again and again.",
        "sections": [
            {"type": "diagram", "title": "The journey in four steps", "shape": "cycle", "picture": "water", "items": [
                {"title": "Evaporation", "text": "The Sun warms the sea, and water rises as vapour."}, {"title": "Condensation", "text": "High up it is cold. The vapour turns into tiny drops: a cloud."},
                {"title": "Rain and snow", "text": "The drops join, grow heavy and fall."}, {"title": "Back to the sea", "text": "Rivers and groundwater carry the water home."}]},
            {"type": "big", "value": "97%", "text": "of the water on Earth is salty. That is why the little fresh water matters so much."},
            {"type": "steps", "title": "See it yourself in ten minutes", "text": "You need a bowl, warm water, plastic wrap and a few ice cubes.", "items": [
                {"title": "Pour warm water into the bowl", "text": "Two fingers high is enough."}, {"title": "Cover it and put ice on top", "text": "The bowl is the sea, the wrap is the cold sky."},
                {"title": "Wait and look underneath", "text": "Small drops form and fall. You have made rain."}]},
            {"type": "questions", "title": "Questions you may have", "items": [
                ["Why is rain not salty?", "Only the water turns into vapour. Salt does not evaporate, so it stays in the sea."], ["How long does one drop travel?", "About nine days in the air, but thousands of years if it ends up in deep ice."]]},
        ],
    },
    "project": {
        "site": {"name": "[your name], [class]", "date": "[date]"},
        "title": "Do plants grow faster with music?",
        "text": "Short answer: not in our test. After three weeks, plants with and without music were almost the same height.",
        "sections": [
            {"type": "steps", "title": "What we did", "items": [
                {"title": "Planted twelve beans", "text": "Same soil, same pots, same window."}, {"title": "Played music to six of them", "text": "Two hours each evening. The other six waited in a quiet room, then went back to the window."},
                {"title": "Measured every third day", "text": "Always at the same time, with the same ruler."}]},
            {"type": "chart", "title": "Average height", "text": "The two lines stay close together from start to end.", "kind": "line", "unit": "cm", "series": ["No music", "Music"],
             "points": [["Day 3", 1.2, 1.1], ["Day 6", 3.4, 3.6], ["Day 9", 6.1, 6.0], ["Day 12", 9.2, 9.5], ["Day 15", 12.0, 12.4], ["Day 18", 14.6, 14.9], ["Day 21", 16.8, 17.1]]},
            {"type": "big", "value": "0.3 cm", "text": "is all that separates the two groups after 21 days. That is less than the difference between two plants in the same group."},
            {"type": "text", "title": "What we learned", "text": ["Light and water matter much more than sound. One plant at the dark end of the window stayed small, even with music.", "Next time we would use more plants, because twelve is not many."]},
            {"type": "points", "title": "Where we looked things up", "items": ["[book or website]", "[who helped you]"]},
        ],
    },
    "compare": {
        "site": {"name": "[who this is for]", "date": "[date]"},
        "title": "Take the bike: it wins on cost and time for a 5 km trip",
        "text": "We compared three ways to get to work each day. Only heavy rain speaks for the bus.",
        "sections": [
            {"type": "compare", "title": "Side by side", "columns": ["Bike", "Bus", "Car"], "pick": "Bike", "rows": [
                ["Cost a month", "$10", "$60", "$180"], ["Door to door", "20 min", "35 min", "25 min"], ["Dry in the rain", False, True, True], ["No parking to look for", True, True, False], ["Counts as exercise", True, False, False]]},
            {"type": "chart", "title": "Cost in one year", "kind": "bars", "unit": "$", "highlight": "Bike", "points": [["Bike", 120], ["Bus", 720], ["Car", 2160]]},
            {"type": "cards", "title": "Choose this one if", "items": [
                {"title": "Bike", "text": "You live within 7 km and have a safe place to lock it."}, {"title": "Bus", "text": "You want to read on the way, or it rains a lot where you live."}, {"title": "Car", "text": "You carry heavy things or drive someone else as well."}]},
            {"type": "note", "title": "What we could not check", "tone": "warn", "text": "Repair costs are an estimate. Ask for a price at [bike shop] before you decide."},
        ],
    },
    "person": {
        "title": "[Your name]",
        "role": "Nurse who likes the night shift",
        "text": "A nurse since 2017, in emergency care since 2021. I stay calm when it is busy, and I explain things so that people understand them.",
        "buttons": [{"label": "Write to me", "link": "[email]"}],
        "sections": [
            {"type": "timeline", "title": "Work", "items": [
                {"when": "2021 to today", "title": "Senior nurse, emergency department", "place": "[hospital]", "points": ["Lead a night team of six", "Wrote the checklist new colleagues use in their first month"]},
                {"when": "2017 to 2021", "title": "Nurse, children's ward", "place": "[hospital]", "points": ["Looked after eight beds", "Trained parents to give medicine at home"]}]},
            {"type": "timeline", "title": "Education", "items": [{"when": "2014 to 2017", "title": "Nursing degree", "place": "[school]"}]},
            {"type": "quote", "text": "[A sentence someone wrote about your work]", "name": "[name]", "role": "[their role]"},
            {"type": "tags", "title": "Good at", "items": ["Triage", "Wound care", "Training", "Calm phone calls"]},
            {"type": "facts", "title": "Languages", "items": [["English", "First language"], ["Spanish", "Good enough for work"]]},
            {"type": "contact", "title": "Contact", "items": [["Email", "[email]"], ["Phone", "[phone]"], ["Town", "[town]"]]},
        ],
    },
    "invitation": {
        "eyebrow": "You are invited",
        "title": "Lina turns seven!",
        "text": "Come and celebrate with cake, games and a treasure hunt in the garden.",
        "sections": [
            {"type": "facts", "items": [["When", "[day and time]"], ["Where", "[address]"], ["Bring", "Shoes for the garden"]]},
            {"type": "timeline", "title": "The plan", "items": [["3:00", "Welcome and lemonade"], ["3:30", "Treasure hunt"], ["4:30", "Cake"], ["6:00", "Home time"]]},
            {"type": "contact", "title": "Can you come?", "text": "Please tell us by [date], and say if there is something your child cannot eat.", "button": {"label": "Answer the invitation", "link": "[phone or email]"}},
        ],
    },
    "trip": {
        "site": {"name": "[who is going]", "date": "[dates]"},
        "title": "Three slow days in Lisbon",
        "text": "One area a day, on foot, by tram or by train, and time to sit down in between.",
        "sections": [
            {"type": "facts", "items": [["Stay", "[hotel or address]"], ["Arrive", "[flight or train]"], ["Budget", "[amount] a day"]]},
            {"type": "timeline", "title": "Day by day", "items": [
                {"when": "Friday", "title": "The old town", "text": "Up through Alfama in the morning, before it gets hot. Lunch at the market.", "points": ["Castle: book online, the line is long", "Sunset from the Graça viewpoint"]},
                {"when": "Saturday", "title": "Along the river to Belém", "text": "Tram 15 from the centre. Warm custard tarts first, then the tower.", "points": ["The monastery is closed on Monday, not today"]},
                {"when": "Sunday", "title": "A morning by the sea", "text": "The train to Cascais takes 40 minutes. Sit on the left for the view.", "points": ["Bring a towel", "Back by four for the flight"]}]},
            {"type": "checklist", "title": "Pack this", "items": ["Passport or ID card", "Shoes with grip, the stones are slippery", "A light jacket for the evening", "Card and some cash"]},
            {"type": "note", "title": "If it rains", "text": "Swap Saturday for the tile museum. It is dry, quiet and near the station."},
        ],
    },
    "recipe": {
        "site": {"name": "[whose recipe]"},
        "eyebrow": "Serves 4, ready in 35 minutes",
        "title": "Red lentil soup that tastes like it took all day",
        "text": "Cheap, filling and made in one pot. Lemon at the end does the magic.",
        "sections": [
            {"type": "checklist", "title": "Ingredients", "items": ["250 g red lentils", "1 large onion", "2 carrots", "2 tablespoons of tomato paste", "1 teaspoon of cumin", "1.2 litres of water or stock", "1 lemon", "Oil and salt"]},
            {"type": "steps", "title": "Method", "items": [
                {"title": "Fry the onion slowly", "text": "Ten minutes on low heat, until it is golden. Most of the taste comes from here."},
                {"title": "Add cumin and tomato paste", "text": "Stir for one minute, until it smells good."}, {"title": "Add lentils, carrots and water", "text": "Bring to a boil, then cook gently for 20 minutes."},
                {"title": "Blend, then add lemon", "text": "Taste first and add salt last."}]},
            {"type": "note", "title": "Keeps for days", "tone": "good", "text": "Three days in the fridge, three months in the freezer. Add a little water when you warm it up."},
        ],
    },
    "plan": {
        "site": {"name": "[team or project]", "date": "[date]"},
        "title": "We move on 14 June, and three jobs are still open",
        "text": "The old office stays ours until the end of the month, so nothing has to be perfect on the first day.",
        "sections": [
            {"type": "table", "title": "Who does what", "columns": ["Job", "Who", "By", "State"], "states": {"Done": "good", "Started": "warn", "Not started": "open"}, "rows": [
                ["Book the van", "Amir", "2 June", "Done"], ["Internet in the new office", "Lena", "9 June", "Started"], ["Labels for every desk", "Tom", "10 June", "Not started"], ["Tell our customers", "Sofia", "12 June", "Not started"]]},
            {"type": "points", "title": "What we decided", "items": ["We take only half of the shelves.", "Everyone packs their own desk.", "The phones move last, so customers can always reach us."]},
            {"type": "timeline", "title": "The day itself", "items": [["8:00", "Load the van", "Heavy things first."], ["11:00", "Drive over", "Amir drives, Lena opens the doors."], ["13:00", "Lunch for everyone"], ["14:00", "Set up desks and internet"]]},
            {"type": "note", "title": "Still to decide", "tone": "warn", "text": "Who gets the room with the window? Please answer by [date]."},
        ],
    },
    "menu": {
        "site": {"name": "[your place]", "date": "[days and hours]"},
        "title": "Hot soup at noon, cake until it is gone",
        "text": "Everything is made in our own kitchen, every morning. Ask us what is in it.",
        "sections": [
            {"type": "menu", "title": "Lunch", "items": [
                {"title": "Soup of the day", "price": "[price]", "text": "With warm bread and butter."}, {"title": "Chickpea stew", "price": "[price]", "text": "Tomato, spinach and lemon.", "badge": "Vegan"},
                {"title": "Roast chicken sandwich", "price": "[price]", "text": "Pickles and mustard on rye."}, {"title": "Big green salad", "price": "[price]", "text": "Seeds, herbs and feta."}]},
            {"type": "menu", "title": "Something sweet", "items": [{"title": "Carrot cake", "price": "[price]", "text": "Our oldest recipe."}, {"title": "Apple tart", "price": "[price]", "text": "Warm, with cream."}]},
            {"type": "menu", "title": "Drinks", "items": [{"title": "Coffee", "price": "[price]"}, {"title": "Fresh mint tea", "price": "[price]"}]},
            {"type": "contact", "title": "Come by, or order ahead", "button": {"label": "Call to order", "link": "[phone]"}, "items": [["Address", "[address]"], ["Phone", "[phone]"]]},
        ],
    },
    "invoice": {
        "site": {"name": "[your name or business]", "date": "[invoice date]"},
        "title": "Invoice [number]",
        "text": "Garden work in April.",
        "note": "Please pay by [date].",
        "sections": [
            {"type": "facts", "items": [["For", "[customer name and address]"], ["From", "[your address]"], ["Tax number", "[if you have one]"]]},
            {"type": "table", "columns": ["Work", "Hours", "Price an hour", "Amount"], "sum": "Amount", "rows": [
                ["Cut the hedge", 6, "$25", "$150"], ["Plant four apple trees", 4, "$25", "$100"], ["Trees and soil", "", "", "$86"]]},
            {"type": "facts", "title": "How to pay", "items": [["Bank transfer", "[account name and number]"], ["Payment reference", "[number]"]]},
            {"type": "note", "title": "Thank you", "text": "Water the trees twice a week in the first summer. Call me if a leaf turns brown: [phone]."},
        ],
    },
    "links": {
        "title": "[your name or shop]",
        "text": "Handmade candles from a small kitchen. New scents every month.",
        "sections": [
            {"type": "links", "items": [
                {"title": "See what is in stock", "link": "[address of your shop]", "text": "Ready to send this week", "icon": "cart"}, {"title": "Order by message", "link": "[phone]", "icon": "chat"},
                {"title": "Photos of new work", "link": "[address of your photos]", "icon": "camera"}, {"title": "Meet us at the market", "link": "#facts", "icon": "pin"}]},
            {"type": "facts", "items": [["Next market", "[place and day]"], ["We send to", "[places you deliver to]"]]},
        ],
    },
    "quiz": {
        "site": {"name": "[class or group]"},
        "title": "How well do you know the solar system?",
        "text": "Five questions, two minutes. Tap an answer and you see at once if it is right.",
        "sections": [
            {"type": "quiz", "items": [
                {"question": "Which planet is closest to the Sun?", "options": ["Venus", "Mercury", "Mars"], "answer": "Mercury", "why": "A year there lasts only 88 days."},
                {"question": "Which planet is the hottest?", "options": ["Mercury", "Venus", "Jupiter"], "answer": "Venus", "why": "Its thick air holds the heat in, like a blanket."},
                {"question": "How long does sunlight need to reach us?", "options": ["8 seconds", "8 minutes", "8 hours"], "answer": "8 minutes", "why": "So you see the Sun as it was eight minutes ago."},
                {"question": "Which planet could float in a giant bathtub?", "options": ["Saturn", "Earth", "Mars"], "answer": "Saturn", "why": "It is made mostly of gas and is less dense than water."},
                {"question": "What is the red spot on Jupiter?", "options": ["A sea", "A mountain", "A storm"], "answer": "A storm", "why": "It is wider than the Earth and has been blowing for at least 150 years."}]},
            {"type": "note", "title": "Three or more right?", "tone": "good", "text": "Well done. Now ask someone at home and compare."},
        ],
    },
    "memorial": {
        "eyebrow": "In loving memory",
        "title": "[Full name]",
        "text": "[Year of birth] to [year of death]. Repaired every bicycle in our street, and never let anyone pay.",
        "sections": [
            {"type": "facts", "items": [["Service", "[day and time]"], ["Where", "[place and address]"], ["Afterwards", "[place], for tea and stories"], ["Flowers", "[welcome, or a gift to a cause instead]"]]},
            {"type": "text", "title": "What we will miss", "text": ["The whistle in the hallway, long before the door opened.", "Two goodbyes every time: one at the table, and one at the gate."]},
            {"type": "contact", "title": "Share a memory", "text": "If you cannot come, a few lines about your time together would mean a great deal to us.", "button": {"label": "Write to the family", "link": "[email or phone]"}},
        ],
    },
    "notice": {
        "eyebrow": "Please read",
        "title": "No water on Thursday from 9 to 12",
        "text": "A pipe in the cellar has to be replaced. The whole building is affected.",
        "sections": [
            {"type": "facts", "items": [["When", "[date], 9:00 to 12:00"], ["Where", "[address], all floors"], ["Done by", "[company]"]]},
            {"type": "steps", "title": "Please do this before", "items": [
                {"title": "Fill a bottle and a bucket", "text": "For drinking, cooking and the toilet."}, {"title": "Switch off the washing machine", "text": "A machine that runs without water can break."},
                {"title": "Close every tap", "text": "So that nothing floods when the water returns."}]},
            {"type": "note", "title": "When the water is back", "text": "Let the cold tap run for two minutes. Cloudy water is normal at first."},
            {"type": "contact", "title": "Questions?", "text": "Call at any time of the day.", "items": [["Building manager", "[name and phone]"]]},
        ],
    },
    "notice/lost": {
        "eyebrow": "Lost since [day]",
        "caption": "[Put a clear photo here]",
        "title": "Have you seen Milo?",
        "text": "He is a little shy, and comes to the sound of a food box.",
        "buttons": [{"label": "Call now", "link": "[phone]"}],
        "sections": [
            {"type": "facts", "items": [["Phone, day or night", "[phone]"], ["Last seen", "[street and time]"], ["Looks like", "[colour, size, special marks]"], ["Collar", "[colour, or none]"], ["Reward", "[if you offer one]"]]},
            {"type": "steps", "title": "If you see Milo", "items": [
                {"title": "Do not run after him", "text": "He is afraid of being chased. Sit down and call him quietly."}, {"title": "Take a photo", "text": "So that we know for sure."},
                {"title": "Call us at once", "text": "Even at night, and even if you are not certain."}]},
        ],
    },
    "business/place": {
        "site": {"name": "[your place]", "button": {"label": "Find us", "link": "#contact"}, "footer": "[your place], [address]"},
        "title": "Warm bread at seven, and the coffee is ready",
        "text": "A small corner shop with four tables, run by one family since [year].",
        "buttons": [{"label": "When we are open", "link": "#contact"}, {"label": "What we make", "link": "#menu"}],
        "sections": [
            {"type": "menu", "menu": "What we make", "title": "Made here every morning", "items": [
                {"title": "Sourdough loaf", "price": "[price]", "text": "Rests for two days, so it stays fresh until Sunday."}, {"title": "Cinnamon roll", "price": "[price]", "text": "Still warm until about nine."},
                {"title": "Seeded rye", "price": "[price]", "text": "Dark and heavy, good with cheese."}, {"title": "Filter coffee", "price": "[price]", "text": "The second cup is on us."}]},
            {"type": "cards", "menu": "Why us", "title": "Why people come back", "items": [
                {"title": "Baked in front of you", "text": "The oven is behind the counter. Come and look.", "icon": "home"},
                {"title": "Nothing is thrown away", "text": "Yesterday's bread costs half.", "icon": "leaf"},
                {"title": "We keep one for you", "text": "Call before ten, and pay when you come.", "icon": "phone"}]},
            {"type": "quote", "text": "[A sentence a customer said about you]", "name": "[name]", "role": "[how they know you]"},
            {"type": "contact", "menu": "Visit", "title": "Come in, or call first", "text": "On Saturday it is quieter after eleven.",
             "button": {"label": "Show me the way", "link": "[link to a map]"},
             "items": [["Address", "[address]"], ["Open", "[days and hours]"], ["Phone", "[phone]"]]},
        ],
    },
    "business/lessons": {
        "site": {"name": "[your name]", "button": {"label": "Ask a question", "link": "#contact"}, "footer": "[your name], [town]"},
        "title": "Play your first song in four weeks",
        "text": "Guitar lessons at your own pace, at home or online. You do not need to read music first.",
        "buttons": [{"label": "Book a first lesson", "link": "#contact"}, {"label": "See prices", "link": "#prices"}],
        "sections": [
            {"type": "steps", "menu": "How you learn", "title": "Your first month", "items": [
                {"title": "Week 1: three chords", "text": "Hundreds of songs need no more than these."}, {"title": "Week 2: rhythm", "text": "Your foot keeps time, and your hand follows."},
                {"title": "Week 3: changing chords", "text": "Slowly, and without stopping. This is the hardest week."}, {"title": "Week 4: one whole song", "text": "You choose which one."}]},
            {"type": "prices", "menu": "Prices", "title": "Pay for one lesson, or for five", "items": [
                {"title": "First lesson", "price": "[price or free]", "unit": "30 minutes", "text": "We meet and find out where to begin.", "icon": "chat"},
                {"title": "Five lessons", "price": "[price]", "unit": "5 x 45 minutes", "text": "The same day and time every week, kept for you.", "strong": True, "badge": "Costs less per lesson"},
                {"title": "One lesson", "price": "[price]", "unit": "45 minutes", "text": "Whenever you like, with no commitment.", "icon": "calendar"}]},
            {"type": "people", "menu": "Teacher", "title": "Who teaches you", "items": [{"name": "[Your name]", "role": "[what you studied, or how long you have taught]", "text": "[One sentence about why you teach.]"}]},
            {"type": "questions", "menu": "Questions", "title": "Before you start", "items": [
                ["Am I too old to begin?", "No. Half an hour of practice, three times a week, matters more than your age."],
                ["What do I need?", "A guitar with six strings. For the first month you can borrow one from me."]]},
            {"type": "contact", "menu": "Contact", "title": "Which song do you want to play?", "text": "Write down the song and the days that suit you.",
             "button": {"label": "Send a message", "link": "[email]"}, "items": [["Phone", "[phone]"], ["Where", "[town, or online]"]]},
        ],
    },
    "invitation/wedding": {
        "eyebrow": "We are getting married",
        "title": "[Name] and [name]",
        "text": "After nine years, two cities and one very patient cat, we are saying yes. We would love you to be there.",
        "sections": [
            {"type": "facts", "items": [["When", "[day and time]"], ["Where", "[place and address]"], ["Wear", "Whatever you can dance in"]]},
            {"type": "timeline", "title": "The day", "items": [["15:00", "Ceremony in the garden"], ["16:00", "Cake, and a photo with everyone"], ["18:30", "Dinner"], ["21:00", "Music and dancing"]]},
            {"type": "questions", "title": "Good to know", "items": [["May I bring someone?", "Yes. Tell us their name, so that we can set a place."], ["What would you like as a gift?", "[your answer]"]]},
            {"type": "contact", "title": "Will you come?", "text": "Please answer by [date], and tell us what you do not eat.", "button": {"label": "Answer the invitation", "link": "[phone or email]"}},
        ],
    },
    "invitation/event": {
        "eyebrow": "Free, and open to everyone",
        "title": "Do not throw it away, we will fix it together",
        "text": "Bring a broken lamp, chair or bicycle. We sit down together and repair it.",
        "sections": [
            {"type": "facts", "items": [["When", "[day and time]"], ["Where", "[address]"], ["Bring", "One broken thing, with all its parts"]]},
            {"type": "timeline", "title": "The evening", "items": [["17:00", "Doors open, tea is ready"], ["17:30", "Who can repair what"], ["18:00", "Repair tables and sewing corner"], ["20:00", "We tidy up together"]]},
            {"type": "contact", "title": "Come along", "text": "You do not need to register. If you are good at repairs and want to help, write to us by [date].", "button": {"label": "I want to help", "link": "[email or phone]"}},
        ],
    },
}

EXAMPLES = {kind: {"en": page, "fa": EXAMPLES_FA[kind], "ms": EXAMPLES_MS[kind]} for kind, page in _EN.items()}
