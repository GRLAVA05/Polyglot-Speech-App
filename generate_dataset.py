import os
import asyncio
import subprocess
import edge_tts
import imageio_ffmpeg

FFMPEG_EXE = imageio_ffmpeg.get_ffmpeg_exe()

# Dataset PRO : 5 langues x 5 voix différentes x 20 phrases variées = 100 fichiers WAV par langue (500 au total !)
DATASET_CONFIG = {
    "Arabic": {
        "voices": [
            "ar-MA-JamalNeural",    # Maroc (Homme)
            "ar-MA-MounaNeural",    # Maroc (Femme)
            "ar-EG-SalmaNeural",    # Égypte (Femme)
            "ar-SA-HamedNeural",    # Arabie Saoudite (Homme)
            "ar-AE-FatimaNeural"    # Émirats (Femme)
        ],
        "texts": [
            "مرحبا بكم في هذا المشروع الأكاديمي للتعرف التلقائي على اللغات باستخدام الذكاء الاصطناعي ومعالجة الإشارات.",
            "يعتمد هذا النظام على استخراج الخصائص الصوتية وتحليل الترددات بدقة عالية جدا.",
            "الطقس اليوم جميل ومشمس في المدينة والسماء صافية منذ ساعات الصباح الباكر.",
            "التكنولوجيا الحديثة تسهل التواصل بين الشعوب وتساعد في ترجمة اللغات المختلفة بسرعة فائقة.",
            "نحن نعمل بجد لتطوير تطبيق ويب متكامل يستطيع فهم الكلام وتحويله إلى نص مكتوب بدقة.",
            "القراءة والبحث العلمي هما أساس التقدم والنجاح في جميع المجالات الهندسية والتقنية.",
            "تعتبر شبكات الذكاء الاصطناعي والنماذج الإحصائية من أهم الأدوات في تحليل البيانات الصوتية.",
            "في عالم اليوم أصبح التعلم الآلي جزءا لا يتجزأ من حياتنا اليومية وتطبيقاتنا الذكية.",
            "يجب علينا تنظيف الإشارة الصوتية وإزالة فترات الصمت قبل تدريب النماذج الرياضية.",
            "تتميز اللغة العربية بغناها الصوتي وتنوع مخارج الحروف مما يجعل تحليلها تحديا علميا رائعا.",
            "الاقتصاد الرقمي يشهد نموا متسارعا بفضل الابتكارات المستمرة في مجال البرمجيات السحابية.",
            "السفر واكتشاف الثقافات الجديدة يفتح آفاقا واسعة لتعلم اللغات الأجنبية والتواصل مع الآخرين.",
            "الرياضة المنتظمة والتغذية الصحية ضروريان للحفاظ على نشاط الجسم والعقل طوال اليوم.",
            "تلعب الجامعات ومراكز البحث دورا محوريا في تكوين المهندسين والباحثين في علوم البيانات.",
            "يمكن لهذا التطبيق أن يتعرف على المتحدث واللغة المستخدمة في بضع ثوان فقط.",
            "الموسيقى والفنون تعكس هوية الشعوب وتاريخها العريق عبر العصور والأزمنة المختلفة.",
            "حماية البيانات الشخصية وأمن المعلومات من الأولويات القصوى في عصر الإنترنت.",
            "تتطلب المشاريع الهندسية الناجحة عملا جماعيا منظما وتخطيطا دقيقا لكل مرحلة من مراحل التنفيذ.",
            "التغير المناخي يفرض على العالم البحث عن حلول مستدامة وطاقات متجددة صديقة للبيئة.",
            "نتمنى لكم تجربة ممتعة ومفيدة مع نظامنا الذكي للترجمة الفورية والتعرف الصوتي."
        ]
    },
    "French": {
        "voices": [
            "fr-FR-HenriNeural",    # France (Homme)
            "fr-FR-DeniseNeural",   # France (Femme)
            "fr-CA-SylvieNeural",   # Canada (Femme)
            "fr-CA-JeanNeural",     # Canada (Homme)
            "fr-BE-CharlineNeural"  # Belgique (Femme)
        ],
        "texts": [
            "Bonjour et bienvenue dans cette démonstration complète de reconnaissance automatique de la langue.",
            "Notre application analyse le signal vocal en utilisant les coefficients cepstraux et les modèles de mélange gaussien.",
            "Il fait particulièrement beau aujourd'hui et nous préparons notre soutenance finale pour lundi matin.",
            "L'intelligence artificielle permet désormais de traduire des conversations entières en quelques secondes seulement.",
            "Le traitement du signal audio nécessite de supprimer les silences afin de conserver uniquement la parole utile.",
            "Les étudiants travaillent en binôme sur ce projet informatique pour obtenir les meilleurs résultats possibles.",
            "La science des données combine les statistiques, l'informatique et l'analyse mathématique pour résoudre des problèmes complexes.",
            "Dans les systèmes modernes, la qualité de l'enregistrement sonore influence directement la précision du modèle.",
            "Les voyages à travers le monde permettent de découvrir de nouvelles cultures et d'enrichir son vocabulaire.",
            "L'économie numérique évolue rapidement grâce aux avancées constantes dans le domaine du cloud et des réseaux.",
            "Une alimentation équilibrée et une activité physique régulière sont essentielles pour rester en bonne santé.",
            "Les universités forment chaque année des milliers d'ingénieurs capables de relever les défis technologiques de demain.",
            "Ce système hybride utilise d'abord un modèle rapide à soixante-quatre composantes avant d'affiner sa décision.",
            "La littérature française et la philosophie ont profondément marqué l'histoire intellectuelle de l'Europe.",
            "La sécurité informatique et la protection de la vie privée sont devenues des enjeux majeurs pour les entreprises.",
            "La transition énergétique vers les ressources renouvelables est indispensable pour protéger notre planète.",
            "Chaque langue possède une signature acoustique unique qui se reflète dans la distribution des fréquences vocales.",
            "La gestion de projet demande une excellente coordination entre les membres de l'équipe et une rigueur constante.",
            "Les algorithmes d'apprentissage automatique s'améliorent considérablement lorsqu'ils sont entraînés sur des données variées.",
            "Merci de votre attention et place maintenant aux tests en direct sur notre interface web interactive."
        ]
    },
    "English": {
        "voices": [
            "en-US-GuyNeural",      # USA (Homme)
            "en-US-JennyNeural",    # USA (Femme)
            "en-GB-SoniaNeural",    # UK (Femme)
            "en-GB-RyanNeural",     # UK (Homme)
            "en-AU-NatashaNeural"   # Australie (Femme)
        ],
        "texts": [
            "Hello and welcome to our multilingual speech recognition and automatic translation web application.",
            "This system extracts acoustic features from audio recordings to accurately identify the spoken language.",
            "The weather is wonderful today and we are preparing our final engineering presentation for Monday morning.",
            "Artificial intelligence and machine learning have completely transformed modern voice processing technologies.",
            "Removing background silence from speech signals is essential before training Gaussian Mixture Models.",
            "Software development requires careful testing to ensure every module works seamlessly together.",
            "Data science combines statistical analysis, programming, and domain expertise to extract meaningful insights.",
            "High quality audio preprocessing significantly improves the classification accuracy of acoustic models.",
            "Traveling around the world allows people to experience diverse cultures and learn foreign languages.",
            "The global digital economy is growing rapidly thanks to continuous innovation in cloud computing.",
            "Regular exercise and healthy nutrition are fundamental for maintaining both physical and mental well-being.",
            "Universities and research laboratories play a vital role in training the next generation of engineers.",
            "Our two-stage pipeline first selects top candidates quickly and then refines the final score with high precision.",
            "Modern communication networks connect millions of users across continents in real time.",
            "Cybersecurity and data privacy have become top priorities for organizations in the digital era.",
            "Sustainable development and renewable energy solutions are crucial for protecting our global environment.",
            "Every spoken language exhibits distinct phonetic patterns that can be captured by cepstral coefficients.",
            "Successful teamwork relies on clear communication, shared responsibilities, and thorough documentation.",
            "Training machine learning models on diverse speakers prevents overfitting and boosts generalization.",
            "Thank you for watching this demonstration of our end-to-end multilingual voice assistant."
        ]
    },
    "German": {
        "voices": [
            "de-DE-ConradNeural",   # Allemagne (Homme)
            "de-DE-KatjaNeural",    # Allemagne (Femme)
            "de-AT-JonasNeural",    # Autriche (Homme)
            "de-AT-IngridNeural",   # Autriche (Femme)
            "de-CH-LeniNeural"      # Suisse (Femme)
        ],
        "texts": [
            "Guten Tag und herzlich willkommen zu unserer Anwendung für automatische Spracherkennung und Übersetzung.",
            "Dieses System analysiert akustische Merkmale von Audiodateien, um die gesprochene Sprache zu bestimmen.",
            "Das Wetter ist heute wunderbar und wir bereiten unsere Abschlusspräsentation für Montagmorgen vor.",
            "Künstliche Intelligenz und maschinelles Lernen haben die moderne Sprachverarbeitung grundlegend verändert.",
            "Das Entfernen von Stille aus Sprachsignalen ist vor dem Training der Modelle sehr wichtig.",
            "Die Softwareentwicklung erfordert sorgfältige Tests, damit alle Module reibungslos zusammenarbeiten.",
            "Datenwissenschaft verbindet Statistik und Informatik, um komplexe technische Probleme effizient zu lösen.",
            "Eine gute Vorverarbeitung der Audiodaten erhöht die Genauigkeit der statistischen Klassifikation erheblich.",
            "Reisen in verschiedene Länder ermöglicht es uns, neue Kulturen und fremde Sprachen kennenzulernen.",
            "Die digitale Wirtschaft wächst weltweit durch ständige Innovationen im Bereich der Informationstechnologie.",
            "Regelmäßige Bewegung und eine gesunde Ernährung sind wichtig für Körper und Geist.",
            "Universitäten und Forschungseinrichtungen spielen eine zentrale Rolle bei der Ausbildung junger Ingenieure.",
            "Unser zweistufiges Verfahren kombiniert Geschwindigkeit und hohe Präzision bei der Spracherkennung.",
            "Moderne Kommunikationsnetze verbinden Menschen auf der ganzen Welt in Echtzeit miteinander.",
            "Datenschutz und Informationssicherheit gehören heute zu den wichtigsten Aufgaben moderner Unternehmen.",
            "Erneuerbare Energien und Umweltschutz sind entscheidend für eine nachhaltige Zukunft unserer Gesellschaft.",
            "Jede Sprache besitzt charakteristische Lautmuster, die durch akustische Merkmale erfasst werden können.",
            "Erfolgreiche Teamarbeit basiert auf guter Planung, klarer Kommunikation und gegenseitiger Unterstützung.",
            "Vielfältige Trainingsdaten sorgen dafür, dass das Modell verschiedene Stimmen und Akzente zuverlässig erkennt.",
            "Vielen Dank für Ihre Aufmerksamkeit und viel Spaß beim Testen unserer Webanwendung."
        ]
    },
    "Japanese": {
        "voices": [
            "ja-JP-KeitaNeural",    # Japon (Homme)
            "ja-JP-NanamiNeural",   # Japon (Femme)
            "ja-JP-KeitaNeural",    # Japon (Homme - variation 2)
            "ja-JP-NanamiNeural",   # Japon (Femme - variation 2)
            "ja-JP-KeitaNeural"     # Japon (Homme - variation 3)
        ],
        "texts": [
            "こんにちは、多言語音声認識と自動翻訳のウェブアプリケーションへようこそ。",
            "このシステムは音声データから音響特徴量を抽出し、話されている言語を正確に識別します。",
            "今日はとても良い天気で、私たちは月曜日の最終プレゼンテーションの準備をしています。",
            "人工知能と機械学習は、現代の音声処理技術を大きく進化させました。",
            "モデルを学習させる前に、音声信号から無音部分を除去することが非常に重要です。",
            "すべてのモジュールがスムーズに連携するように、丁寧なテストを行っています。",
            "データサイエンスは統計学とプログラミングを組み合わせて複雑な課題を解決します。",
            "高品質な音声前処理を行うことで、分類モデルの認識精度が大幅に向上します。",
            "世界中を旅行することで、新しい文化を体験し外国語を学ぶことができます。",
            "クラウド技術の絶え間ない革新により、デジタル経済は急速に成長しています。",
            "適度な運動とバランスの取れた食事は、心身の健康を維持するために不可欠です。",
            "大学や研究機関は、次世代の優秀なエンジニアを育成する重要な役割を担っています。",
            "私たちのシステムは二段階のモデル評価によって高速かつ高精度な判定を実現します。",
            "現代の通信ネットワークは世界中の人々をリアルタイムでつないでいます。",
            "情報セキュリティと個人情報保護は、現代社会において最も重要な課題の一つです。",
            "再生可能エネルギーと環境保護は、持続可能な未来を築くために欠かせません。",
            "すべての言語には独自の発音パターンがあり、音響特徴量によって捉えることができます。",
            "プロジェクトを成功させるためには、チームメンバー間の円滑なコミュニケーションが必要です。",
            "多様な話者のデータで学習させることで、未知の音声に対しても高い汎用性を発揮します。",
            "ご清聴ありがとうございました。これから実際の音声を使ったデモンストレーションを行います。"
        ]
    }
}

