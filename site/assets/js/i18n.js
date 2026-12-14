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
      date_past: "วันที่เลือกผ่านไปแล้ว กรุณาเลือกวันนี้หรือวันถัดไป",
      date_too_far: "กรุณาเลือกวันภายใน 90 วันนับจากวันนี้",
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
      retry_in_one: "ลองใหม่ได้ใน 1 วินาที",
      full: "(เต็ม)",
      slot_taken: "เวลานี้มีผู้จองแล้ว กรุณาเลือกเวลาใหม่",
      at_time: "{date} เวลา {time} น.",
      /* T-214 routes. Telemedicine at the clinic: clinic Facebook banner 19 May 2026 ("บริการ Telemedicine").
         No source names Microsoft Teams or the doctors on the video call, so neither is said. No prices, no promises. */
      mode_clinic_telemedicine: "พบแพทย์ผ่านวิดีโอที่คลินิกมุกดาหาร (Telemedicine)",
      mode_clinic_telemedicine_where: "คลินิกเวชกรรมกรุงเทพขอนแก่น สาขามุกดาหาร ถนนพิทักษ์พนมเขต",
      mode_clinic_telemedicine_travel: "ไม่ต้อง มาที่คลินิกในเมืองมุกดาหาร",
      mode_clinic_telemedicine_what: "คุณพบแพทย์ผ่านวิดีโอที่คลินิก",
      mode_hospital_in_person: "ไปพบแพทย์ที่โรงพยาบาลกรุงเทพขอนแก่น",
      mode_hospital_in_person_where: "โรงพยาบาลกรุงเทพขอนแก่น ถนนมะลิวัลย์ จังหวัดขอนแก่น",
      mode_hospital_in_person_travel: "ใช่ คุณจัดการเดินทางเอง",
      mode_hospital_in_person_what: "คลินิกประสานการส่งต่อ แล้วคุณไปพบแพทย์ที่โรงพยาบาล",
      route_where: "ที่ไหน", route_travel: "ต้องเดินทางไปขอนแก่น", route_what: "สิ่งที่เกิดขึ้น",
      route_not_online: "ทางนี้ยังนัดผ่านเว็บไซต์ไม่ได้ ติดต่อทาง",
      contact_back: "ฝากให้เจ้าหน้าที่ติดต่อกลับ",
      /* T-219: joins "LINE @bknmuk", "WhatsApp" and the call-back link into one sentence */
      word_or: " หรือ ", word_or_last: " หรือ ", sentence_end: "",
      service_picked: "เลือกบริการ: {service}",
      service_not_online: "“{service}” ยังนัดผ่านเว็บไซต์ไม่ได้ ติดต่อทาง"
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
      date_past: "The chosen day has passed. Please choose today or a later day.",
      date_too_far: "Please choose a day within 90 days from today.",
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
      retry_in_one: "Try again in 1 second",
      full: "(full)",
      slot_taken: "This time was just taken. Please choose another time.",
      at_time: "{date} at {time}",
      mode_clinic_telemedicine: "See a doctor by video at the clinic in Mukdahan (Telemedicine)",
      mode_clinic_telemedicine_where: "Bangkok Khon Kaen Clinic, Mukdahan Branch, Phithak Phanom Khet Road",
      mode_clinic_telemedicine_travel: "No. You come to the clinic in Mukdahan town.",
      mode_clinic_telemedicine_what: "You see a doctor by video at the clinic.",
      mode_hospital_in_person: "See a doctor at Bangkok Hospital Khon Kaen",
      mode_hospital_in_person_where: "Bangkok Hospital Khon Kaen, Maliwan Road, Khon Kaen",
      mode_hospital_in_person_travel: "Yes. You arrange your own travel.",
      mode_hospital_in_person_what: "The clinic coordinates your referral, then you see the doctor at the hospital.",
      route_where: "Where", route_travel: "Travel to Khon Kaen", route_what: "What happens",
      route_not_online: "This option can't be booked online yet. Message us on",
      contact_back: "ask our staff to contact you",
      word_or: " or ", word_or_last: ", or ", sentence_end: ".",
      service_picked: "Service selected: {service}",
      service_not_online: "\"{service}\" can't be booked online yet. Message us on"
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
      date_past: "ມື້ທີ່ເລືອກຜ່ານໄປແລ້ວ ກະລຸນາເລືອກມື້ນີ້ ຫຼື ມື້ຕໍ່ໄປ",
      date_too_far: "ກະລຸນາເລືອກມື້ພາຍໃນ 90 ມື້ນັບຈາກມື້ນີ້",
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
      retry_in_one: "ລອງໃໝ່ໄດ້ໃນ 1 ວິນາທີ",
      full: "(ເຕັມ)",
      slot_taken: "ເວລານີ້ມີຄົນຈອງແລ້ວ ກະລຸນາເລືອກເວລາໃໝ່",
      at_time: "{date} ເວລາ {time} ໂມງ",
      mode_clinic_telemedicine: "ພົບທ່ານໝໍຜ່ານວິດີໂອທີ່ຄລີນິກມຸກດາຫານ (Telemedicine)",
      mode_clinic_telemedicine_where: "คลินิกเวชกรรมกรุงเทพขอนแก่น สาขามุกดาหาร ຖະໜົນພິທັກພະນົມເຂດ ຕົວເມືອງມຸກດາຫານ",
      mode_clinic_telemedicine_travel: "ບໍ່ຕ້ອງ ມາທີ່ຄລີນິກໃນຕົວເມືອງມຸກດາຫານ",
      mode_clinic_telemedicine_what: "ທ່ານພົບທ່ານໝໍຜ່ານວິດີໂອທີ່ຄລີນິກ",
      mode_hospital_in_person: "ໄປພົບທ່ານໝໍທີ່ໂຮງໝໍກຸງເທບຂອນແກ່ນ",
      mode_hospital_in_person_where: "ໂຮງໝໍກຸງເທບຂອນແກ່ນ ຖະໜົນມະລິວັນ ແຂວງຂອນແກ່ນ",
      mode_hospital_in_person_travel: "ແມ່ນ ທ່ານຈັດການເດີນທາງເອງ",
      mode_hospital_in_person_what: "ຄລີນິກປະສານການສົ່ງຕໍ່ ແລ້ວທ່ານໄປພົບທ່ານໝໍທີ່ໂຮງໝໍ",
      route_where: "ທີ່ໃສ", route_travel: "ຕ້ອງເດີນທາງໄປຂອນແກ່ນ", route_what: "ສິ່ງທີ່ເກີດຂຶ້ນ",
      route_not_online: "ທາງນີ້ຍັງນັດຜ່ານເວັບໄຊບໍ່ໄດ້ ຕິດຕໍ່ທາງ",
      contact_back: "ຝາກໃຫ້ພະນັກງານຕິດຕໍ່ກັບ",
      word_or: " ຫຼື ", word_or_last: " ຫຼື ", sentence_end: "",
      service_picked: "ເລືອກບໍລິການ: {service}",
      service_not_online: "“{service}” ຍັງນັດຜ່ານເວັບໄຊບໍ່ໄດ້ ຕິດຕໍ່ທາງ"
    }
  };
  var DATE_LOCALE = { th: "th-TH", en: "en-US", lo: "lo-LA" };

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
