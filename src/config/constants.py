'''
This file contains all the constants used in the project.
Do not touch this file unless you know what you are doing.

'''


INTRO_NAME = (r"       ___           ___           ___           ___                        ___           ___           ___           ___           ___           ___           ___       ___  "
               "\n"
              r"      /\  \         /\  \         /\  \         /\__\                      /\  \         /\  \         /\  \         /\  \         /\  \         /\  \         /\__\     /\__\ "
               "\n"
              r"     /::\  \       /::\  \       /::\  \       /:/  /                     /::\  \       /::\  \       /::\  \       /::\  \       /::\  \       /::\  \       /:/  /    /:/  / "
               "\n"
              r"    /:/\:\  \     /:/\:\  \     /:/\ \  \     /:/__/                     /:/\:\  \     /:/\:\  \     /:/\ \  \     /:/\:\  \     /:/\:\  \     /:/\:\  \     /:/  /    /:/  /  "
               "\n"
              r"   /::\~\:\__\   /::\~\:\  \   _\:\~\ \  \   /::\  \ ___                /::\~\:\__\   /::\~\:\  \   _\:\~\ \  \   /::\~\:\  \   /::\~\:\__\   /::\~\:\  \   /:/  /    /:/  /   "
               "\n"
              r"  /:/\:\ \:|__| /:/\:\ \:\__\ /\ \:\ \ \__\ /:/\:\  /\__\              /:/\:\ \:|__| /:/\:\ \:\__\ /\ \:\ \ \__\ /:/\:\ \:\__\ /:/\:\ \:|__| /:/\:\ \:\__\ /:/__/    /:/__/    "
                "\n"
              r"  \:\~\:\/:/  / \/__\:\/:/  / \:\ \:\ \/__/ \/__\:\/:/  /              \:\~\:\/:/  / \/__\:\/:/  / \:\ \:\ \/__/ \:\~\:\ \/__/ \:\~\:\/:/  / \/__\:\/:/  / \:\  \    \:\  \    "
                "\n"                          
              r"   \:\ \::/  /       \::/  /   \:\ \:\__\        \::/  /                \:\ \::/  /       \::/  /   \:\ \:\__\    \:\ \:\__\    \:\ \::/  /       \::/  /   \:\  \    \:\  \   "
                "\n"
              r"    \:\/:/  /        /:/  /     \:\/:/  /        /:/  /                  \:\/:/  /        /:/  /     \:\/:/  /     \:\ \/__/     \:\/:/  /        /:/  /     \:\  \    \:\  \  "   
                "\n"
              r"     \::/__/        /:/  /       \::/  /        /:/  /                    \::/__/        /:/  /       \::/  /       \:\__\        \::/__/        /:/  /       \:\__\    \:\__\ "
                "\n"
              r"      ~~            \/__/         \/__/         \/__/                      ~~            \/__/         \/__/         \/__/         ~~            \/__/         \/__/     \/__/ ")

# Batters box labeled in a 5x5 grid, ranging from numbers 1-25
# This is the default grid that the game will use
# Balls that hit the 7,8,9, 12,13,14, 17,18,19 locations will be considered a strike
# All other locations will be considered a ball
BATTERS_BOX = [
    ['1', '2', '3','4','5'],
    ['6', '7', '8','9','10'],
    ['11', '12', '13','14','15'],
    ['16', '17', '18','19','20'],
    ['21', '22', '23','24','25']
]

INIT_BOX_CHAR = 'o'

def display_batters_box(batters_box, debug=False):
    strikeZoneHorizontalBorder = "---------------"
    
    for row in range(len(batters_box)):

        if row == 1:
            print(f"  {strikeZoneHorizontalBorder}")
        if row == 1 or row == 2 or row == 3:
          print("  |", end=" ")
        for col in range(len(batters_box[row])):
            if batters_box[row][col] == INIT_BOX_CHAR:
              print(" ", end=" ")
            else:
              print(batters_box[row][col], end=" ")
        if row == 1 or row == 2 or row == 3:
          print("  |")
        else:
           print()
        if row == 3:
          print(f"  {strikeZoneHorizontalBorder}")
          



VERSION = "v0.1.0"

