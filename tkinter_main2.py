from Graphics_modules.Objects import *
import tkinter as tk

root = tk.Tk()

root.title("Hra - prsi")
root.attributes("-fullscreen", True)

screen_width = root.winfo_width()
screen_height = root.winfo_height()

img_achiever = ImgAchiever(pics_path="pics", x_size=int(0.9*screen_width//8), y_size=int(0.9*screen_height//4))

GUI = TkinterGUI1(img_achiever , root, tk, game_log = open("game_log.txt", "w"))
GUI.mainloop()

GUI.game_log.close()

#TODO: volitelne: custom utvareni decku