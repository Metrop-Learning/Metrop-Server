-- :name getCardsByIndex :many
SELECT card_key_id,langs, picture_url,set_info,groups,types,
    title ->> :lang AS titleOneLang, 
    text ->> :lang AS textOneLang,
    CASE 
        WHEN jsonb_typeof(list) = 'array' THEN 
            jsonb_array_length(list)
        ELSE
            0
        END AS nb_element
FROM cards
WHERE langs IS NOT NULL
    AND CAST(:lang AS text) = ANY(langs)
    AND (
        :typeOnly IS NULL
        OR cardinality(CAST(:typeOnly AS text[])) = 0
        OR (types IS NOT NULL AND types && CAST(:typeOnly AS text[]))
    )
ORDER BY set_info ASC
LIMIT :size OFFSET :begin;