# Programátorská dokumentace

## Struktura programu

**Program je logicky členěn na 3 části:**

        část řídící - obstarává hrubé spouštění ostatních částí (+ jejich konfiguraci)
        tvořena souborem main.py (případně sandbox.py - tento slouží zejména k testování herní části)

        část uživatelská (grafická) - tvořena grafickým rozhraním, tato část jako jediná obstarává komunikaci
        s uživatelem, velmi úzce spjatá s vrstvou herní (ke správnému řízení hry je potřeba spolupráce těchto částí)
        tvořena balíčkem Graphics_modules, adresářem pics (ve kterém uloženy používané obrázky); 
        využívá i funkce a objekty z balíčku Game_modules

        část herní (algoritmická) - obstarává logiku hry, řídí hru, kontroluje dodržování pravidel hry, 
        součástí je i algoritmus pro hraní hry jako takové (tzv. protivník (PCPlayer, opponent))
        tvořena balíčkem Game_modules; tvoří některé mechanismy objektu TkinterGUI1 v Graphics_modules.Objects

### Obecný průběh programu

    Část řídící zpracuje všechna nastavení, provede všechny přípravy. Pokud se nejedná o sandboxové testování, 
    tak předá další řízení uživatelské části, která uživatele (společně s herní částí) provede celou hrou. 
    Uživatelská vrstva poté na konci hry předá řídící vrstvě veškeré výstupy, které pak řídící vrstva zpracuje.
    Dle těchto výstupů buď program pokračuje dále, nebo končí.

## Struktury a funkce

### Graphics_modules.objects

*zejména grafická vrstva (i s částí herní vrstvy)*

    Třída TkinterGUI1 - samotné grafické rozhraní, zaštiťuje veškerou komunikaci s uživatelem od počátku až po samotný
    konec hry, je postaveno na tkinter, důsledně kontroluje vstupy uživatele; součástí je nejen grafická, 
    ale i část herní části (tkinter plně oddělit tyto části nedovoluje)

    Třída ImgArchiver - slouží k ukládání objektů PhotoImage (obrázků pro tkinter) do paměti + zprostředkovává přístup k nim,
    provádí změnu velikosti obrázků

    Třída FakeGameLog - pokud řídící část nepředá uživatelské části game_log, použije se tento (nic nedělající)

### Game_modules.objects

*herní vrstva*

    Třída Decks - reprezentuje dva balíčky karet - jeden, do kterého je možné karty vkládat, a druhý, ze kterého je 
    možné karty brát ("lízat"), v současné implementaci: pokud v "lízacím" balíčku dojdou karty, automaticky se do něj
    dodají karty z balíčku odkládacího, které se zamíchají

    Třída PCPlayer - reprezentuje protivníka (opponenta) - sám si drží svoje karty, hraje na základě pokynů "zvenčí",
    snaží se vždy najít co nejlepší kombinaci karet, kterou může zahrát (více viz. popis herního algoritmu)

### Game_modules.functions
        
*využívány herní i grafickou vrstvou*

    card_matches - kontroluje, zdali je za normální situace na danou top_card (kartu na vrchu balíčku) zahrát checked_card
    (ta by na ni byla položena) dle pravidel hry prší

    compute_id - z lineárního id suit a value vypočítá card_id (více viz. Identifikace karet, níže)

    compute_linear_id - z card_id vypočítá linear_card_id (více viz. Identifikace karet, níže)

    compute_addition - vypočítá "přídavek k cestě" pro value nějaké karty, využíváno herním algoritme 
    (více viz. popis herního algoritmu)

    return_value, return_suit, return_value_suit - navrátí dané hodnoty v lidské řeči

    print_suit_value - vypíše dané hodnoty v lidské řeči

    bit_list_generator - nejedná se o funkci, ale o generátor, projde pozice všech bitů, ve kterých je hodnota 1 
    pro nějaké číslo (tj. prochází pozice 1 v zápisu čísla ve dvojkové soustavě)

### Používané externí balíčky

