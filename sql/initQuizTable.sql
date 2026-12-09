-- :name create_quiz_table
CREATE TABLE IF NOT EXISTS cards (
    card_key_id VARCHAR(50) PRIMARY KEY,
    title JSONB,
    text JSONB,
    langs TEXT[],
    picture_url TEXT,
    set_info VARCHAR(50),
    groups TEXT[],
    types TEXT[],
    list JSONB
);