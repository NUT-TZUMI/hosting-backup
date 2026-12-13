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

# Thai source text -> (English, Lao). Keys are matched exactly, longest first; they may hold inline HTML.
STRINGS = {
    # ---------- T-208: LINE OA and privacy facts ----------
    "ส่งคำขอนัดทาง LINE @bknmuk": ("Send the request on LINE @bknmuk", "ສົ່ງຄຳຂໍນັດທາງ LINE @bknmuk"),
    "ส่งข้อความทาง LINE @bknmuk": ("Send a message on LINE @bknmuk", "ສົ່ງຂໍ້ຄວາມທາງ LINE @bknmuk"),
    "ส่งคำขอทาง LINE @bknmuk": ("send the request on LINE @bknmuk", "ສົ່ງຄຳຂໍທາງ LINE @bknmuk"),
    "เปิดแอป LINE พร้อมข้อความที่กรอกไว้ แล้วกดส่งในแอป": ("Opens LINE with your details filled in. Press send in LINE.", "ເປີດແອັບ LINE ພ້ອມຂໍ້ຄວາມທີ່ໃສ່ໄວ້ ແລ້ວກົດສົ່ງໃນແອັບ"),
    'ตามมาตรฐานระยะเวลาการเก็บเวชระเบียนตามพระราชบัญญัติสถานพยาบาล พ.ศ. 2541 ตาม<a href="https://www.bangkokhospital.com/th/khonkaen/page/privacy-policy-bkn" rel="noopener">นโยบายความเป็นส่วนตัวของโรงพยาบาลกรุงเทพขอนแก่น</a>': (
        'As long as Thailand\'s Medical Facilities Act B.E. 2541 (1998) sets for medical records, under the <a href="https://www.bangkokhospital.com/th/khonkaen/page/privacy-policy-bkn" rel="noopener">Bangkok Hospital Khon Kaen privacy policy</a> (in Thai).',
        'ຕາມມາດຕະຖານໄລຍະເວລາເກັບເວດລະບຽນຕາມກົດໝາຍສະຖານພະຍາບານຂອງໄທ ພ.ສ. 2541 ຕາມ<a href="https://www.bangkokhospital.com/th/khonkaen/page/privacy-policy-bkn" rel="noopener">ນະໂຍບາຍຄວາມເປັນສ່ວນຕົວຂອງໂຮງໝໍກຸງເທບຂອນແກ່ນ</a> (ພາສາໄທ)'),
    "เฉพาะเจ้าหน้าที่ของคลินิกและโรงพยาบาลกรุงเทพขอนแก่นที่ต้องใช้ข้อมูลเพื่อติดต่อเรื่องนัดหมาย ถ้าคุณส่งข้อความทาง LINE ข้อมูลนั้นจะผ่านบริการของ LINE ด้วย": (
        "Only staff of the clinic and Bangkok Hospital Khon Kaen who need it to contact you about your appointment. If you send a message on LINE, it also passes through LINE's service.",
        "ສະເພາະພະນັກງານຂອງຄລີນິກ ແລະ ໂຮງໝໍກຸງເທບຂອນແກ່ນທີ່ຕ້ອງໃຊ້ຂໍ້ມູນເພື່ອຕິດຕໍ່ເລື່ອງນັດໝາຍ. ຖ້າທ່ານສົ່ງຂໍ້ຄວາມທາງ LINE ຂໍ້ມູນນັ້ນຈະຜ່ານບໍລິການຂອງ LINE ນຳ"),
    'บริษัท โรงพยาบาลกรุงเทพขอนแก่น จำกัด เลขที่ 888 หมู่ 16 ถนนมะลิวัลย์ ตำบลในเมือง อำเภอเมือง จังหวัดขอนแก่น 40000 · เจ้าหน้าที่คุ้มครองข้อมูลส่วนบุคคล (DPO) โทร <a href="tel:043042873">043-042-873</a>': (
        'Bangkok Hospital Khon Kaen Co., Ltd., 888 Moo 16, Maliwan Road, Nai Mueang, Mueang, Khon Kaen 40000, Thailand · Data Protection Officer (DPO): <a href="tel:+6643042873">+66 43 042 873</a>',
        '<span lang="th">บริษัท โรงพยาบาลกรุงเทพขอนแก่น จำกัด</span> ເລກທີ 888 ໝູ່ 16 ຖະໜົນມະລິວັນ ຕາແສງໃນເມືອງ ເມືອງຂອນແກ່ນ ແຂວງຂອນແກ່ນ 40000 ປະເທດໄທ · ເຈົ້າໜ້າທີ່ຄຸ້ມຄອງຂໍ້ມູນສ່ວນບຸກຄົນ (DPO) ໂທ <a href="tel:+6643042873">+66 43 042 873</a>'),
    "ฉบับร่าง v0 (รหัส privacy-draft-v0 ที่ฟอร์มส่งไปพร้อมความยินยอม)": ("Draft v0 (code privacy-draft-v0, sent by the forms with your consent)", "ສະບັບຮ່າງ v0 (ລະຫັດ privacy-draft-v0 ທີ່ແບບຟອມສົ່ງໄປພ້ອມຄວາມຍິນຍອມ)"),
    # ---------- head ----------
    f"นัดพบแพทย์ — {NAME}": (f"Book a doctor's appointment — {NAME_EN}", f"ນັດພົບທ່ານໝໍ — {NAME}"),
    f"ติดต่อคลินิก — {NAME}": (f"Contact the clinic — {NAME_EN}", f"ຕິດຕໍ່ຄລີນິກ — {NAME}"),
    f"ประกาศความเป็นส่วนตัว — {NAME}": (f"Privacy notice — {NAME_EN}", f"ປະກາດຄວາມເປັນສ່ວນຕົວ — {NAME}"),
    f"ส่งคำขอนัดพบแพทย์ที่{NAME} เลือกบริการ วัน และเวลาที่สะดวก เจ้าหน้าที่จะติดต่อกลับเพื่อยืนยัน": (
        f"Request an appointment at {NAME_EN}, Thailand. Choose a service, day and time, and our staff will contact you to confirm.",
        "ສົ່ງຄຳຂໍນັດພົບທ່ານໝໍທີ່ຄລີນິກໃນຕົວເມືອງມຸກດາຫານ ປະເທດໄທ. ເລືອກບໍລິການ ມື້ ແລະ ເວລາທີ່ສະດວກ ພະນັກງານຈະຕິດຕໍ່ກັບເພື່ອຢືນຢັນ"),
    f"ฝากชื่อและเบอร์โทรหรือ LINE ID ให้{NAME} ติดต่อกลับ หรือโทร {PHONE_TH}": (
        f"Leave your name and phone number or LINE ID and {NAME_EN} will contact you, or call {PHONE_INTL}.",
        f"ຝາກຊື່ ແລະ ເບີໂທ ຫຼື LINE ID ໃຫ້ຄລີນິກຕິດຕໍ່ກັບ ຫຼື ໂທ {PHONE_INTL}"),
    f"ร่างประกาศความเป็นส่วนตัวตาม PDPA ของ{NAME} ข้อมูลที่เก็บผ่านเว็บไซต์ การใช้ และสิทธิของคุณ": (
        f"Draft privacy notice of {NAME_EN} under Thailand's PDPA: what the website collects, how it is used and your rights.",
        "ຮ່າງປະກາດຄວາມເປັນສ່ວນຕົວຕາມກົດໝາຍ PDPA ຂອງໄທ: ຂໍ້ມູນທີ່ເກັບຜ່ານເວັບໄຊ ການນຳໃຊ້ ແລະ ສິດຂອງທ່ານ"),
    # ---------- banners ----------
    "โหมดทดลอง: ระบบหลังบ้านยังไม่เปิด บริการและเวลาเป็นข้อมูลตัวอย่าง ไม่มีการจองจริง": (
        "Test mode: the booking system is not open yet. Services and times are sample data, and nothing is really booked.",
        "ໂໝດທົດລອງ: ລະບົບຍັງບໍ່ເປີດ ບໍລິການ ແລະ ເວລາເປັນຂໍ້ມູນຕົວຢ່າງ ບໍ່ມີການຈອງແທ້"),
    "โหมดทดลอง: ระบบหลังบ้านยังไม่เปิด ข้อมูลที่กรอกจะไม่ถูกส่งไปที่ใด": (
        "Test mode: the system is not open yet. What you type here is not sent anywhere.",
        "ໂໝດທົດລອງ: ລະບົບຍັງບໍ່ເປີດ ຂໍ້ມູນທີ່ໃສ່ຈະບໍ່ຖືກສົ່ງໄປໃສ"),
    "ร่าง: ข้อความในหน้านี้ยังไม่ผ่านการตรวจของฝ่ายกฎหมาย ห้ามใช้จริงจนกว่าจะได้รับอนุมัติ": (
        "Draft: the text on this page has not been checked by the legal team. Do not use it until it is approved.",
        "ຮ່າງ: ຂໍ້ຄວາມໃນໜ້ານີ້ຍັງບໍ່ຜ່ານການກວດຂອງຝ່າຍກົດໝາຍ ຫ້າມໃຊ້ແທ້ຈົນກວ່າຈະໄດ້ຮັບອະນຸມັດ"),
    # ---------- shared form text ----------
    "<strong>กรุณาแก้ข้อมูลต่อไปนี้</strong>": ("<strong>Please correct the following</strong>", "<strong>ກະລຸນາແກ້ຂໍ້ມູນຕໍ່ໄປນີ້</strong>"),
    "ชื่อ – นามสกุล": ("Full name", "ຊື່ ແລະ ນາມສະກຸນ"),
    ">เบอร์โทรศัพท์</label>": (">Phone number</label>", ">ເບີໂທລະສັບ</label>"),
    "ส่งถี่เกินไป กรุณาลองใหม่ในอีก 1 นาที": ("Too many tries. Please try again in 1 minute.", "ສົ່ງເລື້ອຍເກີນໄປ ກະລຸນາລອງໃໝ່ໃນອີກ 1 ນາທີ"),
    "กลับหน้าแรก": ("Back to the home page", "ກັບໜ້າຫຼັກ"),
    f"<strong>เบราว์เซอร์ปิด JavaScript อยู่</strong> โทร {PHONE_TH} หรือทัก LINE เพื่อนัดหมายแทนได้เลย": (
        f"<strong>JavaScript is turned off in your browser.</strong> Call {PHONE_INTL} or message us on LINE to book instead.",
        f"<strong>ບຣາວເຊີປິດ JavaScript ຢູ່</strong> ໂທ {PHONE_INTL} ຫຼື ທັກ LINE ເພື່ອນັດໝາຍແທນໄດ້"),
    f"<strong>เบราว์เซอร์ปิด JavaScript อยู่</strong> โทร {PHONE_TH} หรือทัก LINE แทนได้เลย": (
        f"<strong>JavaScript is turned off in your browser.</strong> Call {PHONE_INTL} or message us on LINE instead.",
        f"<strong>ບຣາວເຊີປິດ JavaScript ຢູ່</strong> ໂທ {PHONE_INTL} ຫຼື ທັກ LINE ແທນໄດ້"),
    # ---------- booking ----------
    "<h1>นัดพบแพทย์</h1>": ("<h1>Book a doctor's appointment</h1>", "<h1>ນັດພົບທ່ານໝໍ</h1>"),
    f"เลือกบริการและเวลาที่สะดวก เจ้าหน้าที่จะติดต่อกลับเพื่อยืนยันนัด หรือโทร {TEL_TH} และทัก {LINE} ได้ทันที": (
        f"Choose a service and a time that suit you, and our staff will contact you to confirm. You can also call {TEL} or message us on {LINE} now.",
        f"ເລືອກບໍລິການ ແລະ ເວລາທີ່ສະດວກ ພະນັກງານຈະຕິດຕໍ່ກັບເພື່ອຢືນຢັນນັດ ຫຼື ໂທ {TEL} ແລະ ທັກ {LINE} ໄດ້ທັນທີ"),
    "เลือกบริการ</legend>": ("Choose a service</legend>", "ເລືອກບໍລິການ</legend>"),
    "กำลังโหลดรายการบริการ…": ("Loading services…", "ກຳລັງໂຫຼດລາຍການບໍລິການ…"),
    f"บริการที่นัดได้ทางโทรศัพท์ {PHONE_TH}: ": (f"Booked by phone only ({PHONE_INTL}): ", f"ບໍລິການທີ່ນັດທາງໂທລະສັບ {PHONE_INTL}: "),
    f"ตอนนี้ยังไม่มีบริการที่จองออนไลน์ได้ กรุณาโทร {PHONE_TH}": (
        f"No service can be booked online yet. Please call {PHONE_INTL}.", f"ຕອນນີ້ຍັງບໍ່ມີບໍລິການທີ່ຈອງອອນລາຍໄດ້ ກະລຸນາໂທ {PHONE_INTL}"),
    "เลือกวิธีพบแพทย์</legend>": ("Choose how to see the doctor</legend>", "ເລືອກວິທີພົບທ່ານໝໍ</legend>"),
    "เลือกวันและเวลา</legend>": ("Choose a day and time</legend>", "ເລືອກມື້ ແລະ ເວລາ</legend>"),
    ">วันที่</label>": (">Date</label>", ">ວັນທີ</label>"),
    "กำลังโหลดเวลาว่าง…": ("Loading free times…", "ກຳລັງໂຫຼດເວລາວ່າງ…"),
    'aria-label="เวลาที่จองได้"': ('aria-label="Times you can book"', 'aria-label="ເວລາທີ່ຈອງໄດ້"'),
    'วันนี้ไม่มีเวลาว่าง เลือกวันอื่น หรือ <a href="../contact/?topic=booking">ฝากให้เจ้าหน้าที่ติดต่อกลับเพื่อหาเวลานัด</a>': (
        'No free times on this day. Choose another day, or <a href="../contact/?topic=booking">ask our staff to call you back to find a time</a>.',
        'ມື້ນີ້ບໍ່ມີເວລາວ່າງ ເລືອກມື້ອື່ນ ຫຼື <a href="../contact/?topic=booking">ຝາກໃຫ້ພະນັກງານຕິດຕໍ່ກັບເພື່ອຫາເວລານັດ</a>'),
    "ข้อมูลสำหรับติดต่อ</legend>": ("Your contact details</legend>", "ຂໍ້ມູນສຳລັບຕິດຕໍ່</legend>"),
    "ภาษาที่สะดวกให้ติดต่อกลับ": ("Language for our reply", "ພາສາທີ່ສະດວກໃຫ້ຕິດຕໍ່ກັບ"),
    "หมายเหตุ (ไม่บังคับ)": ("Note (optional)", "ໝາຍເຫດ (ບໍ່ບັງຄັບ)"),
    "กรุณาอย่าใส่อาการหรือประวัติการรักษา แพทย์จะสอบถามเองในวันนัด": (
        "Please do not write symptoms or medical history here. The doctor will ask you at the appointment.",
        "ກະລຸນາຢ່າໃສ່ອາການ ຫຼື ປະຫວັດການປິ່ນປົວ ທ່ານໝໍຈະຖາມເອງໃນມື້ນັດ"),
    'ยินยอมให้คลินิกใช้ชื่อและเบอร์โทรนี้ เพื่อติดต่อยืนยันหรือเปลี่ยนแปลงนัดหมาย ตาม <a href="../privacy/">ประกาศความเป็นส่วนตัว</a>': (
        'I agree that the clinic may use this name and phone number to confirm or change my appointment, as described in the <a href="../privacy/">privacy notice</a>.',
        'ຂ້ອຍຍິນຍອມໃຫ້ຄລີນິກໃຊ້ຊື່ ແລະ ເບີໂທນີ້ ເພື່ອຕິດຕໍ່ຢືນຢັນ ຫຼື ປ່ຽນແປງນັດໝາຍ ຕາມ <a href="../privacy/">ປະກາດຄວາມເປັນສ່ວນຕົວ</a>'),
    f"<strong>ระบบนัดออนไลน์ขัดข้องชั่วคราว</strong> ข้อมูลที่กรอกยังอยู่ ลองอีกครั้งได้ หรือโทร {TEL_TH} / ": (
        f"<strong>Online booking is not working right now.</strong> What you typed is still here. Try again, or call {TEL} / ",
        f"<strong>ລະບົບນັດອອນລາຍຂັດຂ້ອງຊົ່ວຄາວ</strong> ຂໍ້ມູນທີ່ໃສ່ຍັງຢູ່ ລອງອີກຄັ້ງໄດ້ ຫຼື ໂທ {TEL} / "),
    "ส่งคำขอนัด</button>": ("Send appointment request</button>", "ສົ່ງຄຳຂໍນັດ</button>"),
    "ส่งคำขอนัดแล้ว</h2>": ("Appointment request sent</h2>", "ສົ່ງຄຳຂໍນັດແລ້ວ</h2>"),
    ">เลขอ้างอิง<": (">Reference number<", ">ເລກອ້າງອີງ<"),
    "<dt>บริการ</dt>": ("<dt>Service</dt>", "<dt>ບໍລິການ</dt>"),
    ">วิธีพบแพทย์</dt>": (">How you will see the doctor</dt>", ">ວິທີພົບທ່ານໝໍ</dt>"),
    "<dt>วันเวลาที่ขอ</dt>": ("<dt>Requested time</dt>", "<dt>ມື້ ແລະ ເວລາທີ່ຂໍ</dt>"),
    "<strong>นัดนี้ยังรอยืนยัน</strong> เจ้าหน้าที่จะโทรหรือส่งข้อความยืนยันเวลาอีกครั้ง ถ้าเวลาไม่ว่างจะเสนอเวลาใหม่ให้": (
        "<strong>This appointment is not confirmed yet.</strong> Our staff will call or message you to confirm the time. If that time is not free, they will offer you another one.",
        "<strong>ນັດນີ້ຍັງລໍຖ້າຢືນຢັນ</strong> ພະນັກງານຈະໂທ ຫຼື ສົ່ງຂໍ້ຄວາມຢືນຢັນເວລາອີກຄັ້ງ ຖ້າເວລາບໍ່ວ່າງຈະສະເໜີເວລາໃໝ່ໃຫ້"),
    # ---------- contact ----------
    "<h1>ติดต่อคลินิก</h1>": ("<h1>Contact the clinic</h1>", "<h1>ຕິດຕໍ່ຄລີນິກ</h1>"),
    f"ฝากชื่อและช่องทางติดต่อไว้ เจ้าหน้าที่จะติดต่อกลับ หรือโทร {TEL_TH} และทัก {LINE} ได้ทันที": (
        f"Leave your name and how to reach you, and our staff will contact you. You can also call {TEL} or message us on {LINE} now.",
        f"ຝາກຊື່ ແລະ ຊ່ອງທາງຕິດຕໍ່ໄວ້ ພະນັກງານຈະຕິດຕໍ່ກັບ ຫຼື ໂທ {TEL} ແລະ ທັກ {LINE} ໄດ້ທັນທີ"),
    "กรอกเบอร์โทรหรือ LINE ID อย่างน้อยหนึ่งช่อง": ("Fill in a phone number, a LINE ID, or both.", "ໃສ່ເບີໂທ ຫຼື LINE ID ຢ່າງໜ້ອຍໜຶ່ງຊ່ອງ"),
    "เรื่องที่ต้องการติดต่อ": ("What is it about?", "ເລື່ອງທີ່ຕ້ອງການຕິດຕໍ່"),
    ">เลือกเรื่อง<": (">Choose a topic<", ">ເລືອກເລື່ອງ<"),
    ">นัดหมาย<": (">Appointment<", ">ນັດໝາຍ<"),
    ">ตรวจสุขภาพ<": (">Health check-up<", ">ກວດສຸຂະພາບ<"),
    ">เรื่องอื่น<": (">Something else<", ">ເລື່ອງອື່ນ<"),
    "ข้อความ (ไม่บังคับ)": ("Message (optional)", "ຂໍ້ຄວາມ (ບໍ່ບັງຄັບ)"),
    "กรุณาอย่าใส่อาการหรือประวัติการรักษา เจ้าหน้าที่จะสอบถามเองเมื่อติดต่อกลับ": (
        "Please do not write symptoms or medical history here. Our staff will ask when they contact you.",
        "ກະລຸນາຢ່າໃສ່ອາການ ຫຼື ປະຫວັດການປິ່ນປົວ ພະນັກງານຈະຖາມເອງເມື່ອຕິດຕໍ່ກັບ"),
    'ยินยอมให้คลินิกใช้ชื่อและช่องทางติดต่อนี้ เพื่อติดต่อกลับเรื่องที่สอบถาม ตาม <a href="../privacy/">ประกาศความเป็นส่วนตัว</a>': (
        'I agree that the clinic may use this name and contact detail to reply to my question, as described in the <a href="../privacy/">privacy notice</a>.',
        'ຂ້ອຍຍິນຍອມໃຫ້ຄລີນິກໃຊ້ຊື່ ແລະ ຊ່ອງທາງຕິດຕໍ່ນີ້ ເພື່ອຕິດຕໍ່ກັບເລື່ອງທີ່ສອບຖາມ ຕາມ <a href="../privacy/">ປະກາດຄວາມເປັນສ່ວນຕົວ</a>'),
    f"<strong>ส่งไม่สำเร็จ ระบบขัดข้องชั่วคราว</strong> ข้อมูลที่กรอกยังอยู่ กดส่งอีกครั้งได้ หรือโทร {TEL_TH} / ": (
        f"<strong>Not sent: the system is not working right now.</strong> What you typed is still here. Press send again, or call {TEL} / ",
        f"<strong>ສົ່ງບໍ່ສຳເລັດ ລະບົບຂັດຂ້ອງຊົ່ວຄາວ</strong> ຂໍ້ມູນທີ່ໃສ່ຍັງຢູ່ ກົດສົ່ງອີກຄັ້ງໄດ້ ຫຼື ໂທ {TEL} / "),
    "ส่งให้คลินิกติดต่อกลับ": ("Ask the clinic to contact me", "ສົ່ງໃຫ້ຄລີນິກຕິດຕໍ່ກັບ"),
    "ได้รับข้อมูลแล้ว": ("We have your details", "ໄດ້ຮັບຂໍ້ມູນແລ້ວ"),
    f"เจ้าหน้าที่จะติดต่อกลับตามช่องทางที่ให้ไว้ ถ้าต้องการคุยทันที โทร {TEL_TH}": (
        f"Our staff will contact you the way you asked. To talk now, call {TEL}.",
        f"ພະນັກງານຈະຕິດຕໍ່ກັບຕາມຊ່ອງທາງທີ່ໃຫ້ໄວ້ ຖ້າຕ້ອງການລົມທັນທີ ໂທ {TEL}"),
    # ---------- privacy ----------
    "<h1>ประกาศความเป็นส่วนตัว</h1>": ("<h1>Privacy notice</h1>", "<h1>ປະກາດຄວາມເປັນສ່ວນຕົວ</h1>"),
    f"{NAME} เก็บและใช้ข้อมูลส่วนบุคคลของคุณตามพระราชบัญญัติคุ้มครองข้อมูลส่วนบุคคล พ.ศ. 2562</p>": (
        f"{NAME_EN} collects and uses your personal data under Thailand's Personal Data Protection Act B.E. 2562 (2019).</p>\n"
        '        <p class="text-small">This is a translation. If it differs from the <a href="../../privacy/" hreflang="th">Thai notice</a>, the Thai notice applies.</p>',
        f'<span lang="th">{NAME}</span> ເກັບ ແລະ ໃຊ້ຂໍ້ມູນສ່ວນບຸກຄົນຂອງທ່ານ ຕາມກົດໝາຍຄຸ້ມຄອງຂໍ້ມູນສ່ວນບຸກຄົນຂອງປະເທດໄທ ພ.ສ. 2562 (ຄ.ສ. 2019)</p>\n'
        '        <p class="text-small">ນີ້ແມ່ນສະບັບແປ. ຖ້າຂໍ້ຄວາມຕ່າງຈາກ <a href="../../privacy/" hreflang="th">ປະກາດສະບັບພາສາໄທ</a> ໃຫ້ຖືສະບັບພາສາໄທ.</p>'),
    "<h2>ข้อมูลที่เราเก็บผ่านเว็บไซต์</h2>": ("<h2>What we collect through the website</h2>", "<h2>ຂໍ້ມູນທີ່ພວກເຮົາເກັບຜ່ານເວັບໄຊ</h2>"),
    "เมื่อคุณส่งคำขอนัดหมายหรือขอให้ติดต่อกลับ เราเก็บชื่อ เบอร์โทรศัพท์ หรือ LINE ID ที่คุณกรอก บริการที่ต้องการ และเวลาที่สะดวก เราไม่ขอให้กรอกอาการหรือประวัติการรักษาในแบบฟอร์มบนเว็บไซต์": (
        "When you send an appointment request or ask us to contact you, we keep the name, phone number or LINE ID you enter, the service you want and the time that suits you. The website forms do not ask for symptoms or medical history.",
        "ເມື່ອທ່ານສົ່ງຄຳຂໍນັດໝາຍ ຫຼື ຂໍໃຫ້ຕິດຕໍ່ກັບ ພວກເຮົາເກັບຊື່ ເບີໂທລະສັບ ຫຼື LINE ID ທີ່ທ່ານໃສ່ ບໍລິການທີ່ຕ້ອງການ ແລະ ເວລາທີ່ສະດວກ. ແບບຟອມໃນເວັບໄຊບໍ່ຂໍໃຫ້ໃສ່ອາການ ຫຼື ປະຫວັດການປິ່ນປົວ"),
    "แบบประเมินความเสี่ยงมะเร็งลำไส้ใหญ่ประมวลผลในเครื่องของคุณ คำตอบไม่ถูกส่งออกไปที่ใด": (
        "The colorectal cancer risk questionnaire runs on your own device. Your answers are not sent anywhere.",
        "ແບບປະເມີນຄວາມສ່ຽງມະເຮັງລຳໄສ້ໃຫຍ່ ເຮັດວຽກໃນເຄື່ອງຂອງທ່ານ ຄຳຕອບບໍ່ຖືກສົ່ງອອກໄປໃສ"),
    "<h2>เราใช้ข้อมูลเพื่ออะไร</h2>": ("<h2>What we use it for</h2>", "<h2>ພວກເຮົາໃຊ້ຂໍ້ມູນເພື່ອຫຍັງ</h2>"),
    "เพื่อติดต่อกลับ ยืนยัน หรือเปลี่ยนแปลงนัดหมายตามที่คุณขอ": (
        "To contact you, and to confirm or change the appointment you asked for.", "ເພື່ອຕິດຕໍ່ກັບ ຢືນຢັນ ຫຼື ປ່ຽນແປງນັດໝາຍຕາມທີ່ທ່ານຂໍ"),
    "<h2>ระยะเวลาเก็บข้อมูล</h2>": ("<h2>How long we keep it</h2>", "<h2>ໄລຍະເວລາເກັບຂໍ້ມູນ</h2>"),
    "[รอคลินิกกำหนด (REQUIREMENTS Q-06)]": ("[to be set by the clinic (REQUIREMENTS Q-06)]", "[ລໍຖ້າຄລີນິກກຳນົດ (REQUIREMENTS Q-06)]"),
    "<h2>ผู้ที่เข้าถึงข้อมูล</h2>": ("<h2>Who can see it</h2>", "<h2>ຜູ້ທີ່ເຂົ້າເຖິງຂໍ້ມູນ</h2>"),
    "<h2>สิทธิของคุณ</h2>": ("<h2>Your rights</h2>", "<h2>ສິດຂອງທ່ານ</h2>"),
    f"คุณขอดู ขอแก้ไข ขอลบ หรือถอนความยินยอมได้ โดยติดต่อคลินิกที่ {TEL_TH}": (
        f"You can ask to see, correct or delete your data, or withdraw your consent, by contacting the clinic on {TEL}.",
        f"ທ່ານຂໍເບິ່ງ ຂໍແກ້ໄຂ ຂໍລຶບ ຫຼື ຖອນຄວາມຍິນຍອມໄດ້ ໂດຍຕິດຕໍ່ຄລີນິກທີ່ {TEL}"),
    "<h2>ผู้ควบคุมข้อมูลและช่องทางติดต่อ</h2>": ("<h2>Data controller and contact</h2>", "<h2>ຜູ້ຄວບຄຸມຂໍ້ມູນ ແລະ ຊ່ອງທາງຕິດຕໍ່</h2>"),
    "[ชื่อผู้ควบคุมข้อมูลส่วนบุคคล และเจ้าหน้าที่คุ้มครองข้อมูล (DPO) ของเครือ]": (
        "[name of the data controller and the network's data protection officer (DPO)]",
        "[ຊື່ຜູ້ຄວບຄຸມຂໍ້ມູນສ່ວນບຸກຄົນ ແລະ ເຈົ້າໜ້າທີ່ຄຸ້ມຄອງຂໍ້ມູນ (DPO) ຂອງເຄືອ]"),
    "ฉบับร่าง v0 (รหัส privacy-draft-v0 ที่ฟอร์มส่งไปพร้อมความยินยอม) · ": (
        "Draft v0 (code privacy-draft-v0, sent by the forms with your consent) · ",
        "ສະບັບຮ່າງ v0 (ລະຫັດ privacy-draft-v0 ທີ່ແບບຟອມສົ່ງໄປພ້ອມຄວາມຍິນຍອມ) · "),
    "[วันที่มีผล]": ("[date it takes effect]", "[ວັນທີມີຜົນ]"),
}

