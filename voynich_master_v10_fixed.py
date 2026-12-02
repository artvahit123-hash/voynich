import urllib.request
import re
import os
from collections import defaultdict

EVA_BITS = {
    'o': 1 << 0,      'a': 1 << 1,      'e': 1 << 2,      'y': 1 << 3,
    'i': 1 << 4,      'n': 1 << 5,      'r': 1 << 6,      'l': 1 << 7,
    's': 1 << 8,      'd': 1 << 9,      'q': 1 << 10,     'm': 1 << 11,
    'ch': 1 << 12,    'sh': 1 << 13,    'k': 1 << 14,     't': 1 << 15,
    'p': 1 << 16,     'f': 1 << 17,     'ckh': 1 << 18,   'cth': 1 << 19,
    'cph': 1 << 20,   'cfh': 1 << 21,
}

TOKEN_PATTERN = re.compile(r'ckh|cth|cph|cfh|ch|sh|[oaeyinrlqsmdktpf]')

def get_metrics(word):
    tokens = TOKEN_PATTERN.findall(word.lower())
    total_sum = sum(EVA_BITS.get(t, 0) for t in tokens)
    mask_or = 0
    for t in tokens:
        mask_or |= EVA_BITS.get(t, 0)
    return total_sum, mask_or

RAW_DICT = {
    "y": "и",
    "or": "роса / золото",
    "ro": "роса / золото",
    "oiin": "роса / золото",
    "ar": "к / в",
    "aiin": "в / из [кратк.]",
    "ol": "этот / в",
    "lo": "этот / в",
    "olar": "звездный",
    "saraiin": "настойка / раствор",
    "saiin": "настойка / раствор",
    "sar": "настойка / раствор",
    "dal": "в / от",
    "dain": "дать [кратк.]",
    "dar": "дать / из",
    "daiin": "дать / из",
    "dair": "давать / из",
    "doiin": "дать / из",
    "dor": "дать / из",
    "daraiin": "давать / порождать",
    "dairody": "цикл",
    "chor": "цвет / сердцевина",
    "cheor": "цвет / сердцевина",
    "choiin": "цвет / сердцевина",
    "chedy": "в сосуде / в тепле",
    "dchey": "в сосуде / в тепле",
    "lchedy": "теплая влага",
    "shory": "цветы",
    "orshy": "цветы",
    "yshor": "цветы",
    "shol": "лист",
    "shedy": "листья / травы [обраб.]",
    "dshey": "листья / травы [обраб.]",
    "sholdy": "листья [мн.ч.]",
    "oky": "для глаз",
    "yko": "для глаз",
    "kor": "корень / сердце",
    "okor": "корень / сердце",
    "okar": "светило / знак [K]",
    "okaiin": "светило / знак [K]",
    "koaiin": "светило / знак [K]",
    "okary": "рогатый / овен",
    "koary": "рогатый / овен",
    "okal": "градус [K]",
    "ykal": "и каков",
    "kydainy": "верхушка / корень",
    "qokain": "отвар",
    "qokar": "варить / нагревать",
    "qokaiin": "варить / нагревать",
    "qokedy": "сваренный",
    "qokeedy": "сваренный",
    "qoekedy": "сваренный",
    "qokoldy": "для отваров",
    "otar": "звезда / свод [T]",
    "otaiin": "звезда / свод [T]",
    "toaiin": "звезда / свод [T]",
    "taor": "звезда / свод [T]",
    "otal": "круг / градус [T]",
    "otaly": "телец",
    "otedy": "восходящая [T]",
    "teody": "восходящая [T]",
    "otaldar": "солнечный сбор",
    "polaiin": "положи в",
    "pchedar": "приготовь",
    "fachys": "внешний вид",
    "cthar": "прочее [cth]",
    "cthaiin": "прочее [cth]",
    "cthol": "стихии / части",
    "octhl": "стихии / части",
    "cthres": "прочие части",
    "ctholdy": "смесь частей",
    "cphar": "головка / соцветие",
    "cphol": "соцветие",
    "cfhaiin": "снадобье",
    "cfhar": "снадобье",
    "chol": "стебель / побег",
    "chal": "стебель / побег",
    "s": "сей / так",
    "chy": "и сей / который",
    "cthy": "и прочее / который",
    "sho": "трава / зелень",
    "sheo": "трава / зелень",
    "osh": "трава / зелень",
    "shor": "цветок / соцветие",
    "shoiin": "цветок / соцветие",
    "char": "тепло / жар",
    "chaiin": "тепло / жар",
    "chan": "тепло / жар",
    "chain": "тепло / жар",
    "chey": "теплый",
    "shy": "растительный",
    "o": "о / у",
    "cho": "стебель [кратк.]",
    "chog": "стебель [кратк.]",
    "dol": "из этого",
    "odl": "из этого",
    "dor": "дать / из",
    "daiiin": "дать [усил.]",
    "r": "мера / окончание",
    "qokchy": "варить / кипятить",
    "qotchy": "смешивать / настаивать",
    "qoty": "в час / под знаком",
    "otchy": "звездный [T]",
    "choty": "звездный [T]",
    "chtoy": "звездный [T]",
    "ytcho": "звездный [T]",
    "okchy": "солнечный [K]",
    "choky": "солнечный [K]",
    "kchoy": "солнечный [K]",
    "chkoy": "солнечный [K]",
    "ykcho": "солнечный [K]",
    "chody": "стебли [мн.ч.]",
    "ochdy": "стебли [мн.ч.]",
    "ychod": "стебли [мн.ч.]",
    "shody": "травы [мн.ч.]",
    "dshoy": "травы [мн.ч.]",
    "kchy": "который / как",
    "chky": "который / как",
    "tchy": "как / подобно",
    "chty": "как / подобно",
    "ytch": "как / подобно",
    "chyt": "как / подобно",
    "shey": "травяной / зеленый",
    "sheey": "травяной / зеленый",
    "dam": "дать [императив]",
    "dan": "доза / дать",
    "d": "из / от [предлог]",
    "odaiin": "из этого / отсюда",
    "doaiin": "из этого / отсюда",
    "dchor": "из цвета / от сердцевины",
    "chodaiin": "из стебля / стеблевой",
    "odchaiin": "из стебля / стеблевой",
    "l": "этот / та [кратк.]",
    "sy": "так и / сей и",
    "chear": "согревать / жар",
    "cheaiin": "согревать / жар",
    "do": "от / в [этом]",
    "od": "от / в [этом]",
    "dchol": "из стебля / от побега",
    "chodl": "из стебля / от побега",
    "chold": "из стебля / от побега",
    "she": "травяной [кратк.]",
    "shaiin": "травы / зелень [мн.ч.]",
    "shar": "травы / зелень [мн.ч.]",
    "sor": "раствор росы / влага",
    "soiin": "раствор росы / влага",
    "cheey": "очень теплый / горячий",
    "g": "[конец абзаца]",
    "da": "из / от",
    "cheol": "в этом теплом [сосуде]",
    "sheol": "эта трава / в траве",
    "os": "этот / сей",
    "so": "этот / сей",
    "ain": "в / к",
    "al": "в / к [направл.]",
    "alg": "в / к [направл.]",
    "chom": "стебель [вин.п.]",
    "choy": "и стебель / стеблевой",
    "ycho": "и стебель / стеблевой",
    "ochy": "и стебель / стеблевой",
    "ychor": "и цвет / и сердцевина",
    "chory": "и цвет / и сердцевина",
    "sh": "трава [основа]",
    "chees": "теплая смесь / настой",
    "cheos": "теплая смесь / настой",
    "chos": "теплая смесь / настой",
    "ychol": "и стебель",
    "am": "вода / влага",
    "shodaiin": "из травы / травяной",
    "cheo": "тепло / огонь",
    "ycheor": "и цвет / и жар",
    "cham": "стебель / часть [вин.п.]",
    "chl": "стебель [кратк.]",
    "sheaiin": "травы / зелень [мн.ч.]",
    "sol": "раствор / влага",
    "ols": "раствор / влага",
    "qol": "перелив / фильтрация",
    "keody": "восходящая [K]",
    "okedy": "восходящая [K]",
    "vor": "роса / золото",
    "arg": "к / в"
}

