#!/usr/bin/env python3
"""Builds items.json for LEVANT — Arabic & Mediterranean Kitchen.
Bilingual (English + Arabic) menu, white studio background dish photos
for clean cutout compositing, premium Levantine plating with an elegant
gold/emerald Arabic-pattern editorial style."""
import json
import re

WHITE_STUDIO_MANDATE = (
    "THIS IS A STUDIO PRODUCT PHOTOGRAPH FOR AN E-COMMERCE / CUTOUT "
    "CATALOG, NOT A LIFESTYLE OR RESTAURANT-TABLE PHOTO. The background "
    "is a PURE, FLAT, SEAMLESS WHITE (#FFFFFF) PAPER STUDIO BACKDROP "
    "filling the entire frame edge to edge, like a product photo on a "
    "white sweep/cyclorama. ABSOLUTELY FORBIDDEN anywhere in frame: any "
    "wooden table or wood surface of any kind, any linen or cloth "
    "napkin, any window, curtain or daylight, any terracotta pots or "
    "potted plants, any ceramic jug/pitcher, any cutlery (fork, knife, "
    "spoon) resting on a surface, any glass of water, any second plate "
    "or cup in the background, any blurred room or furniture, any "
    "bokeh, any warm ambient room lighting. The ONLY things in frame are "
    "the dish/vessel itself, its immediate garnish, and the plain white "
    "backdrop beneath a soft studio light. If in doubt, make the "
    "background MORE plain and MORE white, never add any prop, surface "
    "or context."
)

STYLE_SUFFIX = (
    "Confident Levantine/Mediterranean plating, everything composed on "
    "the ONE plate or bowl (no side cups, no extra dishes scattered "
    "around it) with intentional asymmetry, height and texture contrast, "
    "a few deliberate garnishes (fresh parsley or mint, a lemon wedge, a "
    "drizzle of olive oil, sumac or za'atar dust) placed like a chef "
    "would place them, never scattered randomly. Absolutely no painted "
    "sauce swooshes, smears, or dragged dots of sauce anywhere on the "
    "plate — any dip, yoghurt or tahini is served neatly in its own "
    "small side ramekin, never painted directly onto the plate's "
    "surface. The dish must look generously portioned and genuinely "
    "irresistible — never sparse, never skimpy. Soft directional studio "
    "lighting from one side, soft natural shadow directly beneath the "
    "plate only, elevated three-quarter angle looking down at the "
    "plate. Photorealistic, shot on a full-frame camera, ultra-detailed, "
    "natural food texture, 2K quality. No text, no logos, no hands, no "
    "watermark. " + WHITE_STUDIO_MANDATE
)

DRINK_STYLE_SUFFIX = (
    "The glass, cup or dallah styled thoughtfully, never cluttered. "
    "Soft directional studio lighting from one side, soft natural "
    "shadow directly beneath it only, straight-on eye-level angle. "
    "Photorealistic, shot on a full-frame camera, ultra-detailed, "
    "natural condensation and steam where relevant, 2K quality. No "
    "text, no logos, no hands, no watermark. " + WHITE_STUDIO_MANDATE
)

CATEGORY_VESSEL = {
    "DIPS": "a wide shallow traditional hand-painted ceramic bowl with an ornate terracotta/blue Arabic pattern rim",
    "SOUPS": "a plain white ceramic soup bowl, wide and shallow with a simple rim",
    "SALADS": "a wide traditional hand-painted ceramic serving bowl with an ornate terracotta Arabic pattern rim",
    "WRAPS": "a long oval traditional hand-painted ceramic platter with an ornate terracotta Arabic pattern rim",
    "FAVOURITES": "a plain white ceramic plate with a simple matte finish and a clean rim",
    "GRILL": "a long oval traditional hand-painted ceramic serving platter with an ornate terracotta Arabic pattern rim",
    "RICE": "a traditional round copper/brass handi serving pot with a hammered finish",
    "BIRYANI": "a traditional round copper/brass handi serving pot with a hammered finish",
    "SIDES": "a traditional hand-painted ceramic bowl with an ornate terracotta Arabic pattern rim",
    "SWEETS": "a plain white ceramic plate with a simple matte finish and a clean rim",
    "DRINKS": "a traditional etched brass/copper Arabic tea glass or dallah coffee pot set",
    "SPIRITS": "a plain rocks glass",
}

