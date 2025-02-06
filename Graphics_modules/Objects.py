from Game_modules.objects import PCPlayer, Decks # see Game_modules. objects
from Game_modules.functions import * # see Game_modules.functions

from PIL import Image, ImageTk # see Python docs, used as an alternative to tkinter PhotoImage (these are resizeable)
import tkinter as tkin # see docs, GUI is built in tkinter

from functools import partial # see Python docs, partial returns an objects that behaves like a function (with fixed arguments)
from time import time # see Python docs, used for time measurement
from random import randint # see Python docs, used for generating an integer in range(a,b), a,b - included

class FakeGameLog:
    """
    for easier implementation of writing into game_log (if no game_log is provided, this one is used)
    these 2 methods are used (in TKinterGUI) on opened file that represents game_log:
    """
    def write(self, arg):
        pass
    def close(self):
        pass

class ImgArchiver:
    """
    its only purpose is to keep resized images in memory (so that garbage collector doesn't delete them)
    """
    def __init__(self, pics_path: str, x_size: int, y_size: int, back_name: str = "back.png",
                 empty_name: str = "empty.png", pics_format: str = ".jpg", suit_pics_format: str = ".png"):
        """
        :param pics_path: a path to access a directory with images (similar to Zapoctovy_program/pics)
        :param x_size: desired width of card images
        :param y_size: desired height of card images
        :param back_name: the name of image that represents the back of cards (with format)
        :param empty_name: the name of image that represents an empty slot (with format)
        :param pics_format: specifies format of all regular card images (they will all probably be the same format)
        """
        # adding all cards' images according to their card_id and linear_id to list self.images:
        self.images = [
            ImageTk.PhotoImage(Image.open(f"{pics_path}/{1 << (8 + reduced_suit)}/{1 << reduced_value}{pics_format}") \
                               .resize((x_size, y_size))) for reduced_suit in range(4) for reduced_value in range(8)
        ] # images[linear_card_id] == card's resized image
        self.images.extend([
            ImageTk.PhotoImage(Image.open(f"{pics_path}/{empty_name}").resize((x_size, y_size))),  # adding "empty slot"
            ImageTk.PhotoImage(Image.open(f"{pics_path}/{back_name}").resize((x_size, y_size))) #adding back of cards
        ])
        self.suit_images = [
            ImageTk.PhotoImage(Image.open(f"{pics_path}/suits/{1 << (8 + reduced_suit)}{suit_pics_format}") \
                               .resize((x_size//3, x_size//3))) for reduced_suit in range(4)
        ] # suit_images[reduced_suit] == suit's resized image

    def get_image(self, card_id: int = 0x00, linear_card_id: int = None) -> ImageTk.PhotoImage:
        """
        :param card_id: of a card of which image is going to be returned
        :param linear_card_id: of a card of which image is going to be returned, preferred over card_id (if not None)
        :return: image object of the desired card (or empty slot, not back of card)
        """
        if linear_card_id is not None: # we have got the linear_id directly
            return self.images[linear_card_id]
        else:
            if card_id == 4352: #empty_card
                return self.images[32]
            else: # we have to compute linear card_id from card_id
                return self.images[compute_linear_id(card_id)]

    def get_suit_image(self, suit_id: int = 0, reduced_suit_id: int = None) -> ImageTk.PhotoImage:
        """
        :param suit_id: see docs
        :param reduced_suit_id: see docs
        :return: image object of the desired suit
        """
        if reduced_suit_id is not None:
            return self.suit_images[reduced_suit_id]
        else: # we were not provided with the suit's linear id
            reduced_suit = bit_scan1(suit_id >> 8)
            return self.suit_images[reduced_suit]

    def get_back(self) -> ImageTk.PhotoImage:
        """
        :return: image object corresponding to the image of back of a card
        """
        return self.images[33]

class TkinterGUI1:
    """
    GUI for playing prsi
    """
    def __init__(self, img_archiver: ImgArchiver, root: tkin.Tk, **kwargs):
        """
        :param img_archiver: we're going to take images from this object
        :param root: tkinter.Tk() object used for this GUI
        :param kwargs: atributes we would like to change before creating tkinter widgets
        """

        # tkinter widgets commands (and other associated with tkinter):
        def toss_a_coin(choice: int) -> None:
            """
            the player has chosen heads/tails; and we have to evaluate, whether he has won (is starting) or not
            moreover, allows the player to draw his 4 cards (together with the opponent)
            :called by: chosen frame_buttons at the beginning of the game
            :param choice: 0 or 1 (the player has chosen coin side corresponding to heads_tails[choice])
            :return: nothing
            """
            nonlocal self, heads_tails # doesn't change any of them
            result = randint(0, 1)
            if result == choice: # the player's guess was correct
                self.info_label.config(text=f"{heads_tails[result]}\nYou have won, you are on turn!\nPlease, draw 4 cards") # informing the player
                self.game_log.write("The user is starting\n")
                self.user_starting = True
            else: # it's the opposite side of coin
                self.info_label.config(text=f"{heads_tails[result]}\nYou have lost, your opponent is on turn :(\nPlease, draw 4 cards") # informing the player
                self.game_log.write("The opponent is starting\n")
                self.user_starting = False
            for i in (1, 3): # frame_buttons that represented heads/tails choice have to be forgotten (for a while)
                self.frame_buttons[i].place_forget()
            self.frame_buttons[4].place(relx = 0.5, rely = 0.75, anchor = "center") # the player clicks in order to start the game
            self.end_task_code(0xEF) # the player is allowed to draw cards now

        def card_button_clicked(button_position: int) -> None:
            """
            makes a card ready for playing or card swapping or deselects a card or assigns another card to its possition
            (considering current layer);
            always active except for the game's end (would make issues)
            :called by: any of card_buttons
            :param button_position: the position of card button on screen (0 - 7)
            :return: nothing
            """
            nonlocal self
            if self.tasks_pending != 0xFF: #we're not at the game's end
                card_position = self.current_layer * 8 + button_position #card's position on screen (according to layer)
                if self.tasks_pending & 0x40 != 0x00:# the user is just swapping cards in his deck (swapping a card for itself will result in deselecting it)
                    self.end_task_code(0xBF)  # the cards are beingn swapped right now
                    # swapping itself:
                    self.positions_cards[self.selected_card_position], self.positions_cards[card_position] \
                        = self.positions_cards[card_position], self.positions_cards[self.selected_card_position]

                    self.unchoose_card() # we don't need to keep any card selected
                    self.change_shown_layer(self.current_layer)  # updating all cards of the current layer
                elif self.tasks_pending & 0x01 != 0x00: # the user has to place a card from top of deck 2 to his deck (and he's doing that)
                    #swapping:
                    self.drawed_card, self.positions_cards[card_position] \
                        = self.positions_cards[card_position], self.drawed_card

                    #after the change:
                    if self.drawed_card != 4352: #we have swapped a card for a card, the proccess hasn't ended
                        self.draw_button.config(image = self.img_archiver.get_image(self.drawed_card)) # setting card's image to deck 2's top image

                    else: #the slot was empty, the user placed a card in an empty slot
                        self.end_task_code(0xFE)  # the proccess of drawing 1 card has just ended
                        self.tasks_pending |= 0x10 # the user is supposed not to do anything for a while

                        self.draw_button.config(image = self.img_archiver.get_back()) #the user can't see the top of deck 2
                        self.draw_button.config(highlightbackground = self.root.cget("background"), borderwidth = 0) # making the border invisible

                        wait = 0 # how much time it will take the opponent to draw his cards (if any)
                        if self.cards_to_draw > 0:
                            self.tasks_pending |= 0x02 # so that the user can't play a card
                            self.cards_to_draw -= 1
                            if self.tasks_pending & 0x20 != 0x00: # the beginning of the game (the opponent has to draw a card too)
                                self.whose_turn_is_it("opponent's")
                                wait = self.opponent_draw() # the opponent is drawing a card, returing the time it will take him to do that
                            if self.cards_to_draw == 0:  # the user is not supposed to be drawing any more cards
                                self.end_task_code(0xF0)  # getting rid of all these states (see docs)

                        # we have to wait for the opponent to end his tasks (that's why self.root.after)
                        if self.cards_to_draw == 0: # the user not supposed to draw any more cards
                            if not self.user_starting or self.tasks_pending & 0x20 == 0x00:  # the opponent is starting or it's not the beginning
                                self.end_task_code(0xDF) #if it is the beginning, it won't be anymore
                                self.root.after(wait, partial(self.rival_play, self)) # let the opponent play
                            else:  # the user is on turn at the beginning
                                self.end_task_code(0xDF)
                                self.root.after(wait, partial(self.rival_play, self.opponent)) # let the user play
                        else: # there are more cards to be drawn
                            self.root.after(wait, partial(self.whose_turn_is_it, "your"))  # the user is on turn
                            self.root.after(wait, partial(self.end_task_code, 0xEF)) # he's allowed to draw again

                    self.unchoose_card()  # we don't need to keep any card selected
                    self.change_shown_layer(self.current_layer)  # updating the current layer

                elif self.positions_cards[card_position] != 4352: # other situations, the user has clicked on a slot that isn't empty (there's a card)
                    self.choose_card(card_position) # the slot's border will turn green or orange

        def play_card(eventa=None) -> None:
            """
            deselect a card, place a card (play it) on top of deck 2 if game's rules allow it, otherwise turn top card button's border red
            :called by: top_card_button or key "p"
            :param eventa: used if called by key "p"
            :return: nothing
            """
            nonlocal self
            wrong_input = True # if the program considers this input isn't wrong, then it becomes False
            position = self.selected_card_position # position of the current selected card
            if position is not None and self.tasks_pending != 0xFF:
                card = self.positions_cards[self.selected_card_position] #selected card's card_id
                if self.tasks_pending & 0xF3 == 0x00:  # the only states allowed are eso and sedma
                    self.unchoose_card() # valid input or not, the card will be deselected
                    if self.tasks_pending & 0x0C == 0x00:  # not eso nor sedma is played (the user is not defending)
                        if card_matches(self.actual_card, card): # input obeys the rules (the same suit, value; or it's a svrsek)
                            self.put_and_set(card, player=self, position=position) # leaving other on this (more general) function
                            wrong_input = False
                    else: #the user is defending (the opponent used eso or sedma against the user)
                        if card & 0x0FF == self.actual_card & 0x0FF: #input obeys the rules (the value is the same)
                            self.put_and_set(card, player=self, position=position) # leaving other on this function
                            wrong_input = False
            if wrong_input: #informing the player that the input isn't valid
                self.unchoose_card()
                self.top_card_button.config(highlightbackground="red", borderwidth=2) # the border of top_card_button turns red
                self.root.after(500, #after 0.5 seconds, it turns back normal
                                partial(self.top_card_button.config, highlightbackground=self.root.cget("background"), borderwidth = 0))

        def draw_card(eventa=None) -> None:
            """
            the player wants to draw a card:
            show the card (taken from deck 1) on the top of deck 1 and make the player place the card into an empty slot
            (if input is valid, otherwise the draw_button's border turns red)
            :called by: draw_button or key "t"
            :param eventa: valid only when called by key "t"
            :return: nothing
            """
            nonlocal self
            try:
                if self.tasks_pending & 0x15 == 0x00:  # no eso or state 0x10 or 0x01 allowed
                    self.unchoose_card()
                    card = self.card_decks.draw() # card that is on top of deck 1, which the player just got
                    suit_reduced = bit_scan1(card >> 8)
                    self.draw_button.config(image = self.img_archiver.get_image(card_id=card)) # now, the player sees the card he got
                    self.tasks_pending |= 0x01 # he's supposed to place the card into his deck
                    self.user_cards_number += 1

                    self.player_cards[suit_reduced] |= (card & 0x0FF) # placing into this list
                    self.drawed_card = card
                    self.draw_button.config(highlightbackground="orange", borderwidth=2) # so that the player knows he's supposed to place the card somewhere
                    self.game_log.write(f"the user is drawing a card: {return_suit_value(card)}\n")

                elif self.tasks_pending & 0x01 == 0x00:  # wrong input, some of the states are active
                    # the draw_button's border turns red for 0.5 seconds, then back normal:
                    self.draw_button.config(highlightbackground="red", borderwidth = 2)
                    self.root.after(500, partial(
                        self.draw_button.config, highlightbackground=self.root.cget("background"), borderwidth=0))
            except RuntimeError: # in the unlikely event of the deck 1 becoming empty, we have to handle an exception raised by the decks (or handling another not expected error)
                self.handle_no_cards_in_decks()

        def pass_eso() -> None:
            """
            if eso is played against the user; and he wants to pass
            :called by: pass_eso
            :return: nothing
            """
            nonlocal self
            if self.tasks_pending != 0xFF:
                self.game_log.write("the user is passing\n")
                self.end_task_code(0xFA)  # getting rid of eso state
                self.pass_button.place_forget() # this button won't be needed anymore
                self.rival_play(self)  # let the opponent play


        def arrow_clicked(event) -> None:
            """
            calls self.change_shown_layer to change to layer + (right arrow) or - (left arrow) 1
            :param event: info, whether left or right arrow key has been pressed
            :return: nothing
            """
            nonlocal self
            if event.keysym == "Left":
                self.change_shown_layer((self.current_layer - 1) % 4)
            else: #it's "Right" arrow key
                self.change_shown_layer((self.current_layer + 1) % 4)

        def forget_info_frame() -> None:
            """
            forgets poped up info_frame and deletes frame_buttons[4]
            :called by: frame_buttons[4] at the beginning of the game
            :return: nothing
            """
            nonlocal self
            self.info_frame.place_forget()
            self.frame_buttons[4].place_forget()
            del self.frame_buttons[4]

        #game variables:
        self.user_starting = True # whether the user is starting or not (decided during toss_a_coin())
        self.opponent = PCPlayer(1) # see Game_modules.objects, the user's opponent
        self.card_decks = Decks() # see Game_modules.objects deck 1 (draw_deck) and deck 2 (put deck)

        # actual_card is the card considered to be on top of deck 2 (always the same, except for svrsky (suits may differ))
        self.actual_card = self.card_decks.get_top_id()
        self.cards_to_draw = 4 # number of cumulated cards to be drawn during the game (the beginning, sedmy)

        #lists with strings that are being variously used by some info labels, frames, buttons:
        heads_tails = ["heads", "tails", "OK, let's play!"] # used at the beginning during heads or tails
        # possible texts that can info_label at info_frame have (index corresponds to kind of message and interaction):
        self.info_label_texts = ["Please, choose either heads or tails", "Please, choose a suit",
                                 "You have won!!!\nAnother round?", "You have lost :(\nAnother round?"]

        #general variables:
        self.player_cards = [0x000] * 4 # indexed by reduced suit, value == all value_ids (or card_ids) that the player has with the suit
        self.positions_cards = [4352] * 32 #for every position, what card is there (position = layer_id * 8 + card_button_id at that layer)
        self.tasks_pending = 0x00  # which proccesses are on go, for further info see docs
        self.minimal_delay = 1  # in seconds, at least how much time should it take the opponent to play his cards (drawing and passing computed from this, but they're different)
        self.selected_card_position = None # position of the current selected card (if any)
        self.drawed_card = 4352 # card on top of deck 1 (draw_deck) (4352 means the player can't see any particular card (he's currently not drawing))

        self.user_cards_number = 0 # how many cards the user has
        self.opponent_cards_number = 0 # the number of opponent's cards, the user sees this number of cards (up to 8 cards)

        #purely gui variables:
        self.img_archiver = img_archiver
        self.root = root
        self.current_layer = 0 # the layer of cards that the user sees right now
        self.game_log = FakeGameLog() #in case no external game log is provided, we use FakeGameLog, which does nothing
        self.another_game = False #whether the game is supposed to continue or not

        #setting attributes from kwargs (can change any attribute from the upper part):
        for key, value in kwargs.items():
            setattr(self, key, value)

        #tkinter objects:
            #buttons:
        self.card_buttons = [tkin.Button(root, command = partial(card_button_clicked,i), # 8 card_buttons for 32 possible cards
                                         image = img_archiver.get_image(4352), borderwidth=0) for i in range(8)]
        self.top_card_button = tkin.Button(root, command = play_card) # card button, the player sees the top of deck 2 (putting_deck)
        self.draw_button = tkin.Button(root, image = img_archiver.get_back(), command = draw_card) # represents deck 1 (drawing_deck)
        self.pass_button = tkin.Button(root, text = "pass", command = pass_eso) # pops up in case the opponent plays eso
        self.layer_buttons = [tkin.Button(root, text = f"Layer {i+1}", #indexed from 1 for users (for programmers: from 0)
                                          command = partial(self.change_shown_layer, i)) for i in range(4)] # clicking changes the current layer
            #labels:
        self.opponent_cards = [tkin.Label(root, image = img_archiver.get_back()) for _ in range(8)] # (max 8) backs of cards representing opponent's current card number
        self.on_turn_info = tkin.Label(root) # info about he's supposed to play right now (either the user or the opponent)
        self.actual_suit_icon = tkin.Label(
            image = self.img_archiver.get_suit_image(self.actual_card & 0xF00))  # informing about top card's suit (because of svrsky - they change their suits)

            #popup frame:
        self.info_frame = tkin.Frame(root, bg="lightblue", height = root.winfo_height()//2, width = root.winfo_width()//2) # info frame (popped up)
        self.info_label = tkin.Label(self.info_frame, text = self.info_label_texts[0]) # shows texts from info_label_texts
        self.frame_buttons = [tkin.Button(self.info_frame, text = return_suit(i), # buttons on popup frame (used for heads/tails and suit choosing)
                                          command = partial(self.tell_suit, i)) for i in range(4)]
        self.frame_buttons.append(tkin.Button(self.info_frame, text = "Let's play!")) # adding this button (just for the beginning)


        #configuring tkinter objects:
            #heads or tails:
        self.frame_buttons[1].config(text = heads_tails[0], command = partial(toss_a_coin,0))
        self.frame_buttons[3].config(text = heads_tails[1], command = partial(toss_a_coin,1))
        self.frame_buttons[4].config(command = forget_info_frame)

        self.whose_turn_is_it("your") # setting this label's text
        self.top_card_button.config(image=img_archiver.get_image(self.actual_card)) # setting the top of deck 2


        #positioning tkinter objects (its meaning is clear):
        self.frame_buttons[1].place(relx = 3/9, rely = 0.75)
        self.frame_buttons[3].place(relx = 5/9, rely = 0.75)
        self.info_label.place(relx=0.5, rely=0.5, anchor="center")

        self.draw_button.place(relx = 4 * 0.125, rely = 1.5 * 0.25)
        self.top_card_button.place(relx = 3 * 0.125, rely = 1.5 * 0.25)

        self.on_turn_info.place(relx = 0.75, rely = 0.5, anchor = "center")
        self.actual_suit_icon.place(relx = 2.5 * 0.125, rely = 0.5, anchor = "center")

        for i in range(4): self.layer_buttons[i].place(relx = 0.06 * i, rely = 0.69)
        for i in range(8): self.card_buttons[i].place(relx = 0.125 * i, rely = 0.74)

        #keyboard controlls:
        root.bind("<d>", self.unchoose_card) # "deselect"
        root.bind("<p>", play_card) # "put"
        root.bind("<t>", draw_card) # "take"
        root.bind('<Left>', arrow_clicked) # changing current layer towards the left layer buttons
        root.bind('<Right>', arrow_clicked) # changing current layer towards the right layer buttons

        self.change_shown_layer(0)  #to show everything correctly (to show empty card positions)

    #button commands that need to be more general:
    def tell_suit(self, reduced_suit: int) -> None:
        """
        :called by: frame_buttons when the user is suppsed to choose a suit (after playing svrsek)
        :param reduced_suit: which suit has the player chosen
        :return: nothing
        """
        card_id = compute_id(reduced_suit + 8, 7) # current top card is going to behave like this one (value is the same, but suit could be different)
        self.info_frame.place_forget()
        self.game_log.write(f"the user has chosen the suit: {return_suit(reduced_suit)}\n")
        self.rival_play(self, card_id)  # let the opponent play, we also have to set a new actual card

    def unchoose_card(self, eventa=None) -> None:
        """
        makes a chosen card unchosen (if there's any)
        :param eventa: used when called by key "d"
        :return: nothing
        """
        self.tasks_pending &= 0xBF # if a card was "orange" chosen, then it's not actual anymore
        if self.selected_card_position is not None:
            self.card_buttons[self.selected_card_position % 8].config( # the border is back neutral
                highlightbackground=self.root.cget("background"), borderwidth=0)

        self.selected_card_position = None
        self.root.update_idletasks()

    #other functions:
    def choose_card(self, position: int) -> None:
        """
        marks a card as selected (if it was not, then green , otherwise orange), changes self.selected_card_position to this card's position
        :param position: card of which position has been chosen
        :return: nothing
        """
        if self.selected_card_position is not None and self.selected_card_position == position: # the user has selected the already selected card
            self.tasks_pending |= 0x40 # the player wants to swap cards
            self.card_buttons[position % 8].config(highlightbackground="orange", borderwidth=2) # changing border's color to orange

        else: #no card was selected or a card with a different position was selected
            self.unchoose_card() # in case a card was chosen
            self.selected_card_position = position # updating
            self.card_buttons[position % 8].config(highlightbackground = "green", borderwidth = 2) # changing border's color to green

    def change_shown_layer(self, new_layer: int) -> None:
        """
            shows cards of desired layer (and updates a layer), changes text color of layer buttons (green for current layer, otherwise black)
            :param new_layer: the layer to show
            :return: nothing
        """
        self.layer_buttons[self.current_layer].config(fg="black") # the previous layer_button's text color turns black
        self.layer_buttons[new_layer].config(fg="green") # the new layer_button's text color turns green

        for i in range(8): # going through all card_buttons
            button = self.card_buttons[i]
            card_id = self.positions_cards[8 * new_layer + i]
            button.config(image=self.img_archiver.get_image(card_id=card_id)) # if there's supposed to be a card, it'll be shown, otherwise the slot will be "empty"

        if self.selected_card_position is not None and self.tasks_pending != 0xFF: # selected card has to remain selected (if the new layer is the same as the card's)
            if new_layer == self.selected_card_position // 8: # the new layer corresponds to card's layer
                if self.tasks_pending & 0x40 != 0x00: # the selected card was "orange" selected
                    self.card_buttons[self.selected_card_position % 8].config(highlightbackground="orange", borderwidth = 2)
                else: #it was "green" selected
                    self.card_buttons[self.selected_card_position % 8].config(highlightbackground="green", borderwidth = 2)

            else: #we have to make the corresponding card_button NOT selected
                self.card_buttons[self.selected_card_position % 8].config(
                    highlightbackground=self.root.cget("background"), borderwidth=0)

        self.current_layer = new_layer
        self.root.update_idletasks()  # to refresh tkinter widgets

    def whose_turn_is_it(self, whose_turn: str) -> None:
        """
        changes on_turn_info label's text
        :param whose_turn: whose turn is it (will be displayed in on_turn_info label's text)
        :return: nothing
        """
        self.on_turn_info.config(text = f"It's {whose_turn} turn.")
        self.root.update_idletasks()

    def save_cards_to_log(self, values: list) -> None:
        """
        writes into game_log (all values in bit_list values (its indexes: suits))
        :param values: list, e.g. self.player_cards
        :return: nothing
        """
        for suit_reduced in range(4):
            if values[suit_reduced] != 0x00:    self.game_log.write(
                f"\t{return_suit(suit_reduced)}: {[return_value(value_reduced) for value_reduced in bit_list_generator(values[suit_reduced])]}\n")

    def popup_info(self, what: int = 1) -> None:
        """
        configures and pops up the info_frame
        ask the user about sth - choosing suit for svrsek (what == 1), choose heads/tails (what == 0)
        inform the user about the sth - the opponent has won (what == 3), the user has won (what == 2)
        what corresponds to an index in info_label_texts (info_label_texts[what] == message we want to appear as text of info_label (at info_frame))
        :return: nothing
        """
        if self.info_label_texts[what] != self.info_label.cget("text"): # we have to configure the info_frame
            self.info_label.config(text = self.info_label_texts[what]) # setting the correct text for info_label
            if what == 1: # the user is asked to choose a suit
                for i in range(4): # clicking on any of the following buttons is a choice of suit (for svrsek)
                    self.frame_buttons[i].config(text = return_suit(i), command = partial(self.tell_suit, i))
                    self.frame_buttons[i].place(relx = (1 + 2*i)/9, rely = 0.75)
            elif what != 0: #the end
                def play_again() -> None:
                    """
                    the player has clicked a button and wants to play again
                    """
                    self.another_game = True # info for outer "caller"
                    self.root.quit()

                def not_play_again() -> None:
                    """
                    the player has clicked a button and doesn't want to play again
                    :return: nothing
                    """
                    self.root.quit()

                for i in (0,3): self.frame_buttons[i].place_forget() # these buttons won't appear
                if what == 2: #the user has won
                    self.frame_buttons[1].config(text="Make him cry again!", command = play_again)
                else: #the opponent has won
                    self.frame_buttons[1].config(text="Vendetta!", command = play_again)

                self.frame_buttons[2].config(text="No interest", command = not_play_again)

                self.frame_buttons[1].place(relx = (1 + 2*1)/9, rely = 0.75)
                self.frame_buttons[2].place(relx = (1 + 2*2)/9, rely = 0.75)


        self.info_frame.place(relx = 0.5, rely = 0.5, anchor = "center") # placing info_frame to the centre of GUI
        self.root.update_idletasks()

    def put_and_set(self, card_id: int, player, position: int = None) -> None:
        """
        put card to deck 2,
        handle special cards(sedma - cards to draw += 2, state 0x08;
                             eso - pass button has to pop up (if the opponent has played eso) or disappear (the user played an eso against the opponent), state 0x04;
                             svrsek - the player who has played it has to be asked about his choiceof suit)
        handle all gui changes (change displayed opponent's card number, display the new top card of deck 2
        remove the played card from its slot, (make the info frame popped up))
        write into game_log

        :param card_id: the card_id of card that has just been played by a player
        :param player: the player who has played the card (either the user's GUI or the opponent)
        :param position: the position of the card that has just been played by the user (if the player is the user)
        :return: nothing
        """
        self.tasks_pending |= 0x10 # the user is not allowed to play and draw

        self.card_decks.put(card_id) # placing the card on top of deck 2 (logically)
        self.top_card_button.config(image =self.img_archiver.get_image(card_id=card_id)) # placing graphically
        value = card_id & 0x0FF # card's value_id

        if player == self: # the user has just played
            self.user_cards_number -= 1
            reduced_suit = bit_scan1(card_id >> 8)
            self.player_cards[reduced_suit] -= value # removing this card from player's cards
            self.positions_cards[position] = 4352 # removing this card from player's cards
            layer = position // 8 # the layer where the card was positioned
            if layer == self.current_layer: # the current layer is the card's
                self.change_shown_layer(layer) #we have to update (graphically remove the card)

            self.game_log.write(f"the user is playing: {return_suit_value(card_id)}\n")

        else: # the player is the opponent
            self.opponent_cards_number -= 1

            if self.opponent_cards_number < 8: # the maximum displayed number of opponent's cards is 8
                self.opponent_cards[self.opponent_cards_number].place_forget() # the exact number of opponent's cards has to be displayed (if < 8)

            self.game_log.write(f"the opponent is playing: {return_suit_value(card_id)}\n")

        if value == 0x080: # svrsek
            if player is self:
                self.popup_info() # the user has to be asked about svrsek (choice of suit)
            else: # the player is the opponent
                result = self.opponent.ask_about_svrsek() # the opponent has to be asked choice of suit
                self.game_log.write(f"the opponent has chosen the suit: {return_suit_value(result)}\n")
                self.rival_play(self.opponent, result)  # let the user play
        else: # not svrsek:
            if value <= 2:  # eso or sedma
                if value == 0x001: # sedma
                    self.tasks_pending |= 0x08 # sedma is the only allowed card to be played now
                    self.cards_to_draw += 2 # cummulating
                else: # value == 0x002 (eso)
                    self.tasks_pending |= 0x04 # eso is the only allowed card to be played now
                    if player is not self: # the player is the opponent (the opponent has just played eso against the user)
                        self.pass_button.place(relx = 3.5 * 0.125, rely = 2.70 * 0.25, anchor="center") # the user has the chance not to do anything (pass)
                        self.root.update_idletasks()
                    else:
                        self.pass_button.place_forget() # if there is the pass button displayed, it has not been used, we have to remove it from the screen
            self.rival_play(player, card_id)  # let the other player play

    def rival_play(self, player, new_actual_card_id: int = None) -> None:
        """
        the function has to:
            switch the roles of players (the player who played won't and the player who didn't will play)
            handle communication with the opponent
            change actual card's id (and update actual suit's icon) if the player played any card
            decide, whether a player has won

        :param player: the player that played
        :param new_actual_card_id: if the player played any card, this is its id (so that we can change actual_card and actual_suit_icon)
        :return: nothing
        """

        def update_actual_suit() -> None:
            """
            change actual_card
            changes actual_suit_icon (tells the player what suit is actual and correct)
            :return: nothing
            """
            nonlocal self, new_actual_card_id
            self.actual_card = new_actual_card_id
            self.actual_suit_icon.config(image = self.img_archiver.get_suit_image(new_actual_card_id & 0xF00)) # icon's suit image is the actual suit's image
            self.root.update_idletasks()

        def compute_wait(time0: float, time1: float, minimal: float = self.minimal_delay) -> int:
            """
            computes the delay of answer of the opponent (if the opponent played any card, drawing and passing time is different)
            :param time0: first recorded time
            :param time1: second recorded time
            :param minimal: minimal difference between time0 and time1
            :return: total amount of time of which the opponent should wait
            """
            nonlocal self
            difference = abs(time1 - time0) # how much time passed betwen t0 and t1
            if difference < minimal: # we have to set the opponent's delay so that it will look more natural
                return int((minimal - difference) * 1000) # in miliseconds, the opponent will wait minimal delay time (in total)
            else: # it has taken the opponent enough time to play his cards
                return 0 # no more time to wait

        try:
            if new_actual_card_id is not None: update_actual_suit() # the player played a card
            if player == self: # let the opponent play
                if self.user_cards_number > 0: # the user has not won
                    # writing into game_log:
                    self.game_log.write(f"\nthe opponent is on turn, the top card = {return_suit_value(self.actual_card)}\n"
                                        f"opponent's cards:\n")
                    self.save_cards_to_log(self.opponent.values)

                    self.whose_turn_is_it("opponent's") # changing on_turn_info
                    t0 = time()
                    if self.tasks_pending & 0x0C == 0x00: # not eso nor sedma
                        result = self.opponent.play(self.actual_card, self.user_cards_number) # opponent's decision
                        delay = compute_wait(t0, time()) # how much time the opponent should wait
                        if result != 4352: # the opponent is playing a card
                            self.root.after(delay, partial(self.put_and_set, result, player = self.opponent)) # after the delay, let everything handle the put_and_set function
                        else: # the opponent is drawing
                            wait = self.opponent_draw() # give a card to the opponent, wait how much time it will take him to take the card

                            self.root.after(wait, partial(self.rival_play,self.opponent)) # after the delay, let the user play
                    else: # eso or sedma (the opponent is defending)
                        result = self.opponent.defend(self.actual_card) # either a card or nothing
                        if result != 4352: # the opponent has got a card with the same value
                            delay = compute_wait(t0, time())
                            self.root.after(delay, partial(self.put_and_set, result, player = self.opponent))
                        else: # the opponent hasn't got anything
                            wait = 0 # how much time is the procedure  going to take the opponent
                            if self.cards_to_draw > 0: # the opponent lost a "sedma fight"
                                for _ in range(self.cards_to_draw): # the opponent has to take this number of cards
                                    wait += self.opponent_draw(wait) # so that the user sees the animation looking good
                                self.cards_to_draw = 0 # there are no more cards to draw
                            else: # the opponent lost an "eso fight"
                                wait = 500
                                self.game_log.write("the opponent is passing\n")

                            self.end_task_code(0xF3) # not eso nor sedma state is actual
                            self.root.after(wait, partial(self.rival_play,self.opponent)) # let the user play
                else: # the user has just won
                    self.game_log.write("the user has won\n")
                    self.tasks_pending |= 0xFF # game over
                    self.root.after(1000, partial(self.popup_info,2)) # inform the user about his victory (after 1 s)

            else: # let the user play
                if self.opponent.number_of_cards > 0: # the opponent has not won yet
                    # writing into game_log:
                    self.game_log.write(f"\nthe user is on turn, top card = {return_suit_value(self.actual_card)}\n"
                                        f"user's cards:\n")
                    self.save_cards_to_log(self.player_cards)

                    self.end_task_code(0xEF) # the user is allowed to play/draw
                    self.whose_turn_is_it("your") # setting the on_turn_info correctly
                else: # the opponent has just won
                    self.game_log.write("the opponent has won\n")
                    self.tasks_pending |= 0xFF # game over
                    self.root.after(1000, partial(self.popup_info,3)) # informing the user about his loss

        except RuntimeError: #not enough cards in decks (or anything not expected)
            self.handle_no_cards_in_decks()

    def handle_no_cards_in_decks(self) -> None:
        """
        called only when a player wants to draw from decks and it's not possible
        :return: nothing
        """
        self.tasks_pending |= 0xFF # game over
        self.game_log.write("Not enough cards in decks\n")
        if self.user_cards_number > self.opponent.number_of_cards: # the player that has more cards has lost
            self.game_log.write("The opponent has won\n")
            self.popup_info(3)  # the opponnent has won
        else:
            self.game_log.write("The opponent has won\n")
            self.popup_info(2)  # the user has won

    def opponent_draw(self, extra_wait: int = 0) -> int:
        """
        makes the opponent draw a card, also changes the number of opponent's cards displayed on GUI screen
        :param extra_wait: how much extra time should the opponent wait to draw a card (=> total wait = extra_wait + delay)
        :return: delay - how much time is the opponent waiting in total minus extra_wait
        """
        delay = 1000 * self.minimal_delay // 2 # in milliseconds, computed from minimal delay (in seconds)
        i = self.opponent_cards_number % 8 # the current last used opponent's cards slot
        card_to_draw = self.card_decks.draw() # card_id of card the opponent gets
        #following 3 calls happen after delay + extra_wait milliseconds:
        self.root.after(delay + extra_wait, partial(self.opponent.draw_card, card_to_draw)) # giving the opponent his card
        self.root.after(delay + extra_wait, partial(self.opponent_cards[i].place, # placing the card's back on screen
                                                    relx = 0.125 * i, rely = 0))
        self.root.after(delay + extra_wait, partial(self.game_log.write, # writing into game_log
                                                    f"the opponent is drawing a card: {return_suit_value(card_to_draw)}\n"))
        self.opponent_cards_number += 1
        self.root.update_idletasks()
        return delay #to configure with other parts of code

    def end_task_code(self, code: int = 0) -> None:
        """
        bit ands tasks_pending with this code
        :param code: code that is going to be bit-anded on tasks_pending
        :return: nothing
        """
        self.tasks_pending &= code

    #called from the outer space (the only method):
    def mainloop(self) -> bool:
        """
        called if the GUI is set up; and we want to start the game
        :return: information whether the user wants to carry on playing or not
        """
        self.game_log.write("new game:\n")
        self.tasks_pending |= 0x30  # the beginning, nothing is happening in the game itself
        self.popup_info(0) # the heads/tails frame pops up
        self.root.mainloop() # tkinter mainloop
        return self.another_game # whether the user wants to continue playing