KNOWN_DB = {}
for word_key, meaning_val in RAW_DICT.items():
    s, m = get_metrics(word_key)
    KNOWN_DB[(s, m)] = meaning_val

def load_voynich_pages():
    raw_text = ""
    candidates = ["ZL3b-n.txt", "ZL_ivtff_2b.txt"]
    for fname in candidates:
        if os.path.exists(fname) and os.path.getsize(fname) > 10000:
            print(f"Найден локальный файл {fname} ({os.path.getsize(fname)} байт)...")
            with open(fname, "r", encoding="latin-1", errors="ignore") as f:
                raw_text = f.read()
            break

    if not raw_text:
        urls = [
            "https://www.voynich.nu/data/ZL3b-n.txt",
            "https://voynich.nu/data/previous/ZL_ivtff_2b.txt"
        ]
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'text/plain,*/*;q=0.8',
        }
        for url in urls:
            try:
                print(f"Попытка загрузки с {url}...")
                req = urllib.request.Request(url, headers=headers)
                with urllib.request.urlopen(req, timeout=20) as response:
                    raw_text = response.read().decode('latin-1', errors='ignore')
                    if len(raw_text) > 10000:
                        with open("ZL3b-n.txt", "w", encoding="latin-1") as f:
                            f.write(raw_text)
                        break
            except Exception as e:
                print(f"Не удалось скачать с {url}: {e}")

    pages = defaultdict(list)
    if raw_text:
        for line in raw_text.splitlines():
            if not line or line.startswith('#'):
                continue
            page_match = re.match(r'^<(f\d+[rv]\d*)([^>]*)>', line)
            if not page_match:
                continue
            page_id = page_match.group(1)
            meta = page_match.group(2)
            if ';' in meta and ';H' not in meta:
                continue

            text_part = re.sub(r'^<[^>]+>\s*', '', line)
            text_part = re.sub(r'\{[^}]*\}|\[[^\]]*\]|<[^>]*>|!|\?|\*', '', text_part)
            words = [w for w in re.split(r'[\.\s,=]+', text_part.strip().lower()) if w and re.fullmatch(r'[a-z]+', w)]
            pages[page_id].extend(words)
    return pages

