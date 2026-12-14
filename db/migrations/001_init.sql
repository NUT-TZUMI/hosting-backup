-- 001_init.sql — first schema for the clinic booking + leads API (T-105).
-- SQLite. Times are stored as ISO 8601 text with the clinic offset (+07:00).
-- PDPA: only the fields the contract needs. No IP address, no symptoms, no ID numbers.
-- The database file itself must never be committed (see .gitignore: *.sqlite, data/private/).

CREATE TABLE services (
  id               TEXT PRIMARY KEY,               -- stable slug, e.g. general-checkup
  duration_minutes INTEGER NOT NULL CHECK (duration_minutes >= 5),
  bookable_online  INTEGER NOT NULL DEFAULT 0 CHECK (bookable_online IN (0, 1)),
  visit_modes      TEXT    NOT NULL DEFAULT '',     -- comma list: hospital_in_person,clinic_telemedicine ('' = none)
  sort_order       INTEGER NOT NULL DEFAULT 0,
  active           INTEGER NOT NULL DEFAULT 1 CHECK (active IN (0, 1))
);

-- Localised names. 'th' is required for every service; other locales fall back to 'th'.
CREATE TABLE service_texts (
  service_id  TEXT NOT NULL REFERENCES services(id) ON DELETE CASCADE,
  locale      TEXT NOT NULL CHECK (locale IN ('th', 'en', 'lo', 'zh', 'vi')),
  name        TEXT NOT NULL,
  description TEXT NOT NULL DEFAULT '',
  PRIMARY KEY (service_id, locale)
);

-- Bookable times, opened by staff (booking rules are owner question Q-04).
CREATE TABLE slots (
  id         INTEGER PRIMARY KEY,
  service_id TEXT    NOT NULL REFERENCES services(id) ON DELETE CASCADE,
  start_at   TEXT    NOT NULL,                     -- 2030-01-07T09:00:00+07:00
  end_at     TEXT    NOT NULL,
  capacity   INTEGER NOT NULL DEFAULT 1 CHECK (capacity >= 1),
  UNIQUE (service_id, start_at)
);
CREATE INDEX slots_by_day ON slots (service_id, start_at);

CREATE TABLE bookings (
  id                 INTEGER PRIMARY KEY,
  reference          TEXT NOT NULL UNIQUE,         -- BKN-7Q4K2, shown to the visitor
  status             TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'confirmed', 'cancelled')),
  slot_id            INTEGER NOT NULL REFERENCES slots(id),
  service_id         TEXT NOT NULL REFERENCES services(id),
  slot_start         TEXT NOT NULL,
  visit_mode         TEXT CHECK (visit_mode IS NULL OR visit_mode IN ('hospital_in_person', 'clinic_telemedicine')),
  name               TEXT NOT NULL,
  phone              TEXT NOT NULL,
  preferred_language TEXT NOT NULL DEFAULT 'th',
  note               TEXT,
  consent_version    TEXT NOT NULL,
  created_at         TEXT NOT NULL,
  updated_at         TEXT NOT NULL
);
CREATE INDEX bookings_by_slot ON bookings (slot_id, status);
CREATE INDEX bookings_by_created ON bookings (created_at);

CREATE TABLE leads (
  id              TEXT PRIMARY KEY,                -- L-XXXXXXXXXX
  name            TEXT NOT NULL,
  phone           TEXT,
  line_id         TEXT,
  topic           TEXT NOT NULL CHECK (topic IN ('booking', 'checkup-package', 'other')),
  message         TEXT,
  source_page     TEXT,
  consent_version TEXT NOT NULL,
  status          TEXT NOT NULL DEFAULT 'new' CHECK (status IN ('new', 'contacted', 'closed')),
  created_at      TEXT NOT NULL,
  CHECK (phone IS NOT NULL OR line_id IS NOT NULL)
);
CREATE INDEX leads_by_created ON leads (created_at);
