-- Existing requests remain accessible to staff only. No guest credentials are backfilled.
ALTER TABLE bookings ADD COLUMN tracking_digest BLOB
    CHECK (tracking_digest IS NULL OR length(tracking_digest) = 32);
ALTER TABLE leads ADD COLUMN preferred_language TEXT
    CHECK (preferred_language IN ('th', 'en', 'lo', 'zh', 'vi'));
ALTER TABLE leads ADD COLUMN assistance TEXT
    CHECK (assistance IN ('travel', 'referral', 'telemedicine', 'vaccine', 'insurance-claim', 'service-info'));
