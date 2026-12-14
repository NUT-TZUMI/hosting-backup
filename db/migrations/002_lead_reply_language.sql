-- T-219 round 7: the contact form asks which language the clinic should reply in (TH / EN / LO, like booking's
-- preferred_language). Optional; NULL when the visitor did not choose or an older page sent the lead.
ALTER TABLE leads ADD COLUMN reply_language TEXT CHECK (reply_language IS NULL OR reply_language IN ('th', 'en', 'lo'));
