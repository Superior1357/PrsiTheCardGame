"""
indexation of cards (index in these lists == partial id):
suits = [srdce, zalud, list, kule]
values = [svrsek, eso, VII, spodek, kral, VIII, IX, X]

id_of_a_card = value_id * 4 + suit_id
suit_id = id_of_a_card % 4
value_id = id_of_a_card // 4
"""
from numpy import array

class CardMemorizer:
    """
    0 = is in a deck
    not 0 = player's id'
    """
    def __init__(self):
        self.cards = array([0]*64)

    def assign_value(self, value_id, suit_id, value):
        self.cards[value_id*4 + suit_id] = value

    def get_value(self, value_id, suit_id):
        return self.cards[value_id*4 + suit_id]

class Decks:
    def __init__(self):
        self.cards = array([65]*64)
        self.top1 = 63 #index of top of deck 1 (indexed from the beginning, higher index == upper card)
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
        self.top1 = (self.top1 - 1) % 64
        return card

    def put(self, card_id):
        self.top2 = (self.top2 - 1) % 64
        self.cards[self.top2] = card_id

    def mix(self):
        pass #TODO: implement mixing numbers using number generator



class Player:
    def __init__(self, player_id):
        self.player_id = player_id

    def play(self):
        pass

    def defend(self):
        pass

    def draw_cards(self, how_many = 1):
        pass

class PCPlayer(Player):
    def __init__(self, player_id):
        super().__init__(player_id)
        self.values = array([0]*8)  # occurence of card's id in player's deck
        self.suits = array([0]*4)  # --||--

#TODO: ktery deck bude zrovna videt a ktery ne bude nejaka separatni promenna v main
