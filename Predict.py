# Import pandas 
import pandas as pd     

# Import string to make the team names look clean   
import string 

# Import Ridge, Lasso, and Logistic Regression from sklearn 
from sklearn.linear_model import Ridge, Lasso, LogisticRegression       

# Import StandardScaler so all of features are on the same scale 
from sklearn.preprocessing import StandardScaler  

# Import make_pipeline so features get scaled before going to the model     
from sklearn.pipeline import make_pipeline  
 
# Welcome message that explains what the program does 
print("Welcome to the NBA Player Statistic Predictor!")     
print("This program predicts if a player will go over or under his sportsbook line for points, rebounds, assists, steals, blocks, and 3-pointers made")
    
# Load all features
df = pd.read_csv("Cleaned Data/Box Score Features.csv") 

# Load cleaned box scores to get each players and teams most recent games 
games = pd.read_csv("Cleaned Data/Cleaned Box Scores.csv") 
    
# Load the results from LinearModels.py   
results = pd.read_csv("Results/Linear Model Results.csv") 

# The six main stats that will be used 
# Points, Rebounds, Assists, Steals, Blocks, and 3-pointers made 
stats = ["Pts", "Reb", "Ast", "Stl", "Blk", "Fg3M"] 

# Menu of stats that the user can pick from 
stat_menu = {"1": ("Pts", "Points"), "2": ("Reb", "Rebounds"), "3": ("Ast", "Assists"),
             "4": ("Stl", "Steals"), "5": ("Blk", "Blocks"), "6": ("Fg3M", "3-Pointers Made")}  
 
# Every team name and the abbreviation that the data uses for it 
teams = {"hawks": "ATL", "celtics": "BOS", "nets": "BKN", "hornets": "CHA", "bulls": "CHI",
         "cavaliers": "CLE", "mavericks": "DAL", "nuggets": "DEN", "pistons": "DET", "warriors": "GSW",
         "rockets": "HOU", "pacers": "IND", "clippers": "LAC", "lakers": "LAL", "grizzlies": "MEM",
         "heat": "MIA", "bucks": "MIL", "timberwolves": "MIN", "pelicans": "NOP", "knicks": "NYK",
         "thunder": "OKC", "magic": "ORL", "76ers": "PHI", "suns": "PHX", "trail blazers": "POR",
         "kings": "SAC", "spurs": "SAS", "raptors": "TOR", "jazz": "UTA", "wizards": "WAS"} 

# Empty list to store the names of the columns that the models will use 
features = []  
 
# Go through each of the six stats and the minutes played
for stat in stats + ["Min"]: 
    # Go through the last 3, 5, and 10 games 
    for n in [3, 5, 10]:    
        # Add players average over their last n games 
        features.append(stat + "_Last_" + str(n))   

# Go through each of the six stats
for stat in stats:
    # Add players season average, per minute average, and how much the opponent gives up
    features.append(stat + "_Season_Avg")
    features.append(stat + "_Per_Min_Last_10")  
    features.append("Opp_" + stat + "_Allowed")     

# Include if game was home or away, days of rest, and if it was a playoff game or not
features = features + ["Is_Home", "Days_Rest", "Is_Playoffs"]   
    
# Empty dictionaries to store the best model for each stat and trained models
best_models = {}
models = {} 

# Go through each of the six stats and train the models once at the start
for stat in stats: 
    # The best model is the one with the lowest MAE in LinearModels.py 
    best_models[stat] = results[results["Stat"] == stat].sort_values("MAE").iloc[0]["Model"] 

    # Only train the best model since the baseline is just the last 10 games average
    if best_models[stat] == "Ridge": 
        models[stat] = make_pipeline(StandardScaler(), Ridge(alpha = 1.0)).fit(df[features], df[stat]) 
    elif best_models[stat] == "Lasso":  
        models[stat] = make_pipeline(StandardScaler(), Lasso(alpha = 0.01)).fit(df[features], df[stat])

    # Logistic Regression uses features and the practice lines to find the chance of going over
    models[stat + "_Over"] = make_pipeline(StandardScaler(), LogisticRegression(max_iter = 1000)).fit(df[features + [stat + "_Line"]], df[stat + "_Over"])  
 
# Make player names lowercase and take out accents and periods so typing for example "luka doncic" or "tj mcconnell" still works 
games["Name"] = games["Player_Name"].str.normalize("NFKD").str.encode("ascii", "ignore").str.decode("ascii").str.lower().str.replace(".", "", regex = False) 
     
