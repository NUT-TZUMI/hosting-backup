/* i18n.js — interface text for the form scripts in th / en / lo (T-207).
   The language comes from <html lang>. Load it before validate.js, api.js, forms.js and the page script.
   English and Lao were written by Claude: ask a native reader to check before launch.
   Owner: Claude (frontend). T-209: no free-text keys (note / message) any more. */
(function (root) {
  "use strict";
  var TEXT = {
    th: {
      line_booking_title: "ขอนัดพบแพทย์ (ส่งจากเว็บไซต์)",
      line_contact_title: "ขอให้คลินิกติดต่อกลับ (ส่งจากเว็บไซต์)",
      line_service: "บริการ", line_mode: "วิธีพบแพทย์", line_time: "วันเวลาที่สะดวก", line_name: "ชื่อ",
      line_phone: "โทร", line_id: "LINE ID", line_topic: "เรื่อง",
      line_date: "วันที่สะดวก", line_window: "ช่วงเวลา", line_lang: "ภาษาที่สะดวก",
      name_required: "กรุณากรอกชื่อ",
      name_too_long: "ชื่อยาวเกิน 100 ตัวอักษร",
      phone_invalid: "เบอร์โทรต้องเป็นตัวเลข 9–15 หลัก เช่น 0812345678",
      contact_required: "กรุณากรอกเบอร์โทรหรือ LINE ID อย่างน้อยหนึ่งช่อง",
      line_too_long: "LINE ID ยาวเกิน 50 ตัวอักษร",
      topic_required: "กรุณาเลือกเรื่องที่ต้องการติดต่อ",
      date_required: "กรุณาเลือกวันที่",
      date_past: "วันที่ผ่านไปแล้ว กรุณาเลือกวันนี้หรือวันถัดไป",
      window_required: "กรุณาเลือกช่วงเวลา",
      window_past: "ช่วงเวลานี้ของวันนี้ผ่านไปแล้ว กรุณาเลือกช่วงอื่นหรือวันอื่น",
      consent_required: "กรุณาติ๊กยินยอมก่อนส่ง",
      service_required: "กรุณาเลือกบริการ",
      visit_mode_required: "กรุณาเลือกวิธีพบแพทย์",
      slot_required: "กรุณาเลือกเวลา",
      language_invalid: "กรุณาเลือกภาษาที่ต้องการ",
      invalid: "ข้อมูลไม่ถูกต้อง กรุณาตรวจอีกครั้ง",
      sending: "กำลังส่ง…",
      retry_in: "ลองใหม่ได้ใน {n} วินาที",
      full: "เต็ม",
      slot_taken: "เวลานี้มีผู้จองแล้ว กรุณาเลือกเวลาใหม่",
      at_time: "{date} เวลา {time} น.",
      mode_clinic_telemedicine: "พบแพทย์เฉพาะทางผ่านวิดีโอ ที่คลินิกมุกดาหาร",
      mode_clinic_telemedicine_desc: "มาที่คลินิก แล้วคุยกับแพทย์ของโรงพยาบาลกรุงเทพขอนแก่นทาง Microsoft Teams",
      mode_hospital_in_person: "ไปพบแพทย์ที่โรงพยาบาลกรุงเทพขอนแก่น",
      mode_hospital_in_person_desc: "เดินทางไปจังหวัดขอนแก่นด้วยตนเอง"
    },
    en: {
      line_booking_title: "Appointment request (from the website)",
      line_contact_title: "Please contact me (from the website)",
      line_service: "Service", line_mode: "How to see the doctor", line_time: "Preferred time", line_name: "Name",
      line_phone: "Phone", line_id: "LINE ID", line_topic: "Topic",
      line_date: "Preferred day", line_window: "Time of day", line_lang: "Language",
      name_required: "Please enter your name.",
      name_too_long: "The name is longer than 100 characters.",
      phone_invalid: "The phone number must have 9 to 15 digits, for example +856 20 1234 5678.",
      contact_required: "Please enter a phone number or a LINE ID.",
      line_too_long: "The LINE ID is longer than 50 characters.",
      topic_required: "Please choose what you are contacting us about.",
      date_required: "Please choose a day.",
      date_past: "That day has passed. Please choose today or a later day.",
      window_required: "Please choose a time of day.",
      window_past: "That time of day has already passed today. Please choose another time or day.",
      consent_required: "Please check the consent box before sending.",
      service_required: "Please choose a service.",
      visit_mode_required: "Please choose how you will see the doctor.",
      slot_required: "Please choose a time.",
      language_invalid: "Please choose a language.",
      invalid: "Some details are not valid. Please check and try again.",
      sending: "Sending…",
      retry_in: "Try again in {n} seconds",
      full: "full",
      slot_taken: "This time was just taken. Please choose another time.",
      at_time: "{date} at {time}",
      mode_clinic_telemedicine: "See a specialist by video at the Mukdahan clinic",
      mode_clinic_telemedicine_desc: "Come to the clinic and talk with a Bangkok Hospital Khon Kaen doctor on Microsoft Teams.",
      mode_hospital_in_person: "See the doctor at Bangkok Hospital Khon Kaen",
      mode_hospital_in_person_desc: "You arrange your own travel to Khon Kaen."
    },
    lo: {
      line_booking_title: "ຂໍນັດພົບທ່ານໝໍ (ສົ່ງຈາກເວັບໄຊ)",
      line_contact_title: "ຂໍໃຫ້ຄລີນິກຕິດຕໍ່ກັບ (ສົ່ງຈາກເວັບໄຊ)",
      line_service: "ບໍລິການ", line_mode: "ວິທີພົບທ່ານໝໍ", line_time: "ມື້ ແລະ ເວລາທີ່ສະດວກ", line_name: "ຊື່",
      line_phone: "ໂທ", line_id: "LINE ID", line_topic: "ເລື່ອງ",
      line_date: "ມື້ທີ່ສະດວກ", line_window: "ຊ່ວງເວລາ", line_lang: "ພາສາທີ່ສະດວກ",
      name_required: "ກະລຸນາໃສ່ຊື່",
      name_too_long: "ຊື່ຍາວເກີນ 100 ຕົວອັກສອນ",
      phone_invalid: "ເບີໂທຕ້ອງເປັນຕົວເລກ 9–15 ໂຕ ເຊັ່ນ +856 20 1234 5678",
      contact_required: "ກະລຸນາໃສ່ເບີໂທ ຫຼື LINE ID ຢ່າງໜ້ອຍໜຶ່ງຊ່ອງ",
      line_too_long: "LINE ID ຍາວເກີນ 50 ຕົວອັກສອນ",
      topic_required: "ກະລຸນາເລືອກເລື່ອງທີ່ຕ້ອງການຕິດຕໍ່",
      date_required: "ກະລຸນາເລືອກມື້",
      date_past: "ມື້ນີ້ຜ່ານໄປແລ້ວ ກະລຸນາເລືອກມື້ນີ້ ຫຼື ມື້ຕໍ່ໄປ",
      window_required: "ກະລຸນາເລືອກຊ່ວງເວລາ",
      window_past: "ຊ່ວງເວລານີ້ຂອງມື້ນີ້ຜ່ານໄປແລ້ວ ກະລຸນາເລືອກຊ່ວງອື່ນ ຫຼື ມື້ອື່ນ",
      consent_required: "ກະລຸນາໝາຍຍິນຍອມກ່ອນສົ່ງ",
      service_required: "ກະລຸນາເລືອກບໍລິການ",
      visit_mode_required: "ກະລຸນາເລືອກວິທີພົບທ່ານໝໍ",
      slot_required: "ກະລຸນາເລືອກເວລາ",
      language_invalid: "ກະລຸນາເລືອກພາສາ",
      invalid: "ຂໍ້ມູນບໍ່ຖືກຕ້ອງ ກະລຸນາກວດອີກຄັ້ງ",
      sending: "ກຳລັງສົ່ງ…",
      retry_in: "ລອງໃໝ່ໄດ້ໃນ {n} ວິນາທີ",
      full: "ເຕັມ",
      slot_taken: "ເວລານີ້ມີຄົນຈອງແລ້ວ ກະລຸນາເລືອກເວລາໃໝ່",
      at_time: "{date} ເວລາ {time} ໂມງ",
      mode_clinic_telemedicine: "ພົບທ່ານໝໍຊ່ຽວຊານຜ່ານວິດີໂອ ທີ່ຄລີນິກມຸກດາຫານ",
      mode_clinic_telemedicine_desc: "ມາທີ່ຄລີນິກ ແລ້ວລົມກັບທ່ານໝໍຂອງໂຮງໝໍກຸງເທບຂອນແກ່ນທາງ Microsoft Teams",
      mode_hospital_in_person: "ໄປພົບທ່ານໝໍທີ່ໂຮງໝໍກຸງເທບຂອນແກ່ນ",
      mode_hospital_in_person_desc: "ເດີນທາງໄປແຂວງຂອນແກ່ນດ້ວຍຕົນເອງ"
    }
  };
  var DATE_LOCALE = { th: "th-TH", en: "en-GB", lo: "lo-LA" };

  function pick(lang) {
    var code = String(lang || "th").toLowerCase().split("-")[0];
    return TEXT[code] ? code : "th";
  }

  function make(lang) {
    var code = pick(lang);
    return {
      lang: code,
      has: function (key) { return Object.prototype.hasOwnProperty.call(TEXT[code], key); },
      t: function (key, vars) {
        var s = TEXT[code][key] || TEXT.th[key] || key;
        Object.keys(vars || {}).forEach(function (k) { s = s.split("{" + k + "}").join(vars[k]); });
        return s;
      },
      date: function (isoDay) {
        var p = String(isoDay).split("-");
        var d = new Date(+p[0], +p[1] - 1, +p[2]);
        try { return d.toLocaleDateString(DATE_LOCALE[code], { weekday: "long", day: "numeric", month: "long", year: "numeric" }); }
        catch (e) { return isoDay; }
      }
    };
  }

  var doc = root.document;
  var api = make(doc && doc.documentElement ? doc.documentElement.lang : "th");
  api.make = make;
  api.TEXT = TEXT;
  if (typeof module === "object" && module.exports) module.exports = api;
  else root.BKNText = api;
})(typeof self !== "undefined" ? self : this);
