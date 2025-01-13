# Programátorská dokumentace

*Tady vysvětlete hlavní koncepty a strukturu vašeho programu. Pokud je váš program rozdělen do několika souborů, napište, k čemu každý soubor slouží a jakou funkcionalitu (třídy nebo funkce) v něm najdu. Pokud v programu používáte třídy, stručně popište význam těch nejdůležitějších (co mají za úkol).*
**id karet:**

    indexation of cards - every card has a suit and a value:
    suits = [None, None, None, None, None, None, None, None, srdce, zalud, list, kule]
    values = [VII, eso, spodek, kral, VIII, IX, X, svrsek]
    
    suit_id = 1 << (suits.index(suit))
    value_id = 1 << (values.index(value))
    
    card_id = suit_id | value_id
    no_card_id = (1 << 12) | (1 << 8)  == 4352

**zdroj obrázků:**
    
    https://www.oranzovestranky.cz/mariasky.php