**Mimo výše uvedené program využívá navíc následující balíčky z knihovny:**

    tkinter - pomocí něj je budováno grafické rozhraní jako takové 

    PIL - používán ke změně rozměrů používaných obrázků (aby se na obrzovce správně zobrazovaly), utváříme z něj 
    obrázkové objekty, které vkládáme do tkinteru

    functools - třída partial: objekt partial se chová jako funkce, uchovává si ale vložené argumenty (využíváno pro 
    správnou funčnost tkinter widgetů (např. Button), které vyžadují pro vykonání příkazu vložit funkci jako parametr)

    time - funkce time: používáno k měření času (abychom zjistili, jestli je protivník dostatečně zpožděn)

    random - funkce randint: náhodně vygeneruje hodnotu ze zadaného intervalu, používána při "hodu mincí" na začátku hry
           - funkce shuffle: promíchá hodnoty v zadaném seznamu, používána k míchání karet
    
    gmpy2 - bitscan1 - funkce, která pro zadaný objekt (zde celé číslo) najde pozici prvního bitu (směrem od LSb a dané
    pozice), který má hodnotu 1 (indexováno od 0), v případě, že žádný takový není, vrátí None (vše v konstantním čase)
    
## Herní algoritmsus

    Pro pochopení samotného herního algoritmu je nejdříve třeba pochopit způsoby, jakým jsou identifikovány jednotlivé 
    karty a jejich suits/values. Posléze je vysvětlen algoritmus pro hraní prší jako takový.

### Identifikace karet

#### Základ
    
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

#### Hlavní identifikace
    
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

#### Zdůvodnění výhodnosti takovéto identifikace

    Tato identifikace nám umožňuje uložit všech 32 karet pouze do 4 B paměti (číslo bytu bude odpovídat 
    reduced_suit_id a pozice jednotlivých bitů budou samotné values). Jelikož jsou všechny values pro nějaký suit 
    unikátní mocniny 2, nebudou se v paměti překrývat. Pomocí bitové masky dokážeme zjistit v konstantním čase, 
    zdali se v daném místě paměti nějaká karta nachází, či ne (bitové operace jsou navíc ty nejrychlejší možné). 
    Získat informaci o pozici LSb v nějakém bytu také dokážeme v konstantním čase pomocí funkce bit_scan1. 
    Karty (jejich card_ids) jsou navíc takto lépe porovnatelné (pomocí bitových masek).

### Algoritmus pro hraní hry prší ("herní algoritmus")

#### Obecný popis algoritmu

    Algoritmus hry prší hráče PCPlayer se chová podle toho, jaké karty PCPlayer má a kolik karet má uživatel. To nám 
    rozděluje algoritmus na 3 vrstvy:

        vrstva 1 - uživatel má méně než 3 karty => je potřeba riskovat a co nejdříve zahrát sedmu, aby se uživateli 
        počet karet navýšil (případně zahrát eso, aby alespoň uživatel nemohl hrát) (pokud je možných sedem/es více,
        vybíráme nejlépe hodnocenou cestu přes nějakou kartu z nich)
        
        vrstva 2 - hraje se čistě podle ohodnocení cesty při zahrání dané karty (vybíráme nejlépe ohodnocenou cestu)

        vrstva 3 - uživatel má více než 3 karty - je lepší ponechat si sedmy, esa či svršky "na horší časy", 
        kdy se bude muset PCPlayer nějaké takové kartě bránit (toto kolo se PCPlayer bude snažit karty nehrát, 
        pokud to nebude nevýhodné, vlastně se jedná o vrstvu 2 bez sedem, es či srvšků), 
        pokud je ale vyhodnocení nejlepší cesty bez použití těchto karet jako prvních menší rovno 1.0, 
        není taková cesta brána jako výhodná a přejde se na klasickou vrstvu 2 (kde již je možno užít eso či sedmu)

    Pokud vrstvy 1 nebo 3 selžou nebo nenastanou (uživatel má právě 3 karty), použije se vrstva 2. Pokud vrstva 2 selže, 
    algoritmus vrátí výsledek žádná karta.

    Pokud může algoritmus zahrát buď jenom sedmu, nebo jen eso, projde pouze karty s daným value (eso/sedma).

#### Ohodnocení cesty při použití nějaké karty

    Algoritmus v současné implementaci využívá tzv. nespekulativní ohodnocení cesty - tj. předpokládá, že uživatel
    nezarhraje žádnou kartu a PCPlayer si tedy vystačí pouze se znalostí vlastních karet. Vyhodnocení probíhá
    průchodem do hloubky (s omezenou hloubkou), kdy na každé hladině se umístí nějaká karta (z omezeného počtu 
    hráčových karet) umístitelná na kartu předchozí. Hodnota takové cesty se spočítá jako součet ohodnocení 
    jednotlivých karet na cestě, přičemž algoritmus pomocí "hloubkového faktoru" (depth_factor) mění jejich ohodnocení
    v závislosti na hloubce, ve které se karty na cestě vyskytují (tj. jinak bude ohodnocena cesta, kde sedmou začínáme,
    a jinak cesta, kde sedmou končíme) Algoritmus vrací pouze ohodnocení nejlepší cesty při zahrání dané karty. 
    Danou první kartu zahranou na cestě nezapočítává (protože byla vybrána mimo tento algoritmus DFS).

