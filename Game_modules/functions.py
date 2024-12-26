def card_matches(top_card_id, checked_card_id):
    if checked_card_id == 32 or (checked_card_id % 4 == top_card_id % 4) or (checked_card_id // 4 == top_card_id // 4):
        return True
    else:
        return False

def compute_id(suit_id_log, value_id_log):
    return (1 << suit_id_log) | value_id_log