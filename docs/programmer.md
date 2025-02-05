# Programátorská dokumentace

*Tady vysvětlete hlavní koncepty a strukturu vašeho programu. Pokud je váš program rozdělen do několika souborů, napište, k čemu každý soubor slouží a jakou funkcionalitu (třídy nebo funkce) v něm najdu. Pokud v programu používáte třídy, stručně popište význam těch nejdůležitějších (co mají za úkol).*
**Identifikace karet - základ:**

    Každá karta je jednoznačně identifikována svým "suit" a "value". V definičních seznamech odpovídá index daného
    suit/value svému "linear_id". To je ovšem využíváno pouze jako mezikrok.

    Definiční seznamy pro indexaci karet:
    suits = [None, None, None, None, None, None, None, None, srdce, zalud, list, kule]
    values = [VII, eso, spodek, kral, VIII, IX, X, svrsek]
    
    Tedy například žaludová VIII má linear_suit_id == 9 a linear_value_id == 4.    

    Využíváno je "reduced_linear_id" (zkracováno na "reduced"), pro které platí:
        reduced_value_id == linear_value_id
        reduced_suit_id == linear_suit_id - 8 
    
    Poté dostaneme: linear_card_id == reduced_value_id + 8 * reduced_suit_id (každá karta je jednoznačně identifikována)
    (pozor, jedná se opravdu o linear_card_id, tato identifikace karet je ale také využívána pouze výjimečně)

    (dodefinováno: linear_no_card_id := 32)

**Identifikace karet - hlavní:**
    
    Momentálně nejvíce využívaný způsob identifikace karet je následující:
    (tato sekce navazuje na předchozí "Identifikace karet - základ")

    není-li řečeno jinak:
        suit_id = 1 << (suits.index(suit)) == 1 << linear_suit_id
        value_id = 1 << (values.index(value)) == 1 << linear_value_id

    Jelikož bitový posun doleva odpovídá umocňování čísla 2, tak například pro žaludovou VIII dostaneme:
        suit_id == 1 << 9 == 2 ** 9 == 0x200
        value_id == 1 << 4 == 2 ** 4 == 0x010

    "Card_id" je poté definováno následovně:
        card_id := suit_id | value_id

    Tedy například pro žaludovou VIII dostaneme:
        card_id == 0x200 | 0x010 == 0x210

    Opět, takováto identifikace karet je jednoznačná.    
    Dále je dodefinováno card_id "žádné karty":

    no_card_id := (1 << 12) | (1 << 8)  == 4352

    (zápis 4352 v deítkové soustavě se v kódu vyskytuje zcela běžně)

**zdroj obrázků:**
    
    https://www.oranzovestranky.cz/mariasky.php

**význam stavů v TkinterGUI1:**

    0x01 == 0000 0001 == uživatel právě vytáhl kartu ze self.draw_decks (self.draw_button změnil svůj image na danou
    kartu), čeká se, až uživatel vloží svou kartu do nějakého slotu

    0x02 == 0000 0010 == čeká se, až uživatel "vylíže" počet karet daný self.cards_to_draw, nastává na začátku hry a 
    při situaci, kdy uživatel neopětuje zahrání karty hodnoty "sedma"

    0x04 == 0000 0100 == hraje se pouze esy

    0x08 == 0000 1000 == hraje se pouze sedmami

    0x10 == 0001 0000 == úplná blokace možnosti lízat a hrát karty pro uživatele (nastává kdykoliv uživatel nesmí hrát)

    0x20 == 0010 0000 == začátek hry

    0x40 == přehazování karet v decku

    0x80 == nepoužitý stav 

    0xFF == konec hry

    upozornění: použití nepoužitých stavů v současné implementaci také zamezuje zahrát uživateli kartu (a jiné)

