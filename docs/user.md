# Uživatelská dokumentace

## Instalace a spuštění

    Program se spustí příkazem: `python main.py`
    (experimentální: vygenerování několika náhodných her do game_logu: `python sandbox.py`)
    
    Doporučený operační systém: macOS Sequoia (na jiných OS momentálně není odladěno)
    Použité balíčky z knihovny: gmpy2, PIL, tkinter, functools, time, random

## Po spuštění

### Orientace 

    V horní části se bude zobrazovat aktuální počet soupeřových karet (až do počtu 8). 
    Uprostřed obrazovky se nachází 2 balíčky karet - levý, do kterého se karty vkládají
                                                   - pravý, ze kterého se karty berou ("lízají").
    Ve středové části se také vyskytují informace o tom, jaký hráč zrovna hraje (napravo od karet ve středu) a 
    jaká barva je platná (kvůli svrškům)(nalevo od středu, obrázek suitu).
    Tlačítko "pass" se zobrazí pod levým balíčkem.
    V dolní části se zobrazují uživatelovy karty, které má uloženy v daném layeru. Současně se tam vyskytují 4 tlačítka, 
    pomocí kterých je možné layery přepínat.


### Průběh

    Hra začíná losem. Uživatel si vybere buď heads, nebo tails. Pokud se jeho tip shoduje s výsledkem, bude hru zahajovat, 
    v opačném případě bude hru zahajovat soupeř.
    
    Následuje táhnutí 4 karet z balíčku. To vždy začíná uživatel. Vždy, když si 1 kartu vezme, ihned si další vezme
    i soupeř. Po vytahání všech 4 karet okamžitě začíná hra (zahajuje ten, kdo má - viz. předchozí odstavec). 

    Pokud uživatel není na řadě, může si prohazovat karty ve svém decku (i mezi layers), jinak nic.
    Čeká na odehrání protivníka.

    Pokud uživatel je na řadě, může si také prohazovat karty. Současně musí odehrát dle platných pravidel hry prší.
    V zásadě má 2 možnosti - buď nějakou kartu "zahrát", tj. položit na vrch odkládacího balíčku, nebo si nějakou
    kartu vzít z balíčku druhého. V případě, že je proti uživateli zahráno eso, má možnost nic neodehrát (stisknutím
    "pass"). Pokud uživatel zahraje svrška, vyskočí mu okno, ve kterém bude moci vybrat ze 4 možných barev tu, která
    mu vyhovuje. 

    Pokud některý z hráčů dosáhne počtu 0 karet, vyhrává. (Pokud dojdou karty v balíčku, vyhrává ten hráč, který má 
    méně karet.) Uživateli vyskočí okno, které jej o tom bude informovat. Uživatel si bude moci vybrat, zda chce začít
    další hru, nebo ukončit program.
    
    Vždy, když nějaká hra skončí, zapíše se průběh do game_logu (game_log.txt) - dostupný v adresáři projektu.
    Vždy, když uživatel započne novou hru, game_log se přepíše.

## Ovládání

    Hra je vždy ovladatelná pomocí kliknutí levým tlačítkem myši na dané místo. 
    Některé úkony je možné provádět i pomocí kláves.

### Jednotlivé úkony

*pokud hráč provede nějaký úkon špatně, projeví se to např. zčervenáním odpovídajícího tlačítka/labelu*

#### Vybrání karty v uživatelově decku

    Stačí na kartu kliknout levým tlačítkem. Pokud karta není barevně ohraničena, ohraničení zezelená.
    Pokud je ohraničení zelené, zoranžoví se. Pokud je oranžové, zruší se "výběr karty" (tedy barevné ohraničení zmizí).

#### Vložení karty do levého balíčku

    Potřeba najít si nějakou kartu a klikat na ni tak, aby zezelenala. Poté je možno (pokud je uživatel na řadě) tuto 
    kartu do balíčku vložit.

#### Braní ("lízání") karty z pravého balíčku

    Pro sejmutí karty z balíčku je potřeba na balíček kliknout. Poté se na balíčku karta zobrazí (s oranžovým
    ohraničením). To je výzva pro to, aby si hráč kartu vložil do nějakého prázdného slotu ve svém decku (může vkládat
    do všech layerů). To provede kliknutím na daný prázdný slot. Pokud daný slot nebude prázdný, prohodí se hráči karta
    na vrcholu balíčku s kartou na pozici tohoto slotu. Hráč musí tuto kartu umístit do nějakého prázdného slotu.
    POZOR! Pokud uživatel klikne na tento balíček a pravidla mu to umožňují, karta bude sejmuta, přestože bude mít 
    vybranou zeleně nebo oranžově nějakou kartu (její "výběr" bude poté zrušen).

#### Prohazování a přemisťování hráčových karet 

    Klikneme na nějakou kartu v decku tak, aby zoranžověla. Poté uživatel může kliknout na libovolné místo ve svém decku
    a karty se mu prohodí (případně se karta umístí na daný prázdný slot, je-li slot prázdný).

### Ovládání stisknutím klávesy

    <t> "take": pokud to pravidla dovolují, sejme kartu z balíčku pro "lízání" karet
    <d> "deselect": pokud je vybrána nějaká karta, stisnutí <d> zruší její "výběr"
    <p> "play": pokud je vybrána karta a pravidla to umožňují, zahraje vybranou kartu
    <levá šipka> :zobrazí layer "nalevo" od současného
    <pravá šipka> :zobrazí layer "napravo" od současného
