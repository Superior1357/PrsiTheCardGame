def card_matches(top_card_id, checked_card_id):
    if checked_card_id == 32 or (checked_card_id % 4 == top_card_id % 4) or (checked_card_id // 4 == top_card_id // 4):
        return True
    else:
        return False

def compute_id(suit_id, value_id):
    return value_id * 4 + suit_id