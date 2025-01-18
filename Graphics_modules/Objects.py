from gmpy2 import bit_scan1

from Game_modules.functions import print_suit_value, compute_linear_id, compute_id, card_matches
from PIL import Image, ImageTk
from Graphics_modules.functions import *
from functools import partial
from time import time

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


class ImgAchiever:
    def __init__(self, pics_path, x_size, y_size, back_name = "back.png", pics_format = ".jpg"):
        self.images = [
            ImageTk.PhotoImage(Image.open(pics_path + "/" + str(1 << (8 + j)) + "/" + str(1 << i) + pics_format).resize((x_size, y_size))) \
            for j in range(4) for i in range(8)
    ]
        self.images.append(ImageTk.PhotoImage(Image.open(pics_path + "/" + back_name).resize((x_size, y_size)))) #adding back of cards

    def get_image(self, bit_id = 0x00, linear_id = 0):
        if linear_id != 0:
            return self.images[linear_id]
        else:
            return self.images[compute_linear_id(bit_id)]

    def get_back(self):
        return self.images[32]

class TkinterGUI1:
    def __init__(self, opponent, card_decks, img_achiever, root, tkin, screen_width, screen_height, x_border = 0, y_border = 0):
        #gui variables:
        self.img_achiever = img_achiever
        self.root = root
        self.x_border = x_border
        self.y_border = y_border
        self.screen_width = screen_width
        self.screen_height = screen_height
        suit = ["srdce", "zaludy", "listy", "kule"]
        self.card_buttons = [tkin.Button(root, command = partial(self.choose_card,1 << i)) for i in range(8)]
        self.top_card_button = tkin.Button(root, command = self.put_card)
        self.draw_button = tkin.Button(root, image = img_achiever.get_back(), command = self.draw_card)
        self.pass_button = tkin.Button(root, text = "pass", command = self.pass_eso)
        self.info_frame = tkin.Label(root)
        self.player_cards = [0x000] * 4 #for every suit: which values the player has
        self.change_buttons = [
            tkin.Button(root, text=suit[i], command=partial(self.change_shown_suit,(1 << (8 + i)))) \
            for i in range(4)
        ]

        self.minimal_delay = 1 #in seconds, at least how much time should it take the opponent to play his cards
        self.current_suit = 0x000
        self.selected_card = None
        self.input_needed = True #False if the player is supposed to do nothing
        self.tasks_pending = 0x00 #which proccesses are on go, if 0, then the player is not obliged to do anything particular
        #TODO: implement a label that tells the player what he's supposed to do
        #game variables:
        self.opponent = opponent
        self.card_decks = card_decks
        self.top_card = self.card_decks.get_top_id()
        self.cards_to_draw = 4
        self.defending = False

        self.draw_button.place(x= compute_x(4, x_border, screen_width), y=compute_y_center(y_border, screen_height))
        self.top_card_button.config(image=img_achiever.get_image(self.top_card))
        self.top_card_button.place(x = compute_x(3, x_border, screen_width), y = compute_y_center(y_border, screen_height))

        for i in range(4):
            self.change_buttons[i].place(x = 70*i, y = compute_y_center(y_border, screen_height))

        #TODO: implement a popup window that starts the run, which will do the rest
    def change_shown_suit(self, suit):
        """
        proccess_id not needed, probably!!!
        shows desired suits
        :param suit: desired suit (NOT log, really suit)
        :return:
        """
        #TODO: check, if there are no bugs
        if self.tasks_pending & 0x01 == 0x00: #the player is currently not drawing a card
            self.unchoose_card() #input provided is not actual anymore
            suit_linear = bit_scan1(suit >> 8)
            cards = self.player_cards[suit_linear]
            for i in range(8):
                button = self.card_buttons[i]
                if cards & (1 << i) != 0x00:
                    button.config(image=self.img_achiever.get_image(bit_id= suit | (1 << i)))
                    button.place(x=compute_x(i, self.x_border, self.screen_width), y=compute_y_down(self.y_border, self.screen_height))
                else:
                    button.place_forget()

            self.current_suit = suit
            self.root.update_idletasks()  # to refresh all the cards

    def pass_eso(self):
        """
        if eso is played against me and I don't want to do anything.
        :return:
        """
        self.tasks_pending &= 0xFA #getting_rid_of_eso
        self.defending = False
        self.pass_button.place_forget()
        self.opponent_play(self)


    def choose_card(self, value):
        """
        :param value: card of which value has been chosen
        :return: could mark a card as selected, changes self.selected_card to this card's id
        """
        self.selected_card = self.current_suit | value

    def unchoose_card(self):
        self.selected_card = None

    def popup_info(self, what):
        """
        ask the player about sth - choosing suit for svrsek, passing while not having an eso
        :return:
        """
        self.tasks_pending |= 0x20
        self.info_frame.config(text = what)
        self.info_frame.place(x=compute_x(3, self.x_border, self.screen_width), y=compute_y_center(self.y_border, self.screen_height))
        self.root.update_idletasks()




    def put_card(self):
        """
        check if it's legal to use the self.selected_card, use it, or warn the player
        :return: True if successful, False if not
        """
        card = self.selected_card
        if card:
            #add sth. like check_on_choice (viz. main.py!!!)
            self.unchoose_card()
            if self.input_needed and self.tasks_pending & 0xFB == 0x00: #eso or nothing else
                if not self.defending:
                    if card_matches(self.top_card, card):
                        self.put_and_set(card, player = self)
                    """
                    else:
                        print("worng input")
                    """
                else:
                    if card & 0x0FF == self.top_card & 0x0FF and self.tasks_pending & 0x02 == 0x00: #the player is not supposed to draw several cards
                        self.put_and_set(card, player = self)
                    """
                    else:
                        print("wrong input, defending")
                    """
        else:
            pass #could add sth. like "please, choose a card"


    def put_and_set(self, card_id, player):
        """
        insert card to decks and delete from gui, change values and let the opponent play
        :param card_id:
        :param player: who is putting the card
        :return:
        """
        self.input_needed = False
        self.tasks_pending = self.tasks_pending | 0x08 #0x08 == putting a card

        self.card_decks.put(card_id)
        self.top_card = card_id

        self.top_card_button.config(image = self.img_achiever.get_image(bit_id= card_id))


        # TODO: esa, svrsky, poresit
        value = card_id & 0x0FF

        if player == self:
            linear_suit = bit_scan1(card_id >> 8)
            self.player_cards[linear_suit] -= value #getting rid of this card
            self.change_shown_suit(card_id & 0xF00)

        if value <= 2: #eso or sedma
            self.defending = True
            if value == 0x001:
                self.cards_to_draw += 2
            else:
                self.tasks_pending |= 0x04
                if player is not self:
                    self.pass_button.place(x = 100, y = 100)
                    self.root.update_idletasks()
                else: #the player is the opponent
                    self.pass_button.place_forget()

        elif value == 0x080: #svrsek
            pass #TODO: ask the player

        self.tasks_pending &= 0xF7 #putting of card ended
        self.opponent_play(player)

    def opponent_play(self, player):
        """

        :param player: the player who has just played
        :return:
        """
        def compute_wait(t0, t1, minimal = self.minimal_delay):
            difference = t1 - t0
            if difference < minimal:
                return int((minimal - difference) * 1000) #in miliseconds
            else:
                return 0


        if player == self: #let the opponent play!
            self.input_needed = False
            t0 = time()
            if not self.defending:
                result = self.opponent.play(self.top_card)
                delay = compute_wait(t0, time())
                if result != 4352:
                    self.root.after(delay, partial(self.put_and_set, result, player = self.opponent))
                else:
                    self.root.after(delay//4,partial(self.opponent.draw_card, self.card_decks.draw()))

                    self.opponent_play(self.opponent)
            else: #defending
                result = self.opponent.defend(self.top_card)
                if result != 4352:
                    delay = compute_wait(t0, time())
                    self.root.after(delay, partial(self.put_and_set, result, player = self.opponent))
                else:
                    self.defending = False
                    if self.tasks_pending & 0x04 != 0x00: #it's eso
                        self.tasks_pending &= 0xFA
                    else: #it's 7
                        delay = self.minimal_delay * 1000 // 4
                        for _ in range(self.cards_to_draw):
                            self.root.after(delay, partial(self.opponent.draw_card, self.card_decks.draw()))
                        self.cards_to_draw = 0

                    self.opponent_play(self.opponent)
        else: #the self.opponent has just played
            if self.opponent.number_of_cards > 0:
                self.input_needed = True
            else: #the opponent has won
                self.popup_info("the opponent has won :(")



    def draw_card(self):
        """
        the player draw wants to draw a card:
        show the card on the top, then make him click again (so that he knows what he got)
        """
        if self.tasks_pending & 0x01 == 0x00:
            if self.input_needed and self.tasks_pending & 0x04 == 0x00: #let's 4 be eso
                self.unchoose_card()
                card = self.card_decks.draw()
                suit_linear = bit_scan1(card >> 8)
                self.draw_button.config(image=self.img_achiever.get_image(bit_id= card))
                self.change_shown_suit(card & 0xF00)
                self.tasks_pending |= 0x01
                self.player_cards[suit_linear] |= (card & 0x0FF)

        else: #the player has clicked the button again, let's update
            self.draw_button.config(image=self.img_achiever.get_back())
            self.tasks_pending &= 0xFE
            if self.cards_to_draw > 0:
                self.tasks_pending |= 0x02
                self.cards_to_draw -= 1
                if self.cards_to_draw == 0: #kdyz bude jen 1, odstranime self.tasks =0X02
                    self.tasks_pending &= 0xED #getting rid of beggining or self.tasks =0x02
                    self.defending = False

            self.change_shown_suit(self.current_suit)
            if self.cards_to_draw == 0:
                self.opponent_play(self)

    def run(self):
        """
        the beggining of game - every player is drawing four cards
        run after clicking on the popup window at the beggining of the game
        also specifying, who's starting
        :return:
        """
        self.tasks_pending |= 0x10 #the beginning
        for _ in range(4):
            self.opponent.draw_card(self.card_decks.draw())

    def mainloop(self):
        self.run()
        self.root.mainloop()

