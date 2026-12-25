"""Начальное содержимое БД: города, квесты, загадки и задания.

Загружается ОДИН раз, когда таблица городов пуста; обычные запуски
приложения ничего не перезаписывают.

Каждый текст задан словарём {язык: текст}, поэтому все переводы одного
элемента лежат рядом. Чтобы добавить контент, просто добавьте словарь в
нужный список. Связи по ID — как в ТЗ:
  * загадка связана с заданием через riddle_id (колонка «Riddle ID»);
  * порядок загадок в квесте — поле riddle_order.
Если у загадки несколько заданий, игроку показывается случайное.
Необязательный ключ квеста 'visibility' ('public' по умолчанию или 'private').
Необязательный ключ 'image' (имя файла в static/img/quests/) у загадки и
задания включает фото на экране «правильно» и на экране с фактом.
"""

CITIES = [
    {
        'id': 1,
        'name': {
            'en': 'Barreiro', 'pt': 'Barreiro', 'de': 'Barreiro',
            'es': 'Barreiro', 'hi': 'बैरेइरो', 'ru': 'Баррейру',
        },
    },
    {
        'id': 2,
        'name': {
            'en': 'Lisbon', 'pt': 'Lisboa', 'de': 'Lissabon',
            'es': 'Lisboa', 'hi': 'लिस्बन', 'ru': 'Лиссабон',
        },
    },
]

