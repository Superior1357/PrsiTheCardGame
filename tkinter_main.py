from tkinter import *
from PIL import Image, ImageTk
from time import sleep
from gmpy2 import bit_scan1 as bit_scan1
root = Tk()
root.title("Hra - prsi")
root.attributes("-fullscreen", True)

class MyButton():
    def __init__(self, suit):
        self.suit = suit
        b = Button(root, text=suity[i], command=lambda: show_specified_cards(suit))
        b.place(x = 80*suit, y = 0)

screen_width = root.winfo_width()
screen_height = root.winfo_height()

x_border_size = screen_width//100
y_border_size = screen_height//36

in_hand = [0xAD, 0xD3, 0xD0, 0x20] #for every suit (log(id) - 8), which cards the player has
current_suit = 0 #by default: srdce

def compute_x(i):
    global x_border_size, screen_width
    return (i + 5 / 8) * x_border_size + i * (screen_width - 9 * x_border_size) // 8

def compute_y_down():
    global y_border_size, screen_height
    return - y_border_size + 3 * screen_height // 4

def compute_y_center():
    global y_border_size, screen_height
    return - y_border_size + 1.5 * screen_height // 4


def compute_linear_id(bit_id):
    value_id_log = bit_scan1(bit_id)
    suit_id_log = bit_scan1(bit_id & 0xF00) - 8
    return suit_id_log * 4 + value_id_log

def show_specified_cards(suit):
    global img_achiever, player_cards, img_achiever, root
    for i in range(8):
        button = player_cards[i]
        if in_hand[suit] & (1 << i) != 0x00:
            button.config(image=img_achiever[suit * 8 + i])
            button.place(x=compute_x(i), y=compute_y_down())
        else:
            button.place_forget()
    root.update_idletasks() #to refresh all the cards

player_cards = [Button(root) for _ in range(8)]

img_achiever = [None]*32 #to keep images in memory
back_img = ImageTk.PhotoImage(Image.open("pics/back.png").resize(((screen_width - 9 * x_border_size) // 8, screen_height // 4)))
top_card_id = 0x201

for j in range(4):
    for i in range(8):
        img = ImageTk.PhotoImage(Image.open("pics/"+str(1 << (8+j))+"/"+str(1 << i) + ".jpg").resize(((screen_width - 9 * x_border_size) // 8, screen_height // 4)))
        img_achiever[j*8 + i] = img

suity = ["Srdce", "Zaludy", "Listy", "Kule"]
l = []
for i in range(4):
    b = MyButton(i)
    l.append(b)


top_card = Button(root, image = img_achiever[compute_linear_id(top_card_id)] )
top_card.place(x=compute_x(3), y=compute_y_center())
draw_card = Button(root, image = back_img)
draw_card.place(x=compute_x(4), y=compute_y_center())

def ff():
    global b
    b.config(text="bb", image=img_achiever[compute_linear_id(top_card_id)])


b = Button(text="ahooj", command=ff)
b.place(x=compute_x(5), y=compute_y_center())



root.mainloop()