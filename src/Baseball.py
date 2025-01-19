import sys
from config import constants as constants

class Baseball:

    def __init__(self):
        self.batters_box = constants.BATTERS_BOX
        self.init_batters_box()
        self.print_batters_box() 

    def init_batters_box(self):
        for row in range(len(self.batters_box)):
            for col in range(len(self.batters_box[row])):
                self.batters_box[row][col] = constants.INIT_BOX_CHAR
        
    def print_batters_box(self):
        constants.display_batters_box(self.batters_box, debug=False)

    '''
        Strikes: [1,1], [1,2], [1,3], [2,1], [2,2], [2,3], [3,1], [3,2], [3,3]

    '''
    def calculate_hit(self):
        pass