LANG_OPTIONS = {  # the visitor's reply language: page language first and selected
    "en": ('<option value="en" selected>English</option>', '<option value="th" lang="th">ไทย (Thai)</option>',
           '<option value="lo" lang="lo">ລາວ (Lao)</option>', '<option value="zh" lang="zh">中文 (Chinese)</option>',
           '<option value="vi" lang="vi">Tiếng Việt (Vietnamese)</option>'),
    "lo": ('<option value="lo" selected>ລາວ</option>', '<option value="th" lang="th">ไทย</option>',
           '<option value="en" lang="en">English</option>', '<option value="zh" lang="zh">中文</option>',
           '<option value="vi" lang="vi">Tiếng Việt</option>'),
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
        current = ' aria-current="true"' if code == lang else ""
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
        return f'{attr}="{"../" if url == "./" else "../" + url}"'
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
    body_tag = re.search(r"<body[^>]*>", src).group(0)
    between = src[src.index("</header>", src.index('<header class="site-header">')) + len("</header>"): src.index("<main")]
    main = src[src.index("<main"): src.index("</main>") + len("</main>")]
    scripts = "\n".join(re.findall(r"  <script src=[^>]*></script>", src)).replace('src="../assets/', 'src="../../assets/')
    if lang in LANG_OPTIONS:
        main = re.sub(r'(<select class="select" id="bk-lang"[^>]*>).*?(\s*</select>)',
                      lambda m: m.group(1) + "".join("\n                " + o for o in LANG_OPTIONS[lang]) + m.group(2), main, flags=re.S)
    html = (translate(head, lang) + body_tag + "\n  " + parts["skip"] + "\n  " + parts["header"]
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
