import json
from pypinyin import Style, lazy_pinyin

# 注音符號對照表
ZHUYIN_KEY_MAP = {
    0x00: ' ',
    0x01: 'ㄅ',
    0x02: 'ㄆ', 
    0x03: 'ㄇ', 
    0x04: 'ㄈ',
    0x05: 'ㄉ',
    0x06: 'ㄊ',
    0x07: 'ㄋ',
    0x08: 'ㄌ',
    0x09: 'ㄍ',
    0x0A: 'ㄎ',
    0x0B: 'ㄏ',
    0x0C: 'ㄐ',
    0x0D: 'ㄑ',
    0x0E: 'ㄒ',
    0x0F: 'ㄓ',
    0x10: 'ㄔ',
    0x11: 'ㄕ',
    0x12: 'ㄖ',
    0x13: 'ㄗ',
    0x14: 'ㄘ',
    0x15: 'ㄙ',
    0x16: '一',
    0x17: 'ㄨ',
    0x18: 'ㄩ',
    0x19: 'ㄚ',
    0x1A: 'ㄛ',
    0x1B: 'ㄜ',
    0x1C: 'ㄝ',
    0x1D: 'ㄞ',
    0x1E: 'ㄟ',
    0x1F: 'ㄠ',
    0x20: 'ㄡ',
    0x21: 'ㄢ',
    0x22: 'ㄣ',
    0x23: 'ㄤ',
    0x24: 'ㄥ',
    0x25: 'ㄦ'
}

# 聲調對照表
TONE_KEY_MAP = {
    0x00: ' ',
    0x26: ' ',
    0x27: 'ˊ',
    0x28: 'ˇ',
    0x29: 'ˋ',
    0x2A: '˙'
}

RECORD_LENGTH = 12 # 每筆資料的長度

# 指定位置開始兩個位元組為一個整數
def decode_word(chunk, start):
    return int.from_bytes(chunk[start:start+2], byteorder='little')

# 將兩個位元組格式化為十六進位字串
def format_word_bytes(chunk, start):
    return f"{chunk[start]:02X} {chunk[start+1]:02X}"

# 解碼一筆音標紀錄, 返回包含起始鍵, EUDC, 音標 和 原始位元組
def decode_phonetic_record(chunk):
    start_key = decode_word(chunk, 0)
    eudc_code = decode_word(chunk, 2)
    phonetic_keys = [decode_word(chunk, 4), decode_word(chunk, 6), decode_word(chunk, 8)]
    point_key = decode_word(chunk, 10)

    if eudc_code == 0:
        return None
    
    if any(key not in ZHUYIN_KEY_MAP for key in phonetic_keys):
        return None
    
    if point_key not in TONE_KEY_MAP:
        return None
    
    phonetic_text = ''.join(
        ZHUYIN_KEY_MAP[key]
        for key in phonetic_keys
    )
    point_text = TONE_KEY_MAP[point_key]

    return {
        'start_key': start_key,
        'eudc_code': eudc_code,
        'phonetic_text': phonetic_text + point_text,
        'start_bytes': format_word_bytes(chunk, 0),
        'eudc_bytes': format_word_bytes(chunk, 2),
        'phonetic_bytes': [
            format_word_bytes(chunk, 4),
            format_word_bytes(chunk, 6),
            format_word_bytes(chunk, 8),
            format_word_bytes(chunk, 10)
        ]
    }

# 檢查字元是否為 Big5 編碼的有效字元
def is_big5_char(text):
    if not text or len(text) != 1:
        return False
    
    try:
        text.encode('big5')
        return True
    except UnicodeEncodeError:
        return False

# 載入已存在的分析對照表, 若檔案不存在或格式錯誤則回傳空字典
def load_existing_analysis_map(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}
    
# 建立從指定注音符號到 Big5 字元的對照表, 以便在分析 EUDC 時使用
def build_cp950_first_char_map(target_phonetics):
    first_char_map = {}

    for lead_byte in range(0x81, 0xFF):
        for trail_byte in list(range(0x40, 0x7F)) + list(range(0xA1, 0xFF)):
            try:
                char = bytes([lead_byte, trail_byte]).decode('cp950')
            except UnicodeDecodeError:
                continue

            if len(char) !=1:
                continue

            phonetics = lazy_pinyin(char, style=Style.BOPOMOFO, strict=False, errors='ignore')
            if len(phonetics) !=1:
                continue

            phonetic_text = phonetics[0]
            if phonetic_text in target_phonetics and phonetic_text not in first_char_map:
                first_char_map[phonetic_text] = char

            if len(first_char_map) == len(target_phonetics):
                return first_char_map
            
    return first_char_map

# 主程式: read .TBL => JSON
def read_tbl_file(file_path, output_path):
    try:
        with open(file_path, 'rb') as f:
            content = f.read()
            json_result = {}

            max_bytes = len(content)
            for i in range(0, max_bytes - RECORD_LENGTH + 1, 2):
                if content[i:i + 2] != b'\x01\x00':
                    continue

                chunk = content[i:i + RECORD_LENGTH]
                decoded = decode_phonetic_record(chunk)
                if decoded is None:
                    continue

                phonetic_bytes = ', '.join(decoded['phonetic_bytes'])
                eudc_key = f'{decoded["eudc_code"]:04X}'
                normalized_phonetic = decoded['phonetic_text']
                json_result[eudc_key] = {
                    'code': phonetic_bytes,
                    'zhuyin': normalized_phonetic
                }

            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(json_result, f, ensure_ascii=False, indent=4)

            print(f"JSON output saved to {output_path}")
    except FileNotFoundError:
        print(f"File not found: {file_path}")
    except Exception as e:
        print(f"read_tbl_file: An error occurred: {e}")
        
# 副程式: read output.json, save big5 words, others save
def analyze_json_file(input_path, output_path):
    try:
        with open(input_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            grouped_result = {}
            analysis_map = load_existing_analysis_map(output_path)

            for eudc_code, info in data.items():
                phonetic_text = info['zhuyin']
                if phonetic_text not in grouped_result:
                    grouped_result[phonetic_text] = []
                grouped_result[phonetic_text].append(eudc_code)

            unresolved_phonetics = {
                phonetic_text
                for phonetic_text in grouped_result
                if phonetic_text not in analysis_map
            }
            cp950_first_char_map = build_cp950_first_char_map(unresolved_phonetics)

            analysis_result = {}
            for phonetic_text, eudc_codes in grouped_result.items():
                if phonetic_text in analysis_map:
                    analysis_result[phonetic_text] = analysis_map[phonetic_text]
                elif phonetic_text in cp950_first_char_map:
                    analysis_result[phonetic_text] = cp950_first_char_map[phonetic_text]
                else:
                    analysis_result[phonetic_text] = eudc_codes

            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(analysis_result, f, ensure_ascii=False, indent=4)

            print(f"Analysis output saved to {output_path}")
    except FileNotFoundError:
        print(f"File not found: {input_path}")
    except Exception as e:
        print(f"analyze_json_file: An error occurred: {e}")

read_tbl_file('TCEUDCPH.TBL', 'eudc_zhuyin.json')
analyze_json_file('eudc_zhuyin.json', 'zhuyin_big5.json')