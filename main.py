from Graphics_modules.objects import * # see Graphics_modules.Objects
import tkinter as tk # see Python docs, for making GUI

root = tk.Tk() # everything is going to be placed on thhis

root.title("Hra - prsi")
root.attributes("-fullscreen", True) # the game is played fullscreen
root.configure(background="#262626") # the background color is going to be gray

root.update_idletasks() # to refresh the root

# to configure card images and GUI:
screen_width = root.winfo_width()
screen_height = root.winfo_height()

img_archiver = ImgArchiver(pics_path="pics", x_size=int(0.95 * screen_width // 8), y_size=screen_height // 4) # setting up all images
carry_on = True # if the user wants to play again

while carry_on: # the user still wants to play
    for widget in root.winfo_children(): # clearing after the last game (if there was any)
        widget.destroy()

    GUI = TkinterGUI1(img_archiver, root, game_log=open("game_log.txt", "w")) # setting up the GUI itself
    carry_on = GUI.mainloop() # the game itself, returns info whether the user wants to carry on playing or not

    GUI.game_log.close() # game over, we have to close the game_log