CATEGORY_GARNISH = {
    "DIPS": "finished with a swirl pattern pressed into the surface, a drizzle of good olive oil pooling in the center, a light dusting of paprika or sumac, and a few whole chickpeas or pomegranate arils, served with warm pita triangles fanned beside it",
    "SOUPS": "finished with a scatter of fresh herbs and a lemon wedge tucked beside the bowl, dramatic wisps of hot steam rising",
    "SALADS": "finished with a scatter of fresh parsley or mint, a lemon wedge tucked beside it, a generous, hearty, abundant portion mounded high rather than a thin scatter",
    "WRAPS": "wrapped tightly in warm Arabic bread, cut at a sharp diagonal to reveal the filling, with a small side ramekin of garlic or tahini sauce and a few pickles, a sprig of parsley for color",
    "FAVOURITES": "finished with fresh herbs and a drizzle of olive oil, a generous, hearty, abundant portion",
    "GRILL": "finished with a scatter of fresh parsley and sumac, charred lemon halves and a few grilled vegetables tucked beside the skewers, a few wisps of smoke still curling up from the char",
    "RICE": "topped with toasted almonds and pine nuts, fresh parsley, a few raisins, dramatic clearly visible wisps of hot steam rising, a generous, hearty, abundant portion mounded high",
    "BIRYANI": "topped with crispy fried onions, fresh coriander and mint leaves, a few whole green chillies, dramatic clearly visible wisps of hot steam rising",
    "SIDES": "finished with a light scatter of fresh herbs, a generous, hearty, abundant portion",
    "SWEETS": "finished with a scatter of chopped pistachios, a few saffron strands or a light drizzle of syrup, presented like a signature dessert",
    "DRINKS": "garnished thoughtfully with a cinnamon stick, fresh mint sprig or roasted nuts beside the glass",
    "SPIRITS": "presented simply and elegantly with a single large ice cube or lime wedge where appropriate, no extra garnish clutter",
}


def slug(name):
    s = name.lower()
    s = re.sub(r"[()/&']", " ", s)
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")


def item(name_en, name_ar, price, category, desc_en, desc_ar, veg=False, new=False, hero=False, extra="", vessel=None):
    drink = category in ("DRINKS", "SPIRITS")
    vessel = vessel or CATEGORY_VESSEL[category]
    garnish = CATEGORY_GARNISH[category]
    style = DRINK_STYLE_SUFFIX if drink else STYLE_SUFFIX
    extra_text = f" {extra}" if extra else ""
    prompt = (
        f"{WHITE_STUDIO_MANDATE}\n\n"
        f"Subject: a premium {'beverage' if drink else 'food'} product photograph of {name_en} "
        f"({desc_en}), served in {vessel}, {garnish}.{extra_text} {style}"
    )
    return {
        "name": name_en,
        "name_ar": name_ar,
        "slug": slug(name_en),
        "price_k": price,
        "category": category,
        "description": desc_en,
        "description_ar": desc_ar,
        "veg": veg,
        "new": new,
        "hero": hero,
        "prompt": prompt,
    }


