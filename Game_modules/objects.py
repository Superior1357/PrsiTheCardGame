
from numpy import array
from functions import card_matches, compute_id
from gmpy2 import bit_scan1 as bit_scan1

class CardMemorizer:
    #TODO: reimplement cardmemorizer
    """
    0 = is in a deck
    not 0 = player's id'
    """
    def __init__(self):
        self.cards = array([0]*32)

    def assign_value(self, card_id, value):
        self.cards[card_id] = value

    def get_value(self, card_id):
        return self.cards[card_id]

class Decks:
    #TODO: reimplement decks
    def __init__(self):
        self.cards = array([4096]*32)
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
    def __init__(self, player_id, card_memorizer):
        self.player_id = player_id
        self.card_memorizer = card_memorizer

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
        self.card_memorizer.assign_value(card_id, self.player_id)


class PCPlayer(Player):
    #TODO: implement PC player - defend, drawcard
    def __init__(self, player_id, card_memorizer):
        super().__init__(player_id, card_memorizer)
        self.values = [0]*8 #sum of suit_ids of player's cards with this value
        self.suits = [8]*4 #sum of value_ids of player's cards with this suit

    def play(self, top_card_id):
        top_value_index = bit_scan1(top_card_id & 0x0FF)
        top_suit_index = bit_scan1(top_card_id & 0xF00) - 8

        best_value_index= 8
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
        self.values[value_index] = self.values[value_index] & ~(1 << suit_index)
        self.suits[suit_index] = self.suits[suit_index] & ~(1 << value_index)

    def defend(self, top_card_id):
        pass

class HumanPlayer(Player):
    def __init__(self, player_id, card_memorizer, gui):
        super().__init__(player_id, card_memorizer)
        self.gui = gui

    def play(self, top_card_id):
        result = self.gui.input_prompt()

        while not card_matches(top_card_id, result):
            self.gui.incorrect_input()
            result = self.gui.input_prompt()

        if result != 32: #actually existing card
            self.gui.remove_card(result)
        return result

    def defend(self, top_card_id):
        result = self.gui.input_prompt()
        while result != 32 and (result // 4 != top_card_id // 4) :
            self.gui.incorrect_input()
            result = self.gui.input_prompt()

        if result != 32:
            self.gui.remove_card(result)

        return result

    def draw_card(self, card_id):
        self.gui.draw_card(card_id)
        super().draw_card(card_id)

#TODO: ktery deck bude zrovna videt a ktery ne bude nejaka separatni promenna v main