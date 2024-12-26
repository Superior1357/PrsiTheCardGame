# Programátorská dokumentace

*Tady vysvětlete hlavní koncepty a strukturu vašeho programu. Pokud je váš program rozdělen do několika souborů, napište, k čemu každý soubor slouží a jakou funkcionalitu (třídy nebo funkce) v něm najdu. Pokud v programu používáte třídy, stručně popište význam těch nejdůležitějších (co mají za úkol).*
**id karet:**

    indexation of cards (index in these lists == partial id):
    suits = [srdce, zalud, list, kule]
    values = [VII, eso, spodek, kral, VIII, IX, X, svrsek]
    
    id_of_a_card = value_id * 4 + suit_id
    suit_id = id_of_a_card % 4
    value_id = id_of_a_card // 4

    id 64 = no card