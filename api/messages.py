"""Localised error messages. Contract: text in the requested language, falling back to Thai."""

LOCALES = ("th", "en", "lo", "zh", "vi")

MESSAGES = {
    "validation_error": {
        "th": "ข้อมูลไม่ถูกต้อง กรุณาตรวจสอบอีกครั้ง",
        "en": "Some details are not valid. Please check and try again.",
        "lo": "ຂໍ້ມູນບໍ່ຖືກຕ້ອງ ກະລຸນາກວດສອບອີກຄັ້ງ",
    },
    "consent_required": {
        "th": "กรุณายอมรับประกาศความเป็นส่วนตัวฉบับปัจจุบันก่อนส่งข้อมูล",
        "en": "Please accept the current privacy notice before sending.",
        "lo": "ກະລຸນາຍອມຮັບປະກາດຄວາມເປັນສ່ວນຕົວສະບັບປັດຈຸບັນກ່ອນສົ່ງຂໍ້ມູນ",
    },
    "not_found": {
        "th": "ไม่พบข้อมูลที่ต้องการ",
        "en": "Not found.",
        "lo": "ບໍ່ພົບຂໍ້ມູນທີ່ຕ້ອງການ",
    },
    "slot_unavailable": {
        "th": "เวลานี้เพิ่งถูกจองไป กรุณาเลือกเวลาอื่น",
        "en": "This time was just taken. Please choose another time.",
        "lo": "ເວລານີ້ຫາກໍ່ຖືກຈອງໄປ ກະລຸນາເລືອກເວລາອື່ນ",
    },
    "unsupported_media_type": {
        "th": "รูปแบบข้อมูลไม่ถูกต้อง กรุณาส่งเป็น JSON",
        "en": "Please send the details as JSON.",
        "lo": "ຮູບແບບຂໍ້ມູນບໍ່ຖືກຕ້ອງ ກະລຸນາສົ່ງເປັນ JSON",
    },
    "rate_limited": {
        "th": "ส่งบ่อยเกินไป กรุณาลองใหม่ในอีกหนึ่งนาที",
        "en": "Too many requests. Please try again in a minute.",
        "lo": "ສົ່ງເລື້ອຍເກີນໄປ ກະລຸນາລອງໃໝ່ໃນອີກໜຶ່ງນາທີ",
    },
    "server_error": {
        "th": "ระบบขัดข้องชั่วคราว กรุณาโทร หรือทัก LINE หรือ WhatsApp ของคลินิก",
        "en": "Something went wrong. Please call the clinic or message it on LINE or WhatsApp.",
        "lo": "ລະບົບຂັດຂ້ອງຊົ່ວຄາວ ກະລຸນາໂທ ຫຼື ທັກ LINE ຫຼື WhatsApp ຄລີນິກ",
    },
}

STATUS = {
    "validation_error": 400, "consent_required": 400, "not_found": 404,
    "slot_unavailable": 409, "unsupported_media_type": 415, "rate_limited": 429, "server_error": 500,
}


def pick_locale(header: str | None) -> str:
    """Accept-Language may be a bare code ('lo') or a browser list ('lo-LA,lo;q=0.9,en;q=0.8')."""
    for part in (header or "").split(","):
        code = part.split(";")[0].strip().lower().split("-")[0]
        if code in LOCALES:
            return code
    return "th"


def message(code: str, locale: str) -> str:
    texts = MESSAGES[code]
    return texts.get(locale) or texts["th"]
