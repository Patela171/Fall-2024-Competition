# Welcome to
# __________         __    __  .__                               __
# \______   \_____ _/  |__/  |_|  |   ____   ______ ____ _____  |  | __ ____
#  |    |  _/\__  \\   __\   __\  | _/ __ \ /  ___//    \\__  \ |  |/ // __ \
#  |    |   \ / __ \|  |  |  | |  |_\  ___/ \___ \|   |  \/ __ \|    <\  ___/
#  |________/(______/__|  |__| |____/\_____>______>___|__(______/__|__\\_____>
#
# This file can be a nice home for your Battlesnake logic and helper functions.
#
# To get you started we've included code to prevent your Battlesnake from moving backwards.
# For more info see docs.battlesnake.com

import random
import typing

directions = [
  {
      'x_offset': 1,
      'y_offset': 0,
      'direction_name': 'right'
  },
  {
      'x_offset': -1,
      'y_offset': 0,
      'direction_name': 'left'
  },
  {
      'x_offset': 0,
      'y_offset': 1,
      'direction_name': 'up'
  },
  {
      'x_offset': 0,
      'y_offset': -1,
      'direction_name': 'down'
  },
]

board_width = 0
board_height = 0


# info is called when you create your Battlesnake on play.battlesnake.com
# and controls your Battlesnake's appearance
# TIP: If you open your Battlesnake URL in a browser you should see this data
def info() -> typing.Dict:
    print("INFO")

    return {
        "apiversion": "1",
        "author": "Patela",  # TODO: Your Battlesnake Username
        "color": "#05e5fa",  # TODO: Choose color
        "head": "dragon",  # TODO: Choose head
        "tail": "ion",  # TODO: Choose tail
    }


# start is called when your Battlesnake begins a game
def start(game_state: typing.Dict):
    print("GAME START")


# end is called when your Battlesnake finishes a game
def end(game_state: typing.Dict):
    print("GAME OVER\n")


# move is called on every turn and returns your next move
# Valid moves are "up", "down", "left", or "right"
# See https://docs.battlesnake.com/api/example-move for available data
def move(game_state: typing.Dict) -> typing.Dict:
    #Variables
    global board_width, board_height
    my_head = game_state["you"]["body"][0]  # Coordinates of your head
  
    board_width = game_state['board']['width']
    board_height = game_state['board']['height']
  
    if game_state["you"]["health"] != 100:
      my_body = game_state["you"]["body"][:-1]
    else:
      my_body = game_state["you"]["body"]
  
    closest_pellet = getClosestFood(game_state, my_head)
    my_tail = game_state["you"]["body"][-1]

    is_move_safe = findAllSafeMoves(game_state, my_head, my_body, False, cautious=True)
  
    # Are there any safe moves left?
    safe_moves = []
    for move, isSafe in is_move_safe.items():
        if isSafe:
            safe_moves.append(move)

    # Figure out which of the safe moves, aren't dead ends
    look_ahead = findLookAheadSafeMoves(safe_moves, 6, game_state, my_head, my_body)
    
    #Run this is I have safe moves available
    if len(safe_moves) > 0:  
      if closest_pellet != None and game_state["you"]["health"] <= 50:
        for best_move in bestDirections(board_width, board_height, closest_pellet, my_head):
          if best_move in safe_moves:
            next_move = best_move
            break
          else:
            next_move = random.choice(safe_moves)

      else:
        for best_move in bestDirections(board_width, board_height, my_tail, my_head):
          if best_move in safe_moves:
            next_move = best_move
            break
          else:
            next_move = random.choice(safe_moves)

    if len(look_ahead) > 0:
      if closest_pellet != None and game_state["you"]["health"] <= 50:
        for best_move in bestDirections(board_width, board_height, closest_pellet, my_head):
          if best_move in look_ahead:
            next_move = best_move
            break
          else:
            next_move = random.choice(look_ahead)

      else:
        for best_move in bestDirections(board_width, board_height, my_tail, my_head):
          if best_move in look_ahead:
            next_move = best_move
            break
          else:
            next_move = random.choice(look_ahead)
  
    #Run if there is no safe moves available
    if (len(safe_moves) + len(look_ahead)) == 0:
      #Find new safe moves without being cautious
      is_move_safe = findAllSafeMoves(game_state, my_head, my_body, False, cautious=False)
  
      # Are there any safe moves left?
      safe_moves = []
      for move, isSafe in is_move_safe.items():
          if isSafe:
              safe_moves.append(move)
      if len(safe_moves) > 0:
        next_move = random.choice(safe_moves)
  
      else:
        print(f"MOVE {game_state['turn']}: No safe moves detected! Moving down")
        return {"move": "down"}

    # Miscellaneous

    print(f"MOVE {game_state['turn']}: {next_move}")
    return {"move": next_move}
          
  #Helper function for Aryan's Snake
def hasSafeMove(is_move_safe):
  safe_moves = []
  for move, isSafe in is_move_safe.items():
      if isSafe:
          safe_moves.append(move)
  return len(safe_moves) != 0

