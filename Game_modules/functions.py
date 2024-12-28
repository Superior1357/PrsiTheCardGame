def card_matches(top_card_id, checked_card_id):
    if checked_card_id == 4352 or (checked_card_id & 0x0FF) == (top_card_id & 0x0FF) \
        or (checked_card_id & 0xF00) == (top_card_id & 0xF00):
        return True
    else:
        return False

def compute_id(suit_id_log, value_id_log):
    return (1 << suit_id_log) | (1 << value_id_log)