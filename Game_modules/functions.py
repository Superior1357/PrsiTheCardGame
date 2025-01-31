from importlib.metadata import pass_none

import gmpy2
from gmpy2 import bit_scan1
def card_matches(top_card_id, checked_card_id):
    if checked_card_id == 4352 or (checked_card_id & 0x0FF == 0x080) or (checked_card_id & 0x0FF) == (top_card_id & 0x0FF) \
        or (checked_card_id & 0xF00) == (top_card_id & 0xF00):
        return True
    else:
        return False

def compute_id(suit_id_log, value_id_log):
    return (1 << suit_id_log) | (1 << value_id_log)

def compute_linear_id(bit_id):
    value_id_log = gmpy2.bit_scan1(bit_id)
    suit_id_log = gmpy2.bit_scan1(bit_id >> 8)
    return suit_id_log * 8 + value_id_log

def bit_list_generator(bit_list):
    """
    :param bit_list: list implemented in bits
    :return: all positions of 1 (of ids) - (their reduced linear forms)
    """
    actual_id = bit_scan1(bit_list)
    while actual_id is not None: #not None
        yield actual_id
        actual_id = bit_scan1(bit_list, actual_id + 1)


def compute_addition(value):
    """
    :param value: value of a card
    :return: 3 for sedma, 2 for eso, 1 for other cards
    """
    if value < 2:  # eso or sedma
        if value == 0:  # sedma
            return 3
        else:  # eso
            return 2
    else:  # granting no additional bonus
        return 1


def print_suit_value(card_id):
    suits = [None, None, None, None, None, None, None, None, "srdce", "zalud", "list", "kule"]
    values = ["VII", "eso", "spodek", "kral", "VIII", "IX", "X", "svrsek"]
    print("suit: ", suits[gmpy2.bit_scan1(card_id & 0xF00)], "| value: ", values[gmpy2.bit_scan1(card_id & 0x0FF)], end="")

def return_value(linear_value_id):
    values = ["VII", "eso", "spodek", "kral", "VIII", "IX", "X", "svrsek", "nic"]
    return values[linear_value_id]

def return_suit(reduced_suit_id):
    suits = ["srdce", "zalud", "list", "kule", "nic"]
    return suits[reduced_suit_id]



def return_suit_value(card_id):
    suits = [None, None, None, None, None, None, None, None, "srdce", "zalud", "list", "kule", "nic"]
    values = ["VII", "eso", "spodek", "kral", "VIII", "IX", "X", "svrsek", "nic"]
    return f"suit: {suits[gmpy2.bit_scan1(card_id & 0xF00)]} | value: {values[gmpy2.bit_scan1(card_id & 0x0FF)]}"