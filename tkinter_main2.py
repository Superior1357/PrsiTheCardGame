from Graphics_modules.Objects import *
import tkinter as tk

root = tk.Tk()

root.title("Hra - prsi")
root.attributes("-fullscreen", True)

screen_width = root.winfo_width()
screen_height = root.winfo_height()

img_achiever = ImgAchiever(pics_path="pics", x_size=screen_width//8, y_size=screen_height//4)

GUI = TkinterGUI1(img_achiever , root, tk)
GUI.mainloop()

#TODO: dodelat umistovani, zacit premyslet nad nahradou (pripadne tam nechat texty, to vlastne staci)

#TODO: volitelne: custom utvareni decku
#TODO: volitelne: vylepsit taktiku protivnika