# image — имя файла в static/img/quests/ (если файла нет, будет заглушка).
# Длина и время у квестов «Граффити Баррейру» и «Nova IMS» — условные,
# замените на реальные, когда маршруты будут готовы.
QUESTS = [
    {
        'id': 1,
        'city_id': 1,
        'slug': 'parque-polis',
        'image': 'parque-polis.jpg',
        'distance_m': 1600,
        'duration_min': 60,
        'price': None,
        'title': {
            'en': 'Polis Leisure Park',
            'pt': 'Parque de Lazer Polis',
            'de': 'Freizeitpark Polis',
            'es': 'Parque de Ocio Polis',
            'hi': 'पोलिस लीज़र पार्क',
            'ru': 'Парк отдыха Полис',
        },
        'description': {
            'en': 'A relaxed park walk with riddles about trees and nature.',
            'pt': (
                'Um passeio tranquilo pelo parque com enigmas sobre árvores '
                'e natureza.'
            ),
            'de': (
                'Ein entspannter Parkspaziergang mit Rätseln über Bäume und '
                'die Natur.'
            ),
            'es': (
                'Un paseo tranquilo por el parque con acertijos sobre '
                'árboles y naturaleza.'
            ),
            'hi': (
                'पार्क में एक आरामदायक सैर, जिसमें पेड़ों और प्रकृति से '
                'जुड़ी पहेलियाँ हैं।'
            ),
            'ru': (
                'Уютный маршрут по парку с загадками о деревьях и природе.'
            ),
        },
        'route': {
            'en': (
                'Follow the park paths from the main entrance and visit '
                'the trees in order. At every stop you solve a riddle and '
                'then complete a small task.'
            ),
            'pt': (
                'Siga os caminhos do parque a partir da entrada principal '
                'e visite as árvores por ordem. Em cada paragem resolve um '
                'enigma e depois cumpre uma pequena tarefa.'
            ),
            'de': (
                'Folge den Parkwegen vom Haupteingang und besuche die Bäume '
                'der Reihe nach. An jeder Station löst du ein Rätsel und '
                'erfüllst danach eine kleine Aufgabe.'
            ),
            'es': (
                'Sigue los senderos del parque desde la entrada principal '
                'y visita los árboles en orden. En cada parada resuelves un '
                'acertijo y luego completas una pequeña tarea.'
            ),
            'hi': (
                'मुख्य प्रवेश द्वार से पार्क के रास्तों पर चलिए और पेड़ों '
                'तक क्रम से पहुँचिए। हर पड़ाव पर एक पहेली सुलझाइए और फिर '
                'एक छोटा-सा कार्य पूरा कीजिए।'
            ),
            'ru': (
                'Идите по дорожкам парка от главного входа и посещайте '
                'деревья по порядку. На каждой остановке вы разгадываете '
                'загадку, а затем выполняете небольшое задание.'
            ),
        },
        'start_point': {
            'en': 'Main entrance of Polis Leisure Park',
            'pt': 'Entrada principal do Parque de Lazer Polis',
            'de': 'Haupteingang des Freizeitparks Polis',
            'es': 'Entrada principal del Parque de Ocio Polis',
            'hi': 'पोलिस लीज़र पार्क का मुख्य प्रवेश द्वार',
            'ru': 'Главный вход в парк отдыха Полис',
        },
    },
    {
        'id': 2,
        'city_id': 1,
        'slug': 'barreiro-graffiti',
        'image': 'barreiro-graffiti.jpg',
        'distance_m': 2400,
        'duration_min': 90,
        'price': None,
        'title': {
            'en': 'Barreiro Graffiti',
            'pt': 'Graffiti Barreiro',
            'de': 'Graffiti Barreiro',
            'es': 'Graffiti Barreiro',
            'hi': 'बैरेइरो ग्रैफ़िटी',
            'ru': 'Граффити Баррейру',
        },
        'description': {
            'en': (
                'Discover the street art of Barreiro and the stories '
                'painted on its walls.'
            ),
            'pt': (
                'Descubra a arte urbana do Barreiro e as histórias '
                'pintadas nas paredes.'
            ),
            'de': (
                'Entdecke die Street-Art von Barreiro und die Geschichten, '
                'die auf ihren Wänden stehen.'
            ),
            'es': (
                'Descubre el arte urbano de Barreiro y las historias '
                'pintadas en sus paredes.'
            ),
            'hi': (
                'बैरेइरो की स्ट्रीट आर्ट और दीवारों पर रंगी कहानियों को '
                'जानिए।'
            ),
            'ru': (
                'Прогулка по уличному искусству Баррейру и историям, '
                'которые скрываются на стенах.'
            ),
        },
        'route': {
            'en': 'A walk through the city centre from mural to mural.',
            'pt': 'Um passeio pelo centro da cidade, de mural em mural.',
            'de': 'Ein Spaziergang durch die Innenstadt von Wandbild zu Wandbild.',
            'es': 'Un paseo por el centro de la ciudad, de mural en mural.',
            'hi': 'शहर के केंद्र में एक सैर, एक भित्तिचित्र से दूसरे तक।',
            'ru': 'Прогулка по центру города от одного мурала к другому.',
        },
        'start_point': {
            'en': 'Barreiro city centre',
            'pt': 'Centro do Barreiro',
            'de': 'Innenstadt von Barreiro',
            'es': 'Centro de Barreiro',
            'hi': 'बैरेइरो शहर का केंद्र',
            'ru': 'Центр Баррейру',
        },
    },
    {
        'id': 3,
        'city_id': 2,
        'slug': 'nova-ims',
        'image': 'nova-ims.jpg',
        'distance_m': 1200,
        'duration_min': 45,
        'price': None,
        'title': {
            'en': 'Nova IMS', 'pt': 'Nova IMS', 'de': 'Nova IMS',
            'es': 'Nova IMS', 'hi': 'Nova IMS', 'ru': 'Nova IMS',
        },
        'description': {
            'en': (
                'Explore the Nova IMS campus and discover how data can '
                'reveal a city in a new way.'
            ),
            'pt': (
                'Explore o campus da Nova IMS e descubra como os dados '
                'revelam a cidade de outra forma.'
            ),
            'de': (
                'Erkunde den Campus der Nova IMS und entdecke, wie Daten '
                'eine Stadt in neuem Licht zeigen.'
            ),
            'es': (
                'Explora el campus de Nova IMS y descubre cómo los datos '
                'revelan una ciudad de una forma nueva.'
            ),
            'hi': (
                'Nova IMS परिसर घूमिए और जानिए कि डेटा किसी शहर को कैसे '
                'नए ढंग से दिखाता है।'
            ),
            'ru': (
                'Исследуйте кампус Nova IMS и узнайте, как данные '
                'помогают видеть город по-новому.'
            ),
        },
        'route': {
            'en': 'A short walk around the campus, stop by stop.',
            'pt': 'Um curto passeio pelo campus, paragem a paragem.',
            'de': 'Ein kurzer Rundgang über den Campus, Station für Station.',
            'es': 'Un breve paseo por el campus, parada a parada.',
            'hi': 'परिसर में एक छोटी सैर, पड़ाव दर पड़ाव।',
            'ru': 'Небольшая прогулка по кампусу от пункта к пункту.',
        },
        'start_point': {
            'en': 'Nova IMS campus entrance',
            'pt': 'Entrada do campus da Nova IMS',
            'de': 'Eingang zum Campus der Nova IMS',
            'es': 'Entrada al campus de Nova IMS',
            'hi': 'Nova IMS परिसर का प्रवेश द्वार',
            'ru': 'Вход в кампус Nova IMS',
        },
    },
]

