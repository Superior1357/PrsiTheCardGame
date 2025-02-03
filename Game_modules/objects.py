#TODO: implement arrays instead of lists (Deck().cards)
from Game_modules.functions import *
from gmpy2 import bit_scan1 as bit_scan1
from random import shuffle

class Decks:
    """
    data structure implementing 2 decks - deck 1 - used for drawing; and deck 2 - used for putting
    cards represented by card_id

    Principle:
    list cards has fixed length == 32 (for all possible cards), while indexing, we have to use modulo 32
    (we're doing cycles)
    deck 2 - indexes: from top2 to ((top2 + len(top2) - 1) % 32 == draw_block) (top2 - highest, draw_block - lowest)
    deck 1 - indexes: from (draw_block + 1) % 32 to top1 (top1 - highest, (draw_block + 1) % 32 - lowest)

    Explanation:
    Swapping of 2 decks is easily implemented like this rather than having 2 separated decks (as deques).
    Also, it's more natural to have decks implemented as lists because of card mixing (shuffle).
    (Disadvantage: some of its space is not used)
    """
    def __init__(self):
        self.cards = [compute_id(suit_log, value_log) for suit_log in range(8,12)
                      for value_log in range(8)] # list holding the card_ids

        self.top1 = 31 # index of top of deck 1 (higher index == upper card)
        self.top2 = 0 # index of top of deck 2 (lower index == upper card)
        self.draw_block = 0 # index of the lowest card in deck 2

        shuffle(self.cards)  # mixing all cards

    def draw(self):
        """
        drawing from (virtual) deck 1, automatically swaps deck 1 and deck 2 when deck 1 is empty
        (while keeping the top card of deck 2 as the top card of deck 2)
        :return: a card (the card on top of deck 1)
        """
        def swap_decks():
            """
            swaps deck 1 and deck 2
            :return: nothing
            """
            # TODO: ask about mixing of cards, do not do it automatically
            self.draw_block = self.top2 # deck 2 now consists of 1 card only, deck 1 is prolonged (by the rest of deck 2)
            # +: keeping cards in order
            self.mix() # mixing cards

        if self.top1 == self.draw_block: # deck 1 is empty
            if self.top1 != self.top2: # we'll just swap the decks
                swap_decks()
            else: # there's no card to be drawn
                raise RuntimeError("Not enough cards to draw")

        card = self.cards[self.top1] # the returned card
        self.top1 = (self.top1 - 1) % 32 # the top card of deck 1 is now the next card
        return card

    def put(self, card_id):
        """
        putting a card into deck 2 (on top of deck 2)
        :param card_id: card_id of the card that is being put
        :return: nothing
        """
        self.top2 = (self.top2 - 1) % 32 # new index
        self.cards[self.top2] = card_id # putting the card to this index

    def get_top_id(self):
        """
        :return: card_id of the top card of deck 2
        """
        return self.cards[self.top2]

    def mix(self):
        """
        a method that mixes all cards in decks (except for top2 - that one stays in deck2)
        WARNING: all mixed cards must be in deck 1 (except for top2) - otherwise results in error
        :return: nothing
        """
        if self.draw_block != self.top2: # not all card are in deck 1
            raise RuntimeError("there are more cards in deck 2")

        mixed_sequence = [] # card_ids that are being mixed
        if self.draw_block <= self.top1: # we do not need to go "over the end" of self.cards
            mixed_sequence.extend(self.cards[(self.draw_block + 1):self.top1+1]) # mixed deck 1
        else: # the end of deck 1 is "higher" than top1
            mixed_sequence.extend(self.cards[(self.draw_block+1):] + self.cards[:(self.top1+1)]) # mixed deck 1

        shuffle(mixed_sequence)
        self.cards[0] = self.cards[self.top2] # setting index 0's value to card_id of top of deck 2
        self.cards[1:(len(mixed_sequence)+1)] = mixed_sequence # copying mixed sequence (deck 1) back into self.cards

        self.top1 = len(mixed_sequence) # new index for top 1
        self.top2, self.draw_block = 0, 0 # adjusting

