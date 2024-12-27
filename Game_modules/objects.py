
import array
#TODO: implement arrays instead of lists
from functions import card_matches, compute_id
from gmpy2 import bit_scan1 as bit_scan1

class Decks:
    #TODO: implement the rest of decks
    def __init__(self):
        self.cards = [4352]*32
        self.top1 = 31 #index of top of deck 1 (indexed from the beginning, higher index == upper card)
        self.top2 = 0 #index of top of deck 2 (indexed from the end, lower index == upper card)
        self.draw_block = 0 #last index from which we'll draw
        #deck 1 always used for drawing

    def draw(self):
        #ALWAYS drawing indexes downwards
        #TODO: handle, if there are no cards in deck 1

        def swap_decks():
            # TODO: ask about mixing of cards
            self.draw_block = self.top2

        card = self.cards[self.top1]
        if self.top1 == self.draw_block:
            swap_decks()
        self.top1 = (self.top1 - 1) % 32
        return card

    def put(self, card_id):
        self.top2 = (self.top2 - 1) % 32
        self.cards[self.top2] = card_id

    def mix(self):
        pass #TODO: implement mixing numbers using number generator
        #https://www.geeksforgeeks.org/generate-a-list-of-random-numbers-without-duplicates-in-python/

class Player:
    def __init__(self, player_id):
        self.player_id = player_id

    def play(self, top_card_id):
        """
        implemented differently for each player type
        the player is normally on turn
        :return: card_id
        """
        pass

    def defend(self, top_card_id):
        """
        implemented differently for each player type
        the player is on defence (eso, sedma)
        :param top_card_id:
        :return: card_id
        """
        pass

    def draw_card(self, card_id):
        """
        implemented differently for each player type
        :param card_id: which card the player got
        """
        pass


class PCPlayer(Player):
    def __init__(self, player_id):
        super().__init__(player_id)
        self.values = [0]*8 #sum of suit_ids of player's cards with this value
        self.suits = [8]*4 #sum of value_ids of player's cards with this suit

    def play(self, top_card_id):
        top_value_index = bit_scan1(top_card_id & 0x0FF)
        top_suit_index = bit_scan1(top_card_id & 0xF00) - 8

        best_value_index = 8
        best_suit_index = 4

        if self.suits[top_suit_index] != 0:
            best_value_index = bit_scan1(self.suits[top_suit_index])
            best_suit_index = top_suit_index

        if top_value_index < best_value_index and self.values[top_value_index] != 0:
            best_value_index = top_value_index
            best_suit_index = bit_scan1(self.values[top_value_index])

        if best_suit_index != 4:
            self.clear_card(best_suit_index, best_value_index)
        elif self.values[7] != 0: #last resort: svrsek
            best_value_index = 7
            best_suit_index = bit_scan1(self.values[7])
            self.clear_card(best_suit_index, best_value_index)

        return compute_id(best_suit_index + 8, best_value_index)

    def clear_card(self, suit_index, value_index):
        self.values[value_index] -= (1 << suit_index)
        self.suits[suit_index] -= (1 << value_index)

    def draw_card(self, card_id):
        value_id = card_id & 0x0FF
        suit_id_reduction = (card_id & 0xF00) >> 8
        self.suits[bit_scan1(suit_id_reduction)] |= value_id
        self.values[bit_scan1(value_id)] |= suit_id_reduction

    def defend(self, top_card_id):
        value_id_index = bit_scan1((top_card_id & 0x0FF))
        if self.values[value_id_index] != 0:
            suit_id_index = bit_scan1(self.values[value_id_index])
            self.clear_card(suit_id_index, value_id_index)

            return compute_id(suit_id_index + 8, value_id_index)
        else:
            return 4352

class HumanPlayer(Player):
    def __init__(self, player_id, gui):
        super().__init__(player_id)
        self.gui = gui

    def play(self, top_card_id):
        result = self.gui.input_prompt()

        while not card_matches(top_card_id, result):
            self.gui.incorrect_input()
            result = self.gui.input_prompt()

        if result != 4352: #actually existing card
            self.gui.remove_card(result)
        return result

    def defend(self, top_card_id):
        result = self.gui.input_prompt()
        while result != 4352 and (result & 0x0FF) != (top_card_id & 0x0FF) :
            self.gui.incorrect_input()
            result = self.gui.input_prompt()

        if result != 4352:
            self.gui.remove_card(result)

        return result

    def draw_card(self, card_id):
        self.gui.draw_card(card_id)
