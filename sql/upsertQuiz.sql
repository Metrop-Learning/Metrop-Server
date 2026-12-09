-- :name upsert_card
INSERT INTO cards (card_key_id, title, text, langs, picture_url, set_info, groups, types, list)
VALUES (
    :card_key_id,
    CAST(:title AS jsonb),
    CAST(:text AS jsonb),
    CAST(:langs AS TEXT[]),
    :picture_url,
    :set_info,
    CAST(:groups AS TEXT[]),
    CAST(:types AS TEXT[]),
    CAST(:list AS jsonb)
)
ON CONFLICT (card_key_id) DO UPDATE SET
    title = EXCLUDED.title,
    text = EXCLUDED.text,
    langs = EXCLUDED.langs,
    picture_url = EXCLUDED.picture_url,
    set_info = EXCLUDED.set_info,
    groups = EXCLUDED.groups,
    types = EXCLUDED.types,
    list = EXCLUDED.list;