# ID и порядок взяты из первой таблицы ТЗ: строки идут в порядке
# Sobreiro (ID 1) -> Ameixoeira (ID 3) -> Ginkgo (ID 2).
RIDDLES = [
    {
        'id': 1,
        'quest_id': 1,
        'order': 1,  # Sobreiro — пробковый дуб
        'question': {
            'en': 'Which tree can lose its “clothes” and stay alive?',
            'pt': 'Que árvore pode perder a sua «roupa» e continuar viva?',
            'de': (
                'Welcher Baum kann seine „Kleidung“ verlieren und trotzdem '
                'am Leben bleiben?'
            ),
            'es': '¿Qué árbol puede perder su «ropa» y seguir vivo?',
            'hi': (
                'कौन-सा पेड़ अपने «कपड़े» उतर जाने पर भी जीवित रहता है?'
            ),
            'ru': 'Какое дерево может лишиться своей «одежды» и остаться живым?',
        },
        'hint1': {
            'en': 'Its bark is a valuable material.',
            'pt': 'A sua casca é um material valioso.',
            'de': 'Seine Rinde ist ein wertvoller Rohstoff.',
            'es': 'Su corteza es un material valioso.',
            'hi': 'इसकी छाल एक मूल्यवान सामग्री है।',
            'ru': 'Его кора — ценный материал.',
        },
        'hint2': {
            'en': 'A thick layer is peeled off it to make many different things.',
            'pt': (
                'Retira-se-lhe uma camada espessa para fabricar muitos '
                'objetos.'
            ),
            'de': (
                'Man schält eine dicke Schicht ab, um viele verschiedene '
                'Dinge herzustellen.'
            ),
            'es': (
                'Se le quita una capa gruesa para fabricar muchos objetos.'
            ),
            'hi': (
                'इसकी मोटी परत उतारकर कई तरह की चीज़ें बनाई जाती हैं।'
            ),
            'ru': 'С неё снимают толстый слой для изготовления разных вещей.',
        },
        'hint3': {
            'en': 'The cork oak — Sobreiro.',
            'pt': 'O sobreiro — a árvore da cortiça.',
            'de': 'Die Korkeiche — Sobreiro.',
            'es': 'El alcornoque — Sobreiro.',
            'hi': 'कॉर्क ओक — सोबरेइरो (Sobreiro)।',
            'ru': 'Пробковый дуб — Sobreiro.',
        },
        'answers': {
            'en': 'cork oak|cork tree|cork|sobreiro|quercus suber',
            'pt': 'sobreiro|sobro|árvore da cortiça|carvalho da cortiça',
            'de': 'korkeiche|kork eiche|korkbaum|kork',
            'es': 'alcornoque|árbol del corcho|corcho',
            'hi': 'कॉर्क ओक|कॉर्क|सोबरेइरो|कॉर्क का पेड़',
            'ru': 'пробковый дуб|пробковое дерево|пробка|соброй|собрейро',
        },
    },
    {
        'id': 3,
        'quest_id': 1,
        'order': 2,  # Ameixoeira — слива
        'question': {
            'en': (
                'Which tree dresses in white flowers in spring and offers '
                'sweet stone fruit in summer?'
            ),
            'pt': (
                'Que árvore se enfeita de flores brancas na primavera e '
                'oferece frutos doces com caroço no verão?'
            ),
            'de': (
                'Welcher Baum schmückt sich im Frühling mit weißen Blüten '
                'und bietet im Sommer süße Steinfrüchte?'
            ),
            'es': (
                '¿Qué árbol se adorna con flores blancas en primavera y '
                'ofrece en verano frutos dulces con hueso?'
            ),
            'hi': (
                'कौन-सा पेड़ वसंत में सफ़ेद फूलों से सज जाता है और गर्मियों '
                'में गुठली वाले मीठे फल देता है?'
            ),
            'ru': (
                'Какое дерево весной украшает себя белыми цветами, а летом '
                'предлагает сладкие плоды с косточкой?'
            ),
        },
        'hint1': {
            'en': 'Its blossom looks like a cloud.',
            'pt': 'A sua floração parece uma nuvem.',
            'de': 'Seine Blüte sieht aus wie eine Wolke.',
            'es': 'Su floración parece una nube.',
            'hi': 'इसके फूल बादल जैसे दिखते हैं।',
            'ru': 'Его цветение напоминает облако.',
        },
        'hint2': {
            'en': 'The fruit can be purple, red or yellow.',
            'pt': 'Os frutos podem ser roxos, vermelhos ou amarelos.',
            'de': 'Die Früchte können violett, rot oder gelb sein.',
            'es': 'Los frutos pueden ser morados, rojos o amarillos.',
            'hi': 'इसके फल बैंगनी, लाल या पीले हो सकते हैं।',
            'ru': 'Плоды бывают фиолетовыми, красными и жёлтыми.',
        },
        'hint3': {
            'en': 'The plum tree — Ameixoeira.',
            'pt': 'A ameixoeira — Ameixoeira.',
            'de': 'Der Pflaumenbaum — Ameixoeira.',
            'es': 'El ciruelo — Ameixoeira.',
            'hi': 'आलूबुखारे का पेड़ — अमेइशोइरा (Ameixoeira)।',
            'ru': 'Слива — Ameixoeira.',
        },
        'answers': {
            'en': 'plum|plum tree|ameixoeira',
            'pt': 'ameixoeira|ameixeira|ameixa',
            'de': 'pflaume|pflaumenbaum|zwetschge|zwetschgenbaum',
            'es': 'ciruelo|ciruela',
            'hi': 'आलूबुखारा|आलूबुखारे का पेड़|आलू बुखारा|अमेइशोइरा',
            'ru': 'слива|сливовое дерево|сливовое',
        },
    },
    {
        'id': 2,
        'quest_id': 1,
        'order': 3,  # Ginkgo biloba — гинкго двулопастный
        'question': {
            'en': (
                'Which tree is called a living fossil because its relatives '
                'lived in the time of the dinosaurs?'
            ),
            'pt': (
                'Que árvore é chamada «fóssil vivo» porque os seus parentes '
                'existiam no tempo dos dinossauros?'
            ),
            'de': (
                'Welcher Baum wird „lebendes Fossil“ genannt, weil seine '
                'Verwandten schon zur Zeit der Dinosaurier lebten?'
            ),
            'es': (
                '¿Qué árbol se llama «fósil viviente» porque sus parientes '
                'existían en la época de los dinosaurios?'
            ),
            'hi': (
                'किस पेड़ को «जीवित जीवाश्म» कहा जाता है, क्योंकि उसके '
                'रिश्तेदार डायनासोरों के ज़माने में मौजूद थे?'
            ),
            'ru': (
                'Какое дерево называют живым ископаемым, потому что его '
                'родственники существовали во времена динозавров?'
            ),
        },
        'hint1': {
            'en': 'Its evolutionary history spans hundreds of millions of years.',
            'pt': 'A sua história evolutiva tem centenas de milhões de anos.',
            'de': (
                'Seine Entwicklungsgeschichte reicht Hunderte Millionen '
                'Jahre zurück.'
            ),
            'es': 'Su historia evolutiva abarca cientos de millones de años.',
            'hi': 'इसका विकास-इतिहास करोड़ों वर्ष पुराना है।',
            'ru': 'Его эволюционная история насчитывает сотни миллионов лет.',
        },
        'hint2': {
            'en': 'It is the only living member of its group.',
            'pt': 'É o único representante vivo do seu grupo.',
            'de': 'Er ist der einzige lebende Vertreter seiner Gruppe.',
            'es': 'Es el único representante vivo de su grupo.',
            'hi': 'यह अपने समूह का एकमात्र जीवित सदस्य है।',
            'ru': 'Это единственный современный представитель своей группы.',
        },
        'hint3': {
            'en': 'The ginkgo — Ginkgo biloba.',
            'pt': 'O ginkgo — Ginkgo biloba.',
            'de': 'Der Ginkgo — Ginkgo biloba.',
            'es': 'El ginkgo — Ginkgo biloba.',
            'hi': 'जिंकगो — Ginkgo biloba।',
            'ru': 'Гинкго — Ginkgo biloba.',
        },
        'answers': {
            'en': 'ginkgo|gingko|ginkgo biloba|maidenhair tree',
            'pt': 'ginkgo|ginkgo biloba|ginco',
            'de': 'ginkgo|ginkgo biloba|ginkgobaum|fächerblattbaum',
            'es': 'ginkgo|ginkgo biloba|ginko',
            'hi': 'जिंकगो|गिंगको|जिंको|जिन्कगो|जिंकगो बाइलोबा',
            'ru': 'гинкго|гингко|гинкго двулопастный|гинкго билоба',
        },
    },
]

