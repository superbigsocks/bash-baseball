import time
from config import constants as constants
import Baseball

class GameSession:

    def __init__(self, debug=False):
        if not debug:
            self.start_intro_screen()
        

    def start_intro_screen(self):
        print("[INFO]: Starting game session...")
        time.sleep(1)

        print("[INFO]: Local session initialized.")
        print("[INFO]: Generating intro screen...")
        time.sleep(.1)
        
        # Printing the ASCII art intro :)
        print()
        print(constants.INTRO_NAME)
        print()
        print()

        print(f"Welcome to bash-baseball {constants.VERSION}!")
        time.sleep(.1)
        print()
        print("This is a simple baseball game that you can play in your terminal.")

    def batting_practice(self):
        # Initialize the Baseball class
        b = Baseball.Baseball()


