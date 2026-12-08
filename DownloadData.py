# Import pandas
import pandas as pd

# Import time to wait inbetween downloads since NBA.com is able to block too many downloads that happen in a row
import time
 
# Import leaguegamelog from the nba_api which gets every single players box score from NBA.com
from nba_api.stats.endpoints import leaguegamelog   

# Make an empty list to store the box scores from every season as well as game type
all_games = [] 
    
# Go through every single season starting from 2003-04 which was Lebron James rookie season to current day 2026-27
for year in range(2003, 2027):   
    # Make the season name the same exact way that NBA.com has them like "2003-04"
    season = str(year) + "-" + str(year + 1)[2:]

    # Include both the regular season and playoff games 
    game_types = ["Regular Season", "Playoffs"] 

    # Add the play-in games which started from the 2019-20 season as that is when the play-in started
    if year >= 2019:  
        game_types.append("PlayIn") 

    # Add NBA cup games starting from the 2023-24 season as that is when they started
    # NBA.com uses "IST" to identify these games which stands for In-Season Tournament
    if year >= 2023:
        game_types.append("IST")
    
    # Go through each type of game in the current season
    for game_type in game_types:
        # Download every single players box score for this current season and the game type with "P" giving one row per player per game  
        games = leaguegamelog.LeagueGameLog(season = season, season_type_all_star = game_type, player_or_team_abbreviation = "P") 

        # Convert the downloaded box scores into a dataframe
        df = games.get_data_frames()[0] 
   
        # Made the column names look clean so each word starts with a capital letter
        df.columns = df.columns.str.title() 
  
        # Add a column to identify which season each game comes from  
        df["Season"] = season 

        # Add a column with the type of game  
        df["Game_Type"] = game_type 
    
        # Add the box scores for this season and the game type to the list  
        all_games.append(df) 

        # Print the total number of rows downloaded for this current season and game type
        print(f"The number of rows downloaded for the {season} {game_type} games is {len(df)}") 
    
        # Made it wait 2 seconds before downloading the next set of games so that NBA.com does not block it 
        time.sleep(2) 
    
# Combine all the downloaded box scores into a single dataframe 
all_games = pd.concat(all_games)    

# Keep only the columns that are needed so the file is small enough to upload to GitHub  
all_games = all_games[["Player_Id", "Player_Name", "Game_Id", "Game_Date", "Matchup", "Season", "Game_Type",
                       "Min", "Pts", "Reb", "Ast", "Stl", "Blk", "Fg3M"]]   
  
# Save original downloaded data as a CSV file in the Raw Data folder 
all_games.to_csv("Raw Data/NBA Box Scores.csv", index = False)    
    
# Print the total number of rows downloaded from all the seasons and game types 
print(f"\nThe total number of rows downloaded from NBA.com is {len(all_games)}") 