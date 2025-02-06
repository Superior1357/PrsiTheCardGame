# Programátorská dokumentace

*Tady vysvětlete hlavní koncepty a strukturu vašeho programu. Pokud je váš program rozdělen do několika souborů, napište, k čemu každý soubor slouží a jakou funkcionalitu (třídy nebo funkce) v něm najdu. Pokud v programu používáte třídy, stručně popište význam těch nejdůležitějších (co mají za úkol).*

## Struktura programu

    Program je logicky členěn na 3 části: 
        část řídící - obstarává hrubé spouštění ostatních částí (+ jejich konfiguraci)
        tvořena souborem main.py (případně sandbox.py - tento slouží zejména k testování herní části)

        část uživatelská (grafická) - tvořena grafickým rozhraním, tato část jako jediná obstarává komunikaci
        s uživatelem, velmi úzce spjatá s vrstvou herní (ke správnému řízení hry je potřeba spolupráce těchto částí)
        tvořena balíčkem Graphics_modules, adresářem pics (ve kterém uloženy používané obrázky); 
        využívá i funkce a objekty z balíčku Game_modules

        část herní (algoritmická) - obstarává logiku hry, řídí hru, kontroluje dodržování pravidel hry, 
        součástí je i algoritmus pro hraní hry jako takové (tzv. protivník (PCPlayer, opponent))
        tvořena balíčkem Game_modules; tvoří některé mechanismy objektu TkinterGUI1 v Graphics_modules.Objects

## Používané externí balíčky

**Mimo výše uvedené program využívá navíc následující balíčky z knihovny:**

    tkinter - pomocí něj je budováno grafické rozhraní jako takové 

    PIL - používán ke změně rozměrů používaných obrázků (aby se na obrzovce správně zobrazovaly), utváříme z něj 
    obrázkové objekty, které vkládáme do tkinteru

    functools - objekt partial: objekt partial se chová jako funkce, uchovává si ale vložené argumenty (využíváno pro 
    správnou funčnost tkinter widgetů (např. Button), které vyžadují pro vykonání příkazu vložit funkci jako parametr)

    time - funkce time: používáno k měření času (abychom zjistili, jestli je protivník dostatečně zpožděn)

    random - funkce randint: náhodně vygeneruje hodnotu ze zadaného intervalu, používána při "hodu mincí" na začátku hry
           - funkce shuffle: promíchá hodnoty v zadaném seznamu, používána k míchání karet
    
    gmpy2 - bitscan1 - funkce, která pro zadaný objekt (zde celé číslo) najde pozici prvního bitu (směrem od LSb a dané
    pozice), který má hodnotu 1 (indexováno od 0), v případě, že žádný takový není, vrátí None (vše v konstantním čase)

## Struktury a funkce

### Graphics_modules.objects

    Třída TkinterGUI1 - samotné grafické rozhraní, zaštiťuje veškerou komunikaci s uživatelem od počátku až po samotný
    konec hry, je postaveno na tkinter; součástí je nejen grafická, ale i část herní části (tkinter plně oddělit 
    tyto části nedovoluje)

    Třída ImgArchiver - slouží k ukládání objektů PhotoImage (obrázků pro tkinter) do paměti + zprostředkovává přístup k nim,
    provádí změnu velikosti obrázků

    Třída FakeGameLog - pokud řídící část nepředá uživatelské části game_log, použije se tento (nic nedělající)

### Game_modules.objects

    Třída Decks - reprezentuje dva balíčky karet - jeden, do kterého je možné karty vkládat, a druhý, ze kterého je 
    možné karty brát ("lízat"), v současné implementaci: pokud v "lízacím" balíčku dojdou karty, automaticky se do něj
    dodají karty z balíčku odkládacího, které se zamíchají

    Třída PCPlayer - reprezentuje protivníka (opponenta) - sám si drží svoje karty, hraje na základě pokynů "zvenčí",
    snaží se vždy najít co nejlepší kombinaci karet, kterou může zahrát (více viz. popis herního algoritmu)

### Game_modules.functions
        

    

## Identifikace karet
    
**Základ:**
    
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

**Hlavní:**
    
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