class PCPlayer:
    def __init__(self, player_id):
        self.player_id = player_id
        self.number_of_cards = 0
        self.suits = [0] * 8 #sum of suit_ids of player's cards with this value
        self.values = [0] * 4 #sum of value_ids of player's cards with this suit
        self.depth = 2
        self.best_suit_to_choose = 8 #recommendation made by the algorithm, used, when sb. asks this player to choose a suit

    def depth_search(self, used_value: int, used_suit: int, depth: int = None, speculating: bool = False) -> int:
        """
        using: linear reduction of used_value and used_suit
        :param used_value: the value of the card that the PC player wants to play, will serve as the top for the following DFS
        :param used_suit: the suit of the card that the PC player wants to play
        :param speculating: True trying to guess, what the user will play (False: using only this player's cards)
        :param depth: limited depth of DFS
        :return: evalution of the best path (not the path itself, because it will probably change)
        """
        if depth is None:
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

            if actual_depth > 0:
                #going through lists in DFS:

                best_path = 0

                if top_value != 7: #not a svrsek
                    #deleting from the lists:
                    suits_copy[top_value] -= (1 << top_suit)
                    values_copy[top_suit] -= (1 << top_value)

                    #we're not going through suits_copy[7] (svrsky) - would make no sense
                    value_addition = compute_addition(top_value)
                    for suit_id in bit_list_generator(suits_copy[top_value]):
                        best_path = max(best_path, search(top_value, suit_id, actual_depth - 1) + value_addition)

                else:
                    svrsky_count -= 1

                #used both for svrsky and non-svrsky:
                for value_id in bit_list_generator(values_copy[top_suit] & 0x7F): #not considering svrsky
                    best_path = max(best_path, search(value_id, top_suit, actual_depth - 1) + compute_addition(value_id))

                #trying a svrsek as the next card:
                if svrsky_count > 0:
                    svrsek_addition = compute_addition(7)
                    for suit in range(4):
                        best_path = max(best_path, search(7, suit, actual_depth - 1) + svrsek_addition)

                #returning to lists:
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

    def play(self, top_card_id, opponent_card_number):
        """
        3 layers of play:
            1st - the user has < than 3 cards => this player tries to play sedma first (or eso/svrsek) (not considering other cards)
            2nd - the user has < than 4 cards => eso/sedma first, if it's tactical - it's the best evaluated path
            3rd - all other possibilities => eso/sedma last (keeping for worse times), but still evaluating the path
        :param top_card_id:
        :return: the played card
        """

        def go_through_values(fixed_suit: int, bit_mask: int = 0xFF):
            nonlocal best_path, best_value, best_suit
            for value in bit_list_generator(self.values[fixed_suit] & bit_mask):  #going through positions of ones
                possible_path = self.depth_search(value, fixed_suit) + compute_addition(value)
                if possible_path > best_path:
                    best_path = possible_path
                    best_value = value
                    best_suit = fixed_suit

        def go_through_suits(fixed_value: int, bit_mask: int = 0xFF):
            nonlocal best_path, best_value, best_suit
            for suit in bit_list_generator(self.suits[fixed_value] & bit_mask):  # going through positions of ones
                possible_path = self.depth_search(fixed_value, suit) + compute_addition(fixed_value)
                if possible_path > best_path:
                    best_path = possible_path
                    best_value = fixed_value
                    best_suit = suit

        top_value_index = bit_scan1(top_card_id & 0x0FF)
        top_suit_index = bit_scan1(top_card_id & 0xF00) - 8

        best_value = 8
        best_suit = 4
        best_path = 0

        if opponent_card_number < 3: #trying to use sedma or eso first (if not possible, we will use layer 2)

            #looking for a value matching top card's suit
            if self.values[top_suit_index] != 0x00:
                best_value, best_suit = next(bit_list_generator(self.values[top_suit_index])), top_suit_index

            if top_value_index < 2: #top card is eso or sedma
                if best_value == 0: #we have found a sedma (=> we're looking for other (better) cards of value sedma)
                    if top_value_index == 0: #our sedma may not be the only possible one
                        go_through_suits(0)

                elif self.suits[top_value_index] != 0x00: #we haven't found a sedma, but we can still find something useful (even sedma)
                    go_through_suits(top_value_index)

            if best_value < 2: #we have found either the best sedma or the best eso
                self.clear_card(best_suit, best_value)
                return compute_id(best_suit + 8, best_value)
            """
            else:
                we will use layer 2
                TODO: if 2 cards have the same path, consider speculating (if implemented)
            """

        elif opponent_card_number > 3: #layer 3 (the opponent has a lot of cards), trying not to use svrsek, sedma and eso
            # we're going through cards with the same suit (top card's suit):
            go_through_values(top_suit_index, 0x7C) # svrsek, eso, sedma not now

            if top_value_index > 2 and top_value_index != 7:
                # we're going through cards with the same value (top card's value) (if top value is not svrsek or eso or sedma)
                go_through_suits(top_value_index)

            if best_path > 1: #it makes sense to go this way
                self.clear_card(best_suit, best_value)
                return compute_id(best_suit + 8, best_value)


        #layer 2, we're evaluating according to results of depth search:
        best_value = 8
        best_suit = 4
        best_path = 0

        #we're going through cards with the same suit (top card's suit):
        go_through_values(top_suit_index, 0x7F)

        if top_value_index != 7: #we're going through cards with the same value (top card's value) (if top value is not svrsek)
            go_through_suits(top_value_index)

        #now svrsky:
        if self.suits[7] != 0x00: #there are some svrsky
            for suit in range(4):
                path = self.depth_search(7, suit) + compute_addition(7)
                if path > best_path:
                    best_path = path
                    best_value = 7
                    best_suit = bit_scan1(self.suits[7])
                    self.best_suit_to_choose = suit + 8

        self.clear_card(best_suit, best_value)
        return compute_id(best_suit + 8, best_value)

    def clear_card(self, suit_index, value_index):
        if value_index != 8:
            self.suits[value_index] -= (1 << suit_index)
            self.values[suit_index] -= (1 << value_index)
            self.number_of_cards -= 1

    def draw_card(self, card_id):
        self.number_of_cards += 1
        value_id = card_id & 0x0FF
        suit_id_reduction = card_id >> 8
        self.values[bit_scan1(suit_id_reduction)] |= value_id
        self.suits[bit_scan1(value_id)] |= suit_id_reduction

    def defend(self, top_card_id):
        value_id_index = bit_scan1(top_card_id)
        suit_id_index = 0

        best_path = 0
        for suit in bit_list_generator(self.suits[value_id_index]):
            actual_path = self.depth_search(value_id_index, suit) + compute_addition(value_id_index)
            if actual_path > best_path:
                best_path = actual_path
                suit_id_index = suit

        if best_path > 0:
            self.clear_card(suit_id_index, value_id_index)
            return compute_id(suit_id_index + 8, value_id_index)
        else: #no card with this value_id
            return 4352

    def ask_about_svrsek(self):
        return compute_id(self.best_suit_to_choose, 7)