# riddle_id — значение из колонки «Riddle ID» второй таблицы ТЗ.
CHALLENGES = [
    {
        'id': 1,
        'riddle_id': 1,  # Sobreiro
        'question': {
            'en': (
                'Look at the branches or the ground under the tree. What is '
                'the fruit of an oak called?'
            ),
            'pt': (
                'Observe os ramos ou o chão debaixo da árvore. Como se chama '
                'o fruto do carvalho?'
            ),
            'de': (
                'Schau dir die Zweige oder den Boden unter dem Baum an. Wie '
                'heißt die Frucht der Eiche?'
            ),
            'es': (
                'Mira las ramas o el suelo bajo el árbol. ¿Cómo se llama el '
                'fruto de los robles?'
            ),
            'hi': (
                'पेड़ की शाखाओं या उसके नीचे की ज़मीन को देखिए। ओक के फल को '
                'क्या कहते हैं?'
            ),
            'ru': (
                'Посмотрите на ветви или землю под деревом. Как называется '
                'плод дуба?'
            ),
        },
        'hint1': {
            'en': 'Look for a small oval fruit.',
            'pt': 'Procure um pequeno fruto oval.',
            'de': 'Such nach einer kleinen ovalen Frucht.',
            'es': 'Busca un fruto pequeño y ovalado.',
            'hi': 'एक छोटा अंडाकार फल खोजिए।',
            'ru': 'Ищите небольшой овальный плод.',
        },
        'hint2': {
            'en': 'It has a hard shell and a little “cap”.',
            'pt': 'Tem uma casca dura e um pequeno «chapéu».',
            'de': 'Sie hat eine harte Schale und ein kleines „Hütchen“.',
            'es': 'Tiene una cáscara dura y un pequeño «sombrerito».',
            'hi': (
                'इसका खोल सख़्त होता है और ऊपर एक छोटी-सी «टोपी» होती है।'
            ),
            'ru': 'У него твёрдая оболочка и маленькая «шапочка».',
        },
        'hint3': {
            'en': 'An acorn (bolota).',
            'pt': 'Uma bolota.',
            'de': 'Die Eichel (bolota).',
            'es': 'Una bellota (bolota).',
            'hi': 'बलूत का फल — एकॉर्न (bolota)।',
            'ru': 'Жёлудь (bolota).',
        },
        'answers': {
            'en': 'acorn|acorns|bolota',
            'pt': 'bolota|bolotas',
            'de': 'eichel|eicheln',
            'es': 'bellota|bellotas',
            'hi': 'बलूत का फल|बलूत फल|बलूत|एकॉर्न|एकोर्न|बोलोता',
            'ru': 'желудь|желуди',
        },
        'fact': {
            'en': (
                'Cork oak acorns feed birds and mammals; the tree itself '
                'can live for several hundred years.'
            ),
            'pt': (
                'As bolotas do sobreiro alimentam aves e mamíferos; a '
                'própria árvore pode viver várias centenas de anos.'
            ),
            'de': (
                'Die Eicheln der Korkeiche dienen Vögeln und Säugetieren '
                'als Nahrung; der Baum selbst kann mehrere Hundert Jahre '
                'alt werden.'
            ),
            'es': (
                'Las bellotas del alcornoque alimentan a aves y mamíferos; '
                'el propio árbol puede vivir varios cientos de años.'
            ),
            'hi': (
                'कॉर्क ओक के बलूत फल पक्षियों और स्तनधारियों का भोजन हैं; '
                'यह पेड़ स्वयं कई सौ वर्षों तक जीवित रह सकता है।'
            ),
            'ru': (
                'Жёлуди пробкового дуба служат пищей для птиц и '
                'млекопитающих; само дерево может жить несколько сотен лет.'
            ),
        },
        'season': {
            'en': 'Autumn, usually September–November, for acorns.',
            'pt': 'Outono, normalmente de setembro a novembro, para as bolotas.',
            'de': 'Herbst, meist September bis November, wegen der Eicheln.',
            'es': 'Otoño, normalmente de septiembre a noviembre, por las bellotas.',
            'hi': 'शरद ऋतु, आमतौर पर सितंबर–नवंबर, बलूत फलों के लिए।',
            'ru': 'Осень, обычно сентябрь–ноябрь, для желудей.',
        },
    },
    {
        'id': 2,
        'riddle_id': 2,  # Ginkgo biloba
        'question': {
            'en': 'Look at a leaf. How many main lobes can you usually see?',
            'pt': 'Observe uma folha. Quantos lóbulos principais se veem normalmente?',
            'de': (
                'Betrachte ein Blatt. Wie viele Hauptlappen sind '
                'normalerweise zu sehen?'
            ),
            'es': (
                'Mira una hoja. ¿Cuántos lóbulos principales se ven '
                'normalmente?'
            ),
            'hi': (
                'एक पत्ती को देखिए। आमतौर पर उसमें कितनी मुख्य पालियाँ '
                'दिखती हैं?'
            ),
            'ru': (
                'Посмотрите на лист. Сколько основных лопастей обычно '
                'заметно?'
            ),
        },
        'hint1': {
            'en': 'The species name gives you the answer.',
            'pt': 'O nome da espécie dá a resposta.',
            'de': 'Der Artname verrät dir die Antwort.',
            'es': 'El nombre de la especie te da la respuesta.',
            'hi': 'प्रजाति का नाम ही उत्तर बता देता है।',
            'ru': 'Название вида подсказывает ответ.',
        },
        'hint2': {
            'en': 'The leaf often has a notch dividing it into two parts.',
            'pt': (
                'A folha tem muitas vezes um corte que a divide em duas '
                'partes.'
            ),
            'de': (
                'Das Blatt hat oft eine Einkerbung, die es in zwei Teile '
                'teilt.'
            ),
            'es': (
                'La hoja suele tener una muesca que la divide en dos partes.'
            ),
            'hi': (
                'पत्ती में अक्सर एक कटाव दिखता है जो उसे दो हिस्सों में '
                'बाँटता है।'
            ),
            'ru': (
                'У листа часто видна выемка, разделяющая его на две части.'
            ),
        },
        'hint3': {
            'en': 'Two lobes.',
            'pt': 'Dois lóbulos.',
            'de': 'Zwei Lappen.',
            'es': 'Dos lóbulos.',
            'hi': 'दो पालियाँ।',
            'ru': 'Две лопасти.',
        },
        'answers': {
            'en': '2|two|two lobes|2 lobes',
            'pt': '2|dois|dois lóbulos|2 lóbulos',
            'de': '2|zwei|zwei lappen|2 lappen',
            'es': '2|dos|dos lóbulos|2 lóbulos',
            'hi': '2|२|दो|दो पालियाँ|2 पालियाँ',
            'ru': '2|два|две|две лопасти|2 лопасти',
        },
        'fact': {
            'en': (
                'Ginkgo trees survived the atomic bombing of Hiroshima and '
                'became a symbol of Japan’s recovery.'
            ),
            'pt': (
                'Os ginkgos sobreviveram ao bombardeamento atómico de '
                'Hiroxima e tornaram-se um símbolo da recuperação do Japão.'
            ),
            'de': (
                'Ginkgobäume überlebten den Atombombenabwurf auf Hiroshima '
                'und wurden zu einem Symbol für Japans Wiederaufbau.'
            ),
            'es': (
                'Los ginkgos sobrevivieron al bombardeo atómico de Hiroshima '
                'y se convirtieron en un símbolo de la recuperación de Japón.'
            ),
            'hi': (
                'जिंकगो के पेड़ हिरोशिमा पर परमाणु बमबारी में बच गए थे और '
                'जापान के पुनर्निर्माण का प्रतीक बन गए।'
            ),
            'ru': (
                'Деревья этого вида пережили атомную бомбардировку '
                'Хиросимы и стали символом восстановления Японии.'
            ),
        },
        'season': {
            'en': 'April–November; autumn for the seeds of female trees.',
            'pt': 'De abril a novembro; outono para as sementes das árvores femininas.',
            'de': 'April bis November; Herbst für die Samen der weiblichen Bäume.',
            'es': 'De abril a noviembre; otoño para las semillas de los árboles hembra.',
            'hi': 'अप्रैल–नवंबर; मादा पेड़ों के बीजों के लिए शरद ऋतु।',
            'ru': 'Апрель–ноябрь; осень для семян женского дерева.',
        },
    },
    {
        'id': 3,
        'riddle_id': 3,  # Ameixoeira
        'question': {
            'en': (
                'If the tree is in bloom, look at its flowers. What helps a '
                'flower turn into fruit?'
            ),
            'pt': (
                'Se a árvore estiver em flor, observe as flores. O que ajuda '
                'uma flor a transformar-se em fruto?'
            ),
            'de': (
                'Wenn der Baum blüht, schau dir die Blüten an. Was hilft '
                'einer Blüte, zur Frucht zu werden?'
            ),
            'es': (
                'Si el árbol está en flor, fíjate en las flores. ¿Qué ayuda '
                'a que una flor se convierta en fruto?'
            ),
            'hi': (
                'अगर पेड़ पर फूल आए हों, तो उन्हें ध्यान से देखिए। फूल को फल '
                'बनने में क्या मदद करता है?'
            ),
            'ru': (
                'Если дерево цветёт, рассмотрите цветы. Что помогает цветку '
                'превратиться в плод?'
            ),
        },
        'hint1': {
            'en': 'Without this step, no fruit will form.',
            'pt': 'Sem este passo, o fruto não se forma.',
            'de': 'Ohne diesen Schritt bildet sich keine Frucht.',
            'es': 'Sin este paso no se forma el fruto.',
            'hi': 'इस चरण के बिना फल नहीं बनेगा।',
            'ru': 'Без этого шага плод не сформируется.',
        },
        'hint2': {
            'en': 'Pollen must reach the female part of the flower.',
            'pt': 'O pólen tem de chegar à parte feminina da flor.',
            'de': 'Der Pollen muss auf den weiblichen Teil der Blüte gelangen.',
            'es': 'El polen debe llegar a la parte femenina de la flor.',
            'hi': 'परागकण को फूल के मादा भाग तक पहुँचना होता है।',
            'ru': 'Пыльца должна попасть на женскую часть цветка.',
        },
        'hint3': {
            'en': 'Pollination.',
            'pt': 'A polinização.',
            'de': 'Die Bestäubung.',
            'es': 'La polinización.',
            'hi': 'परागण।',
            'ru': 'Опыление.',
        },
        'answers': {
            'en': 'pollination|pollinating|pollinate',
            'pt': 'polinização|polinizacao',
            'de': 'bestäubung',
            'es': 'polinización',
            'hi': 'परागण|परागन|पॉलिनेशन',
            'ru': 'опыление',
        },
        'fact': {
            'en': (
                'Plum blossoms attract bees and other insects. Flowering '
                'often falls in late winter and spring.'
            ),
            'pt': (
                'As flores da ameixoeira atraem abelhas e outros insetos. A '
                'floração ocorre muitas vezes no fim do inverno e na '
                'primavera.'
            ),
            'de': (
                'Pflaumenblüten locken Bienen und andere Insekten an. Die '
                'Blütezeit liegt oft Ende Winter und im Frühling.'
            ),
            'es': (
                'Las flores del ciruelo atraen a abejas y otros insectos. La '
                'floración suele ocurrir a finales del invierno y en '
                'primavera.'
            ),
            'hi': (
                'आलूबुखारे के फूल मधुमक्खियों और अन्य कीटों को आकर्षित करते '
                'हैं। फूल अक्सर सर्दियों के अंत और वसंत में खिलते हैं।'
            ),
            'ru': (
                'Цветы сливы привлекают пчёл и других насекомых. Цветение '
                'часто приходится на конец зимы и весну.'
            ),
        },
        'season': {
            'en': 'February–April, during flowering.',
            'pt': 'De fevereiro a abril, durante a floração.',
            'de': 'Februar bis April, während der Blüte.',
            'es': 'De febrero a abril, durante la floración.',
            'hi': 'फरवरी–अप्रैल, फूल खिलने के दौरान।',
            'ru': 'Февраль–апрель во время цветения.',
        },
    },
]