def run_full_translation_and_audit():
    pages = load_voynich_pages()
    if not pages:
        print("Ошибка: не найден файл транскрипции ZL3b-n.txt или ZL_ivtff_2b.txt.")
        return

    total_words_book = 0
    direct_hits_book = 0
    grammar_hits_book = 0
    unknown_words = defaultdict(int)
    page_scores = []
    translation_output = []

    for page_id, words in pages.items():
        if not words:
            continue
        p_direct = 0
        p_grammar = 0
        translated_words = []

        for w in words:
            total_words_book += 1
            w_sum, w_mask = get_metrics(w)

            if (w_sum, w_mask) in KNOWN_DB:
                direct_hits_book += 1
                p_direct += 1
                translated_words.append(f"{KNOWN_DB[(w_sum, w_mask)]} ({w})")
            else:
                is_grammar = False
                tag_label = ""
                if w.startswith('d') and len(w) > 2:
                    is_grammar = True
                    tag_label = f"[из/от {w}?]"
                elif (w_mask & 524) == 524 or (w_mask & 520) == 520 or w.startswith('qo') or w_mask >= 16384:
                    is_grammar = True
                    tag_label = f"[{w}?]"

                if is_grammar:
                    grammar_hits_book += 1
                    p_grammar += 1
                    translated_words.append(tag_label)
                else:
                    unknown_words[(w, w_sum, w_mask)] += 1
                    translated_words.append(f"({w})")

        score = ((p_direct + p_grammar * 0.5) / len(words)) * 100
        page_scores.append((page_id, len(words), p_direct, score))

        translation_output.append(f"=== ЛИСТ {page_id} (Понимание: {score:.1f}%) ===")
        translation_output.append("ОРИГИНАЛ: " + " ".join(words))
        translation_output.append("ПЕРЕВОД:  " + " ".join(translated_words))
        translation_output.append("")

    page_scores.sort(key=lambda x: x[3], reverse=True)

    report_lines = [
        "==================================================================",
        "ПОЛНЫЙ АУДИТ ВСЕЙ РУКОПИСИ ВОЙНИЧА v10.0 (ВСЕ ЛИСТЫ IVTFF / ;H)",
        "==================================================================",
        f"Всего проанализировано страниц: {len(page_scores)}",
        f"Всего слов в рукописи:          {total_words_book}",
        f"Прямое попадание в словарь:     {direct_hits_book} ({direct_hits_book/total_words_book*100:.1f}%)",
        f"Распознано по грамматике (XOR): {grammar_hits_book} ({grammar_hits_book/total_words_book*100:.1f}%)",
        f"ОБЩИЙ ИНДЕКС ПОНИМАНИЯ ТЕКСТА:  {(direct_hits_book+grammar_hits_book)/total_words_book*100:.1f}%",
        "",
        "--- ТОП-20 САМЫХ ОСМЫСЛЕННЫХ СТРАНИЦ ВСЕЙ КНИГИ ---"
    ]

    for pid, w_cnt, d_cnt, sc in page_scores[:20]:
        report_lines.append(f"Лист {pid:<7} | Слов: {w_cnt:<4} | Прямых совпадений: {d_cnt:<3} | Индекс: {sc:.1f}%")

    report_lines.append("")
    report_lines.append("--- ТОП-15 ОСТАВШИХСЯ НЕИЗВЕСТНЫХ СЛОВ ---")
    top_unk = sorted(unknown_words.items(), key=lambda x: x[1], reverse=True)[:15]
    for (u_word, u_sum, u_mask), freq in top_unk:
        report_lines.append(f"Слово {u_word:<12} | Вес: {u_sum:<8} | Маска: {u_mask:<8} | Встречается {freq} раз")

    report_text = "\n".join(report_lines)
    print("\n" + report_text)

    with open("voynich_blind_test_v10_FULL.txt", "w", encoding="utf-8") as f:
        f.write(report_text)

    with open("voynich_full_translation_v10_FULL.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(translation_output))

    print("\nГотово! Созданы два файла по всей книге:")
    print("1. voynich_blind_test_v10_FULL.txt — полный отчет по всем страницам")
    print("2. voynich_full_translation_v10_FULL.txt — построчный перевод всей рукописи")

if __name__ == "__main__":
    run_full_translation_and_audit()
