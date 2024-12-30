from Game_modules.functions import print_suit_value
import tkinter

"""
GUI should at least contain an implementation of the following functions:
    card_input_prompt
    incorrect_input
    add_card
    remove_card
    update_top_card
    ask_about - e.g. what svrsek, to mix or not to mix the cards?
"""
class Primitive_Graphics_Interface:
    def __init__(self):
        self.card_list = []
    def input_prompt(self):
        print("tvoje karty: ", end = "")
        for card_id in self.card_list:
            print_suit_value(card_id)
            print(" -- ", end="")
        print("")
        res = int(input("Jakou vyberes?").strip())
        if res == 4352:
            return 4352
        else:
            return self.card_list[res]
    def incorrect_input(self):
        """
        tells the player that the input was incorrect (e.g a card's border turns red)
        """
        print("wrong input")
    def draw_card(self, card_id):
        self.card_list.append(card_id)

    def change_top(self, card_id):
        pass

    def remove_card(self, card_id):
        self.card_list.remove(card_id)

    def what_suit_for_svrsek(self):
        return int(input("jaky chcete suit?").strip())

class Graphical_Interface:
    def card_input_prompt(self):
        pass

    def incorrect_input(self):
        pass

    def add_card(self, card_id):
        pass

    def remove_card(self, confirmation = True):
        """
        :param confirmation: if it's allowed to remove the last card that the player tried to put
        """
        pass

    def update_top_card(self, card_id):
        pass

    def ask_about(self, question):
        """
        :param question: what kind of input we want to ask about - e.g what svrsek
        :return: answer from the player
        """
        pass