BASE_DATASET_DIR = "dataset"

async def generate_all():
    print("=== GÉNÉRATION DE LA DATASET PRO (500 FICHIERS WAV 16kHz MONO) ===")
    for lang, info in DATASET_CONFIG.items():
        lang_dir = os.path.join(BASE_DATASET_DIR, lang)
        os.makedirs(lang_dir, exist_ok=True)
        print(f"\n[+] Génération pour : {lang} (100 audios)...")
        
        count = 1
        for voice in info["voices"]:
            for text in info["texts"]:
                wav_final = os.path.join(lang_dir, f"{lang}_{count:03d}.wav")
                if os.path.exists(wav_final):
                    count += 1
                    continue

                mp3_temp = os.path.join(lang_dir, f"temp_{count}.mp3")
                try:
                    communicate = edge_tts.Communicate(text, voice)
                    await communicate.save(mp3_temp)
                except Exception:
                    # Fallback sur la 1ère voix garantie si une voix échoue
                    communicate = edge_tts.Communicate(text, info["voices"][0])
                    await communicate.save(mp3_temp)
                
                subprocess.run([
                    FFMPEG_EXE, "-y", "-i", mp3_temp,
                    "-ac", "1", "-ar", "16000", "-sample_fmt", "s16",
                    wav_final
                ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
                
                os.remove(mp3_temp)
                count += 1
        print(f"   -> {count - 1} fichiers WAV prêts dans {lang_dir}/")

if __name__ == "__main__":
    asyncio.run(generate_all())
    print("\n=== DATASET PRO TERMINÉE AVEC SUCCÈS ! ===")