def load(db):
    """Записать начальное содержимое в БД и сохранить изменения."""
    for city in CITIES:
        db.execute('INSERT INTO wq_city (id) VALUES (?)', (city['id'],))
        db.executemany(
            'INSERT INTO wq_city_text (city_id, lang, name) VALUES (?, ?, ?)',
            [(city['id'], lang, name) for lang, name in city['name'].items()],
        )

    for quest in QUESTS:
        db.execute(
            'INSERT INTO wq_quest '
            '(id, city_id, slug, image, distance_m, duration_min, price, '
            'visibility) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
            (
                quest['id'], quest['city_id'], quest['slug'], quest['image'],
                quest['distance_m'], quest['duration_min'], quest['price'],
                quest.get('visibility', 'public'),
            ),
        )
        db.executemany(
            'INSERT INTO wq_quest_text '
            '(quest_id, lang, title, description, route, start_point) '
            'VALUES (?, ?, ?, ?, ?, ?)',
            [
                (
                    quest['id'], lang, title,
                    quest['description'].get(lang),
                    quest['route'].get(lang),
                    quest['start_point'].get(lang),
                )
                for lang, title in quest['title'].items()
            ],
        )

    for riddle in RIDDLES:
        db.execute(
            'INSERT INTO wq_riddle (id, quest_id, riddle_order, image) '
            'VALUES (?, ?, ?, ?)',
            (
                riddle['id'], riddle['quest_id'], riddle['order'],
                riddle.get('image'),
            ),
        )
        db.executemany(
            'INSERT INTO wq_riddle_text '
            '(riddle_id, lang, question, hint1, hint2, hint3, answers) '
            'VALUES (?, ?, ?, ?, ?, ?, ?)',
            [
                (
                    riddle['id'], lang, question,
                    riddle['hint1'].get(lang),
                    riddle['hint2'].get(lang),
                    riddle['hint3'].get(lang),
                    riddle['answers'][lang],
                )
                for lang, question in riddle['question'].items()
            ],
        )

    for challenge in CHALLENGES:
        db.execute(
            'INSERT INTO wq_challenge (id, riddle_id, image) '
            'VALUES (?, ?, ?)',
            (challenge['id'], challenge['riddle_id'], challenge.get('image')),
        )
        db.executemany(
            'INSERT INTO wq_challenge_text '
            '(challenge_id, lang, question, hint1, hint2, hint3, answers, '
            'fact, season) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)',
            [
                (
                    challenge['id'], lang, question,
                    challenge['hint1'].get(lang),
                    challenge['hint2'].get(lang),
                    challenge['hint3'].get(lang),
                    challenge['answers'][lang],
                    challenge['fact'].get(lang),
                    challenge['season'].get(lang),
                )
                for lang, question in challenge['question'].items()
            ],
        )

    db.commit()
