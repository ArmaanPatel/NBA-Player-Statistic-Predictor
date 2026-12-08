# Import pandas
import pandas as pd 

# Import numpy
import numpy as np  

# Load the cleaned box scores from the Cleaned Data folder   
df = pd.read_csv("Cleaned Data/Cleaned Box Scores.csv")  

# Convert the game dates into a datetime format so that the games can be sorted and days of rest can be found 
df["Game_Date"] = pd.to_datetime(df["Game_Date"])    
    
# The six main stats that will be used   
# Points, Rebounds, Assists, Steals, Blocks, and 3-pointers made      
stats = ["Pts", "Reb", "Ast", "Stl", "Blk", "Fg3M"] 
    
# Find how much of each stat every team gives up per minute over the last 20 games   
# Uses every single player that played against the team so that it shows how the whole team defends overall  
# Add up all of the stats and minutes against each team for every single game    
team_games = df.groupby(["Opponent", "Game_Id", "Game_Date"])[stats + ["Min"]].sum().reset_index() 
    
# Sort each teams games from oldest to newest  
team_games = team_games.sort_values(["Opponent", "Game_Date"])  
    
# Group the games by team so that each team only uses its own past games   
teams = team_games.groupby("Opponent")

# shift(1) leaves out the current game so only the games before it are used  
past_minutes = teams["Min"].shift(1) 

# Get the total minutes played against each team over its last 20 games 
total_minutes = past_minutes.groupby(team_games["Opponent"]).rolling(20, min_periods = 1).sum().reset_index(level = 0, drop = True) 

# Go through each of the six stats
for stat in stats:
    # shift(1) leaves out the current game for the stat
    past_stat = teams[stat].shift(1) 

    # Get the total of the stat that the team gave up over its last 20 games not counting the current game 
    total_stat = past_stat.groupby(team_games["Opponent"]).rolling(20, min_periods = 1).sum().reset_index(level = 0, drop = True) 

    # Divide by the total minutes to get how much of the stat the team gives up per minute  
    team_games["Opp_" + stat + "_Allowed"] = total_stat / total_minutes 

# Get the IDs of the players who played in either the 2025-26 or 2026-27 season 
# Last season is included so that players who are hurt this season still count as current players 
active_players = df[df["Season"].isin(["2025-26", "2026-27"])]["Player_Id"] 
 
# Keep only the games from the current players  
df = df[df["Player_Id"].isin(active_players)] 

# Sort the games by player and then by the game date from oldest to newest  
df = df.sort_values(["Player_Id", "Game_Date"]) 

# Group the games by player so that each average only uses that players own games   
players = df.groupby("Player_Id") 

# Go through each of the six stats and the minutes played 
for stat in stats + ["Min"]: 
    # shift(1) leaves out the current game so that it is not part of its own average 
    past_games = players[stat].shift(1) 

    # Go through the last 3, 5, and 10 games
    for n in [3, 5, 10]:
        # Find the players average over his last n games 
        df[stat + "_Last_" + str(n)] = past_games.groupby(df["Player_Id"]).rolling(n, min_periods = 1).mean().reset_index(level = 0, drop = True) 

# Group the games by player and season to find each players average for the current season 
seasons = df.groupby(["Player_Id", "Season"]) 

# Go through each of the six stats
for stat in stats:
    # Add up the stat for the season so far and take away the current game so only the games before it are used
    season_total = seasons[stat].cumsum() - df[stat]

    # Divide by the number of games before the current one to find the players average so far this season 
    df[stat + "_Season_Avg"] = season_total / seasons.cumcount()

    # Use the last 10 games average for the first game of each season since there is no season average yet  
    df[stat + "_Season_Avg"] = df[stat + "_Season_Avg"].fillna(df[stat + "_Last_10"]) 
    
    # shift(1) leaves out the current game for the per minute stat 
    past_per_min = players[stat + "_Per_Min"].shift(1) 

    # Find the players per minute average for the stat over his last 10 games 
    df[stat + "_Per_Min_Last_10"] = past_per_min.groupby(df["Player_Id"]).rolling(10, min_periods = 1).mean().reset_index(level = 0, drop = True) 

# Find the number of days since the players last game 
df["Days_Rest"] = players["Game_Date"].diff().dt.days 

# Set the first game and any rest over a week to 7 days since more than a week of rest is about the same  
df["Days_Rest"] = df["Days_Rest"].fillna(7).clip(upper = 7)  
    
# Value of 1 means a playoff or play-in game and value of 0 means any other game
df["Is_Playoffs"] = df["Game_Type"].isin(["Playoffs", "PlayIn"]).astype(int)  
  
# Add the opponent defense columns to each players game by matching the opponent and the game 
df = df.merge(team_games.drop(columns = stats + ["Min", "Game_Date"]), on = ["Opponent", "Game_Id"]) 

# Go through each of the six stats
for stat in stats:
    # Make a practice line by rounding the last 10 games average down and adding 0.5 like a sportsbook does
    # For example an average of 24.3 points would be a line of 24.5 points 
    df[stat + "_Line"] = np.floor(df[stat + "_Last_10"]) + 0.5 
    
    # Value of 1 means the player went over the line and value of 0 means the player went under it 
    df[stat + "_Over"] = (df[stat] > df[stat + "_Line"]).astype(int) 
   
# Get rid of every players first game since there are no past games to use for it 
df = df.dropna() 

# Round every decimal number to 6 decimal places so the file is small enough to upload to GitHub 
decimals = df.select_dtypes("float").columns 
df[decimals] = df[decimals].round(6) 
     
# Save features as a CSV file in the Cleaned Data folder 
df.to_csv("Cleaned Data/Box Score Features.csv", index = False) 
   
# Print the total number of current players 
print(f"The number of active players in the features data is {df['Player_Id'].nunique()}") 
 
# Print the total number of rows 
print(f"\nThe number of rows in the features data is {len(df)}") 
 
# Print the total number of columns
print(f"\nThe number of columns in the features data is {len(df.columns)}") 