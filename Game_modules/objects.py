"""
indexation of cards (index in these lists == id):
suits = [srdce, zalud, list, kule]
values = [svrsek, eso, VII, spodek, kral, VIII, IX, X]
"""
from array import array as arr

class Block:
    def __init__(self):
        self.attached_to = self
        self.show_image = False
    def attach(self, other_base):
        self.attached_to = other_base

class Card:
    def __init__(self, suit, value, attached_to):
        self.suit = suit
        self.value = value
        self.attached_to = attached_to
        self.show_image = False
    def attach(self, other_base):
        self.attached_to = other_base

class Deck:
    def __init__(self, show_top = False, new_top_card = None):
        self.show_top = show_top
        self.block = Block()
        if new_top_card:
            new_top_card.attach(self.block)
            self.topcard = new_top_card
            new_top_card.show_image = show_top
            self.block.attach(new_top_card)
        else:
            self.topcard = self.block

    def draw_card(self):
        card = self.block.attached_to
        if card is not self.block:
            self.block.attach(card.attached_to)
            return card
        else:
            return None

    def add_card(self, card):
        card.attach(self.block)
        card.show_image = self.show_top
        self.topcard.attach(card)
        self.topcard.show_image = False
        self.topcard = card

class CardMatrix:
    """
    information about whom every single card belongs to
    access: matrix[suit_index][value_index]
    """
    def __init__(self):
        self.matrix = [arr("B",[0]*8) for _ in range(4)]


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
        self.values = arr("B",[0] * 8)  # occurence of card's id in player's deck
        self.suits = arr("B",[0] * 4)  # --||--
