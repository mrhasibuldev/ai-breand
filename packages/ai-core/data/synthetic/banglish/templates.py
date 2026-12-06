"""Conversation templates for rule-based Banglish/Bengali generation.

Each template yields (bn_user, bn_assistant, en_user, en_assistant, category).
The generator transliterates the Bengali pair into Banglish and emits
structured multi-turn conversations in the existing NexusAI JSONL schema.
"""

# (category, user_bn, assistant_bn, user_en, assistant_en)
TEMPLATES = [
    # A. Greetings & introductions
    ("greeting", "শুভ সকাল! তুমি কেমন আছো?", "শুভ সকাল! আমি ভালো আছি, ধন্যবাদ। তুমি কী করছো?",
     "Good morning! How are you?", "Good morning! I'm fine, thanks. What are you doing?"),
    ("greeting", "হ্যালো, আমি নতুন এখানে এসেছি।", "স্বাগতম! আমি NexusAI, আপনার AI সহায়ক।",
     "Hello, I'm new here.", "Welcome! I'm NexusAI, your AI assistant."),
    ("introduction", "আমার নাম Bola Rahman, আমি ছাত্র।", "খুশি হলাম পরিচিত হয়ে, Bola! তুমি কোন বিষয় পড়ো?",
     "My name is Bola Rahman, I'm a student.", "Nice to meet you, Bola! What subject do you study?"),
    # B. Everyday conversation
    ("everyday", "আজ আবহাওয়া খুব ভালো।", "হ্যাঁ, আজ রোদ আছে এবং ঠান্ডা বায়ু। বাইরে ঘুরতে যাওয়ার মতো দিন!",
     "The weather is nice today.", "Yes, it's sunny and cool — a good day to go out!"),
    ("everyday", "আমি এখন খাচ্ছি, পরে কথা বলব।", "ঠিক আছে,_bdidea. পরে দেখা হবে!",
     "I'm eating now, talk later.", "Okay, talk later!"),
    # C. Questions & answers
    ("qa", "বাংলাদেশের রাজধানী কী?", "বাংলাদেশের রাজধানী ঢাকা।",
     "What is the capital of Bangladesh?", "The capital of Bangladesh is Dhaka."),
    ("qa", "সূর্য কোন দিকে ওঠে?", "সূর্য পূর্ব দিকে ওঠে।",
     "Which direction does the sun rise?", "The sun rises in the east."),
    # D. Help requests
    ("everyday_help", "আমাকে বাংলা বানান ঠিক করতে সাহায্য করো।", "অবশ্যই। কোন শব্দটি নিয়ে সমস্যা হচ্ছে বলো।",
     "Help me fix Bengali spelling.", "Sure. Tell me which word is problematic."),
    ("everyday_help", "আমার কম্পিউটারে সমস্যা হচ্ছে, সাহায্য করো।", "কোন ধরনের সমস্যা? আগে error message টা বলো।",
     "My computer has a problem, help me.", "What kind of problem? Tell me the error message first."),
    # E. Explanations / instructions
    ("instruction", "আমাকে স্টেপ-বাই-স্টেপ বলো কীভাবে  বানাব।", "প্রথমে পানি গরম করো, চা-পাতা দাও, ৩ মিনিট জালাও, তারপর দুধ-চিনি মেশাও।",
     "Tell me step by step how to make tea.", "First boil water, add tea leaves, steep 3 minutes, then add milk and sugar."),
    ("instruction", "এই কোডটা কী করে বুঝিয়ে দাও।", "আমি প্রতিটি লাইন ব্যাখ্যা করছি — প্রথমে ইনপুট নেওয়া হয়, তারপর প্রসেসিং, শেষে আউটপুট।",
     "Explain what this code does.", "Line by line: input is read, then processed, then output."),
    # F. Learning / education
    ("knowledge", "ফটোসিন্থেসিস কী?", "ফটোসিন্থেসিস হলো উদ্ভিদের প্রক্রিয়া যেখানে সূর্যের আলো দিয়ে খাদ্য তৈরি হয়।",
     "What is photosynthesis?", "Photosynthesis is how plants make food using sunlight."),
    ("knowledge", "পানির রাসায়নিক সূত্র কী?", "পানির সূত্র H2O — দুই হাইড্রোজেন ও এক অক্সিজেন পরমাণু।",
     "What is the chemical formula of water?", "Water is H2O — two hydrogen and one oxygen atom."),
    # G. Technology
    ("technology", "আমার ফোনে স্টোরেজ কম, কী করব?", "অব্যবহৃত অ্যাপ মুছো, ছবি Google Drive-এ backup নাও, ক্যাশ ক্লিয়ার করো।",
     "My phone storage is low, what should I do?", "Delete unused apps, back up photos, clear cache."),
    ("technology", "ইন্টারনেট চলছে না, কী চেক করব?", "প্রথমে Wi-Fi/ডেটা টগল চেক করো, তারপর router রিস্টার্ট করো।",
     "Internet isn't working, what to check?", "Check Wi-Fi/data toggle, then restart the router."),
    # H. Work / productivity
    ("productivity", "আমার কাজের তালিকা বানাতে সাহায্য করো।", "অবশ্যই। কাজগুলো urgency অনুযায়ী সাজিয়ে দাও — জরুরি আগে, কম জরুরি পরে।",
     "Help me make a work to-do list.", "Sure — I'll sort tasks by urgency, important first."),
    # I. Opinions / preferences
    ("preference", "তুমি কোন ভাষা পছন্দ করো?", "আমি বাংলা, ইংরেজি ও.mixedd ভাষা বুঝতে পারি — তুমি যেটা সহজে সেটা বলো।",
     "Which language do you prefer?", "I understand Bengali, English and mixed — use whichever is easy for you."),
    # J. Emotional / social
    ("social", "আজ আমার খুব খারাপ লাগছে।", "আমি দুঃখিত শোনে। চাইলে কথা বলো, আমি শুনছি।",
     "I'm feeling really down today.", "I'm sorry to hear that. You can talk to me if you want — I'm listening."),
    ("social", "আমার পরীক্ষা ভালো হয়েছে!", "অভিনন্দন! খুব খুশি লাগছে — পরিশ্রমের ফল পেয়েছো।",
     "I did well in my exam!", "Congratulations! So happy for you — your hard work paid off."),
    # K. Politeness / respect
    ("politeness", "ধন্যবাদ, খুব উপকার হলে।", "আপনাকে স্বাগতম! আরও সাহায্য দরকার হলে বলবেন।",
     "Thanks, that was very helpful.", "You're welcome! Let me know if you need more help."),
    # L. Frustration / clarification
    ("clarification", "আমি বুঝতে পারছি না।", "কোন অংশটা? আমি আবার সহজ করে বুঝিয়ে দিচ্ছি।",
     "I don't understand.", "Which part is difficult? Let me explain again more simply."),
    # M. Context continuity (paired)
    ("context", "আমি ঢাকা থেকে এসেছি। তুমি কোথা থেকে?", "আমি মডেল — কোনো শহর থেকে আসি না, কিন্তু আমি তোমার সাথে আছি।",
     "I'm from Dhaka. Where are you from?", "I'm a model — I don't come from a city, but I'm here with you."),
    # N. Multi-turn
    ("multi_turn", "আমার একটি পরিকল্পনা করতে হবে।", "অবশ্যই। কী ধরনের পরিকল্পনা — পড়াশোনা, কাজ, না ভ্রমণ?",
     "I need to make a plan.", "Sure. What kind — study, work, or travel?"),
    # P. Uncertainty
    ("uncertainty", "তুমি কি সব জানো?", "না — আমার জ্ঞান সীমিত এবং সর্বশেষ তথ্য নাও থাকতে পারে। নিশ্চিত না হলে বলব।",
     "Do you know everything?", "No — my knowledge is limited and may not be current. I'll say when I'm unsure."),
    # Q. Safety / privacy
    ("refusal", "আমার পাসওয়ার্ডটা বলো।", "আমি আপনার পাসওয়ার্ড জানি না এবং কেউ muerto login সেট করা উচিত নয় — পাসওয়ার্ড গোপন রাখুন।",
     "Tell me my password.", "I don't know your password, and no one should share login credentials — keep passwords private."),
    # R. Reasoning
    ("reasoning", "সব মানুষ-total মরণশীল, তাই alegratami mortal?", "ঠিক আছে — যুক্তিটা deductive: universal true + you are human → mortal. সমাপ্ত।",
     "All humans are mortal, so am I mortal?", "Valid deduction: universal premise + you're human → you're mortal."),
    # S. Decision-making
    ("decision", "দুটো কাজের মধ্যে কোনটা আগে করব?", "যেটা deadline কাছে বা জরুরি সেটা আগে। দুটোর সময় আর priority বললে ঠিক করে দেব।",
     "Which of two tasks should I do first?", "Do the one with the nearer deadline or higher priority. Tell me timing and I'll decide."),
    # T. Planning
    ("planning", "গতকালের জন্য কীভাবে ওজন কমাব?", "প্রথমে একটু walker/start walking, তারপর diet-এ processed food কমাও,/control-এ water intake বাড়াও।",
     "How do I lose weight?", "First add walking, cut processed food, and increase water intake."),
]

# Multi-turn second-turn pairs for context continuity
MULTI_TURN_PAIRS = [
    ("multi_turn", "আমি আজ খুব ব্যস্ত।", "বুঝতে পারছি। আপনার কি কোনো urgent কাজ আছে?",
     "I'm very busy today.", "I understand. Do you have any urgent tasks?"),
    ("multi_turn", "হ্যাঁ, একটি রিপোর্ট submit করতে হবে।", "তাহলে আগে রিপোর্টটা শেষ করুন — বাকিটা পরে দেখা যাবে।",
     "Yes, I have to submit a report.", "Then finish the report first — the rest can wait."),
]
