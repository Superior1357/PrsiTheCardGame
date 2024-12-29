class Graphics_Interface:
    def __init__(self):
        self.card_list = []
    def input_prompt(self):
        res = int(input().strip())
        return res
    def incorrect_input(self):
        """
        tells the player that the input was incorrect (e.g a card's border turns red)
        """
        pass
    def draw_card(self, card_id):
        pass

    def change_top(self, card_id):
        pass

    def remove_card(self, card_id):
        pass
    def what_suit_for_svrsek(self):
        pass