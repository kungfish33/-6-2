import re
from typing import Dict, List, Optional
import easyocr

reader = easyocr.Reader(["ch_tra", "ch_sim", "en"], gpu=False)

DATE_REGEX = re.compile(r"(\d{4}[\-/]\d{1,2}[\-/]\d{1,2})")
AMOUNT_REGEX = re.compile(r"(\d{1,3}(?:,\d{3})*(?:\.\d{1,2})?)")


def extract_receipt_data(image_path: str) -> Dict[str, object]:
    """對收據影像執行 OCR，並擷取店家、日期與金額。"""
    ocr_data = reader.readtext(image_path, detail=0)
    text = "\n".join(ocr_data)
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    store_name = _extract_store_name(lines)
    date = _extract_date(text)
    amount = _extract_amount(text)

    return {
        "store_name": store_name,
        "date": date or "",
        "amount": amount,
        "raw_text": text,
    }


def _extract_store_name(lines: List[str]) -> str:
    if not lines:
        return ""

    keywords = ["超商", "便利", "餐廳", "咖啡", "麵包", "食品", "公司", "商店", "賣場", "便利商店", "麥當勞", "星巴克", "全家", "7-11", "萊爾富"]
    for line in lines[:5]:
        for keyword in keywords:
            if keyword in line:
                return line

    return lines[0]


def _extract_date(text: str) -> Optional[str]:
    match = DATE_REGEX.search(text)
    if match:
        return match.group(1)

    patterns = [r"(\d{2}/\d{1,2}/\d{1,2})", r"(\d{2}-\d{1,2}-\d{1,2})"]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(1)

    return None


def _extract_amount(text: str) -> float:
    candidates = AMOUNT_REGEX.findall(text.replace("$", "").replace("NT", "").replace("元", ""))
    nums = [float(c.replace(",", "")) for c in candidates if c and re.search(r"\d", c)]
    if not nums:
        return 0.0

    return max(nums)