#### Diskuze o vhodnosti algoritmu

    Algoritmus je plně postačující pro hru s průměrným uživatelem. Na druhou stranu, algoritmus nemusí najít vždy
    nejvýhodnější řešení, protože nebere v úvahu možný uživatelův protitah. Navíc ohodnocení karet není podloženo žádným
    statistickým šetřením (chcete-li: učením), což by bylo nezbytné pro úplnou správnost. Takové metody jsou ovšem 
    pro naše potřeby příliš pokročilé.

## Dovysvětlení a jiné

### Význam stavů v TkinterGUI1

    0x01 == 0000 0001 == uživatel právě vytáhl kartu ze self.draw_decks (self.draw_button změnil svůj image na danou
    kartu), čeká se, až uživatel vloží svou kartu do nějakého slotu

    0x02 == 0000 0010 == čeká se, až uživatel "vylíže" počet karet daný self.cards_to_draw, nastává na začátku hry a 
    při situaci, kdy uživatel neopětuje zahrání karty hodnoty "sedma"

    0x04 == 0000 0100 == hraje se pouze esy

    0x08 == 0000 1000 == hraje se pouze sedmami

    0x10 == 0001 0000 == úplná blokace možnosti lízat a hrát karty pro uživatele (nastává kdykoliv uživatel nesmí hrát)

    0x20 == 0010 0000 == začátek hry

    0x40 == přehazování karet v decku (nikoliv zařazování karty z balíčku)

    0xFF == konec hry

    0x80 == nepoužitý stav 

    upozornění: použití nepoužitých stavů v současné implementaci také zamezuje zahrát uživateli kartu

### Výpočet pozice karty na obrazovce

    Karta je umístěna na nějakém layeru a její přesné umístění odpovídá jednomu z 8 buttonů (tzv. button_position).
    Její card_id je tedy uloženo v seznamu layer_cards pod id (číslo_layeru * 8) + číslo buttonu.
    Číslo buttonu z indexu v tomto seznamu zíkáme jako index % 8.
    Číslo layeru získáme jako index // 8.
    Pokud je aktuálně zobrazen layer, ve kterém se karta nachází, zobrazí se karta na daném buttonu.

### Obrázky
    
#### Zdroj obrázků

    https://www.oranzovestranky.cz/mariasky.php

#### Adresář pics

*pro správné fungování programu musí být v hlavním adresáři projektu i adresář pics, ve kterém jsou uloženy obrázky*

    Jako příklad může fungovat současný adresář pics. Ten musí obsahovat 2 obrázky: zobrazující zadní stranu karty 
    (back.png) a prázdné pole (empty.png). Dále obsahuje 4 adresáře, kde každý adresář má jeden ze 4 možných suit_id,
    zapsané v desítkové soustavě. V každém z těchto adresářů je právě 8 obrázků karet (všechny ve stejném formátu),
    kde každý z obrázků je pojmenován podle value_id v desítkové soustavě, které je na obrázku vyobrazeno. Suit obrázku
    karty odpovídá suitu adresáře, ve kterém se obrázek nachází. Navíc obsahuje jeden adresář s názvem suits, ve kterém
    jsou uloženy pouze obrázky suitů (jméno obrázku suitu == jeho suit_id). V tomto adresáři musí být ve stejném formátu.

## Doporučení na vylepšení

*Přestože je program funkční, pro dosažení dokonalosti je potřeba ještě mnoho práce.*

### Co přidat v dalších verzích

    Důsledněji zlepšit interoperabilitu (zajistit jistotu hladkého fungování i na jiných OS).
    Zlepšit grafiku grafického rozhraní (zejména vyskakovací okno). 
    Opravit bug, kdy při první hře jsou některé buttony zašedlé (pravděpodobně ale chyba tkinter).
    Dát uživateli možnost volby nastavení (co se týče obtížnosti, zobrazení na obrazovce apod.).
    Ptaní se na zamíchání karet, nedělat to automaticky.
    Zlepšování herního algoritmu (výsledky programu v současnosti nemusí být vždy ideální).
    
