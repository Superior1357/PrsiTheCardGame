#TODO: implement arrays instead of lists (Deck.cards)
from Game_modules.functions import * # see Game_modules.functions
from gmpy2 import bit_scan1 as bit_scan1 # bit_scan1 finds the LSb of value 1 in a sequence of bits
from random import shuffle # shuffles values in a list (used for card mixing)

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
        self.cards = [compute_id(suit_log, value_log) for suit_log in range(8, 12)
                      for value_log in range(8)] # list holding the card_ids

        self.top1 = 31 # index of top of deck 1 (higher index == upper card)
        self.top2 = 0 # index of top of deck 2 (lower index == upper card)
        self.draw_block = 0 # index of the lowest card in deck 2

        shuffle(self.cards)  # mixing all cards

    def draw(self) -> int:
        """
        drawing from (virtual) deck 1, automatically swaps deck 1 and deck 2 when deck 1 is empty
        (while keeping the top card of deck 2 as the top card of deck 2)
        :return: a card (the card on top of deck 1)
        """
        def swap_decks() -> None:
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

    def put(self, card_id: int) -> None:
        """
        putting a card into deck 2 (on top of deck 2)
        :param card_id: card_id of the card that is being put
        :return: nothing
        """
        self.top2 = (self.top2 - 1) % 32 # new index
        self.cards[self.top2] = card_id # putting the card to this index

    def get_top_id(self) -> int:
        """
        :return: card_id of the top card of deck 2
        """
        return self.cards[self.top2]

    def mix(self) -> None:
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
    def __init__(self, player_id: int):
        """
        :param player_id: identifier of the player
        """
        self.player_id = player_id

        self.number_of_cards = 0 #number of cards in the player's deck
        self.suits = [0] * 8 # indexed by reduced_value_id, suits[reduced_id] == sum of (suit_ids >> 8) of player's cards with this value
        self.values = [0] * 4 # indexed by reduced_suit_id, values[reduced_id] == sum of value_ids of player's cards with this suit

        self.depth_factor = 0.8 # result in every depth is going to be multiplied by this constant (so that results are more accurate)
        self.depth = 2 # maximum depth of DFS in depth_search (0 == immediately returning 0, no depth search)
        self.best_suit_to_choose = 12 # linear_id, recommendation made by the algorithm,
        # used, when sb. asks this player to choose a suit

    def depth_search(self, used_value: int, used_suit: int, depth: int = None,
                     depth_factor = None ,speculating: bool = False) -> float:
        """
        computes the best evaluated path (accroding to results of function compute_addition from Game_modules.functions)
        if the player uses the card corresponding to used_suit and used_depth, measures up to a certain depth
        :param used_value: reduced_id, the value of the card that the PC player wants to play,
        will serve as the top for the following DFS
        :param used_suit: reduced_id, the suit of the card that the PC player wants to play,(also TOP of DFS)
        :param speculating: True: trying to guess, what the user will play (False: using only this player's cards) NOT implemented
        :param depth_factor: returned value in every depth is going to be multiplied by this constant
        :param depth: limited depth of DFS
        :return: evaluation of the best (highest evaluated) path (not the path itself, because it will probably change)
        """
        #TODO: the program could remember the best possible path for every card in his deck (could save some time)
        if depth is None: depth = self.depth # assigning, if it has not been assigned at function call
        if depth_factor is None: depth_factor = self.depth_factor

        suits_copy = self.suits.copy() # making a copy of these lists, which are safe to change (and manipulate)
        values_copy = self.values.copy()

        svrsky_count = 0 # how many cards of value svrsek this player has
        for _ in bit_list_generator(suits_copy[7]): #adding all svrsky (we do not disguintish svrsky)
            svrsky_count += 1

        def search(top_value: int, top_suit: int, actual_depth: int) -> float:
            """
            recursive function, looking for the best evaluated path up to depth actual_depth)
            :param top_value: reduced_id of the current (possible) top card
            :param top_suit: reduced_id -||-
            :param actual_depth: the depth we're in
            :return: evaluated path (which consists of the best combination of cards with the best evaluation)
            """
            nonlocal suits_copy, values_copy, svrsky_count, depth_factor

            if actual_depth > 0:
                # going through lists in DFS:

                best_path = 0.0 #evaluation of the current best path (from all possible cards at this level)

                if top_value != 7: # current top value is not a svrsek - gone through separately later
                    # deleting current top card id from the lists:
                    suits_copy[top_value] -= (1 << top_suit)
                    values_copy[top_suit] -= (1 << top_value)

                    # we're not going through suits_copy[7] (svrsky) - would make no sense
                    value_addition = compute_addition(top_value)
                    # looking for card matching top card's value:
                    for suit_id in bit_list_generator(suits_copy[top_value]):
                        best_path = max(best_path, search(top_value, suit_id, actual_depth - 1) + value_addition)
                        # we're looking for the best evaluated path, that's why max of these 2

                else: # the top value is svrsek
                    svrsky_count -= 1

                # used both for top card value svrsky and non-svrsky, looking for a card matching top card's suit:
                for value_id in bit_list_generator(values_copy[top_suit] & 0x7F): # not considering svrsky
                    best_path = max(best_path, search(value_id, top_suit, actual_depth - 1) + compute_addition(
                        value_id))

                # trying a svrsek as the next card:
                if svrsky_count > 0:
                    svrsek_addition = compute_addition(7)
                    for suit in range(4): # trying all possible suits (since it's a svrsek)
                        best_path = max(best_path, search(7, suit, actual_depth - 1) + svrsek_addition)

                # returning current top card to lists (it was placed at previous level. can be then used again):
                if top_value != 7:
                    suits_copy[top_value] |= (1 << top_suit)
                    values_copy[top_suit] |= (1 << top_value)
                else:
                    svrsky_count += 1

                return best_path * depth_factor # the depth of this call has to be considered

            else: # actual_depth = 0, the end
                return 0.0

        if not speculating: # we're just going through this player's cards
            return search(used_value, used_suit, depth) #returning th value of the best path for this top card value, suit

    def play(self, top_card_id: int, opponent_card_number: int) -> int:
        """
        used when eso and sedma haven't just been played against this player
        3 layers of play:
            1st - the user has < than 3 cards => this player tries to play sedma (or eso) first (prioritizing sedma over eso),
            if not possible, trying layer 2
            2nd - the user has < than 4 cards => playing according to the best evaluated path
            3rd - all other possibilities => eso/sedma last (keeping for worse times), but still evaluating the path, \
            if it is not possible or best_value == 1, we use layer 2
        :param top_card_id: current card_id of card on top of deck 2
        :return: the card_id that the player is playing or 4352
        """

        def go_through_values(fixed_suit: int, bit_mask: int = 0xFF) -> None:
            """
            could change best_path, best_value, best_suit
            finding the best card in player's deck corresponding to top card's suit (fixed_suit)
            :param fixed_suit: we're looking for cards matching this suit (reduced_id)
            :param bit_mask: what values to consider and what not
            :return: the best card matching fixed_suit to be played now (considering bit_mask)
            """
            nonlocal best_path, best_value, best_suit #these are changed !!!
            for value in bit_list_generator(self.values[fixed_suit] & bit_mask):  #going through reduced_ids of possible card
                possible_path = self.depth_search(value, fixed_suit) + compute_addition(
                    value)  #the best path if we choose this card
                if possible_path > best_path: #possible path is better
                    best_path = possible_path
                    #this card might be the best choice:
                    best_value = value
                    best_suit = fixed_suit

        def go_through_suits(fixed_value: int, bit_mask: int = 0xFF) -> None:
            """
            going through all cards (considering bit_mask) in player's deck corresponding to top card's value (fixed_value)
            everything similar to go_through_values, for further info, see go_through_values
            :param fixed_value: (reduced_id)
            :param bit_mask: -||-
            :return: -||- matching fixed_value -||-
            """
            nonlocal best_path, best_value, best_suit
            for suit in bit_list_generator(self.suits[fixed_value] & bit_mask):  # going through reduced id's of suits
                possible_path = self.depth_search(fixed_value, suit) + compute_addition(fixed_value)
                if possible_path > best_path:
                    best_path = possible_path
                    best_value = fixed_value
                    best_suit = suit

        # reduced_linear id (equivalent to indexes in self.suits and self.values):
        top_value_index = bit_scan1(top_card_id & 0x0FF)
        top_suit_index = bit_scan1(top_card_id & 0xF00) - 8

        # the current best we have found (by default nothing):
        best_value = 8
        best_suit = 4
        best_path = 0.0

        if opponent_card_number < 3: # layer 1, trying to use sedma (or eso) first (if not possible, we will use layer 2)

            # firstly, we're looking for the best value matching top card's suit:
            if self.values[top_suit_index] != 0x00:
                best_value, best_suit = next(bit_list_generator(self.values[top_suit_index])), top_suit_index

            # secondly, looking for value matching top card's value (if top card's value is eso or sedma)
            if top_value_index < 2: #top card is eso or sedma
                if best_value == 0: #we have found a sedma (=> we're looking for other (better) cards of value sedma)
                    if top_value_index == 0: #our sedma may not be the only possible one
                        go_through_suits(0)

                elif self.suits[top_value_index] != 0x00: #we haven't found a sedma, but we can still find something useful
                    go_through_suits(top_value_index) # looking for cards corresponding to top_value_index

            if best_value < 2: #we have found the best sedma (or the best eso)
                self.clear_card(best_suit, best_value)
                return compute_id(best_suit + 8, best_value)
            """
            else:
                we will use layer 2
                TODO: if 2 cards have the same path evaluation, consider speculating (if implemented)
            """

        elif opponent_card_number > 3: #layer 3 (the opponent has a lot of cards), trying not to use svrsek, sedma and eso
            # we're going through cards with the same suit (top card's suit):
            go_through_values(top_suit_index, 0x7C) # svrsek, eso, sedma excluded (by bitmask)

            if top_value_index > 2 and top_value_index != 7:
                # we're going through cards with the same value (top card's value) (if top value is not svrsek or eso or sedma)
                go_through_suits(top_value_index)

            if best_path > 1.0: #it makes sense to be satisfied with our result
                self.clear_card(best_suit, best_value)
                return compute_id(best_suit + 8, best_value)


        # layer 2, we're evaluating according to results of depth search:
        # resetting these variables:
        best_value = 8
        best_suit = 4
        best_path = 0.0

        #we're going through cards with the same suit (top card's suit):
        go_through_values(top_suit_index, 0x7F) #srvsek excluded

        if top_value_index != 7: #we're going through cards with the same value (top card's value) (if top value is not svrsek)
            go_through_suits(top_value_index)

        #now svrsky (the only part that considers them, used as the last option):
        if self.suits[7] != 0x00: #there are some svrsky
            for suit in range(4): #we're considering all 4 possibilities and trying to find the best path
                path = self.depth_search(7, suit) + compute_addition(7)
                if path > best_path:
                    best_path = path
                    best_value = 7
                    best_suit = bit_scan1(self.suits[7])
                    self.best_suit_to_choose = suit + 8 # the player will be asked to choose a suit,

        self.clear_card(best_suit, best_value)  # deleting from player's deck
        return compute_id(best_suit + 8, best_value)  # returning card_id

    def clear_card(self, reduced_suit: int, reduced_value: int) -> None:
        """
        clear a card from player's deck' (self. suits and values), doesn't control if a card really is in player's deck
        :param reduced_suit: of cleared card
        :param reduced_value: of clared card
        :return: nothing
        """
        if reduced_value != 8: #the card exists (it is not "no card")
            self.suits[reduced_value] -= (1 << reduced_suit)
            self.values[reduced_suit] -= (1 << reduced_value)
            self.number_of_cards -= 1

    def draw_card(self, card_id: int) -> None:
        """
        adds card to player's deck
        :param card_id: add card with card_id to player's deck (self. suits and values)
        :return: nothing
        """
        self.number_of_cards += 1
        value_id = card_id & 0x0FF
        # bit_scan1(value_id) == linear_value, bit_scan1(card_id >> 8) == reduced_suit:
        self.values[bit_scan1(card_id >> 8)] |= value_id
        self.suits[bit_scan1(value_id)] |= card_id >> 8

    def defend(self, top_card_id: int) -> int:
        """
        for more detailed documentation see self.play (its functions)
        used when sedma or eso has just been used against this player
        :param top_card_id: the card on top of deck 2 (sedma or eso)
        :return: card_id of card that this player is going to use or 4352
        """
        value_id_reduced = bit_scan1(top_card_id)
        suit_id_reduced = 5

        best_path = 0.0
        for suit in bit_list_generator(self.suits[value_id_reduced]): #going through all cards with value_id_reduced
            actual_path = self.depth_search(value_id_reduced, suit) + compute_addition(value_id_reduced)
            if actual_path > best_path:
                best_path = actual_path
                suit_id_reduced = suit

        if best_path > 0: #we have found a card with the same value (and it's the best choice)
            self.clear_card(suit_id_reduced, value_id_reduced)
            return compute_id(suit_id_reduced + 8, value_id_reduced)
        else: #no card with this value_id
            return 4352

    def ask_about_svrsek(self) -> int:
        """
        this player has just used svrsek, he's supposed to choose a suit (self.best_suit_to_choose)
        :return: card_id of svrsek of desired suit
        """
        return compute_id(self.best_suit_to_choose, 7)