# Keep asking the user for players until they type quit
while True:
    # Ask for the player and stop if the user types quit 
    player = input("\nPlayer name (e.g. Stephen Curry) or quit to stop: ").strip().lower().replace(".", "")     
    if player == "quit":    
        break 

    # Find the player and start over if he was not found or is not a current player 
    found = games[(games["Name"] == player) & (games["Player_Id"].isin(df["Player_Id"]))]  
    if len(found) == 0: 
        print("\nCould not find that player so please check the spelling")
        continue    

    # Get all players games from oldest to newest using their player ID
    player_games = games[games["Player_Id"] == found["Player_Id"].iloc[0]].sort_values("Game_Date") 
 
    # Ask for opponent and start over if the team was not found 
    team = input("Opponent (e.g. Celtics or Lakers): ").strip().lower() 
    if team not in teams: 
        print("\nCould not find that team so please type a team name like Celtics or Lakers") 
        continue    

    # Ask if it is a home or away game
    location = input("Home or away (e.g. Home or Away): ").strip().lower() 

    # Show menu of stats 
    print("\nWhich stats do you want predictions for?")
    for key, (stat, label) in stat_menu.items():    
        print(f"  {key}: {label}")  

    # Ask for the stats and split them up if the user picked more than one  
    choices = input("Enter the numbers separated by commas (e.g. 1,2,6): ").replace(" ", "").split(",") 

    # Ask for the sportsbook line of each stat from any sports betting app 
    print("\nEnter the sportsbook line for each stat (e.g. 24.5)")
    lines = {} 
    for choice in choices:  
        stat, label = stat_menu[choice] 
        lines[stat] = float(input(f"{label} line: "))   

    # Add up all stats and minutes against the opponent for each game and keep the last 20 games
    opponent_games = games[games["Opponent"] == teams[team]].groupby(["Game_Id", "Game_Date"])[stats + ["Min"]].sum().reset_index() 
    opponent_games = opponent_games.sort_values("Game_Date").tail(20)   

    # Get their games from this season    
    this_season = player_games[player_games["Season"] == "2026-27"] 

    # Use their last 10 games if they have not played this season like in BuildFeatures.py
    if len(this_season) == 0:
        this_season = player_games.tail(10) 

    # Empty dictionary to store features for the players next game  
    row = {}

    # Go through each of the six stats and the minutes played
    for stat in stats + ["Min"]: 
        # Find the players average over their  last 3, 5, and 10 games
        for n in [3, 5, 10]: 
            row[stat + "_Last_" + str(n)] = player_games[stat].tail(n).mean()
    
    # Go through each of the six stats
    for stat in stats:
        # Find the players season average, per minute average, and how much the opponent gives up the same way as BuildFeatures.py 
        row[stat + "_Season_Avg"] = this_season[stat].mean()     
        row[stat + "_Per_Min_Last_10"] = player_games[stat + "_Per_Min"].tail(10).mean() 
        row["Opp_" + stat + "_Allowed"] = opponent_games[stat].sum() / opponent_games["Min"].sum()

    # Value of 1 means a home game and value of 0 means an away game
    if location == "home": 
        row["Is_Home"] = 1
    else:
        row["Is_Home"] = 0
 
    # Use 2 days of rest since that is the most common and the next game is not a playoff game 
    row["Days_Rest"] = 2    
    row["Is_Playoffs"] = 0 

    # Add the sportsbook line for each stat the user picked
    for stat in lines:
        row[stat + "_Line"] = lines[stat] 

    # Turn features into a one row dataframe
    row = pd.DataFrame([row]) 

    # Print the player, the opponent, and if it is a home or away game 
    print(f"\nHere are the predictions for {player_games['Player_Name'].iloc[-1]} against the {string.capwords(team)} ({location.title()})") 

    # Go through each stat the user picked
    for choice in choices:
        stat, label = stat_menu[choice]

        # Predict the stat with the best model 
        if best_models[stat] == "Baseline": 
            predicted = row[stat + "_Last_10"][0]
        else:
            predicted = models[stat].predict(row[features])[0] 

        # Find the chance that the player goes over the line with Logistic Regression 
        chance = models[stat + "_Over"].predict_proba(row[features + [stat + "_Line"]])[0][1] * 100

        # Skip the bet if the chance is between 45% and 55% since it is too close to call
        if chance >= 45 and chance <= 55: 
            pick = "Skip this bet since it is too close" 
        elif chance > 55: 
            pick = "Take the over"
        else:
            pick = "Take the under"

        # Print all the results for the stat    
        print(f"\n{label}")
        print(f"The line is {lines[stat]} and he is predicted to have {predicted:.1f}") 
        print(f"His average over his last 10 games is {row[stat + '_Last_10'][0]:.1f}")
        print(f"The chance of him going over the line is {chance:.1f}%")
        print(f"Recommendation: {pick}")    
 
# Print the final goodbye message
print("\nThank you for using the NBA Player Statistic Predictor!")