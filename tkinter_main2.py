from Game_modules.functions import *
from Game_modules.objects import *
from Graphics_modules.Objects import *
from Graphics_modules.functions import *
from PIL import Image, ImageTk
import tkinter as tk

root = tk.Tk()

root.title("Hra - prsi")
root.attributes("-fullscreen", True)

screen_width = root.winfo_width()
screen_height = root.winfo_height()



img_achiever = ImgAchiever(pics_path="pics", x_size=screen_width//8, y_size=screen_height//4)


GUI = TkinterGUI1(PCPlayer(1), Decks(), img_achiever , root, tk, screen_width, screen_height)
GUI.mainloop()

#TODO: konecne implementovat svrsky, implementovat ukazatel aktualniho suitu

#TODO: custom utvareni decku
#TODO: volitelne: vylepsit taktiku protivnika