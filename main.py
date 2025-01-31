#TODO: ktery deck bude zrovna videt a ktery ne bude nejaka separatni promenna v main

from Game_modules.functions import *
from Game_modules.objects import *
from Graphics_modules.Objects import Primitive_Graphics_Interface

game_log = open("game_log.txt", "w")

stat = [0,0]
for _ in range(1): #argument: how many games to generate
    d = Decks()
    players = [PCPlayer(0), PCPlayer(1)]

    game_log.write("New game:\n")
    for player in players:
        for _ in range(4):
            card = d.draw()
            game_log.write(f"player {player.player_id} is drawing: {return_suit_value(card)}\n")

            player.draw_card(card)

    on_turn = 1
    top_card_id = d.get_top_id()
    defending = False
    accumulation_of_7 = 0

    while players[on_turn].number_of_cards != 0:
        opponent_card_number = players[on_turn].number_of_cards
        on_turn = (on_turn + 1) % 2
        game_log.write(f"\nit's player's {players[on_turn].player_id} turn, the top card ="
                       f" {return_suit_value(top_card_id)}\n"
                       f"the player's cards:\n")

        #telling the player's cards:
        for suit in range(4):
            if players[on_turn].values[suit] != 0x00:
                game_log.write(f"\tcards of suit {return_suit(suit)}: "
                               f"{[return_value(value) for value in bit_list_generator(players[on_turn].values[suit])]} \n")

        print("player", on_turn, "is on turn |||", "top card - ", end="")
        print_suit_value(top_card_id)
        print("")
        if not defending:
            result = players[on_turn].play(top_card_id, opponent_card_number)
            if result != 4352:
                game_log.write(f"player {players[on_turn].player_id} is playing: {return_suit_value(result)}\n")
                d.put(result) #also show to guis
                for player in players:
                    player.update_top_gui(result)

                if result & 0x0FF <= 2:
                    defending = True
                    if result & 0x0FF == 0x001:
                        accumulation_of_7 += 1
                elif result & 0x0FF == 0x080: #svrsek
                    result = players[on_turn].ask_about_svrsek() #inform guis that the card behaves like this
                    game_log.write(f"player {players[on_turn].player_id} is choosing: {return_suit_value(result)} "
                                   f"as the top card\n")
                    for player in players:
                        player.show_true_suit(result)

                top_card_id = result
            else:
                card = d.draw()
                game_log.write(f"player {players[on_turn].player_id} is drawing: {return_suit_value(card)}\n")
                players[on_turn].draw_card(card)

        else:
            result = players[on_turn].defend(top_card_id)
            if result != 4352:
                game_log.write(f"player {players[on_turn].player_id} is playing: {return_suit_value(result)}\n")
                d.put(result)
                for player in players:
                    player.update_top_gui(result)

                top_card_id = result
                if accumulation_of_7 > 0:
                    accumulation_of_7 += 1

            else: #poor being
                if accumulation_of_7 > 0:
                    for _ in range(accumulation_of_7*2):
                        card = d.draw()
                        game_log.write(f"player {players[on_turn].player_id} is drawing: {return_suit_value(card)}\n")
                        players[on_turn].draw_card(card)
                    accumulation_of_7 = 0
                else:
                    game_log.write(f"player {players[on_turn].player_id} stoji\n")

                defending = False #for the next player

    print("finalni karta je: ", end="")
    print_suit_value(top_card_id)
    print("")
    print("the winner is ", on_turn)
    game_log.write(f"\nthe winner is player {players[on_turn].player_id}\n")
    stat[on_turn] += 1

print(stat)
game_log.close()