items = [
    # ---------------- DIPS & MEZZE ----------------
    item("Hummus", "حمص", 99, "DIPS",
         "Creamy chickpea dip blended with tahini, lemon and olive oil.",
         "حمص كريمي بالطحينة والليمون وزيت الزيتون.", veg=True),
    item("Mutabal", "متبل", 119, "DIPS",
         "Smoky roasted eggplant dip finished with tahini, lemon and olive oil.",
         "متبل باذنجان مشوي مدخن بالطحينة والليمون وزيت الزيتون.", veg=True),
    item("Tzatziki", "تزاتزيكي", 119, "DIPS",
         "Cool Greek yogurt dip with cucumber, garlic, olive oil and herbs.",
         "تزاتزيكي يوناني بارد باللبن والخيار والثوم وزيت الزيتون والأعشاب.", veg=True),
    item("Garlic Sauce (Toum)", "صلصة الثوم", 79, "DIPS",
         "A smooth and creamy garlic dip, perfect with grills and bread.",
         "صلصة ثوم ناعمة وكريمية، مثالية مع المشاوي والخبز.", veg=True,
         extra="A small portion in a bowl, pure white and glossy."),
    item("Tahini Sauce", "صلصة الطحينة", 79, "DIPS",
         "Rich sesame dip with a light lemon and garlic note.",
         "صلصة طحينة غنية بلمسة خفيفة من الليمون والثوم.", veg=True),
    item("Labneh", "لبنة", 119, "DIPS",
         "Thick strained yogurt served with olive oil and za'atar.",
         "لبنة سميكة مصفاة تُقدَّم مع زيت الزيتون والزعتر.", veg=True, new=True,
         extra="No bread or pita anywhere in frame — this dip is served completely on its own, just the yogurt in its bowl with the olive oil and za'atar garnish."),

    # ---------------- SOUPS & STARTERS ----------------
    item("Lentil Soup", "شوربة العدس", 119, "SOUPS",
         "Warm red lentil soup with garlic, cumin and a touch of lemon.",
         "شوربة عدس أحمر دافئة بالثوم والكمون ولمسة من الليمون.", veg=True,
         extra="A thin, light, pourable broth consistency — NOT thick or porridge-like."),
    item("Harira Soup", "شوربة الحريرة", 129, "SOUPS",
         "Moroccan-style tomato soup with chickpeas, lentils, herbs and warming spices, prepared with vegetable stock.",
         "شوربة حريرة مغربية بالطماطم والحمص والعدس والأعشاب والبهارات الدافئة.", veg=True, new=True,
         extra="This must look like a real SOUP, not a thick stew or curry — a generous amount of visible red-tomato broth/liquid surrounding and between the chickpeas and lentils, which are suspended in the broth rather than piled dry. The surface should look glossy and liquid, with steam rising, clearly pourable, not a thick mounded paste."),
    item("Chicken Soup", "شوربة الدجاج", 139, "SOUPS",
         "Comforting chicken broth with vegetables, herbs and a touch of lemon.",
         "مرق دجاج مريح بالخضار والأعشاب ولمسة من الليمون.", new=True),
    item("Tomato Shorba", "شوربة الطماطم", 119, "SOUPS",
         "Warm tomato soup with garlic, herbs and a touch of cream.",
         "شوربة طماطم دافئة بالثوم والأعشاب ولمسة من الكريمة.", veg=True, new=True,
         extra="The soup must look vividly RED/deep tomato-red in color, rich and vibrant, like a fresh tomato puree — not pale, not orange, not washed out."),
    item("Chicken Samosa", "سمبوسة دجاج", 139, "SOUPS",
         "Crisp pastry triangles filled with spiced chicken.",
         "مثلثات عجين مقرمشة محشوة بالدجاج المتبل.",
         vessel="a plain white ceramic plate with a simple matte finish and a clean rim",
         extra="Exactly TWO samosa triangles on the plate, no more, generously sized."),
    item("Vegetable Samosa", "سمبوسة خضار", 119, "SOUPS",
         "Crisp pastry triangles filled with spiced mixed vegetables.",
         "مثلثات عجين مقرمشة محشوة بالخضار المتبلة.", veg=True, new=True,
         vessel="a plain white ceramic plate with a simple matte finish and a clean rim",
         extra="Exactly TWO samosa triangles on the plate, no more, generously sized."),
    item("Cheese Samosa", "سمبوسة جبن", 119, "SOUPS",
         "Crisp pastry triangles filled with melted cheese.",
         "مثلثات عجين مقرمشة محشوة بالجبن الذائب.", veg=True, new=True,
         vessel="a plain white ceramic plate with a simple matte finish and a clean rim",
         extra="Exactly TWO samosa triangles on the plate, one of them cut open to reveal a melted cheese pull, no more, generously sized."),

    # ---------------- SALADS & WRAPS ----------------
    item("Arabic Salad", "سلطة عربية", 119, "SALADS",
         "Fresh cucumber, tomato, onion and parsley tossed in a light lemon dressing.",
         "خيار وطماطم وبصل وبقدونس طازج مع صلصة ليمون خفيفة.", veg=True),
    item("Fattoush Salad", "سلطة فتوش", 129, "SALADS",
         "A crisp garden salad with toasted Arabic bread, sumac and lemon dressing.",
         "سلطة فتوش مقرمشة بخبز عربي محمص والسماق وصلصة الليمون.", veg=True),
    item("Tabbouleh Salad", "سلطة تبولة", 129, "SALADS",
         "Fresh parsley salad with tomato, bulgur, mint and lemon.",
         "سلطة تبولة بالبقدونس الطازج والطماطم والبرغل والنعناع والليمون.", veg=True),
    item("Greek Salad", "سلطة يونانية", 149, "SALADS",
         "Crisp cucumber, tomato, olives and feta cheese tossed with olive oil and herbs.",
         "خيار وطماطم مقرمشة وزيتون وجبنة فيتا مع زيت الزيتون والأعشاب.", veg=True),
    item("Chicken Shawarma", "شاورما دجاج", 199, "WRAPS",
         "Marinated sliced chicken wrapped in warm Arabic bread with vegetables and garlic sauce.",
         "دجاج متبل مشرح ملفوف بخبز عربي دافئ مع الخضار وصلصة الثوم."),
    item("Vegetable Shawarma", "شاورما خضار", 169, "WRAPS",
         "Spiced grilled vegetables wrapped in warm Arabic bread with salad and tahini sauce.",
         "خضار مشوية متبلة ملفوفة بخبز عربي دافئ مع السلطة وصلصة الطحينة.", veg=True, new=True),

    # ---------------- ALL-DAY FAVOURITES & SHARING ----------------
    item("Shakshuka", "شكشوكة", 149, "FAVOURITES",
         "Eggs gently baked in a rich tomato, pepper and herb sauce.",
         "بيض مطهو برفق في صلصة طماطم وفلفل وأعشاب غنية.",
         extra="Served in its traditional blackened cast-iron skillet, two eggs nestled in the simmering sauce, with warm Arabic bread fanned beside it.", vessel="a traditional blackened cast-iron skillet"),
    item("Chicken Sausage", "سجق دجاج", 179, "FAVOURITES",
         "Grilled chicken sausages served with fresh garnish and warm bread.",
         "سجق دجاج مشوي يُقدَّم مع إضافات طازجة وخبز دافئ."),
    item("Arabic Omelette", "أومليت عربي", 139, "FAVOURITES",
         "A fluffy omelette with onion, tomato, herbs and mild Arabic spices.",
         "أومليت هش بالبصل والطماطم والأعشاب وبهارات عربية خفيفة."),
    item("Arabic Bread with Cheese", "خبز عربي بالجبن", 149, "FAVOURITES",
         "Warm Arabic flatbread filled with melted cheese.",
         "خبز عربي دافئ محشو بالجبن الذائب.", veg=True,
         vessel="a plain white ceramic plate with a simple matte finish and a clean rim"),
    item("Mediterranean Mezze Platter", "طبق المقبلات المتوسطية", 349, "FAVOURITES",
         "A generous sharing platter with hummus, mutabal, falafel, cheese samosas, tabbouleh, olives and warm pita.",
         "طبق مقبلات متوسطي سخي يضم الحمص والمتبل والفلافل وسمبوسة الجبن والتبولة والزيتون والخبز العربي الدافئ.",
         veg=True, hero=True,
         vessel="a large round hand-painted ceramic sharing platter with an ornate terracotta Arabic pattern rim",
         extra="A large, generous, varied sharing portion that reads as real substantial food, not just dips — the ENTIRE platter must be fully visible in frame, nothing cropped or bled off any edge. Clearly distinct zones around the platter: a mound of hummus, a mound of mutabal, a small pile of fresh tabbouleh (bulgur, parsley, tomato), a few golden-fried triangular cheese samosas (crisp pastry filled with melted cheese, one cut open to reveal the melted cheese pull) arranged in a row, a pile of golden falafel, a cluster of kalamata and green olives, and 2-3 warm pita bread triangles tucked at the edge. Abundant and impressive, filling the whole platter edge to edge, never looking small or sparse."),
    item("Falafel Plate", "طبق فلافل", 189, "FAVOURITES",
         "Crispy chickpea fritters served with salad and tahini sauce.",
         "فلافل مقرمشة تُقدَّم مع السلطة وصلصة الطحينة.", veg=True),
    item("Batata Harra (Spicy Potatoes)", "بطاطا حارة", 139, "FAVOURITES",
         "Spicy Lebanese potatoes tossed with garlic, coriander and chilli.",
         "بطاطا لبنانية حارة مع الثوم والكزبرة والفلفل الحار.", veg=True,
         vessel="a traditional hand-painted ceramic bowl with an ornate terracotta Arabic pattern rim"),
    item("Chicken Salona", "دجاج صالونة", 299, "FAVOURITES",
         "Traditional Arabic chicken stew with potatoes, carrots, tomatoes and Arabic spices, served with khubz or rice.",
         "صالونة دجاج تقليدية بالبطاطا والجزر والطماطم والبهارات العربية، تُقدَّم مع الخبز أو الأرز.", new=True,
         vessel="a traditional hand-painted ceramic bowl with an ornate terracotta Arabic pattern rim"),
    item("Mutton Bamia", "بامية لحم ضأن", 319, "FAVOURITES",
         "Slow-cooked mutton with okra, garlic and a rich tomato gravy.",
         "بامية لحم ضأن مطهوة ببطء مع الثوم وصلصة الطماطم الغنية.", new=True,
         vessel="a traditional hand-painted ceramic bowl with an ornate terracotta Arabic pattern rim"),
    item("Mango Butter Chicken", "دجاج بالزبدة والمانجو", 269, "FAVOURITES",
         "Creamy butter chicken prepared with Kesar mango and a signature spice blend.",
         "دجاج بالزبدة محضر بالمانجو الزعفرانية ومزيج توابل مميز.", new=True,
         vessel="a dark round serving bowl",
         extra="A rich, glossy, vivid orange-gold creamy curry sauce, generously drizzled in a crosshatch pattern with white cream, finished with a scatter of sliced green pistachios and a few saffron threads, with pieces of tender chicken visible beneath the sauce surface."),
    item("Arabic Butter Chicken", "دجاج عربي بالزبدة", 269, "FAVOURITES",
         "Classic creamy butter chicken prepared with a rich Arabic spice blend.",
         "دجاج بالزبدة الكلاسيكي محضر بمزيج توابل عربي غني.", new=True,
         vessel="a dark round serving bowl",
         extra="A rich, glossy, deep orange-red creamy curry sauce, generously drizzled in a crosshatch pattern with white cream, finished with a scatter of sliced almonds and pistachios, with pieces of tender chicken visible beneath the sauce surface."),

    # ---------------- CHARCOAL GRILL & MEDITERRANEAN SPECIALITIES ----------------
    item("Shish Tawook", "شيش طاووق", 219, "GRILL",
         "Skewers of grilled marinated chicken cubes with Arabic spices.",
         "أسياخ دجاج مكعبات متبلة ومشوية بالبهارات العربية.",
         extra="Two full skewers of grilled chicken cubes, generously sized, char-marked."),
    item("Chicken Kebab", "كباب دجاج", 219, "GRILL",
         "Minced chicken kebabs grilled over flame and served with garnish.",
         "كباب دجاج مفروم مشوي على اللهب ويُقدَّم مع إضافات."),
    item("Lamb Kebab", "كباب لحم غنم", 299, "GRILL",
         "Juicy minced lamb kebabs seasoned with herbs and spices.",
         "كباب لحم غنم مفروم طري متبل بالأعشاب والبهارات."),
    item("Grilled Chicken Wings", "أجنحة دجاج مشوية", 199, "GRILL",
         "Charcoal-grilled chicken wings with mild seasoning.",
         "أجنحة دجاج مشوية على الفحم بتتبيلة خفيفة."),
    item("Chicken Souvlaki", "سوفلاكي دجاج", 219, "GRILL",
         "Greek-style grilled chicken skewers marinated with lemon, garlic and Mediterranean herbs.",
         "أسياخ دجاج مشوية على الطريقة اليونانية متبلة بالليمون والثوم والأعشاب المتوسطية."),
    item("Mediterranean Grilled Fish", "سمك مشوي متوسطي", 269, "GRILL",
         "Fresh fish fillet grilled with lemon, garlic, olive oil and herbs.",
         "شرائح سمك طازجة مشوية بالليمون والثوم وزيت الزيتون والأعشاب."),
    item("Arabic Mixed Grill", "مشاوي عربية مشكلة", 399, "GRILL",
         "A generous platter of grilled chicken and kebabs served with bread, salad and sauces.",
         "طبق سخي من الدجاج المشوي والكباب يُقدَّم مع الخبز والسلطة والصلصات.",
         hero=True, vessel="a large long oval hammered copper sharing platter",
         extra="A large, generous sharing portion, abundant and impressive, filling the whole platter with an assortment of grilled chicken skewers, kebabs and lamb pieces, charred and glistening, never looking small or sparse."),
    item("Vegetarian Seekh Kebabs", "سيخ كباب نباتي", 199, "GRILL",
         "Spiced vegetable and paneer seekh kebabs grilled over charcoal and served with tahini.",
         "سيخ كباب نباتي متبل بالجبن والخضار مشوي على الفحم ويُقدَّم مع الطحينة.", veg=True, new=True),
    item("Grilled Chicken", "دجاج مشوي", 229, "GRILL",
         "Juicy grilled chicken served with herbs, lemon and fresh garnish.",
         "دجاج مشوي طري يُقدَّم مع الأعشاب والليمون وإضافات طازجة."),

    # ---------------- SIGNATURE ARABIC RICE ----------------
    item("Chicken Kabsa Rice", "أرز كبسة دجاج", 229, "RICE",
         "Aromatic spiced rice with chicken, tomato and Middle Eastern seasoning.",
         "أرز معطر بالبهارات مع الدجاج والطماطم والتوابل الشرق أوسطية."),
    item("Lamb Kabsa Rice", "أرز كبسة لحم غنم", 359, "RICE",
         "Tender lamb served over tomato-spiced basmati rice with aromatic Gulf spices.",
         "لحم غنم طري يُقدَّم فوق أرز بسمتي متبل بالطماطم وبهارات خليجية عطرية.", new=True),
    item("Chicken Mandi Rice", "أرز مندي دجاج", 229, "RICE",
         "Fragrant Arabic rice served with tender roasted chicken and traditional spices.",
         "أرز عربي معطر يُقدَّم مع دجاج محمص طري وبهارات تقليدية.",
         hero=True, extra="A whole roasted chicken, golden and glistening, mounded on a generous bed of fragrant rice."),
    item("Lamb Mandi Rice", "أرز مندي لحم غنم", 359, "RICE",
         "Slow-cooked lamb with fragrant basmati rice, cardamom and warm spices.",
         "لحم غنم مطهو ببطء مع أرز بسمتي معطر وهيل وبهارات دافئة.", new=True),
    item("Chicken Madhbi Rice", "أرز مضبي دجاج", 239, "RICE",
         "Charcoal-grilled marinated chicken served over aromatic Arabic rice.",
         "دجاج متبل مشوي على الفحم يُقدَّم فوق أرز عربي معطر.", new=True),
    item("Lamb Madhbi Rice", "أرز مضبي لحم غنم", 369, "RICE",
         "Grilled lamb served with fragrant spiced Arabic rice and house sauce.",
         "لحم غنم مشوي يُقدَّم مع أرز عربي متبل وصلصة خاصة بالمطعم.", new=True),
    item("Chicken Kharouf Rice", "أرز الخروف بالدجاج", 239, "RICE",
         "House-style roasted chicken served over aromatic rice inspired by traditional kharouf rice.",
         "دجاج محمص على طريقة البيت يُقدَّم فوق أرز معطر مستوحى من أرز الخروف التقليدي.", new=True),
    item("Lamb Kharouf Rice", "أرز الخروف", 379, "RICE",
         "Slow-roasted lamb served over fragrant spiced rice with toasted nuts.",
         "لحم غنم محمص ببطء يُقدَّم فوق أرز معطر متبل مع مكسرات محمصة.", new=True),

    # ---------------- BIRYANI & OTHER RICE ----------------
    item("Chicken Biryani", "برياني دجاج", 219, "BIRYANI",
         "Aromatic rice cooked with chicken, herbs and Indian spices.",
         "أرز معطر مطهو مع الدجاج والأعشاب والبهارات الهندية."),
    item("Chicken Fried Rice", "أرز دجاج مقلي", 179, "BIRYANI",
         "Savory fried rice tossed with chicken and vegetables.",
         "أرز مقلي شهي مع الدجاج والخضار."),
    item("Vegetable Biryani", "برياني خضار", 179, "BIRYANI",
         "Fragrant basmati rice layered with seasonal vegetables, herbs and Indian spices.",
         "أرز بسمتي معطر بطبقات من الخضار الموسمية والأعشاب والبهارات الهندية.", veg=True, new=True),
    item("Vegetable Fried Rice", "أرز خضار مقلي", 149, "BIRYANI",
         "Wok-tossed rice with vegetables and mild seasoning, prepared without egg.",
         "أرز مقلي بالخضار وتتبيلة خفيفة، يُحضَّر بدون بيض.", veg=True, new=True),

    # ---------------- SIDES, DESSERT & DRINKS ----------------
    item("French Fries", "بطاطا مقلية", 119, "SIDES",
         "Golden fries, lightly salted and served hot.",
         "بطاطا مقلية ذهبية ومملحة قليلاً تُقدَّم ساخنة.", veg=True,
         vessel="a traditional hand-painted ceramic bowl with an ornate terracotta Arabic pattern rim",
         extra="A generous, hearty mound of crisp golden fries with a small side ramekin of ketchup."),
    item("Peri Peri Fries", "بطاطا بيري بيري", 129, "SIDES",
         "Golden fries tossed in a spicy peri peri seasoning.",
         "بطاطا مقلية ذهبية بتتبيلة بيري بيري الحارة.", veg=True, new=True,
         vessel="a traditional hand-painted ceramic bowl with an ornate terracotta Arabic pattern rim",
         extra="A generous mound of crisp fries dusted with vivid red-orange peri peri seasoning, a lemon wedge tucked beside."),
    item("Cheese Fries", "بطاطا بالجبن", 149, "SIDES",
         "Golden fries loaded with melted cheese.",
         "بطاطا مقلية ذهبية مغطاة بالجبن الذائب.", veg=True, new=True,
         vessel="a traditional hand-painted ceramic bowl with an ornate terracotta Arabic pattern rim",
         extra="A generous mound of crisp fries draped in melted, stretchy cheese."),
    item("Arabic Bread (Pita)", "خبز عربي (بيتا)", 59, "SIDES",
         "Soft warm Arabic bread, perfect with dips and grills.",
         "خبز عربي طري ودافئ، مثالي مع المقبلات والمشاوي.", veg=True,
         vessel="a woven bread basket lined with a cloth napkin",
         extra="Exactly ONE single round of soft warm pita bread, lightly puffed, resting alone in the basket — not two, not three, only one piece. ABSOLUTELY NO dip, sauce, ramekin, or bowl of any kind anywhere in frame — the bread stands alone with only a light herb garnish, nothing else on the plate or basket."),
    item("Flat Bread", "خبز مسطح", 69, "SIDES",
         "Soft grilled flatbread, lightly brushed with ghee.",
         "خبز مسطح طري مشوي، مدهون قليلاً بالسمن.", veg=True,
         vessel="a plain wooden serving board",
         extra="Exactly ONE single large flatbread with light char-grill marks, lightly brushed with ghee for a subtle sheen, folded or laid flat alone on the board. No dip, sauce, ramekin, or bowl of any kind anywhere in frame."),
    item("Butter Naan", "خبز نان بالزبدة", 90, "SIDES",
         "Soft tandoor-baked naan finished with melted butter.",
         "خبز نان طري مخبوز بالتندور ومدهون بالزبدة الذائبة.", veg=True, new=True,
         vessel="a plain wooden serving board",
         extra="Exactly ONE single large teardrop-shaped naan, lightly charred with blister spots, glossy with melted butter, resting alone on the board. No dip, sauce, ramekin, or bowl of any kind anywhere in frame."),
    item("Garlic Naan", "خبز نان بالثوم", 95, "SIDES",
         "Soft tandoor-baked naan topped with fresh garlic and coriander.",
         "خبز نان طري مخبوز بالتندور ومغطى بالثوم الطازج والكزبرة.", veg=True, new=True,
         vessel="a plain wooden serving board",
         extra="Exactly ONE single large teardrop-shaped naan, lightly charred with blister spots, scattered with chopped garlic and fresh coriander, resting alone on the board. No dip, sauce, ramekin, or bowl of any kind anywhere in frame."),
    item("Cheese Naan", "خبز نان بالجبن", 105, "SIDES",
         "Soft tandoor-baked naan stuffed with melted cheese.",
         "خبز نان طري مخبوز بالتندور محشو بالجبن الذائب.", veg=True, new=True,
         vessel="a plain wooden serving board",
         extra="Exactly ONE single large teardrop-shaped naan, lightly charred with blister spots, torn open slightly to reveal a melted cheese pull inside, resting alone on the board. No dip, sauce, ramekin, or bowl of any kind anywhere in frame."),
    item("Kheer", "مهلبية", 89, "SIDES",
         "Traditional slow-cooked rice pudding with cardamom, saffron and nuts.",
         "مهلبية أرز تقليدية مطهوة ببطء بالهيل والزعفران والمكسرات.", veg=True,
         vessel="a small white ceramic bowl with a simple matte finish",
         extra="A creamy bowl of rice pudding topped with slivered almonds, pistachios and a few saffron strands."),
    item("Ice Cream", "آيس كريم", 69, "SIDES",
         "A scoop of classic ice cream served chilled.",
         "كرة آيس كريم كلاسيكية تُقدَّم باردة.", veg=True,
         vessel="a small glass dessert bowl",
         extra="Two generous scoops of ice cream, lightly melting at the edges, in a chilled glass bowl."),

    # ---------------- DRINKS ----------------
    item("Arabic Chai", "شاي عربي", 59, "DRINKS",
         "Traditional black tea with aromatic spices.",
         "شاي أسود تقليدي بالبهارات العطرية.", veg=True,
         vessel="a traditional small etched glass teacup on a brass saucer"),
    item("Masala Chai", "شاي ماسالا", 65, "DRINKS",
         "Spiced Indian-style milk tea with cardamom, ginger and cloves.",
         "شاي حليب هندي متبل بالهيل والزنجبيل والقرنفل.", veg=True,
         vessel="a traditional small etched glass teacup on a brass saucer"),
    item("Arabic Coffee", "قهوة عربية", 79, "DRINKS",
         "Traditional Arabic coffee with a rich aroma.",
         "قهوة عربية تقليدية برائحة غنية.", veg=True,
         vessel="a small white porcelain Arabic coffee cup (finjan) beside a traditional brass dallah coffee pot"),
    item("Mango Yogurt Smoothie", "سموذي المانجو باللبن", 119, "DRINKS",
         "A creamy chilled smoothie blending ripe mango and yogurt.",
         "سموذي بارد وكريمي من المانجو الناضجة واللبن.", veg=True, new=True,
         vessel="a tall glass"),
    item("Classic Yogurt Smoothie", "سموذي اللبن الكلاسيكي", 119, "DRINKS",
         "A refreshing chilled smoothie made with creamy yogurt.",
         "سموذي بارد ومنعش من اللبن الكريمي.", veg=True, new=True,
         vessel="a tall glass"),
    item("Chocolate Milkshake", "ميلك شيك الشوكولاتة", 119, "DRINKS",
         "A rich, creamy chocolate milkshake topped with whipped cream.",
         "ميلك شيك شوكولاتة غني وكريمي مغطى بالكريمة المخفوقة.", veg=True, new=True,
         vessel="a tall glass"),
    item("Strawberry Milkshake", "ميلك شيك الفراولة", 119, "DRINKS",
         "A sweet, creamy strawberry milkshake topped with whipped cream.",
         "ميلك شيك فراولة حلو وكريمي مغطى بالكريمة المخفوقة.", veg=True, new=True,
         vessel="a tall glass"),
    item("Fresh Lime Soda", "ليمون صودا طازج", 75, "DRINKS",
         "Fresh lime with soda, sweet or salted.",
         "ليمون طازج مع الصودا، حلو أو مملح.", veg=True, new=True,
         vessel="a tall glass"),
    item("Soft Drink", "مشروب غازي", 50, "DRINKS",
         "Choice of soft drink.",
         "اختيارك من المشروبات الغازية.", veg=True, new=True,
         vessel="a glass bottle or can of soft drink beside a glass of ice"),
    item("Still / Sparkling Water", "مياه عادية / غازية", 25, "DRINKS",
         "Still or sparkling water.",
         "مياه عادية أو غازية.", veg=True, new=True,
         vessel="a bottle of water beside a plain drinking glass"),
    item("Hot Chocolate", "شوكولاتة ساخنة", 90, "DRINKS",
         "Rich warm hot chocolate.",
         "شوكولاتة ساخنة غنية ودافئة.", veg=True, new=True,
         vessel="a white porcelain mug"),
    item("Vanilla Milkshake", "ميلك شيك الفانيليا", 119, "DRINKS",
         "A sweet, creamy vanilla milkshake topped with whipped cream.",
         "ميلك شيك فانيليا حلو وكريمي مغطى بالكريمة المخفوقة.", veg=True, new=True,
         vessel="a tall glass"),
    item("Mango Milkshake", "ميلك شيك المانجو", 119, "DRINKS",
         "A sweet, creamy mango milkshake topped with whipped cream.",
         "ميلك شيك مانجو حلو وكريمي مغطى بالكريمة المخفوقة.", veg=True, new=True,
         vessel="a tall glass"),
    item("Cold Coffee", "قهوة باردة", 85, "DRINKS",
         "A chilled, creamy blended coffee drink.",
         "مشروب قهوة بارد وكريمي ومخفوق.", veg=True, new=True,
         vessel="a tall glass"),
    item("Virgin Mojito", "موهيتو بدون كحول", 129, "DRINKS",
         "Fresh mint, lime and soda, a refreshing zero-proof mocktail.",
         "نعناع طازج وليمون وصودا، موهيتو منعش بدون كحول.", veg=True, new=True,
         vessel="a tall glass"),
    item("Fresh Juices", "عصائر طازجة", 89, "DRINKS",
         "A selection of seasonal fresh-pressed fruit juices.",
         "تشكيلة من العصائر الطازجة الموسمية.", veg=True, new=True,
         vessel="a tall glass"),
    # ---------------- SPIRITS & BAR ----------------
    item("Johnnie Walker Red Label", "جوني ووكر ليبل أحمر", 149, "SPIRITS",
         "Blended Scotch whisky, served neat or on the rocks.",
         "ويسكي اسكتلندي ممزوج، يُقدَّم صافياً أو مع الثلج.", new=True,
         vessel="a plain rocks glass with a single large ice cube"),
    item("Johnnie Walker Black Label", "جوني ووكر ليبل أسود", 169, "SPIRITS",
         "Aged blended Scotch whisky, served neat or on the rocks.",
         "ويسكي اسكتلندي ممزوج ومعتق، يُقدَّم صافياً أو مع الثلج.", new=True,
         vessel="a plain rocks glass with a single large ice cube"),
    item("Jameson", "جيمسون", 149, "SPIRITS",
         "Smooth Irish whiskey, served neat or on the rocks.",
         "ويسكي إيرلندي ناعم، يُقدَّم صافياً أو مع الثلج.", new=True,
         vessel="a plain rocks glass with a single large ice cube"),
    item("Jack Daniel's", "جاك دانيلز", 169, "SPIRITS",
         "Tennessee sour mash whiskey, served neat or on the rocks.",
         "ويسكي تينيسي، يُقدَّم صافياً أو مع الثلج.", new=True,
         vessel="a plain rocks glass with a single large ice cube"),
    item("Glenfiddich", "جلينفيديك", 199, "SPIRITS",
         "Single malt Scotch whisky, served neat or on the rocks.",
         "ويسكي اسكتلندي مقطر مفرد، يُقدَّم صافياً أو مع الثلج.", new=True,
         vessel="a plain rocks glass with a single large ice cube"),
    item("Bombay Sapphire", "بومباي سافير", 149, "SPIRITS",
         "London dry gin, served neat or on the rocks.",
         "جن لندن الجاف، يُقدَّم صافياً أو مع الثلج.", new=True,
         vessel="a plain rocks glass with a single large ice cube"),
    item("Jose Cuervo Gold", "خوسيه كويرفو جولد", 149, "SPIRITS",
         "Gold tequila, served neat or on the rocks.",
         "تيكيلا ذهبية، تُقدَّم صافية أو مع الثلج.", new=True,
         vessel="a plain rocks glass with a single large ice cube"),
    item("Bacardi", "باكاردي", 139, "SPIRITS",
         "White rum, served neat or on the rocks.",
         "رم أبيض، يُقدَّم صافياً أو مع الثلج.", new=True,
         vessel="a plain rocks glass with a single large ice cube"),
    item("Captain Morgan", "كابتن مورغان", 139, "SPIRITS",
         "Spiced rum, served neat or on the rocks.",
         "رم متبل، يُقدَّم صافياً أو مع الثلج.", new=True,
         vessel="a plain rocks glass with a single large ice cube"),
    item("Smirnoff", "سميرنوف", 129, "SPIRITS",
         "Classic vodka, served neat or on the rocks.",
         "فودكا كلاسيكية، تُقدَّم صافية أو مع الثلج.", new=True,
         vessel="a plain rocks glass with a single large ice cube"),
    item("Absolut", "أبسولوت", 139, "SPIRITS",
         "Premium vodka, served neat or on the rocks.",
         "فودكا فاخرة، تُقدَّم صافية أو مع الثلج.", new=True,
         vessel="a plain rocks glass with a single large ice cube"),
    item("Grey Goose", "غراي غوس", 199, "SPIRITS",
         "Super-premium French vodka, served neat or on the rocks.",
         "فودكا فرنسية فائقة الفخامة، تُقدَّم صافية أو مع الثلج.", new=True,
         vessel="a plain rocks glass with a single large ice cube"),
    item("White Wine", "نبيذ أبيض", 149, "SPIRITS",
         "A glass of chilled white wine.",
         "كأس من النبيذ الأبيض المثلج.", veg=True, new=True,
         vessel="a stemmed white wine glass"),
    item("Red Wine", "نبيذ أحمر", 149, "SPIRITS",
         "A glass of red wine.",
         "كأس من النبيذ الأحمر.", veg=True, new=True,
         vessel="a stemmed red wine glass"),
    item("Red Saigon Beer", "بيرة سايغون الحمراء", 85, "SPIRITS",
         "A local Vietnamese lager, served ice cold.",
         "جعة فيتنامية محلية، تُقدَّم باردة جداً.", veg=True, new=True,
         vessel="a chilled beer bottle beside a plain glass"),
    item("Green Saigon Beer", "بيرة سايغون الخضراء", 95, "SPIRITS",
         "A local Vietnamese export lager, served ice cold.",
         "جعة فيتنامية محلية للتصدير، تُقدَّم باردة جداً.", veg=True, new=True,
         vessel="a chilled beer bottle beside a plain glass"),
    item("Heineken", "هاينكن", 100, "SPIRITS",
         "A Dutch lager, served ice cold.",
         "جعة هولندية، تُقدَّم باردة جداً.", veg=True, new=True,
         vessel="a chilled beer bottle beside a plain glass"),
    item("Budweiser", "بودفايزر", 100, "SPIRITS",
         "An American lager, served ice cold.",
         "جعة أمريكية، تُقدَّم باردة جداً.", veg=True, new=True,
         vessel="a chilled beer bottle beside a plain glass"),
]

if __name__ == "__main__":
    with open("items.json", "w") as f:
        json.dump(items, f, indent=2, ensure_ascii=False)
    print(f"Wrote {len(items)} items to items.json ({sum(1 for i in items if i['hero'])} heroes)")
