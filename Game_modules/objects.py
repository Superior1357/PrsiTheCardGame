
import array
#TODO: implement arrays instead of lists
from Game_modules.functions import card_matches, compute_id, print_suit_value
from gmpy2 import bit_scan1 as bit_scan1
from random import shuffle
from time import sleep, time

class Decks:
    #TODO: implement the rest of decks
    def __init__(self):
        self.cards = [compute_id(suit_log, value_log) for suit_log in range(8,12) for value_log in range(8)]
        shuffle(self.cards)
        self.top1 = 31 #index of top of deck 1 (indexed from the beginning, higher index == upper card)
        self.top2 = 0 #index of top of deck 2 (indexed from the end, lower index == upper card)
        self.draw_block = 1 #last index from which we'll draw
        #deck 1 always used for drawing

    def draw(self):
        #ALWAYS drawing indexes downwards
        #TODO: handle, if there are no cards in deck 1

        def swap_decks():
            # TODO: ask about mixing of cards
            self.draw_block = (self.top2 + 1) % 32
            self.mix()

        card = self.cards[self.top1]
        if self.top1 == self.draw_block:
            swap_decks()
        self.top1 = (self.top1 - 1) % 32
        return card

    def put(self, card_id):
        self.top2 = (self.top2 - 1) % 32
        self.cards[self.top2] = card_id

    def get_top_id(self):
        return self.cards[self.top2]

    def mix(self):
        #all cards must be in deck 1 (except for top2 - that one stays in deck2)
        mixed_sequence = []
        if self.draw_block <= self.top1:
            mixed_sequence.extend(self.cards[self.draw_block:self.top1+1])
        else:
            mixed_sequence.extend(self.cards[self.draw_block:] + self.cards[:self.top1+1])

        shuffle(mixed_sequence)
        self.cards = [self.cards[self.top2]] + mixed_sequence + [4352]*(31-len(mixed_sequence))
        self.top1 = len(mixed_sequence)
        self.top2 = 0
        self.draw_block = 1


class Player:
    #TODO: implement "general ui" for both human players and pc players (if it makes any sense)
    def __init__(self, player_id):
        self.player_id = player_id
        self.number_of_cards = 0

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

    def ask_about_svrsek(self):
        """

        :return: card_id
        """
        pass

    def draw_card(self, card_id):
        """
        implemented differently for each player type
        :param card_id: which card the player got
        """
        self.number_of_cards += 1

    def update_top_gui(self, topcard_id):
        pass

    def show_true_suit(self, topcard_id):
        """
        because of svrsek
        """
        pass

class PCPlayer(Player):
    def __init__(self, player_id):
        super().__init__(player_id)
        self.values = [0]*8 #sum of suit_ids of player's cards with this value
        self.suits = [0]*4 #sum of value_ids of player's cards with this suit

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
        elif self.values[7] != 0: #last resort: svrsek #TODO: should be used more tactically (not as a last resort) - the same for other cards
            best_value_index = 7
            best_suit_index = bit_scan1(self.values[7])
            self.clear_card(best_suit_index, best_value_index)

        result = compute_id(best_suit_index + 8, best_value_index)

        return result

    def clear_card(self, suit_index, value_index):
        self.values[value_index] -= (1 << suit_index)
        self.suits[suit_index] -= (1 << value_index)
        self.number_of_cards -= 1

    def draw_card(self, card_id):
        super().draw_card(card_id)
        value_id = card_id & 0x0FF
        suit_id_reduction = (card_id & 0xF00) >> 8
        self.suits[bit_scan1(suit_id_reduction)] |= value_id
        self.values[bit_scan1(value_id)] |= suit_id_reduction
        print("player ", self.player_id, "is drawing a card")

    def defend(self, top_card_id):
        value_id_index = bit_scan1((top_card_id & 0x0FF))
        if self.values[value_id_index] != 0:
            suit_id_index = bit_scan1(self.values[value_id_index])
            self.clear_card(suit_id_index, value_id_index)

            return compute_id(suit_id_index + 8, value_id_index)
        else:
            return 4352

    def ask_about_svrsek(self):
        for value_index in range(8):
            if self.values[value_index] != 0:
                return compute_id(bit_scan1(self.values[value_index]) + 8, 7)
        return  compute_id(8, 7) #the player has no cards, let's return srdce!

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
            self.number_of_cards -= 1
        return result

    def defend(self, top_card_id):
        result = self.gui.input_prompt()
        while result != 4352 and (result & 0x0FF) != (top_card_id & 0x0FF) :
            self.gui.incorrect_input()
            result = self.gui.input_prompt()

        if result != 4352:
            self.gui.remove_card(result)
            self.number_of_cards -= 1

        return result

    def draw_card(self, card_id):
        super().draw_card(card_id)
        print("player ", self.player_id, "is drawing a card")
        self.gui.draw_card(card_id)

    def ask_about_svrsek(self):
        return compute_id(self.gui.what_suit_for_svrsek(), 7)