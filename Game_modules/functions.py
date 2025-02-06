from gmpy2 import bit_scan1 # bit_scan1 finds the LSb of value 1 in a sequence of bits (or a number written in bin)

#functions:
def card_matches(top_card_id: int, checked_card_id: int) -> bool:
    """
    checks if it's possible to play checked_card after top_card (4352 possible to play after any card)
    (according to rules of prsi)
    :param top_card_id: top card's id
    :param checked_card_id: card that we want to place on top_card
    :return: True <=> when it's possible to play checked_card after top_card
    """
    if checked_card_id == 4352 or (checked_card_id & 0x0FF == 0x080) or (checked_card_id & 0x0FF) == (top_card_id & 0x0FF) \
        or (checked_card_id & 0xF00) == (top_card_id & 0xF00): # value or suit matches or checked_card_id = 4352
        return True
    else: # playing this card would disobey the rules
        return False

def compute_id(suit_linear: int, value_linear: int) -> int:
    """
    computes card id of card with these value and suit (from their linear_ids)
    :param suit_linear: linear id of a suit
    :param value_linear: linear id of a value
    :return: card_id with these value and suit
    """
    return (1 << suit_linear) | (1 << value_linear)

def compute_linear_id(card_id: int) -> int:
    """
    :param card_id: card_id that we want to convert into linear_card_id
    :return: linear_card_id of a card
    """
    value_reduced = bit_scan1(card_id)
    suit_reduced = bit_scan1(card_id >> 8)
    return suit_reduced * 8 + value_reduced

def compute_addition(linear_value: int) -> float:
    """
    evaluates a card
    :param linear_value: linear (reduced) value_id of a card
    :return: 3 for sedma, 2 for eso, 1 for other cards
    """
    #TODO: set the following constants statistically
    if linear_value < 2:  # eso or sedma
        if linear_value == 0:  # sedma
            return 3.0
        else:  # eso
            return 2.0
    else:  # granting no additional bonus
        if linear_value == 7: # for svrsek, the player suffers a bit (because he lost a card that helps him)
            return 0.9
        else: # for any other card
            return 1.0

def return_value(reduced_value_id: int) -> str:
    """
    :return: value in human language (corresponding to reduced)
    """
    values = ["VII", "eso", "spodek", "kral", "VIII", "IX", "X", "svrsek", "nic"]
    return values[reduced_value_id]

def return_suit(reduced_suit_id: int) -> str:
    """
    :return: suit in human language (corresponding to reduced_id)
    """
    suits = ["srdce", "zalud", "list", "kule", "nic"]
    return suits[reduced_suit_id]

def return_suit_value(card_id: int) -> str:
    """
    :return: value and suit of a card in human language (corresponding to card_id) in a single string
    format: "suit: {suit} | value: {value}"
    """
    return f"suit: {return_suit(bit_scan1(card_id & 0xF00)-8)} | value: {return_value(bit_scan1(card_id))}"

def print_suit_value(card_id: int) -> None:
    #prints card's suit and value (result of return_suit_value())
    print(return_suit_value(card_id), end = "")

#generators:
def bit_list_generator(bit_list: int):
    """
    :param bit_list: list implemented in bits (e.g. suits or values in class PCPlayer)
    :return: iterates through all positions of ones in bit_list (from LSb to MSb) (equivalent to reduced suit or reduced value id)
    """
    actual_position = bit_scan1(bit_list)
    while actual_position is not None: #if bit_scan1 returnes None, then there are no more positions of value 1 (from certain position)
        yield actual_position
        actual_position = bit_scan1(bit_list, actual_position + 1) #looking for the next position