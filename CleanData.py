# Import pandas 
import pandas as pd  

# Load the raw box scores from NBA.com 
df = pd.read_csv("Raw Data/NBA Box Scores.csv") 

# Print the total number of rows in the raw data before cleaning 
print(f"The number of rows in the raw data is {len(df)}") 
   
# Convert the games dates into a datetime format so that the games can be sorted by date    
df["Game_Date"] = pd.to_datetime(df["Game_Date"])  

# Only keep the games up to December 4, 2026 so that the data stays the same every time the code is run
df = df[df["Game_Date"] <= "2026-12-04"]
    
# NBA Cup games are also included in the regular season data so most show up twice 
# Get the game IDs of all the regular season games    
regular_games = df[df["Game_Type"] == "Regular Season"]["Game_Id"] 

# Remove NBA Cup games that are already in the regular season data 
# Keep the NBA Cup finals since those are not counted as a regular season game  
df = df[~((df["Game_Type"] == "IST") & (df["Game_Id"].isin(regular_games)))]
    
# Remove games where the player did not play any minutes  
df = df[df["Min"] > 0]  
 
# Check if the game was at home or if it was away using the matchup column
# For example "NYK vs. BOS" is a home game for New York and "NYK @ BOS" is an away game for New York 
# Value of 1 means a home game and value of 0 means an away game    
df["Is_Home"] = df["Matchup"].str.contains("vs.").astype(int) 
    
# Get the opponents three letter team abbreviation from the matchup 
df["Opponent"] = df["Matchup"].str[-3:]    
   
# Update the names of teams that moved or changed their names  
# Makes games against the same team using one consistent abbreviation so that it looks cleaner  
df["Opponent"] = df["Opponent"].replace({"NJN": "BKN", "NOH": "NOP", "NOK": "NOP", "SEA": "OKC"})
 
# The six main stats that will be used  
# Points, Rebounds, Assists, Steals, Blocks, and 3-pointers made 
stats = ["Pts", "Reb", "Ast", "Stl", "Blk", "Fg3M"] 

# Go through each of the six stats
for stat in stats:
    # Divide each stat by minutes played to calculate the per minute average
    # Rounded the results to 4 decimal places
    df[stat + "_Per_Min"] = (df[stat] / df["Min"]).round(4) 
    
# Keep only the columns that are needed
df = df[["Player_Id", "Player_Name", "Opponent", "Is_Home", "Game_Id", "Game_Date", "Season", "Game_Type",
         "Min", "Pts", "Reb", "Ast", "Stl", "Blk", "Fg3M",
         "Pts_Per_Min", "Reb_Per_Min", "Ast_Per_Min", "Stl_Per_Min", "Blk_Per_Min", "Fg3M_Per_Min"]] 
   
# Sort the games by player and then by the game date from oldest to newest   
df = df.sort_values(["Player_Id", "Game_Date"])   
  
# Save cleaned box scores as a CSV file in the Cleaned Data folder  
# Every player is still kept here so that each teams defense can be found using every player that it played against  
df.to_csv("Cleaned Data/Cleaned Box Scores.csv", index = False)  
    
# Print the total number of rows left after cleaning 
print(f"\nThe number of rows in the cleaned data is {len(df)}")  
 
# Print the date of the very first game in the cleaned data  
print(f"\nThe first game in the cleaned data is from {df['Game_Date'].min().date()}")    
  
# Print the date of the most recent game in the cleaned data  
print(f"\nThe last game in the cleaned data is from {df['Game_Date'].max().date()}")  