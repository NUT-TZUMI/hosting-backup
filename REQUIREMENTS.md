# REQUIREMENTS.md

> สรุปภาษาไทย: รวมความต้องการของเว็บคลินิก แยกเป็น "ยืนยันแล้ว" (มาจากโค้ดเดิมหรือคำสั่งเจ้าของ)
> กับ "คำถามที่ยังเปิดอยู่" ห้ามเดาข้อมูลคลินิก ถ้าไม่แน่ใจให้เพิ่มเป็นคำถามในส่วน Open questions

Status labels: **confirmed** (from the existing code or the owner's own instructions) · **proposed** (needs owner OK) · **open** (unknown).

## 1. Product
- **confirmed** Website of คลินิกเวชกรรมกรุงเทพขอนแก่น สาขามุกดาหาร (BKN Clinic Mukdahan). The clinic name is always written exactly like this in Thai.
- **confirmed** The existing site in this repo is a public backup site with a colorectal-cancer risk quiz (`colorectal-risk-quiz/`). It must keep working through every change.
- **confirmed** Developed by two AIs only: Claude (frontend/UX) and ChatGPT Codex (backend/ops). Rules in `AGENTS.md`.

## 2. Functional requirements

| ID | Requirement | Owner | Status |
|---|---|---|---|
| F-01 | Colorectal risk quiz keeps computing results on the device only; no answers leave the browser | Claude | confirmed (current behaviour) |
| F-02 | Landing page with clinic services, contact and directions | Claude | done (T-202, T-212) |
| F-03 | Online booking: choose service → date/time slot → contact details + PDPA consent → reference code | Claude (UI) + Codex (API) | superseded 14 Dec 2026: static only; the booking form opens LINE OA @bknmuk or WhatsApp with the request filled in (no reference code) |
| F-04 | Lead / contact form feeding a CRM | Claude (UI) + Codex (API, CRM) | superseded 14 Dec 2026: the contact form opens LINE OA @bknmuk or WhatsApp; no CRM is fed by the site |
| F-05 | Staff notification of new bookings/leads (automation) | Codex | superseded 14 Dec 2026: requests arrive in the clinic's LINE OA / WhatsApp chats |
| F-06 | Languages: Thai first; English and Lao versions | Claude | done (T-205, T-207; native readers still to check) |
| F-07 | LINE contact link on result/contact screens | Claude | confirmed (already in quiz) |

## 3. Non-functional requirements
- **NF-01 Privacy (PDPA):** collect the minimum personal data; explicit consent checkbox (not pre-ticked) before sending; privacy notice page; retention period defined by owner (Q-06).
- **NF-02 Security:** no secrets or real patient data in the repo (public repo); HTTPS only; input validation and rate limiting on every write endpoint; spam protection on forms.
- **NF-03 Medical advertising:** content follows Thai medical-advertising rules (no guarantees, no misleading claims, no before/after). Health content must be reviewed by the clinic doctor before publishing.
- **NF-04 Performance:** pages usable on 3G/4G mobile; Largest Contentful Paint < 2.5 s on mid-range phone; images optimised (no 200 KB inline images on new pages).
- **NF-05 Accessibility:** WCAG 2.1 AA colour contrast, large readable text for older visitors, keyboard and screen-reader friendly.
- **NF-06 Responsive:** works at 360–1440 px; mobile first.
- **NF-07 Resilience:** superseded 14 Dec 2026: there is no API on the site; phone, LINE and WhatsApp are always shown.

## 4. Open questions (owner to answer — do not guess)
- **Q-01** Is this repo (`hosting-backup`) the long-term home of the main clinic website, or only a backup? It is public; a private repo may be better once backend code and configuration grow.
- **Q-02** Official domain name for the site.
- **Q-03** Where does the backend run (host, region, budget)? GitHub Pages is static only.
- **Q-04** Booking rules: which services can be booked online, opening hours, slot length, how many per slot, cancellation policy.
- **Q-05** Where staff receive new bookings/leads (LINE OA, email, a dashboard).
- **Q-06** Data retention period for bookings and leads, and who may access them.
- **Q-07** Which CRM (existing tool or a simple database first).
- **Q-08** Official contact details, address, map link and opening hours to publish.
- **Q-09** Brand assets allowed on the site (logos, colours, fonts) and network brand rules.
