#TODO: ktery deck bude zrovna videt a ktery ne bude nejaka separatni promenna v main

from Game_modules.functions import *
from Game_modules.objects import *
from Graphics_modules.Objects import Primitive_Graphics_Interface

for _ in range(100): #argument: how many games to generate
    d = Decks()
    players = [PCPlayer(0), PCPlayer(1)]

    for player in players:
        for _ in range(4):
            player.draw_card(d.draw())

    on_turn = 1
    top_card_id = d.get_top_id()
    defending = False
    accumulation_of_7 = 0

    while players[on_turn].number_of_cards != 0:
        opponent_card_number = players[on_turn].number_of_cards
        on_turn = (on_turn + 1) % 2
        print("player", on_turn, "is on turn |||", "top card - ", end="")
        print_suit_value(top_card_id)
        print("")
        if not defending:
            result = players[on_turn].play(top_card_id, opponent_card_number)
            if result != 4352:
                d.put(result) #also show to guis
                for player in players:
                    player.update_top_gui(result)

                if result & 0x0FF <= 2:
                    defending = True
                    if result & 0x0FF == 0x001:
                        accumulation_of_7 += 1
                elif result & 0x0FF == 0x080: #svrsek
                    result = players[on_turn].ask_about_svrsek() #inform guis that the card behaves like this
                    for player in players:
                        player.show_true_suit(result)

                top_card_id = result
            else:
                players[on_turn].draw_card(d.draw())

        else:
            result = players[on_turn].defend(top_card_id)
            if result != 4352:
                d.put(result)
                for player in players:
                    player.update_top_gui(result)

                top_card_id = result
                if accumulation_of_7 > 0:
                    accumulation_of_7 += 1

            else: #poor being
                if accumulation_of_7 > 0:
                    for _ in range(accumulation_of_7*2):
                        players[on_turn].draw_card(d.draw())
                    accumulation_of_7 = 0
                """
                else: #player is skipped on turn
                    pass
                """

                defending = False #for the next player

    print("finalni karta je: ", end="")
    print_suit_value(top_card_id)
    print("")
    print("the winner is ", on_turn)
    #TODO: remake it so that it is compatible with tkinter
    #TODO:(add game log)