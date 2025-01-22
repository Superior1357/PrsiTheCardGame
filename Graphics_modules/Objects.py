from gmpy2 import bit_scan1

from Game_modules.functions import print_suit_value, compute_linear_id, compute_id, card_matches
from PIL import Image, ImageTk
from Graphics_modules.functions import *
from functools import partial
from time import time
from random import randint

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
        def toss_a_coin(value):
            result = randint(0, 1)
            if result == value:
                self.info_label.config(text="You are on turn!\nPlease, draw 4 cards")
                self.user_starting = True
            else:
                self.info_label.config(text="Your opponent is on turn :(\nPlease, draw 4 cards")
                self.user_starting = False
            for i in range(1, 4, 2):
                self.frame_buttons[i].place_forget()
            self.frame_buttons[4].config(command = self.info_frame.place_forget)
            self.frame_buttons[4].place(x=compute_x_frame(4, screen_width // 4), y=compute_y_down(0, screen_height // 3))
            self.tasks_pending &= 0xEF
            self.tasks_pending |= 0x20


        #gui variables:
        self.img_achiever = img_achiever
        self.root = root
        self.x_border = x_border
        self.y_border = y_border
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.suits = ["srdce", "zaludy", "listy", "kule"]
        heads_tails = ["heads", "tails", "OK, let's play!"]
        self.svrsek_buttons_texts = ["srdce", "zaludy","listy", "kule", "OK, let's play"]
        self.label_texts = ["Please, choose either heads or tails", "Please, choose a suit"]

        self.card_buttons = [tkin.Button(root, command = partial(self.choose_card,1 << i)) for i in range(8)]
        self.top_card_button = tkin.Button(root, command = self.put_card)
        self.draw_button = tkin.Button(root, image = img_achiever.get_back(), command = self.draw_card)
        self.pass_button = tkin.Button(root, text = "pass", command = self.pass_eso)

        self.opponent_cards = [tkin.Label(self.root, image = self.img_achiever.get_back()) for _ in range(8)]
        self.opponent_cards_number = 0

        self.info_frame = tkin.Frame(root, bg="lightblue", height = screen_height//3, width = screen_width//4)
        self.info_label = tkin.Label(self.info_frame, text = self.label_texts[0])
        self.frame_buttons = [tkin.Button(self.info_frame, text = self.svrsek_buttons_texts[i], command = partial(self.tell_suit, i)) for i in range(5)]

        self.info_label.place(relx=0.5, rely=0.5, anchor="center")
        self.frame_buttons[1].config(text = heads_tails[0], command = partial(toss_a_coin,0))
        self.frame_buttons[1].place(x=compute_x_frame(1, screen_width // 4), y=compute_y_down(0,screen_height//3))
        self.frame_buttons[3].config(text = heads_tails[1], command = partial(toss_a_coin,1))
        self.frame_buttons[3].place(x=compute_x_frame(3, screen_width // 4), y=compute_y_down(0, screen_height // 3))

        self.player_cards = [0x000] * 4 #for every suit: which values the player has
        self.change_buttons = [
            tkin.Button(root, text=self.suits[i], command=partial(self.change_shown_suit,(1 << (8 + i)))) \
            for i in range(4)
        ]

        self.minimal_delay = 1 #in seconds, at least how much time should it take the opponent to play his cards
        self.user_starting = True
        self.current_suit = 0x000
        self.selected_card = None
        self.input_needed = True #False if the player is supposed to do nothing
        self.tasks_pending = 0x00 #which proccesses are on go, if 0, then the player is not obliged to do anything particular
        #TODO: implement a label that tells the player what he's supposed to do
        #game variables:
        self.opponent = opponent
        self.card_decks = card_decks
        self.top_card = self.card_decks.get_top_id() #top_card is only showed
        self.actual_card = self.top_card #actual_card is the played one
        self.actual_suit_icon = tkin.Label(text = self.suits[bit_scan1(self.actual_card >> 8)])
        self.cards_to_draw = 4
        self.defending = False

        self.actual_suit_icon.place(x = compute_x(6, self.x_border, self.screen_width), y=compute_y_center(self.y_border, self.screen_height))

        self.draw_button.place(x= compute_x(4, x_border, screen_width), y=compute_y_center(y_border, screen_height))
        self.top_card_button.config(image=img_achiever.get_image(self.top_card))
        self.top_card_button.place(x = compute_x(3, x_border, screen_width), y = compute_y_center(y_border, screen_height))

        for i in range(4):
            self.change_buttons[i].place(x = 70*i, y = compute_y_center(y_border, screen_height))

    def update_actual_suit(self, actual_card_id, player):
        """

        :param actual_card_id: how the top of the deck behaves
        :return:
        """
        self.actual_card = actual_card_id
        self.actual_suit_icon.config(text = self.suits[bit_scan1(self.actual_card >> 8)])
        self.root.update_idletasks()
        self.tasks_pending &= 0xAF
        self.opponent_play(player)


    def tell_suit(self, linear_suit_minus_8):
        card_value_id = self.top_card & 0x0FF
        card_value_id |= (1 << (linear_suit_minus_8 + 8))
        self.info_frame.place_forget()
        self.update_actual_suit(card_value_id, self)


    def change_shown_suit(self, suit):
        """
        proccess_id not needed, probably!!!
        shows desired suits
        :param suit: desired suit (NOT log, really suit)
        :return:
        """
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

    def popup_info(self, what = 1):
        """
        ask the player about sth - choosing suit for svrsek, passing while not having an eso
        :return:
        """
        """
        self.tasks_pending |= 0x20
        self.info_frame.config(text = what)
        self.info_frame.place(x=compute_x(3, self.x_border, self.screen_width), y=compute_y_center(self.y_border, self.screen_height))
        self.root.update_idletasks()
        """
        #TODO: pridat cudliky na frame
        if self.label_texts[what] != self.info_label.cget("text"):
            self.info_label.config(text = self.label_texts[what])
            if what == 1:
                for i in range(5):
                    self.frame_buttons[i].config(text = self.svrsek_buttons_texts[i], command = partial(self.tell_suit, i))
                    self.frame_buttons[i].place(x=compute_x_frame(i, self.screen_width // 4), y=compute_y_down(0, self.screen_height // 3))

        self.info_frame.place(x=500, y=300)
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
                    if card_matches(self.actual_card, card):
                        self.put_and_set(card, player = self)
                    """
                    else:
                        print("worng input")
                    """
                else:
                    if card & 0x0FF == self.actual_card & 0x0FF and self.tasks_pending & 0x02 == 0x00: #the player is not supposed to draw several cards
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
        self.tasks_pending |= 0x10
        self.tasks_pending = self.tasks_pending | 0x08 #0x08 == putting a card

        self.card_decks.put(card_id)
        self.top_card = card_id

        self.top_card_button.config(image = self.img_achiever.get_image(bit_id= card_id))


        # TODO: svrsky poresit
        value = card_id & 0x0FF

        if player == self:
            linear_suit = bit_scan1(card_id >> 8)
            self.player_cards[linear_suit] -= value #getting rid of this card
            self.change_shown_suit(card_id & 0xF00)
        else: #the player is the opponent
            self.opponent_cards_number -= 1
            if self.opponent_cards_number < 8:
                self.opponent_cards[self.opponent_cards_number].place_forget()



        if value == 0x080: #svrsek
            self.tasks_pending |= 0x40
            if player is self:
                self.tasks_pending &= 0xF7  # putting of card ended
                self.popup_info()
            else:
                result = self.opponent.ask_about_svrsek()
                self.tasks_pending &= 0xF7  # putting of card ended
                self.update_actual_suit(result, self.opponent)
        else:
            if value <= 2:  # eso or sedma
                self.defending = True
                if value == 0x001:
                    self.cards_to_draw += 2
                else:
                    self.tasks_pending |= 0x04
                    if player is not self:
                        self.pass_button.place(x=100, y=300)
                        self.root.update_idletasks()
                    else:  # the player is the opponent
                        self.pass_button.place_forget()

            self.tasks_pending &= 0xF7 #putting of card ended
            self.update_actual_suit(card_id, player)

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
                result = self.opponent.play(self.actual_card)
                delay = compute_wait(t0, time())
                if result != 4352:
                    self.root.after(delay, partial(self.put_and_set, result, player = self.opponent))
                else:
                    wait = self.opponent_draw()

                    self.root.after(wait, partial (self.opponent_play, self.opponent))
            else: #defending
                result = self.opponent.defend(self.actual_card)
                if result != 4352:
                    delay = compute_wait(t0, time())
                    self.root.after(delay, partial(self.put_and_set, result, player = self.opponent))
                else:
                    self.defending = False
                    wait = 0
                    if self.tasks_pending & 0x04 != 0x00: #it's eso
                        self.tasks_pending &= 0xFA
                    else: #it's 7
                        for _ in range(self.cards_to_draw):
                            wait += self.opponent_draw(wait)
                        self.cards_to_draw = 0

                    self.root.after(wait, partial(self.opponent_play, self.opponent))
        else: #the self.opponent has just played
            if self.opponent.number_of_cards > 0:
                self.tasks_pending &= 0xEF
                self.input_needed = True
            else: #the opponent has won
                self.popup_info("the opponent has won :(")

    def opponent_draw(self, extra_wait = 0):
        delay = 1000 * self.minimal_delay // 2
        self.root.after(delay + extra_wait, partial(self.opponent.draw_card, self.card_decks.draw()))
        self.root.after(delay + extra_wait, partial(self.opponent_cards[self.opponent_cards_number % 8].place,
                                       x=compute_x(self.opponent_cards_number, self.x_border, self.screen_width), y = compute_y_top(self.y_border)))
        self.opponent_cards_number += 1

        self.root.update_idletasks()
        return delay #to configure with other parts of code

    def end_task_code(self, code):
        self.tasks_pending &= code

    def draw_card(self):
        """
        the player draw wants to draw a card:
        show the card on the top, then make him click again (so that he knows what he got)
        """
        if self.tasks_pending & 0x11 == 0x00:
            if self.input_needed and self.tasks_pending & 0x04 == 0x00: #let's 4 be eso
                self.unchoose_card()
                card = self.card_decks.draw()
                suit_linear = bit_scan1(card >> 8)
                self.draw_button.config(image=self.img_achiever.get_image(bit_id= card))
                self.change_shown_suit(card & 0xF00)
                self.tasks_pending |= 0x01
                self.player_cards[suit_linear] |= (card & 0x0FF)

        elif self.tasks_pending & 0x10 == 0x00: #the player has clicked the button again (and he's allowed to do that), let's update
            self.tasks_pending |= 0x10
            self.draw_button.config(image=self.img_achiever.get_back())
            wait = 0
            if self.cards_to_draw > 0:
                self.tasks_pending |= 0x02
                self.cards_to_draw -= 1
                if self.tasks_pending & 0x20 != 0x00:
                    wait = self.opponent_draw()
                if self.cards_to_draw == 0: #kdyz bude jen 1, odstranime self.tasks =0X02


                    self.tasks_pending &= 0xFD #getting rid of self.tasks =0x02
                    self.defending = False

            self.tasks_pending &= 0xFE
            self.change_shown_suit(self.current_suit)
            if self.cards_to_draw == 0:
                if not self.user_starting or self.tasks_pending & 0x20 == 0x00: #the opponent is starting or it's not the beginning
                    self.tasks_pending &= 0xDF
                    self.root.after(wait, partial(self.opponent_play, self))
                else: #the user is on turn at the beginning
                    self.tasks_pending &= 0xDF
                    self.root.after(wait, partial(self.opponent_play, self.opponent))
            else:
                self.root.after(wait, partial(self.end_task_code, 0xEF))

    def mainloop(self):
        self.tasks_pending |= 0x10  # the beginning, nothing is happening in the game itself
        self.popup_info(0)
        self.root.mainloop()

