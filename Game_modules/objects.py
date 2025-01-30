
import array

#TODO: implement arrays instead of lists
from Game_modules.functions import card_matches, compute_id, bit_list_generator
from gmpy2 import bit_scan1 as bit_scan1
from random import shuffle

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
        self.suits = [0] * 8 #sum of suit_ids of player's cards with this value
        self.values = [0] * 4 #sum of value_ids of player's cards with this suit
        self.depth = 2

    def depth_search(self, used_value: int, used_suit: int, depth: int = None, speculating: bool = False) -> int:
        """
        using: linear reduction of used_value and used_suit
        :param used_value: the value of the card that the PC player wants to play, will serve as the top for the following DFS
        :param used_suit: the suit of the card that the PC player wants to play
        :param speculating: True trying to guess, what the user will play (False: using only this player's cards)
        :param depth: limited depth of DFS
        :return: evalution of the best path (not the path itself, because it will probably change)
        """
        if not depth:
            depth = self.depth

        suits_copy = self.suits.copy()
        values_copy = self.values.copy()

        svrsky_count = 0
        for _ in bit_list_generator(suits_copy[7]):#adding all svrsky
            svrsky_count += 1

        def search(top_value, top_suit, actual_depth):
            """
            recursive function, looking for the best evaluated path
            :param top_value: of a card
            :param top_suit: of a card
            :param actual_depth: the depth we're in
            :return:
            """
            nonlocal suits_copy, values_copy, svrsky_count

            def compute_addition(value):
                """
                :param value: value of a card
                :return: 3 for sedma, 2 for eso, 1 for other cards
                """
                if value < 3:  # eso or sedma
                    if value == 1:  # sedma
                        return 3
                    else:  # eso
                        return 2
                else: #granting no additional bonus
                    return 1

            if actual_depth > 0:
                #going through lists in DFS:

                best_path = 0

                if top_value != 7: #not a svrsek
                    #deleting from the lists:
                    suits_copy[top_value] -= (1 << top_suit)
                    values_copy[top_suit] -= (1 << top_value)

                    #we're not going through suits_copy[7] (svrsky) - would make no sense
                    for last_suit_id in bit_list_generator(suits_copy[top_value]):
                        actual_path = search(top_value, last_suit_id, actual_depth-1)
                        if actual_path > best_path:
                            best_path = actual_path

                    #adding to best_path:
                    best_path += compute_addition(top_value)

                else:
                    svrsky_count -= 1

                #used both for svrsky and non-svrsky:
                for last_value_id in bit_list_generator(values_copy[top_suit] & 0x7F): #not considering svrsky
                    actual_path = search(last_value_id, top_suit, actual_depth - 1) + compute_addition(last_value_id)
                    if actual_path > best_path:
                        best_path = actual_path

                #trying a svrsek as the next card:
                if svrsky_count > 0:
                    for suit in range(4):
                        actual_path = search(7, suit, actual_depth - 1) + compute_addition(7)
                        if actual_path > best_path:
                            best_path = actual_path

                if top_value != 7:
                    suits_copy[top_value] |= (1 << top_suit)
                    values_copy[top_suit] |= (1 << top_value)
                else:
                    svrsky_count += 1

                return best_path

            else: #actual_depth = 0
                return 0

        if not speculating:
            return search(used_value, used_suit, depth)


    def play(self, top_card_id):
        top_value_index = bit_scan1(top_card_id & 0x0FF)
        top_suit_index = bit_scan1(top_card_id & 0xF00) - 8

        best_value_index = 8
        best_suit_index = 4

        if self.values[top_suit_index] != 0x00:
            best_value_index, best_suit_index = next(bit_list_generator(self.values[top_suit_index])), top_suit_index

        if best_value_index > top_value_index and self.suits[top_value_index] != 0x00:
            best_value_index, best_suit_index = top_value_index, next(bit_list_generator(self.suits[top_value_index]))

        if best_suit_index != 4:
            self.clear_card(best_suit_index, best_value_index)
        elif self.suits[7] != 0:
            best_value_index = 7
            best_suit_index = next(bit_list_generator(self.suits[7]))
            self.clear_card(best_suit_index, best_value_index)

        result = compute_id(best_suit_index + 8, best_value_index)

        return result

    def clear_card(self, suit_index, value_index):
        self.suits[value_index] -= (1 << suit_index)
        self.values[suit_index] -= (1 << value_index)
        self.number_of_cards -= 1

    def draw_card(self, card_id):
        super().draw_card(card_id)
        value_id = card_id & 0x0FF
        suit_id_reduction = (card_id & 0xF00) >> 8
        self.values[bit_scan1(suit_id_reduction)] |= value_id
        self.suits[bit_scan1(value_id)] |= suit_id_reduction
        print("player ", self.player_id, "is drawing a card")

    def defend(self, top_card_id):
        value_id_index = bit_scan1((top_card_id & 0x0FF))
        if self.suits[value_id_index] != 0x00:
            suit_id_index = next(bit_list_generator(self.suits[value_id_index]))
            self.clear_card(suit_id_index, value_id_index)
            return compute_id(suit_id_index + 8, value_id_index)
        else: #no card with this value_id
            return 4352

    def ask_about_svrsek(self):
        for value_index in range(8):
            if self.suits[value_index] != 0:
                return compute_id(bit_scan1(self.suits[value_index]) + 8, 7)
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