from Game_modules.objects import PCPlayer, Decks
from Game_modules.functions import *
from PIL import Image, ImageTk

from functools import partial
from time import time
from random import randint

class FakeGameLog:
    def write(self, arg):
        pass
    def close(self):
        pass

class ImgAchiever:
    def __init__(self, pics_path, x_size, y_size, back_name = "back.png", empty_name = "empty.png", pics_format = ".jpg"):
        self.images = [
            ImageTk.PhotoImage(Image.open(f"{pics_path}/{1 << (8 + j)}/{1 << i}{pics_format}").resize((x_size, y_size))) \
            for j in range(4) for i in range(8)
        ]
        self.images.extend([
            ImageTk.PhotoImage(Image.open(f"{pics_path}/{back_name}").resize((x_size, y_size))), #adding back of cards
            ImageTk.PhotoImage(Image.open(f"{pics_path}/{empty_name}").resize((x_size, y_size))) #adding "empty" card
        ])

    def get_image(self, bit_id = 0x00, linear_id = 0):
        if linear_id != 0:
            return self.images[linear_id]
        else:
            if bit_id == 4352: #empty_card
                return self.images[33]
            else:
                return self.images[compute_linear_id(bit_id)]

    def get_back(self):
        return self.images[32]

class TkinterGUI1:
    def __init__(self, img_achiever, root, tkin, **kwargs):
        #tkinter widgets commands (and other associated with tkinter):
        def toss_a_coin(value):
            nonlocal self, heads_tails
            result = randint(0, 1)
            if result == value:
                self.info_label.config(text=f"{heads_tails[result]}\nYou have won, you are on turn!\nPlease, draw 4 cards")
                self.game_log.write("The user is starting\n")
                self.user_starting = True
            else:
                self.info_label.config(text=f"{heads_tails[result]}\nYou have lost, your opponent is on turn :(\nPlease, draw 4 cards")
                self.game_log.write("The opponent is starting\n")
                self.user_starting = False
            for i in (1, 3):
                self.frame_buttons[i].place_forget()
            self.frame_buttons[4].place(relx = 0.5, rely = 0.75, anchor = "center")
            self.tasks_pending &= 0xEF

        def card_button_clicked(button_position):
            nonlocal self
            if self.tasks_pending != 0xFF: #we're not at the game's end
                card_position = self.current_layer * 8 + button_position
                if self.tasks_pending & 0x40 != 0x00:#the user is swapping cards
                    self.tasks_pending &= 0xBF  # getting rid of state 0x40
                    self.positions_cards[self.selected_card_position], self.positions_cards[card_position] \
                        = self.positions_cards[card_position], self.positions_cards[self.selected_card_position]

                    self.unchoose_card() #we don't need to keep any card selected
                    self.change_shown_layer(self.current_layer)  #updating
                elif self.tasks_pending & 0x01 != 0x00: #the user is drawing a card
                    self.drawed_card, self.positions_cards[card_position] \
                        = self.positions_cards[card_position], self.drawed_card

                    #after the change:
                    if self.drawed_card != 4352: #we have swapped a card for a card
                        self.draw_button.config(image = self.img_achiever.get_image(self.drawed_card))

                    else: #the place was empty
                        self.tasks_pending |= 0x10

                        self.draw_button.config(image = self.img_achiever.get_back())
                        self.draw_button.config(highlightbackground = self.root.cget("background"), borderwidth = 0)

                        wait = 0
                        if self.cards_to_draw > 0:
                            self.tasks_pending |= 0x02
                            self.cards_to_draw -= 1
                            if self.tasks_pending & 0x20 != 0x00:
                                self.whose_turn_is_it("opponent's")
                                wait = self.opponent_draw()
                            if self.cards_to_draw == 0:  # kdyz bude jen 1, odstranime self.tasks =0X02
                                self.tasks_pending &= 0xF0  # getting rid of all these states

                        self.tasks_pending &= 0xFE # getting rid of state 0x01
                        if self.cards_to_draw == 0:
                            if not self.user_starting or self.tasks_pending & 0x20 == 0x00:  # the opponent is starting or it's not the beginning
                                self.tasks_pending &= 0xDF
                                self.root.after(wait, partial(self.opponent_play, self))
                            else:  # the user is on turn at the beginning
                                self.tasks_pending &= 0xDF
                                self.root.after(wait, partial(self.opponent_play, self.opponent))
                        else:
                            self.root.after(wait, partial(self.whose_turn_is_it, "your"))  # the user is on turn
                            self.root.after(wait, partial(self.end_task_code, 0xEF))

                    self.unchoose_card()  # we don't need to keep any card selected
                    self.change_shown_layer(self.current_layer)  # updating

                elif self.positions_cards[card_position] != 4352: #the user is choosing a card
                    self.choose_card(card_position)

        def put_card(eventa=None):
            """
            check if it's legal to use the self.selected_card, use it, or warn the player
            :return: True if successful, False if not
            """
            nonlocal self
            wrong_input = True
            position = self.selected_card_position
            if position is not None and self.tasks_pending != 0xFF:
                card = self.positions_cards[self.selected_card_position]
                if self.tasks_pending & 0xF3 == 0x00:  # eso, sedma or nothing else
                    self.unchoose_card()
                    if self.tasks_pending & 0x0C == 0x00:  # not eso nor sedma is played
                        if card != 4352 and card_matches(self.actual_card, card):
                            self.put_and_set(card, player=self, position=position)
                            wrong_input = False
                    else:
                        if card & 0x0FF == self.actual_card & 0x0FF:
                            self.put_and_set(card, player=self, position=position)
                            wrong_input = False
            if wrong_input:
                self.unchoose_card()
                self.top_card_button.config(highlightbackground="red")
                self.root.after(500,
                                partial(self.top_card_button.config, highlightbackground=self.root.cget("background")))

        def draw_card(eventa=None):
            """
            the player draw wants to draw a card:
            show the card on the top, then make him click again (so that he knows what he got)
            """
            nonlocal self
            try:
                if self.tasks_pending & 0x15 == 0x00:  # no eso and state 0x10 allowed
                    self.unchoose_card()
                    card = self.card_decks.draw()
                    suit_reduced = bit_scan1(card >> 8)
                    self.draw_button.config(image=self.img_achiever.get_image(bit_id=card))
                    self.tasks_pending |= 0x01
                    self.user_cards_number += 1

                    self.player_cards[suit_reduced] |= (card & 0x0FF)
                    self.drawed_card = card
                    self.draw_button.config(highlightbackground="orange", borderwidth=2)
                    self.game_log.write(f"the user is drawing a card: {return_suit_value(card)}\n")

                elif self.tasks_pending & 0x01 == 0x00:  # wrong input
                    self.draw_button.config(highlightbackground="red")
                    self.root.after(500, partial(
                        self.draw_button.config, highlightbackground=self.root.cget("background")), borderwidth=2)
            except RuntimeError:
                self.handle_no_cards_in_decks()

        def pass_eso():
            """
            if eso is played against me and I don't want to do anything.
            :return:
            """
            nonlocal self
            if self.tasks_pending != 0xFF:
                self.game_log.write("the user is passing\n")
                self.tasks_pending &= 0xFA  # getting_rid_of_eso
                self.pass_button.place_forget()
                self.opponent_play(self)


        def arrow_clicked(event):
            nonlocal self
            if event.keysym == "Left":
                self.change_shown_layer((self.current_layer - 1) % 4)
            else: #it's "Right"
                self.change_shown_layer((self.current_layer + 1) % 4)

        def forget_info_frame():
            nonlocal self
            self.info_frame.place_forget()
            self.frame_buttons[4].place_forget()
            del self.frame_buttons[4]

        #game variables:
        self.user_starting = True
        self.opponent = PCPlayer(1)
        self.card_decks = Decks()
        self.actual_card = self.card_decks.get_top_id() #actual_card is the played one
        self.cards_to_draw = 4

        #lists with strings that :
        heads_tails = ["heads", "tails", "OK, let's play!"]
        self.suits = ["srdce", "zaludy", "listy", "kule"]
        self.svrsek_buttons_texts = ["srdce", "zaludy","listy", "kule", "OK, let's play!"]
        self.info_label_texts = ["Please, choose either heads or tails", "Please, choose a suit",
                                 "You have won!!!\nAnother round?", "You have lost :(\nAnother round?"]

        #general variables:
        self.player_cards = [0x000] * 4 #for every suit: which values the player has
        self.positions_cards = [4352] * 32 #for every position
        self.tasks_pending = 0x00  # which proccesses are on go, if 0, then it's not forbidden for the player to do anything
        self.minimal_delay = 1  # in seconds, at least how much time should it take the opponent to play his cards
        self.selected_card_position = None
        self.drawed_card = 4352 #card on top of draw_deck (4352 means the player can't see any card)

        self.user_cards_number = 0
        self.opponent_cards_number = 0 #the number of opponent's cards that the user actually sees

        #purely gui variables:
        self.img_achiever = img_achiever
        self.root = root
        self.current_layer = 0
        self.actual_suit_icon = tkin.Label(text=self.suits[bit_scan1(self.actual_card >> 8)])
        self.game_log = FakeGameLog() #in case no external game log is provided
        self.another_game = False

        #setting variables from kwargs:
        for key, value in kwargs.items():
            setattr(self, key, value)

        #tkinter objects:
        self.card_buttons = [tkin.Button(root, command = partial(card_button_clicked,i),
                                         image = img_achiever.get_image(4352), borderwidth=0) for i in range(8)]
        self.top_card_button = tkin.Button(root, command = put_card)
        self.draw_button = tkin.Button(root, image = img_achiever.get_back(), command = draw_card)
        self.pass_button = tkin.Button(root, text = "pass", command = pass_eso)
        self.layer_buttons = [tkin.Button(root, text = f"Layer {i+1}", #indexed from 1 for users (for programmers: from 0)
                                          command = partial(self.change_shown_layer, i)) for i in range(4)]

        self.opponent_cards = [tkin.Label(root, image = img_achiever.get_back()) for _ in range(8)]
        self.on_turn_info = tkin.Label(root)
        self.info_frame = tkin.Frame(root, bg="lightblue", height = root.winfo_height()//2, width = root.winfo_width()//2)
        self.info_label = tkin.Label(self.info_frame, text = self.info_label_texts[0])
        self.frame_buttons = [tkin.Button(self.info_frame, text = self.svrsek_buttons_texts[i],
                                          command = partial(self.tell_suit, i)) for i in range(5)]


        #configuring tkinter objects:
        self.frame_buttons[1].config(text = heads_tails[0], command = partial(toss_a_coin,0))
        self.frame_buttons[3].config(text = heads_tails[1], command = partial(toss_a_coin,1))
        self.frame_buttons[4].config(command = forget_info_frame)

        self.whose_turn_is_it("your")
        self.top_card_button.config(image=img_achiever.get_image(self.actual_card))


        #positioning tkinter objects:
        self.frame_buttons[1].place(relx = 3/9, rely = 0.75)
        self.frame_buttons[3].place(relx = 5/9, rely = 0.75)
        self.info_label.place(relx=0.5, rely=0.5, anchor="center")

        self.draw_button.place(relx = 4 * 0.125, rely = 1.5 * 0.25)
        self.top_card_button.place(relx = 3 * 0.125, rely = 1.5 * 0.25)

        self.on_turn_info.place(relx = 0.75, rely = 0.5, anchor = "center")
        self.actual_suit_icon.place(relx = 0.75, rely = 0.4, anchor = "center")

        for i in range(4): self.layer_buttons[i].place(relx = 0.06 * i, rely = 0.69)
        for i in range(8): self.card_buttons[i].place(relx = 0.125 * i, rely = 0.74)



        #keyboard controlls:
        root.bind("<d>", self.unchoose_card) #"deselect"
        root.bind("<p>", put_card) #"put"
        root.bind("<t>", draw_card) #"take"
        root.bind('<Left>', arrow_clicked)
        root.bind('<Right>', arrow_clicked)

        self.change_shown_layer(0)  #to show empty card positions

    #button function that needs to be general:
    def tell_suit(self, reduced_suit):
        card_id = (1 << (reduced_suit + 8)) | 0x80
        self.info_frame.place_forget()
        self.game_log.write(f"the user has chosen the suit: {return_suit(reduced_suit)}\n")
        self.update_actual_suit(card_id, self)

    #other functions:
    def choose_card(self, position):
        """
        :param position: card of which position has been chosen
        :return: could mark a card as selected, changes self.selected_card to this card's id
        """
        if self.selected_card_position is not None: #a card is selected
            if self.selected_card_position == position: #the same card has been selected
                self.tasks_pending |= 0x40 #the player wants to swap cards
                self.card_buttons[position % 8].config(highlightbackground="orange", borderwidth=2)

            else: #a card was selected, but with a different position
                self.unchoose_card()
                self.selected_card_position = position
                self.card_buttons[position % 8].config(highlightbackground="green", borderwidth=2)

        else: #no card is selected
            self.selected_card_position = position
            self.card_buttons[position % 8].config(highlightbackground = "green", borderwidth = 2)

    def change_shown_layer(self, new_layer):
        """
            shows cards of desired layer
            :param new_layer: desired layer
            :return:
        """
        self.layer_buttons[self.current_layer].config(fg="black")
        self.layer_buttons[new_layer].config(fg="green")

        for i in range(8):
            button = self.card_buttons[i]
            card_id = self.positions_cards[8 * new_layer + i]
            button.config(image=self.img_achiever.get_image(bit_id=card_id))

        if self.selected_card_position is not None and self.tasks_pending != 0xFF: #we have to make sure if a selected card is selected properly
            if new_layer == self.selected_card_position // 8: #we have to make the card_button selected
                if self.tasks_pending & 0x40 != 0x00: #it was orange
                    self.card_buttons[self.selected_card_position % 8].config(highlightbackground="orange", borderwidth = 2)
                else: #it was green
                    self.card_buttons[self.selected_card_position % 8].config(highlightbackground="green", borderwidth = 2)

            else: #we have to make the card_button NOT selected
                self.card_buttons[self.selected_card_position % 8].config(
                    highlightbackground=self.root.cget("background"), borderwidth=0)

        self.current_layer = new_layer
        self.root.update_idletasks()  # to refresh all the cards

    #other functions:
    def update_actual_suit(self, actual_card_id, player):
        """
        bridge between play of 2 players
        :param actual_card_id: how the top of the deck behaves
        :return:
        """
        self.actual_card = actual_card_id
        self.actual_suit_icon.config(text = self.suits[bit_scan1(self.actual_card >> 8)])
        self.root.update_idletasks()
        self.opponent_play(player)

    def unchoose_card(self, eventa=None):
        self.tasks_pending &= 0xBF #getting rid of state 0x40
        if self.selected_card_position is not None:
            self.card_buttons[self.selected_card_position % 8].config(
                highlightbackground=self.root.cget("background"), borderwidth=0)

        self.selected_card_position = None
        self.root.update_idletasks()

    def whose_turn_is_it(self, whose_turn: str):
        self.on_turn_info.config(text = f"It's {whose_turn} turn.")
        self.root.update_idletasks()

    def save_cards_to_log(self, values):
        for suit in range(4):
            if values[suit] != 0x00:    self.game_log.write(
                f"\t{return_suit(suit)}: {[return_value(value) for value in bit_list_generator(values[suit])]}\n")

    def popup_info(self, what = 1):
        """
        ask the player about sth - choosing suit for svrsek, passing while not having an eso
        :return:
        """
        if self.info_label_texts[what] != self.info_label.cget("text"):
            self.info_label.config(text = self.info_label_texts[what])
            if what == 1:
                for i in range(4):
                    self.frame_buttons[i].config(text = self.svrsek_buttons_texts[i], command = partial(self.tell_suit, i))
                    self.frame_buttons[i].place(relx = (1 + 2*i)/9, rely = 0.75)
            elif what != 0: #the end
                def play_again():
                    self.another_game = True
                    self.root.quit()

                def not_play_again():
                    self.root.quit()

                for i in (0,3): self.frame_buttons[i].place_forget()
                if what == 2: #the user has won
                    self.frame_buttons[1].config(text="Make him cry again!", command = play_again)
                else: #the opponent has won
                    self.frame_buttons[1].config(text="Vendetta!", command = play_again)
                self.frame_buttons[2].config(text="No interest", command = not_play_again)

                self.frame_buttons[1].place(relx = (1 + 2*1)/9, rely = 0.75)
                self.frame_buttons[2].place(relx = (1 + 2*2)/9, rely = 0.75)


        self.info_frame.place(relx = 0.5, rely = 0.5, anchor = "center")
        self.root.update_idletasks()

    def put_and_set(self, card_id, player, position=None):
        """
        insert card to decks and delete from gui, change suits and let the opponent play
        :param card_id:
        :param player: who is putting the card
        :return:
        """
        self.tasks_pending |= 0x10

        self.card_decks.put(card_id)
        self.top_card_button.config(image = self.img_achiever.get_image(bit_id= card_id))
        value = card_id & 0x0FF

        if player == self:
            self.user_cards_number -= 1
            linear_suit = bit_scan1(card_id >> 8)
            self.player_cards[linear_suit] -= value #getting rid of this card
            self.positions_cards[position] = 4352
            layer = position // 8
            if layer == self.current_layer: #the current layer is the card's
                self.change_shown_layer(layer) #we have to update

            self.game_log.write(f"the user is playing: {return_suit_value(card_id)}\n")

        else: #the player is the opponent
            self.opponent_cards_number -= 1

            if self.opponent_cards_number < 8:
                self.opponent_cards[self.opponent_cards_number].place_forget()

            self.game_log.write(f"the opponent is playing: {return_suit_value(card_id)}\n")

        if value == 0x080: #svrsek
            if player is self:
                self.popup_info()
            else:
                result = self.opponent.ask_about_svrsek()
                self.game_log.write(f"the opponent has chosen the suit: {return_suit_value(result)}\n")
                self.update_actual_suit(result, self.opponent)
        else:
            if value <= 2:  # eso or sedma
                if value == 0x001: #sedma
                    self.tasks_pending |= 0x08
                    self.cards_to_draw += 2
                else: #value == 0x002 (eso)
                    self.tasks_pending |= 0x04
                    if player is not self: # the player is the opponent
                        self.pass_button.place(relx=0, rely=0.5)
                        self.root.update_idletasks()
                    else: #pass button has not been used:
                        self.pass_button.place_forget()

            self.update_actual_suit(card_id, player)

    def opponent_play(self, player):
        """

        :param player: the player who has just played
        :return:
        """
        def compute_wait(time0, time1, minimal = self.minimal_delay):
            difference = abs(time1 - time0) #in case sb. exchanged these two parameters
            if difference < minimal:
                return int((minimal - difference) * 1000) #in miliseconds
            else:
                return 0

        try:
            if player == self: #let the opponent play!
                if self.user_cards_number > 0:
                    self.game_log.write(f"\nthe opponent is on turn, the top card = {return_suit_value(self.actual_card)}\n"
                                        f"opponent's cards:\n")
                    self.save_cards_to_log(self.opponent.values)
                    self.whose_turn_is_it("opponent's")
                    t0 = time()
                    if self.tasks_pending & 0x0C == 0x00: #not eso nor sedma
                        result = self.opponent.play(self.actual_card, self.user_cards_number)
                        delay = compute_wait(t0, time())
                        if result != 4352:
                            self.root.after(delay, partial(self.put_and_set, result, player = self.opponent))
                        else:
                            wait = self.opponent_draw()

                            self.root.after(wait, partial (self.opponent_play, self.opponent))
                    else: #eso or sedma (defending)
                        result = self.opponent.defend(self.actual_card)
                        if result != 4352:
                            delay = compute_wait(t0, time())
                            self.root.after(delay, partial(self.put_and_set, result, player = self.opponent))
                        else:

                            wait = 0
                            if self.cards_to_draw > 0:
                                for _ in range(self.cards_to_draw):
                                    wait += self.opponent_draw(wait)
                                self.cards_to_draw = 0
                            else: #it's just eso
                                wait = 500
                                self.game_log.write("the opponent is passing\n")

                            self.tasks_pending &= 0xF3 #eso nor sedma is actual
                            self.root.after(wait, partial(self.opponent_play, self.opponent))
                else: #the user has won
                    self.game_log.write("the user has won\n")
                    self.tasks_pending |= 0xFF #kill switch
                    self.popup_info(2)

            else: #the self.opponent has just played
                if self.opponent.number_of_cards > 0:
                    self.game_log.write(f"\nthe user is on turn, top card = {return_suit_value(self.actual_card)}\n"
                                        f"user's cards:\n")
                    self.save_cards_to_log(self.player_cards)

                    self.tasks_pending &= 0xEF
                    self.whose_turn_is_it("your")
                else: #the opponent has won
                    self.game_log.write("the opponent has won\n")
                    self.tasks_pending |= 0xFF
                    self.popup_info(3)

        except RuntimeError: #not enough cards in decks
            self.handle_no_cards_in_decks()

    def handle_no_cards_in_decks(self):
        self.tasks_pending |= 0xFF
        self.game_log.write("Not enough cards in decks\n")
        if self.user_cards_number > self.opponent.number_of_cards:
            self.game_log.write("The opponent has won\n")
            self.popup_info(3)  # the opponnent has won
        else:
            self.game_log.write("The opponent has won\n")
            self.popup_info(2)  # the user has won

    def opponent_draw(self, extra_wait = 0):
        delay = 1000 * self.minimal_delay // 2
        i = self.opponent_cards_number % 8
        card_to_draw = self.card_decks.draw()
        self.root.after(delay + extra_wait, partial(self.opponent.draw_card, card_to_draw))
        self.root.after(delay + extra_wait, partial(self.opponent_cards[i].place,
                                                    relx = 0.125 * i, rely = 0))
        self.root.after(delay + extra_wait, partial(self.game_log.write,
                                                    f"the opponent is drawing a card: {return_suit_value(card_to_draw)}\n"))
        self.opponent_cards_number += 1
        self.root.update_idletasks()
        return delay #to configure with other parts of code

    def end_task_code(self, code = 0):
        self.tasks_pending &= code

    #called from the outer space (the only methods):
    def mainloop(self):
        self.game_log.write("new game:\n")
        self.tasks_pending |= 0x30  # the beginning, nothing is happening in the game itself
        self.popup_info(0)
        self.root.mainloop()
        return self.another_game