def convertToArray(is_move_safe):
    safe_moves = []
    for move, isSafe in is_move_safe.items():
        if isSafe:
            safe_moves.append(move)
    return safe_moves
  
def findLookAheadSafeMoves(safe_moves, current_step, game_state, my_head, my_body):
    # figure out which of the safe moves, arent dead ends
    look_ahead_safe_moves = []

    for move in safe_moves:
      for direction in directions:
          if move == direction['direction_name']:
              new_head = addDirection(my_head, direction)
              new_body = [new_head] + my_body
              current_safe_moves = convertToArray(
                  findAllSafeMoves(game_state, new_head, new_body, True))
              if len(current_safe_moves) > 0:
                  if current_step == 1:
                      look_ahead_safe_moves.append(direction['direction_name'])
                  elif len(
                          findLookAheadSafeMoves(current_safe_moves, current_step - 1,
                                                 game_state, new_head,
                                                 new_body)) > 0:
                      look_ahead_safe_moves.append(direction['direction_name'])
        
    return look_ahead_safe_moves

def findAllSafeMoves(game_state, my_head, my_body, look_ahead, cautious=True):
  is_move_safe = {
      "up": True, 
      "down": True, 
      "left": True, 
      "right": True
    } # Move safe array

  # If statements check if Battlesnake is going to crash into a wall
  if my_head["x"] == 0:
      is_move_safe["left"] = False
      
  elif my_head["x"] == board_width - 1:
      is_move_safe["right"] = False
      
  if my_head["y"] == 0:
      is_move_safe["down"] = False
      
  elif my_head["y"] == board_height - 1:
        is_move_safe["up"] = False

  for direction in directions:
      if addDirection(my_head, direction) in my_body:
          is_move_safe[direction['direction_name']] = False
        
  enemies = getEnemies(game_state)
  # Loop through all enemies and see if they are 
  # Occupying an adjacent spot   
  for enemy in enemies:
      for direction in directions:
        if enemy["health"] != 100:
          if addDirection(my_head, direction) in enemy['body'][:-1]:
              is_move_safe[direction['direction_name']] = False
        else:
          if addDirection(my_head, direction) in enemy['body']:
              is_move_safe[direction['direction_name']] = False
            
  # Avoid enemy heads, IF they are bigger or equal to us
  # Get the length of my snake
  if cautious:
    myLength = game_state["you"]["length"]
    for enemy in enemies:
      # Check if the enemy snake is longer 
      if enemy["length"] >= myLength or look_ahead:
        # Find all points around the enemy snake's head
        enemyDeathZone = []
        for direction in directions:
          enemyDeathZone.append(addDirection(enemy["head"], direction))
        
        for direction in directions:
            if addDirection(my_head, direction) in enemyDeathZone:
                is_move_safe[direction['direction_name']] = False
              
  # Avoid hazards
  if cautious:
    for direction in directions:
      if addDirection(my_head, direction) in game_state["board"]["hazards"]:
          is_move_safe[direction['direction_name']] = False

  return is_move_safe

# Returns where the closest food pellet is, to the parameter "position"
def getClosestFood(game_state, position):
  food = game_state['board']['food']

  # Find the closest food pellet
  closest_pellet_dist = float('inf')
  closest_pellet = None
  for food_pellet in food:
      dist = distBetween(food_pellet, position)
      if dist < closest_pellet_dist:
          closest_pellet_dist = dist
          closest_pellet = food_pellet
  return closest_pellet

def addDirection(position, direction):
  return {
      'x': (position['x'] + direction['x_offset']) % board_width,
      'y': (position['y'] + direction['y_offset']) % board_height
  }
  
def getEnemies(game_state):
  my_id = game_state['you']['id'] # Id of my snake
  enemies = game_state['board']['snakes'] # Array of all snakes
  # Filter my snake out of the array of all snakes
  for enemy in enemies:
    if enemy['id'] == my_id:
      enemies.remove(enemy)
      break
  return enemies

def distBetween(p1, p2):
    return abs(p1['x'] - p2['x']) + abs(p1['y'] - p2['y'])

  #Gives array of best directions to go in to get to the food quickly
def bestDirections(width, height, pellet, head):
    directions = []
    x_dist = abs(head['x'] - pellet['x'])
    y_dist = abs(head['y'] - pellet['y'])
    if head['x'] < pellet['x']:
      directions.append("right")
      
      if x_dist > width / 2:
        directions.append("left")
      else:
        directions.append("right")
      
    if head['x'] > pellet['x']:
      directions.append("left")
      
      if x_dist > width / 2:
        directions.append("right")
      else:
        directions.append("left")
        
    if head['y'] < pellet['y']:
      directions.append("up")

      if y_dist > height / 2:
        directions.append("down")
      else:
        directions.append("up")
        
    if head['y'] > pellet['y']:
      directions.append("down")
      if y_dist > height / 2:
        directions.append("up")
      else:
        directions.append("down")
        
    return directions   

# Start server when `python main.py` is run
if __name__ == "__main__":
    from server import run_server

    run_server({"info": info, "start": start, "move": move, "end": end})
