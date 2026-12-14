"""Build the English and Lao copies of the inner pages from the Thai pages (T-207).

    python site/i18n/build_pages.py          # writes site/en/<page>/ and site/lo/<page>/, updates the Thai pages

The Thai page (site/<page>/index.html) is the source. Change it, add any new Thai text to STRINGS
below, and run this again. The header, emergency bar and footer come from the language's landing
page (site/en/index.html, site/lo/index.html), so they always match it. The script stops if any Thai
text is left untranslated outside lang="th".
English and Lao were written by Claude: a native reader should check them before launch.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
PAGES = ("booking", "contact", "privacy")
LANGS = ("en", "lo")
PHONE_TH, PHONE_INTL = "096-293-2888", "+66 96 293 2888"
LINE = '<a href="https://line.me/R/ti/p/@bknmuk" rel="noopener">LINE</a>'
NAME = "คลินิกเวชกรรมกรุงเทพขอนแก่น สาขามุกดาหาร"
NAME_EN = "Bangkok Khon Kaen Clinic, Mukdahan Branch"
TEL = f'<a href="tel:+66962932888">{PHONE_INTL}</a>'
TEL_TH = f'<a href="tel:0962932888">{PHONE_TH}</a>'
WA_A = '<a href="https://wa.me/66962932888" rel="noopener">'   # T-218: the clinic's WhatsApp (same number)
POLICY = "https://www.bangkokhospital.com/th/khonkaen/page/privacy-policy-bkn"
OG_LOCALE = {"en": "en_US", "lo": "lo_LA"}

# Thai source text -> (English, Lao). Keys are matched exactly, longest first; they may hold inline HTML.
STRINGS = {
    # ---------- head ----------
    f"นัดพบแพทย์ — {NAME}": (f"Book a doctor's appointment — {NAME_EN}", f"ນັດພົບທ່ານໝໍ — {NAME}"),
    f"ฝากให้คลินิกติดต่อกลับ — {NAME}": (f"Ask the clinic to contact you — {NAME_EN}", f"ຝາກໃຫ້ຄລີນິກຕິດຕໍ່ກັບ — {NAME}"),
    f"ประกาศความเป็นส่วนตัว — {NAME}": (f"Privacy notice — {NAME_EN}", f"ປະກາດຄວາມເປັນສ່ວນຕົວ — {NAME}"),
    f"ส่งคำขอนัดพบแพทย์ที่{NAME} เลือกบริการ วัน และเวลาที่สะดวก เจ้าหน้าที่จะติดต่อกลับเพื่อยืนยัน": (
        f"Request an appointment at {NAME_EN}, Thailand. Choose a service, day and time, and our staff will contact you to confirm.",
        "ສົ່ງຄຳຂໍນັດພົບທ່ານໝໍທີ່ຄລີນິກໃນຕົວເມືອງມຸກດາຫານ ປະເທດໄທ. ເລືອກບໍລິການ ມື້ ແລະ ເວລາທີ່ສະດວກ ພະນັກງານຈະຕິດຕໍ່ກັບເພື່ອຢືນຢັນ"),
    f"ฝากชื่อและเบอร์โทรหรือ LINE ID ให้{NAME} ติดต่อกลับ หรือโทร {PHONE_TH}": (
        f"Leave your name and phone number or LINE ID and {NAME_EN} will contact you, or call {PHONE_INTL}.",
        f"ຝາກຊື່ ແລະ ເບີໂທ ຫຼື LINE ID ໃຫ້ຄລີນິກຕິດຕໍ່ກັບ ຫຼື ໂທ {PHONE_INTL}"),
    f"วิธีที่{NAME} เก็บและใช้ข้อมูลที่คุณกรอกบนเว็บไซต์ และช่องทางติดต่อเจ้าหน้าที่คุ้มครองข้อมูลส่วนบุคคล": (
        "How the clinic collects and uses the details you enter on this website, and how to contact the Data Protection Officer.",
        "ວິທີທີ່ຄລີນິກເກັບ ແລະ ໃຊ້ຂໍ້ມູນທີ່ທ່ານປ້ອນໃນເວັບໄຊ ແລະ ຊ່ອງທາງຕິດຕໍ່ເຈົ້າໜ້າທີ່ປົກປ້ອງຂໍ້ມູນສ່ວນບຸກຄົນ."),
    # ---------- shared form text ----------
    "<strong>กรุณาแก้ข้อมูลต่อไปนี้</strong>": ("<strong>Please correct the following</strong>", "<strong>ກະລຸນາແກ້ຂໍ້ມູນຕໍ່ໄປນີ້</strong>"),
    "ชื่อ – นามสกุล": ("Full name", "ຊື່ ແລະ ນາມສະກຸນ"),
    ">เบอร์โทรศัพท์</label>": (">Phone number</label>", ">ເບີໂທລະສັບ</label>"),
    "ส่งถี่เกินไป กรุณาลองใหม่ในอีก 1 นาที": ("Too many attempts. Please try again in 1 minute.", "ສົ່ງເລື້ອຍເກີນໄປ ກະລຸນາລອງໃໝ່ໃນອີກ 1 ນາທີ"),
    "กลับหน้าแรก": ("Back to the home page", "ກັບໜ້າຫຼັກ"),
    f'<strong>เบราว์เซอร์ปิด JavaScript อยู่</strong> โทร {TEL_TH} <a href="https://line.me/R/ti/p/@bknmuk" rel="noopener">แชท LINE @bknmuk</a> หรือ {WA_A}WhatsApp</a> เพื่อนัดหมายแทนได้เลย': (
        f'<strong>JavaScript is turned off in your browser.</strong> Call {TEL}, <a href="https://line.me/R/ti/p/@bknmuk" rel="noopener">chat on LINE @bknmuk</a> or {WA_A}WhatsApp</a> to book instead.',
        f'<strong>ບຣາວເຊີປິດ JavaScript ຢູ່</strong> ໂທ {TEL} <a href="https://line.me/R/ti/p/@bknmuk" rel="noopener">ແຊັດ LINE @bknmuk</a> ຫຼື {WA_A}WhatsApp</a> ເພື່ອນັດໝາຍແທນໄດ້'),
    f'<strong>เบราว์เซอร์ปิด JavaScript อยู่</strong> โทร {TEL_TH} <a href="https://line.me/R/ti/p/@bknmuk" rel="noopener">แชท LINE @bknmuk</a> หรือ {WA_A}WhatsApp</a> แทนได้เลย': (
        f'<strong>JavaScript is turned off in your browser.</strong> Call {TEL}, <a href="https://line.me/R/ti/p/@bknmuk" rel="noopener">chat on LINE @bknmuk</a> or {WA_A}WhatsApp</a> instead.',
        f'<strong>ບຣາວເຊີປິດ JavaScript ຢູ່</strong> ໂທ {TEL} <a href="https://line.me/R/ti/p/@bknmuk" rel="noopener">ແຊັດ LINE @bknmuk</a> ຫຼື {WA_A}WhatsApp</a> ແທນໄດ້'),
    '<span class="visually-hidden"> (เปิดหน้าต่างใหม่)</span>': (
        '<span class="visually-hidden"> (opens in a new window)</span>', '<span class="visually-hidden"> (ເປີດໜ້າຕ່າງໃໝ່)</span>'),
    "ส่งคำขอนัดทาง LINE @bknmuk": ("Send the request on LINE @bknmuk", "ສົ່ງຄຳຂໍນັດທາງ LINE @bknmuk"),
    "ส่งข้อความทาง LINE @bknmuk": ("Send a message on LINE @bknmuk", "ສົ່ງຂໍ້ຄວາມທາງ LINE @bknmuk"),
    "ส่งคำขอทาง LINE @bknmuk": ("send the request on LINE @bknmuk", "ສົ່ງຄຳຂໍທາງ LINE @bknmuk"),
    "ส่งคำขอนัดทาง WhatsApp": ("Send the request on WhatsApp", "ສົ່ງຄຳຂໍນັດທາງ WhatsApp"),
    "ส่งข้อความทาง WhatsApp": ("Send a message on WhatsApp", "ສົ່ງຂໍ້ຄວາມທາງ WhatsApp"),
    "เปิดแอป LINE หรือ WhatsApp พร้อมข้อมูลที่เลือกไว้ ข้อมูลจะถึงคลินิกเมื่อคุณกดส่งในแอปนั้น": (
        "Opens LINE or WhatsApp with your choices filled in. The clinic receives them only when you press Send in that app.",
        "ເປີດແອັບ LINE ຫຼື WhatsApp ພ້ອມຂໍ້ມູນທີ່ເລືອກໄວ້ ຂໍ້ມູນຈະເຖິງຄລີນິກເມື່ອທ່ານກົດສົ່ງໃນແອັບນັ້ນ"),
    f"โทร {PHONE_TH}</a>": (f"Call {PHONE_INTL}</a>", f"ໂທ {PHONE_INTL}</a>"),
    # ---------- booking ----------
    "<h1>นัดพบแพทย์</h1>": ("<h1>Book a doctor's appointment</h1>", "<h1>ນັດພົບທ່ານໝໍ</h1>"),
    f"เลือกบริการ วัน และเวลาที่สะดวก เจ้าหน้าที่จะตอบกลับเพื่อยืนยันเวลานัด หรือโทร {TEL_TH} เปิดทุกวัน 08.00–20.00 น.": (
        f"Choose a service, a day and a time that suit you, and our staff will reply to confirm the time. Or call {TEL}. Open every day, 08:00–20:00.",
        f"ເລືອກບໍລິການ ມື້ ແລະ ເວລາທີ່ສະດວກ ພະນັກງານຈະຕອບກັບເພື່ອຢືນຢັນເວລານັດ ຫຼື ໂທ {TEL} ເປີດທຸກມື້ 08:00–20:00 ໂມງ"),
    'aria-label="ขั้นตอนการนัด"': ('aria-label="Booking steps"', 'aria-label="ຂັ້ນຕອນການນັດ"'),
    "<b>1</b>บริการ</li>": ("<b>1</b>Service</li>", "<b>1</b>ບໍລິການ</li>"),
    "<b>2</b>วันเวลา</li>": ("<b>2</b>Day and time</li>", "<b>2</b>ມື້ ແລະ ເວລາ</li>"),
    "<b>3</b>ข้อมูลติดต่อ</li>": ("<b>3</b>Your details</li>", "<b>3</b>ຂໍ້ມູນຕິດຕໍ່</li>"),
    "<b>4</b>ส่งคำขอ</li>": ("<b>4</b>Send</li>", "<b>4</b>ສົ່ງຄຳຂໍ</li>"),
    "เลือกบริการ</legend>": ("Choose a service</legend>", "ເລືອກບໍລິການ</legend>"),
    'choice__title">ตรวจรักษาโรคทั่วไปโดยแพทย์<': ('choice__title">General medical care<', 'choice__title">ກວດປິ່ນປົວພະຍາດທົ່ວໄປໂດຍທ່ານໝໍ<'),
    'choice__title">ตรวจสุขภาพ<': ('choice__title">Health check-up<', 'choice__title">ກວດສຸຂະພາບ<'),
    'choice__title">วัคซีนภูมิคุ้มกันโรค<': ('choice__title">Vaccination<', 'choice__title">ວັກຊີນປ້ອງກັນພະຍາດ<'),
    'choice__title">บริการให้คำปรึกษา<': ('choice__title">Health consultation<', 'choice__title">ບໍລິການໃຫ້ຄຳປຶກສາ<'),
    'choice__title">เวชศาสตร์ชะลอวัย<': ('choice__title">Anti-aging medicine<', 'choice__title">ເວດສາດຊະລໍຄວາມແກ່<'),
    'choice__title">บริการ Telemedicine (พบแพทย์ผ่านวิดีโอที่คลินิก)<': ('choice__title">Telemedicine (see a doctor by video at the clinic)<', 'choice__title">ບໍລິການ Telemedicine (ພົບທ່ານໝໍຜ່ານວິດີໂອທີ່ຄລີນິກ)<'),
    'choice__title">แฟกซ์เคลมประกัน<': ('choice__title">Direct billing to insurers (fax claim)<', 'choice__title">ແຟັກເຄລມປະກັນໄພ<'),
    'choice__title">ส่งต่อโรงพยาบาลกรุงเทพขอนแก่น<': ('choice__title">Referral to Bangkok Hospital Khon Kaen<', 'choice__title">ສົ່ງຕໍ່ໂຮງໝໍກຸງເທບຂອນແກ່ນ<'),
    'choice__title">เรื่องอื่น หรือยังไม่แน่ใจ<': ('choice__title">Something else, or not sure<', 'choice__title">ເລື່ອງອື່ນ ຫຼື ຍັງບໍ່ແນ່ໃຈ<'),
    'อาการฉุกเฉิน เช่น เจ็บหน้าอก หายใจลำบาก หมดสติ ไม่ต้องนัด โทร <a href="tel:1669">1669</a> ทันที': (
        'For an emergency such as chest pain, difficulty breathing or loss of consciousness, do not book: call <a href="tel:1669">1669</a> immediately (in Thailand).',
        'ອາການສຸກເສີນ ເຊັ່ນ ເຈັບໜ້າເອິກ ຫາຍໃຈຍາກ ສະຫຼົບ ບໍ່ຕ້ອງນັດ ໂທ <a href="tel:1669">1669</a> ທັນທີ (ໃນປະເທດໄທ)'),
    f"บริการที่นัดได้ทางโทรศัพท์ {PHONE_TH}: ": (f"These services can be booked by phone only ({PHONE_INTL}): ", f"ບໍລິການທີ່ນັດທາງໂທລະສັບ {PHONE_INTL}: "),
    f"ตอนนี้ยังไม่มีบริการที่จองออนไลน์ได้ กรุณาโทร {PHONE_TH}": (
        f"No service can be booked online yet. Please call {PHONE_INTL}.", f"ຕອນນີ້ຍັງບໍ່ມີບໍລິການທີ່ຈອງອອນລາຍໄດ້ ກະລຸນາໂທ {PHONE_INTL}"),
    # ---------- booking: T-214 service carried from the home page, route comparison ----------
    '<a href="#service-list">เปลี่ยนบริการ</a>': ('<a href="#service-list">Change service</a>', '<a href="#service-list">ປ່ຽນບໍລິການ</a>'),
    "<span>บริการนี้ยังนัดผ่านเว็บไซต์ไม่ได้ ติดต่อทาง</span>": (
        "<span>This service can't be booked online yet. Message us on</span>",
        "<span>ບໍລິການນີ້ຍັງນັດຜ່ານເວັບໄຊບໍ່ໄດ້ ຕິດຕໍ່ທາງ</span>"),
    '</a> หรือ <a href="https://wa.me/66962932888" rel="noopener">WhatsApp</a> หรือ <a id="service-offline-contact"': (
        '</a> or <a href="https://wa.me/66962932888" rel="noopener">WhatsApp</a>, or <a id="service-offline-contact"',
        '</a> ຫຼື <a href="https://wa.me/66962932888" rel="noopener">WhatsApp</a> ຫຼື <a id="service-offline-contact"'),
    '<a id="service-offline-contact" href="../contact/?topic=booking">ฝากให้เจ้าหน้าที่ติดต่อกลับ</a></p>': (
        '<a id="service-offline-contact" href="../contact/?topic=booking">ask our staff to contact you</a>.</p>',
        '<a id="service-offline-contact" href="../contact/?topic=booking">ຝາກໃຫ້ພະນັກງານຕິດຕໍ່ກັບ</a></p>'),
    "สองทางนี้ต่างกันที่สถานที่และการเดินทาง เลือกหนึ่งทาง เจ้าหน้าที่จะตอบกลับเพื่อยืนยัน": (
        "The two options differ in where you go and whether you travel to Khon Kaen. Choose one, and our staff will reply to confirm.",
        "ສອງທາງນີ້ຕ່າງກັນທີ່ສະຖານທີ່ ແລະ ການເດີນທາງ ເລືອກໜຶ່ງທາງ ພະນັກງານຈະຕອບກັບເພື່ອຢືນຢັນ"),
    "เลือกวิธีพบแพทย์</legend>": ("Choose how to see the doctor</legend>", "ເລືອກວິທີພົບທ່ານໝໍ</legend>"),
    "เลือกวันและเวลา</legend>": ("Choose a day and time</legend>", "ເລືອກມື້ ແລະ ເວລາ</legend>"),
    ">วันที่</label>": (">Date</label>", ">ວັນທີ</label>"),
    " ช่วงเวลาที่สะดวก (เปิดทุกวัน 08.00–20.00 น.)</legend>": (" Preferred time of day (open every day, 08:00–20:00)</legend>", " ຊ່ວງເວລາທີ່ສະດວກ (ເປີດທຸກມື້ 08:00–20:00 ໂມງ)</legend>"),
    'choice__title">เช้า 08.00–12.00 น.<': ('choice__title">Morning, 08:00–12:00<', 'choice__title">ຕອນເຊົ້າ 08:00–12:00 ໂມງ<'),
    'choice__title">บ่าย 12.00–16.00 น.<': ('choice__title">Afternoon, 12:00–16:00<', 'choice__title">ຕອນບ່າຍ 12:00–16:00 ໂມງ<'),
    'choice__title">เย็น 16.00–20.00 น.<': ('choice__title">Evening, 16:00–20:00<', 'choice__title">ຕອນແລງ 16:00–20:00 ໂມງ<'),
    "กำลังโหลดเวลาว่าง…": ("Loading available times…", "ກຳລັງໂຫຼດເວລາວ່າງ…"),
    'aria-label="เวลาที่จองได้"': ('aria-label="Times you can book"', 'aria-label="ເວລາທີ່ຈອງໄດ້"'),
    'วันที่เลือกไม่มีเวลาว่าง เลือกวันอื่น หรือ <a href="../contact/?topic=booking">ฝากให้เจ้าหน้าที่ติดต่อกลับเพื่อหาเวลานัด</a>': (
        'No available times on the chosen day. Choose another day, or <a href="../contact/?topic=booking">ask our staff to contact you to find a time</a>.',
        'ມື້ທີ່ເລືອກບໍ່ມີເວລາວ່າງ ເລືອກມື້ອື່ນ ຫຼື <a href="../contact/?topic=booking">ຝາກໃຫ້ພະນັກງານຕິດຕໍ່ກັບເພື່ອຫາເວລານັດ</a>'),
    "ข้อมูลสำหรับติดต่อ</legend>": ("Your contact details</legend>", "ຂໍ້ມູນສຳລັບຕິດຕໍ່</legend>"),
    "ภาษาที่สะดวกให้ติดต่อกลับ": ("Language for our reply", "ພາສາທີ່ສະດວກໃຫ້ຕິດຕໍ່ກັບ"),
    'ยินยอมให้คลินิกใช้ชื่อและเบอร์โทรนี้ เพื่อติดต่อยืนยันหรือเปลี่ยนแปลงนัดหมาย ตาม <a href="../privacy/">ประกาศความเป็นส่วนตัว</a> และให้ส่งคำขอผ่าน LINE หรือ WhatsApp หากใช้ปุ่มเหล่านั้น': (
        'I agree that the clinic may use this name and phone number to confirm or change my appointment, as described in the <a href="../privacy/">privacy notice</a>, and that my request is sent through LINE or WhatsApp if I use those buttons.',
        'ຂ້ອຍຍິນຍອມໃຫ້ຄລີນິກໃຊ້ຊື່ ແລະ ເບີໂທນີ້ ເພື່ອຕິດຕໍ່ຢືນຢັນ ຫຼື ປ່ຽນແປງນັດໝາຍ ຕາມ <a href="../privacy/">ປະກາດຄວາມເປັນສ່ວນຕົວ</a> ແລະ ໃຫ້ສົ່ງຄຳຂໍຜ່ານ LINE ຫຼື WhatsApp ຖ້າໃຊ້ປຸ່ມເຫຼົ່ານັ້ນ'),
    f"<strong>ระบบนัดออนไลน์ขัดข้องชั่วคราว</strong> ข้อมูลที่กรอกยังอยู่ ลองอีกครั้ง โทร {TEL_TH} หรือ ": (
        f"<strong>Online booking is not working right now.</strong> What you typed is still here. Try again, call {TEL}, or ",
        f"<strong>ລະບົບນັດອອນລາຍຂັດຂ້ອງຊົ່ວຄາວ</strong> ຂໍ້ມູນທີ່ໃສ່ຍັງຢູ່ ລອງອີກຄັ້ງ ໂທ {TEL} ຫຼື "),
    '</a> หรือ <a class="wa-send" data-form="booking-form" href="https://wa.me/66962932888" rel="noopener">WhatsApp</a></p>': ('</a> or <a class="wa-send" data-form="booking-form" href="https://wa.me/66962932888" rel="noopener">WhatsApp</a>.</p>', '</a> ຫຼື <a class="wa-send" data-form="booking-form" href="https://wa.me/66962932888" rel="noopener">WhatsApp</a></p>'),
    "ส่งคำขอนัด</button>": ("Send appointment request</button>", "ສົ່ງຄຳຂໍນັດ</button>"),
    "กดส่งในแอป LINE หรือ WhatsApp เพื่อส่งคำขอ เจ้าหน้าที่จะตอบกลับเพื่อยืนยันเวลา": (
        "Press Send in LINE or WhatsApp to send your request. Our staff will reply to confirm the time.",
        "ກົດສົ່ງໃນແອັບ LINE ຫຼື WhatsApp ເພື່ອສົ່ງຄຳຂໍ ພະນັກງານຈະຕອບກັບເພື່ອຢືນຢັນເວລາ"),
    "รับคำขอนัดแล้ว รอเจ้าหน้าที่ยืนยัน</h2>": ("Request received: waiting for our staff to confirm</h2>", "ຮັບຄຳຂໍນັດແລ້ວ ລໍຖ້າພະນັກງານຢືນຢັນ</h2>"),
    ">เลขอ้างอิง<": (">Reference number<", ">ເລກອ້າງອີງ<"),
    "<dt>บริการ</dt>": ("<dt>Service</dt>", "<dt>ບໍລິການ</dt>"),
    ">วิธีพบแพทย์</dt>": (">How you will see the doctor</dt>", ">ວິທີພົບທ່ານໝໍ</dt>"),
    "<dt>วันเวลาที่ขอ</dt>": ("<dt>Requested time</dt>", "<dt>ມື້ ແລະ ເວລາທີ່ຂໍ</dt>"),
    "<strong>นัดนี้ยังรอยืนยัน</strong> เจ้าหน้าที่จะโทรหรือส่งข้อความยืนยันเวลาอีกครั้ง ถ้าเวลาไม่ว่างจะเสนอเวลาใหม่ให้": (
        "<strong>This appointment is not confirmed yet.</strong> Our staff will call or message you to confirm the time. If that time is not available, they will offer you another one.",
        "<strong>ນັດນີ້ຍັງລໍຖ້າຢືນຢັນ</strong> ພະນັກງານຈະໂທ ຫຼື ສົ່ງຂໍ້ຄວາມຢືນຢັນເວລາອີກຄັ້ງ ຖ້າເວລາບໍ່ວ່າງຈະສະເໜີເວລາໃໝ່ໃຫ້"),
    # ---------- contact ----------
    "<h1>ฝากให้คลินิกติดต่อกลับ</h1>": ("<h1>Ask the clinic to contact you</h1>", "<h1>ຝາກໃຫ້ຄລີນິກຕິດຕໍ່ກັບ</h1>"),
    f"เลือกเรื่องที่ต้องการ ใส่ชื่อและช่องทางติดต่อ แล้วส่งข้อความทาง LINE @bknmuk หรือ WhatsApp เจ้าหน้าที่จะตอบกลับ หรือโทร {TEL_TH} เปิดทุกวัน 08.00–20.00 น.": (
        f"Choose a topic, add your name and how to reach you, then send the message on LINE @bknmuk or WhatsApp and our staff will reply. Or call {TEL}. Open every day, 08:00–20:00.",
        f"ເລືອກເລື່ອງທີ່ຕ້ອງການ ໃສ່ຊື່ ແລະ ຊ່ອງທາງຕິດຕໍ່ ແລ້ວສົ່ງຂໍ້ຄວາມທາງ LINE @bknmuk ຫຼື WhatsApp ພະນັກງານຈະຕອບກັບ ຫຼື ໂທ {TEL} ເປີດທຸກມື້ 08:00–20:00 ໂມງ"),
    "กรอกเบอร์โทรหรือ LINE ID อย่างน้อยหนึ่งช่อง": ("Fill in a phone number, a LINE ID, or both.", "ໃສ່ເບີໂທ ຫຼື LINE ID ຢ່າງໜ້ອຍໜຶ່ງຊ່ອງ"),
    "เรื่องที่ต้องการติดต่อ": ("What is it about?", "ເລື່ອງທີ່ຕ້ອງການຕິດຕໍ່"),
    ">เลือกเรื่อง<": (">Choose a topic<", ">ເລືອກເລື່ອງ<"),
    ">นัดหมาย<": (">Appointment<", ">ນັດໝາຍ<"),
    ">สอบถามบริการ<": (">Questions about a service<", ">ສອບຖາມບໍລິການ<"),
    ">วัคซีน<": (">Vaccination<", ">ວັກຊີນ<"),
    ">ตรวจสุขภาพ<": (">Health check-up<", ">ກວດສຸຂະພາບ<"),
    ">แฟกซ์เคลมประกัน<": (">Direct billing to insurers (fax claim)<", ">ແຟັກເຄລມປະກັນໄພ<"),
    ">ส่งต่อโรงพยาบาลกรุงเทพขอนแก่น<": (">Referral to Bangkok Hospital Khon Kaen<", ">ສົ່ງຕໍ່ໂຮງໝໍກຸງເທບຂອນແກ່ນ<"),
    ">เรื่องอื่น<": (">Something else<", ">ເລື່ອງອື່ນ<"),
    'ยินยอมให้คลินิกใช้ชื่อและช่องทางติดต่อนี้ เพื่อติดต่อกลับเรื่องที่สอบถาม ตาม <a href="../privacy/">ประกาศความเป็นส่วนตัว</a> และให้ส่งคำขอผ่าน LINE หรือ WhatsApp หากใช้ปุ่มเหล่านั้น': (
        'I agree that the clinic may use this name and these contact details to reply to my question, as described in the <a href="../privacy/">privacy notice</a>, and that my request is sent through LINE or WhatsApp if I use those buttons.',
        'ຂ້ອຍຍິນຍອມໃຫ້ຄລີນິກໃຊ້ຊື່ ແລະ ຊ່ອງທາງຕິດຕໍ່ນີ້ ເພື່ອຕິດຕໍ່ກັບເລື່ອງທີ່ສອບຖາມ ຕາມ <a href="../privacy/">ປະກາດຄວາມເປັນສ່ວນຕົວ</a> ແລະ ໃຫ້ສົ່ງຄຳຂໍຜ່ານ LINE ຫຼື WhatsApp ຖ້າໃຊ້ປຸ່ມເຫຼົ່ານັ້ນ'),
    f"<strong>ส่งไม่สำเร็จ ระบบขัดข้องชั่วคราว</strong> ข้อมูลที่กรอกยังอยู่ กดส่งอีกครั้ง โทร {TEL_TH} หรือ ": (
        f"<strong>Not sent: the system is down right now.</strong> What you typed is still here. Try again, call {TEL}, or ",
        f"<strong>ສົ່ງບໍ່ສຳເລັດ ລະບົບຂັດຂ້ອງຊົ່ວຄາວ</strong> ຂໍ້ມູນທີ່ໃສ່ຍັງຢູ່ ກົດສົ່ງອີກຄັ້ງ ໂທ {TEL} ຫຼື "),
    "ส่งทาง LINE @bknmuk": ("send it on LINE @bknmuk", "ສົ່ງທາງ LINE @bknmuk"),
    '</a> หรือ <a class="wa-send" data-form="lead-form" href="https://wa.me/66962932888" rel="noopener">WhatsApp</a></p>': ('</a> or <a class="wa-send" data-form="lead-form" href="https://wa.me/66962932888" rel="noopener">WhatsApp</a>.</p>', '</a> ຫຼື <a class="wa-send" data-form="lead-form" href="https://wa.me/66962932888" rel="noopener">WhatsApp</a></p>'),
    "ส่งให้คลินิกติดต่อกลับ": ("Ask the clinic to contact me", "ສົ່ງໃຫ້ຄລີນິກຕິດຕໍ່ກັບ"),
    "กดส่งในแอป LINE หรือ WhatsApp เพื่อส่งข้อความ เจ้าหน้าที่จะตอบกลับทางแอปเดียวกัน": (
        "Press Send in LINE or WhatsApp to send your message. Our staff will reply in the same app.",
        "ກົດສົ່ງໃນແອັບ LINE ຫຼື WhatsApp ເພື່ອສົ່ງຂໍ້ຄວາມ ພະນັກງານຈະຕອບກັບທາງແອັບດຽວກັນ"),
    "ได้รับข้อมูลแล้ว": ("Request received", "ໄດ້ຮັບຂໍ້ມູນແລ້ວ"),
    f"เจ้าหน้าที่จะติดต่อกลับตามช่องทางที่ให้ไว้ ถ้าต้องการคุยทันที โทร {TEL_TH}": (
        f"Our staff will contact you through the channel you gave. To talk now, call {TEL}.",
        f"ພະນັກງານຈະຕິດຕໍ່ກັບຕາມຊ່ອງທາງທີ່ໃຫ້ໄວ້ ຖ້າຕ້ອງການລົມທັນທີ ໂທ {TEL}"),
    # ---------- privacy (from https://www.bangkokhospital.com/th/khonkaen/page/privacy-policy-bkn, read 13 Dec 2026) ----------
    "<h1>ประกาศความเป็นส่วนตัว</h1>": ("<h1>Privacy notice</h1>", "<h1>ປະກາດຄວາມເປັນສ່ວນຕົວ</h1>"),
    f"{NAME} เก็บและใช้ข้อมูลส่วนบุคคลของคุณตามพระราชบัญญัติคุ้มครองข้อมูลส่วนบุคคล พ.ศ. 2562</p>": (
        f"{NAME_EN} collects and uses your personal data under Thailand's Personal Data Protection Act B.E. 2562 (2019).</p>\n"
        '        <p class="text-small">This is a translation. If it differs from the <a href="../../privacy/" hreflang="th">Thai notice</a>, the Thai notice applies.</p>',
        f'<span lang="th">{NAME}</span> ເກັບ ແລະ ໃຊ້ຂໍ້ມູນສ່ວນບຸກຄົນຂອງທ່ານ ຕາມກົດໝາຍຄຸ້ມຄອງຂໍ້ມູນສ່ວນບຸກຄົນຂອງປະເທດໄທ ພ.ສ. 2562 (ຄ.ສ. 2019)</p>\n'
        '        <p class="text-small">ນີ້ແມ່ນສະບັບແປ. ຖ້າຂໍ້ຄວາມຕ່າງຈາກ <a href="../../privacy/" hreflang="th">ປະກາດສະບັບພາສາໄທ</a> ໃຫ້ຖືສະບັບພາສາໄທ.</p>'),
    f'หน้านี้สรุปส่วนที่เกี่ยวกับเว็บไซต์ของคลินิก จาก<a href="{POLICY}" rel="noopener">นโยบายความเป็นส่วนตัวของโรงพยาบาลกรุงเทพขอนแก่น</a> ถ้าข้อความต่างกัน ให้ถือตามนโยบายของโรงพยาบาล': (
        f'This page summarizes the parts of the <a href="{POLICY}" rel="noopener">Bangkok Hospital Khon Kaen privacy policy</a> (in Thai) that relate to the clinic\'s website. If the two differ, the hospital\'s policy applies.',
        f'ໜ້ານີ້ສະຫຼຸບສ່ວນທີ່ກ່ຽວກັບເວັບໄຊຂອງຄລີນິກ ຈາກ<a href="{POLICY}" rel="noopener">ນະໂຍບາຍຄວາມເປັນສ່ວນຕົວຂອງໂຮງໝໍກຸງເທບຂອນແກ່ນ</a> (ພາສາໄທ) ຖ້າຂໍ້ຄວາມຕ່າງກັນ ໃຫ້ຖືຕາມນະໂຍບາຍຂອງໂຮງໝໍ'),
    "<h2>ข้อมูลที่กรอกบนเว็บไซต์</h2>": ("<h2>What you enter on the website</h2>", "<h2>ຂໍ້ມູນທີ່ໃສ່ໃນເວັບໄຊ</h2>"),
    "แบบฟอร์มนัดหมายและแบบฟอร์มติดต่อขอชื่อ เบอร์โทรศัพท์หรือ LINE ID บริการหรือเรื่องที่ต้องการ วันและช่วงเวลาที่สะดวก และภาษาที่สะดวกให้ติดต่อกลับ ไม่มีช่องให้กรอกอาการหรือประวัติการรักษา": (
        "The booking and contact forms ask for your name, phone number or LINE ID, the service or topic, the day and time of day that suit you, and the language for our reply. There is no box for symptoms or medical history.",
        "ແບບຟອມນັດໝາຍ ແລະ ແບບຟອມຕິດຕໍ່ ຂໍຊື່ ເບີໂທລະສັບ ຫຼື LINE ID ບໍລິການ ຫຼື ເລື່ອງທີ່ຕ້ອງການ ມື້ ແລະ ຊ່ວງເວລາທີ່ສະດວກ ແລະ ພາສາທີ່ສະດວກໃຫ້ຕິດຕໍ່ກັບ. ບໍ່ມີຊ່ອງໃຫ້ໃສ່ອາການ ຫຼື ປະຫວັດການປິ່ນປົວ"),
    "แบบประเมินความเสี่ยงมะเร็งลำไส้ใหญ่ประมวลผลในเครื่องของคุณ คำตอบไม่ถูกส่งออกไปที่ใด": (
        "The colorectal cancer risk questionnaire runs on your own device. Your answers are not sent anywhere.",
        "ແບບປະເມີນຄວາມສ່ຽງມະເຮັງລຳໄສ້ໃຫຍ່ ເຮັດວຽກໃນເຄື່ອງຂອງທ່ານ ຄຳຕອບບໍ່ຖືກສົ່ງອອກໄປໃສ"),
    "<h2>คำขอที่ส่งทาง LINE หรือ WhatsApp</h2>": ("<h2>Requests sent on LINE or WhatsApp</h2>", "<h2>ຄຳຂໍທີ່ສົ່ງທາງ LINE ຫຼື WhatsApp</h2>"),
    f"ปุ่ม WhatsApp ทำงานแบบเดียวกัน เว็บไซต์จะเปิด WhatsApp พร้อมข้อมูลที่คุณเลือกไว้ เมื่อส่งแล้ว ข้อความจะไปถึง WhatsApp ของคลินิกที่หมายเลข {PHONE_TH} และอยู่ภายใต้ข้อกำหนดการใช้งานและนโยบายความเป็นส่วนตัวของ WhatsApp ด้วย": (
        f"The WhatsApp buttons work the same way: the website opens WhatsApp with your choices filled in. Once sent, the message goes to the clinic's WhatsApp at {PHONE_INTL} and is also covered by WhatsApp's terms of service and privacy policy.",
        f"ປຸ່ມ WhatsApp ເຮັດວຽກແບບດຽວກັນ: ເວັບໄຊຈະເປີດ WhatsApp ພ້ອມຂໍ້ມູນທີ່ທ່ານເລືອກໄວ້. ເມື່ອສົ່ງແລ້ວ ຂໍ້ຄວາມຈະໄປເຖິງ WhatsApp ຂອງຄລີນິກທີ່ເບີ {PHONE_INTL} ແລະ ຢູ່ພາຍໃຕ້ຂໍ້ກຳນົດການນຳໃຊ້ ແລະ ນະໂຍບາຍຄວາມເປັນສ່ວນຕົວຂອງ WhatsApp ນຳ"),
    "ข้อมูลจะยังไม่ถึงคลินิกจนกว่าคุณจะกดส่ง ถ้าเครื่องไม่มีแอป ลิงก์จะเปิดเว็บไซต์ของ LINE หรือ WhatsApp ซึ่งจะได้รับข้อความที่กรอกไว้": (
        "Nothing reaches the clinic until you press Send. If the app is not installed, the link opens LINE's or WhatsApp's website, which receives the filled-in text.",
        "ຂໍ້ມູນຈະຍັງບໍ່ເຖິງຄລີນິກຈົນກວ່າທ່ານຈະກົດສົ່ງ. ຖ້າເຄື່ອງບໍ່ມີແອັບ ລິ້ງຈະເປີດເວັບໄຊຂອງ LINE ຫຼື WhatsApp ເຊິ່ງຈະໄດ້ຮັບຂໍ້ຄວາມທີ່ໃສ່ໄວ້."),
    "ฉบับของประกาศ:": ("Version:", "ສະບັບຂອງປະກາດ:"),
    'ปรับปรุงล่าสุด <time datetime="2026-12-13">13 ธ.ค. 2569</time>': (
        'Updated <time datetime="2026-12-13">December 13, 2026</time>', 'ປັບປຸງລ່າສຸດ <time datetime="2026-12-13">13 ທັນວາ 2026</time>'),
    "เมื่อกดปุ่ม LINE เว็บไซต์จะเปิดแอป LINE พร้อมข้อมูลที่คุณเลือกไว้ เมื่อส่งแล้ว ข้อความจะไปถึงบัญชี LINE Official Account @bknmuk ของคลินิก และอยู่ภายใต้ข้อกำหนดการใช้งานและนโยบายความเป็นส่วนตัวของ LINE ด้วย": (
        "When you press a LINE button, the website opens the LINE app with your choices filled in. Once sent, the message goes to the clinic's LINE Official Account @bknmuk and is also covered by LINE's terms of use and privacy policy.",
        "ເມື່ອກົດປຸ່ມ LINE ເວັບໄຊຈະເປີດແອັບ LINE ພ້ອມຂໍ້ມູນທີ່ທ່ານເລືອກໄວ້. ເມື່ອສົ່ງແລ້ວ ຂໍ້ຄວາມຈະໄປເຖິງບັນຊີ LINE Official Account @bknmuk ຂອງຄລີນິກ ແລະ ຢູ່ພາຍໃຕ້ຂໍ້ກຳນົດການນຳໃຊ້ ແລະ ນະໂຍບາຍຄວາມເປັນສ່ວນຕົວຂອງ LINE ນຳ"),
    "<h2>เราใช้ข้อมูลเพื่ออะไร</h2>": ("<h2>What we use it for</h2>", "<h2>ພວກເຮົາໃຊ້ຂໍ້ມູນເພື່ອຫຍັງ</h2>"),
    "เพื่อติดต่อกลับ ยืนยัน หรือเปลี่ยนแปลงนัดหมายตามที่คุณขอ": (
        "To contact you, and to confirm or change the appointment you asked for.", "ເພື່ອຕິດຕໍ່ກັບ ຢືນຢັນ ຫຼື ປ່ຽນແປງນັດໝາຍຕາມທີ່ທ່ານຂໍ"),
    "<h2>ผู้ที่เข้าถึงข้อมูล</h2>": ("<h2>Who can see it</h2>", "<h2>ຜູ້ທີ່ເຂົ້າເຖິງຂໍ້ມູນ</h2>"),
    "เฉพาะเจ้าหน้าที่ของคลินิกและโรงพยาบาลกรุงเทพขอนแก่นที่ต้องใช้ข้อมูลเพื่อติดต่อเรื่องนัดหมาย ถ้าคุณส่งข้อความทาง LINE หรือ WhatsApp ข้อมูลนั้นจะผ่านบริการของแอปนั้นด้วย": (
        "Only staff of the clinic and Bangkok Hospital Khon Kaen who need it to contact you about your appointment. If you send a message on LINE or WhatsApp, it also passes through that app's service.",
        "ສະເພາະພະນັກງານຂອງຄລີນິກ ແລະ ໂຮງໝໍກຸງເທບຂອນແກ່ນທີ່ຕ້ອງໃຊ້ຂໍ້ມູນເພື່ອຕິດຕໍ່ເລື່ອງນັດໝາຍ. ຖ້າທ່ານສົ່ງຂໍ້ຄວາມທາງ LINE ຫຼື WhatsApp ຂໍ້ມູນນັ້ນຈະຜ່ານບໍລິການຂອງແອັບນັ້ນນຳ"),
    "<h2>ระยะเวลาเก็บข้อมูล</h2>": ("<h2>How long we keep it</h2>", "<h2>ໄລຍະເວລາເກັບຂໍ້ມູນ</h2>"),
    f'เป็นไปตาม<a href="{POLICY}" rel="noopener">นโยบายความเป็นส่วนตัวของโรงพยาบาลกรุงเทพขอนแก่น</a> ซึ่งใช้มาตรฐานระยะเวลาการเก็บเวชระเบียนตามพระราชบัญญัติสถานพยาบาล พ.ศ. 2541 และฉบับแก้ไขล่าสุด': (
        f'As set in the <a href="{POLICY}" rel="noopener">Bangkok Hospital Khon Kaen privacy policy</a> (in Thai), which follows the medical-record retention periods of Thailand\'s Medical Facilities Act B.E. 2541 (1998) and its latest amendments.',
        f'ຕາມ<a href="{POLICY}" rel="noopener">ນະໂຍບາຍຄວາມເປັນສ່ວນຕົວຂອງໂຮງໝໍກຸງເທບຂອນແກ່ນ</a> (ພາສາໄທ) ເຊິ່ງໃຊ້ມາດຕະຖານໄລຍະເວລາເກັບເວດລະບຽນຕາມກົດໝາຍສະຖານພະຍາບານຂອງໄທ ພ.ສ. 2541 ແລະ ສະບັບແກ້ໄຂລ່າສຸດ'),
    "<h2>สิทธิของคุณ</h2>": ("<h2>Your rights</h2>", "<h2>ສິດຂອງທ່ານ</h2>"),
    "<li>ถอนความยินยอม</li>": ("<li>Withdraw your consent</li>", "<li>ຖອນຄວາມຍິນຍອມ</li>"),
    "<li>ขอเข้าถึงข้อมูลส่วนบุคคลของคุณ</li>": ("<li>Access your personal data</li>", "<li>ຂໍເຂົ້າເຖິງຂໍ້ມູນສ່ວນບຸກຄົນຂອງທ່ານ</li>"),
    "<li>ขอแก้ไขข้อมูลให้ถูกต้อง</li>": ("<li>Have it corrected</li>", "<li>ຂໍແກ້ໄຂຂໍ້ມູນໃຫ້ຖືກຕ້ອງ</li>"),
    "<li>ขอลบข้อมูล</li>": ("<li>Have it deleted</li>", "<li>ຂໍລຶບຂໍ້ມູນ</li>"),
    "<li>ขอระงับการใช้ข้อมูล</li>": ("<li>Restrict its use</li>", "<li>ຂໍລະງັບການໃຊ້ຂໍ້ມູນ</li>"),
    "<li>ขอให้โอนย้ายข้อมูล</li>": ("<li>Have it transferred to another organization</li>", "<li>ຂໍໃຫ້ໂອນຍ້າຍຂໍ້ມູນ</li>"),
    "<li>คัดค้านการประมวลผลข้อมูล</li>": ("<li>Object to its processing</li>", "<li>ຄັດຄ້ານການປະມວນຜົນຂໍ້ມູນ</li>"),
    "<li>ร้องเรียนต่อสำนักงานคณะกรรมการคุ้มครองข้อมูลส่วนบุคคล (สคส.)</li>": (
        "<li>Complain to Thailand's Personal Data Protection Committee (PDPC) office</li>",
        "<li>ຮ້ອງຮຽນຕໍ່ <span lang=\"th\">สำนักงานคณะกรรมการคุ้มครองข้อมูลส่วนบุคคล</span> (ສຳນັກງານຄະນະກຳມະການຄຸ້ມຄອງຂໍ້ມູນສ່ວນບຸກຄົນ ປະເທດໄທ)</li>"),
    f"ติดต่อคลินิกได้ที่ {TEL_TH} หรือเจ้าหน้าที่คุ้มครองข้อมูลส่วนบุคคลตามช่องทางด้านล่าง": (
        f"Contact the clinic at {TEL}, or the Data Protection Officer using the details below.",
        f"ຕິດຕໍ່ຄລີນິກໄດ້ທີ່ {TEL} ຫຼື ເຈົ້າໜ້າທີ່ຄຸ້ມຄອງຂໍ້ມູນສ່ວນບຸກຄົນຕາມຊ່ອງທາງດ້ານລຸ່ມ"),
    "<h2>ผู้ควบคุมข้อมูลและช่องทางติดต่อ</h2>": ("<h2>Data controller and contact details</h2>", "<h2>ຜູ້ຄວບຄຸມຂໍ້ມູນ ແລະ ຊ່ອງທາງຕິດຕໍ່</h2>"),
    'บริษัท โรงพยาบาลกรุงเทพขอนแก่น จำกัด เลขที่ 888 หมู่ 16 ถนนมะลิวัลย์ ตำบลในเมือง อำเภอเมือง จังหวัดขอนแก่น 40000<br>เจ้าหน้าที่คุ้มครองข้อมูลส่วนบุคคล (DPO) โทร <a href="tel:043042873">043-042-873</a>': (
        'Bangkok Hospital Khon Kaen Co., Ltd., 888 Moo 16, Maliwan Road, Nai Mueang, Mueang, Khon Kaen 40000, Thailand<br>Data Protection Officer (DPO): <a href="tel:+6643042873">+66 43 042 873</a>',
        '<span lang="th">บริษัท โรงพยาบาลกรุงเทพขอนแก่น จำกัด</span> ເລກທີ 888 ໝູ່ 16 ຖະໜົນມະລິວັນ ຕາແສງໃນເມືອງ ເມືອງຂອນແກ່ນ ແຂວງຂອນແກ່ນ 40000 ປະເທດໄທ<br>ເຈົ້າໜ້າທີ່ຄຸ້ມຄອງຂໍ້ມູນສ່ວນບຸກຄົນ (DPO) ໂທ <a href="tel:+6643042873">+66 43 042 873</a>'),
}

LANG_OPTIONS = {  # the visitor's reply language: page language first and selected; autonyms only (WCAG 3.1.2, round 11)
    "en": ('<option value="en" selected>English</option>', '<option value="th" lang="th">ไทย</option>',
           '<option value="lo" lang="lo">ລາວ</option>'),
    "lo": ('<option value="lo" selected>ລາວ</option>', '<option value="th" lang="th">ไทย</option>',
           '<option value="en" lang="en">English</option>'),
}
THAI = re.compile("[฀-๿]")


def page_href(from_lang: str, to_lang: str, page: str) -> str:
    """Relative link from <from_lang>/<page>/ to the same page in <to_lang> ('th' lives at site/<page>/)."""
    up = "../" if from_lang == "th" else "../../"
    if from_lang == to_lang:
        return "./"
    return up + (page if to_lang == "th" else f"{to_lang}/{page}") + "/"


def switcher(lang: str, page: str, label: str) -> str:
    items = []
    for code, title, text in (("th", "ภาษาไทย", "ไทย"), ("en", "English", "EN"), ("lo", "ພາສາລາວ", "ລາວ")):
        current = ' aria-current="page"' if code == lang else ""
        items.append(f'<li><a href="{page_href(lang, code, page)}" lang="{code}" hreflang="{code}" title="{title}"{current}>{text}</a></li>')
    return f'<ul class="lang-switch" aria-label="{label}">' + "".join(items) + "</ul>"


def alternates(lang: str, page: str) -> str:
    links = [f'  <link rel="alternate" hreflang="{c}" href="{page_href(lang, c, page)}">' for c in ("th", "en", "lo")]
    links.append(f'  <link rel="alternate" hreflang="x-default" href="{page_href(lang, "th", page)}">')
    return "\n".join(links) + "\n"


def set_switcher_and_alternates(html: str, lang: str, page: str) -> str:
    label = re.search(r'<ul class="lang-switch" aria-label="([^"]*)">', html).group(1)
    html = re.sub(r'<ul class="lang-switch".*?</ul>', lambda m: switcher(lang, page, label), html, count=1, flags=re.S)
    html = re.sub(r'  <link rel="alternate" hreflang="[^"]*" href="[^"]*">\n', "", html)
    return html.replace('  <link rel="stylesheet" href="', alternates(lang, page) + '  <link rel="stylesheet" href="', 1)


def deeper(block: str) -> str:
    """Move relative links one folder down (landing page -> inner page)."""
    def fix(m):
        attr, url = m.group(1), m.group(2)
        if re.match(r"(https?:|tel:|mailto:|#|/)", url):
            return m.group(0)
        if url.startswith("./"):   # "./" -> "../", "./#services" -> "../#services" (not ".././#services")
            url = url[2:]
        return f'{attr}="../{url}"'
    return re.sub(r'(href|src)="([^"]*)"', fix, block)


def chrome(lang: str) -> dict:
    landing = (SITE / lang / "index.html").read_text(encoding="utf-8")
    grab = lambda pattern: deeper(re.search(pattern, landing, re.S).group(0))
    return {
        "skip": grab(r'<a class="skip-link"[^>]*>.*?</a>'),
        "header": grab(r'<header class="site-header">.*?</header>'),
        "emergency": grab(r'<div class="emergency-bar[^"]*".*?</div>'),
        "footer": grab(r'<footer class="site-footer">.*?</footer>'),
    }


def translate(text: str, lang: str) -> str:
    i = LANGS.index(lang)
    for th in sorted(STRINGS, key=len, reverse=True):
        text = text.replace(th, STRINGS[th][i])
    return text.replace('href="tel:0962932888"', 'href="tel:+66962932888"').replace(PHONE_TH, PHONE_INTL)


def build(page: str, lang: str) -> str:
    src = (SITE / page / "index.html").read_text(encoding="utf-8")
    parts = chrome(lang)
    head = src[: src.index("<body")]
    head = head.replace('<html lang="th">', f'<html lang="{lang}">', 1)
    head = re.sub(r'(href|src)="\.\./assets/', r'\1="../../assets/', head)
    if lang == "lo":  # like lo/index.html: the Lao face is needed on first paint
        thai_font = '  <link rel="preload" href="../../assets/fonts/NotoSansThai.woff2" as="font" type="font/woff2" crossorigin>\n'
        head = head.replace(thai_font, thai_font + thai_font.replace("NotoSansThai.woff2", "NotoSansLao.woff2"), 1)
    body_tag = re.search(r"<body[^>]*>", src).group(0)
    between = src[src.index("</header>", src.index('<header class="site-header">')) + len("</header>"): src.index("<main")]
    main = src[src.index("<main"): src.index("</main>") + len("</main>")]
    main = re.sub(r'(href|src)="\.\./assets/', r'\1="../../assets/', main)   # T-218: icons in the page body (WhatsApp button)
    scripts = "\n".join(re.findall(r"  <script src=[^>]*></script>", src.split("</main>", 1)[-1])).replace('src="../assets/', 'src="../../assets/')
    if lang in LANG_OPTIONS:
        main = re.sub(r'(<select class="select[^"]*" id="(?:bk|lead)-lang"[^>]*>).*?(\s*</select>)',
                      lambda m: m.group(1) + "".join("\n                " + o for o in LANG_OPTIONS[lang]) + m.group(2), main, flags=re.S)
    head = translate(head, lang)
    # T-219 round 4: Open Graph. og:title and og:description were translated with the <title> and the description above.
    head = head.replace('<meta property="og:locale" content="th_TH">', f'<meta property="og:locale" content="{OG_LOCALE[lang]}">', 1)
    if lang == "en":
        head = head.replace(f'<meta property="og:site_name" content="{NAME}">', f'<meta property="og:site_name" content="{NAME_EN}">', 1)
    html = (head + body_tag + "\n  " + parts["skip"] + "\n  " + parts["header"]
            + translate(between, lang) + translate(main, lang) + "\n  " + parts["emergency"] + "\n\n  "
            + parts["footer"] + "\n" + scripts + "\n</body>\n</html>\n")
    html = set_switcher_and_alternates(html, lang, page)
    check(html, f"{lang}/{page}")
    return html


def check(html: str, where: str) -> None:
    """Fail when Thai text is left outside an element marked lang="th" (title and the language menu excepted)."""
    body = re.sub(r"<title>.*?</title>|<script.*?</script>|<!--.*?-->", "", html, flags=re.S)
    body = re.sub(r'<(\w+)[^>]*\blang="th"[^>]*>.*?</\1>', "", body, flags=re.S)
    body = re.sub(r'(content|aria-label|title)="[^"]*"', "", body)
    left = [t.strip() for t in re.split(r"<[^>]+>", body) if THAI.search(t)]
    if left:
        sys.exit(f"{where}: untranslated Thai text: {left[:5]}")


def main():
    for page in PAGES:
        th_path = SITE / page / "index.html"
        th = th_path.read_text(encoding="utf-8")
        th = set_switcher_and_alternates(th, "th", page)
        if page in ("booking", "contact") and "assets/js/i18n.js" not in th:
            th = th.replace('  <script src="../assets/js/validate.js">', '  <script src="../assets/js/i18n.js"></script>\n  <script src="../assets/js/validate.js">', 1)
        th_path.write_text(th, encoding="utf-8")
        for lang in LANGS:
            out = SITE / lang / page / "index.html"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(build(page, lang), encoding="utf-8")
            print("wrote", out.relative_to(SITE))


if __name__ == "__main__":
    main()
