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

**význam stavů v TkinterGUI1:**

    0x01 == 0000 0001 == uživatel právě vytáhl kartu ze self.draw_decks (self.draw_button změnil svůj image na danou
    kartu), čeká se, až uživatel opětovně stiskne self.draw_button, čímž se hráči karta zařadí do správného slotu už. karet

    0x02 == 0000 0010 == čeká se, až uživatel "vylíže" počet karet daný self.cards_to_draw, nastává na začátku hry a 
    při situaci, kdy uživatel neopětuje zahrání karty hodnoty "sedma"

    0x04 == 0000 0100 == hraje se pouze esy

    0x08 == 0000 1000 == hraje se pouze sedmami

    0x10 == 0001 0000 == úplná blokace možnosti lízat a hrát karty pro uživatele (nastává kdykoliv uživatel nesmí hrát)

    0x20 == 0010 0000 == začátek hry

    0x40 == přehazování karet v decku

    0x80 == nepoužitý stav 

    upozornění: použití nepoužitých stavů v současné implementaci také zamezuje zahrát uživateli kartu

    