from Graphics_modules.Objects import *
import tkinter as tk

root = tk.Tk()

root.title("Hra - prsi")
root.attributes("-fullscreen", True)
root.configure(background="#262626")

screen_width = root.winfo_width()
screen_height = root.winfo_height()

img_archiver = ImgArchiver(pics_path="pics", x_size=int(0.95 * screen_width // 8), y_size=screen_height // 4)
carry_on = True #if the user wants to play again

while carry_on:
    for widget in root.winfo_children(): #clearing
        widget.destroy()

    GUI = TkinterGUI1(img_archiver, root, game_log=open("game_log.txt", "w"))
    carry_on = GUI.mainloop()

    GUI.game_log.close()

#TODO: better implementation of error handling