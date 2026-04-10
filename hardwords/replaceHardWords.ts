import { EUDC_ZHUYIN } from './eudc_zhuyin';
import { ZHUYIN_BIG5 } from './zhuyin_big5';

/**
 * 傳入字串,將其中的難字替換成簡單的Big5常用字
 * @param input 原始字串
 * @return 替換後的字串
 */
export function replaceHardWords(input: string): string {
    let result = "";

    for (const char of input) {
        const codePoint = char.codePointAt(0);

        if (codePoint === undefined) {
            result += ' ';
            continue;
        }

        if (codePoint >= 0xE000) {
            const eudcCode = codePoint.toString(16).toUpperCase().padStart(4, '0');
            const zhuyin = EUDC_ZHUYIN[eudcCode]?.zhuyin;
            const big5Char = zhuyin ? ZHUYIN_BIG5[zhuyin] : undefined;
            result += big5Char ?? ' ';
            continue
        }

        result += char;
    }

    return result;
}