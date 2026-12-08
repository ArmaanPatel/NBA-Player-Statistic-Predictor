# Import pandas   
import pandas as pd     

# DraftKings sportsbook lines from Apify   
lines = pd.read_csv("Raw Data/Sportsbook Lines 2026-27.csv")   

# Print the total number of lines  
print(f"The number of lines in the raw sportsbook data is {len(lines)}")  

# Sportsbook names for the six main stats to match NBA.com 
markets = {"Total Points": "Pts", "Total Rebounds": "Reb", "Total Assists": "Ast",
           "Total Steals": "Stl", "Total Blocks": "Blk", "Total 3-Point Field Goals": "Fg3M"}

# Only keep the lines for the six main stats  
lines = lines[lines["market"].isin(markets)] 
    
# Change the sportsbook stat names to the same names in NBA.com
lines["Stat"] = lines["market"].replace(markets)

# Remove the lines where the player did not end up playing
lines = lines[lines["actual"].notna()]

# Function that cleans up the player names so names from both datasets match
def clean_name(names):
    # Remove accents in names like "Luka Dončić" so it is "Luka Doncic"
    names = names.str.normalize("NFKD").str.encode("ascii", "ignore").str.decode("ascii")
 
    # Remove periods in names like "Jr." 
    names = names.str.replace(".", "", regex = False)
    
    # Take out the endings like Jr, Sr, II, III, IV 
    names = names.str.replace(r" (Jr|Sr|II|III|IV)$", "", regex = True) 
    
    return names 
 
# Clean the player names in the sportsbook lines
lines["Name"] = clean_name(lines["playerName"])  
   
# Load the features from BuildFeatures.py 
features = pd.read_csv("Cleaned Data/Box Score Features.csv")  
   
# Clean the player names in the features the same way 
features["Name"] = clean_name(features["Player_Name"])  

# Match each line to the same player and game in NBA.com using the player name and the game date  
df = lines.merge(features, left_on = ["Name", "gameDateET"], right_on = ["Name", "Game_Date"])

# Rename the sportsbook line column so it is clear   
df = df.rename(columns = {"line": "Sportsbook_Line"})

# Get what the player actually had for the stat on each line from NBA.com 
df["Actual"] = 0
for stat in markets.values(): 
    df.loc[df["Stat"] == stat, "Actual"] = df.loc[df["Stat"] == stat, stat] 

# Value of 1 means the player went over the sportsbook line, value of 0 means the player went under   
df["Sportsbook_Over"] = (df["Actual"] > df["Sportsbook_Line"]).astype(int)  

# How often the sportsbook result matches NBA.com to make sure both datasets match
matching = (df["Actual"] == df["actual"]).mean() * 100

# Keep the columns that are needed to test the models  
df = df[["Player_Id", "Player_Name", "Game_Id", "Game_Date", "Opponent", "Stat", "Sportsbook_Line", "Actual", "Sportsbook_Over"]] 
   
# Remove any line that shows up twice for the same player, game, and stat  
df = df.drop_duplicates(subset = ["Player_Id", "Game_Id", "Stat"])   
    
# Save matched sportsbook lines as a CSV file  
df.to_csv("Cleaned Data/Sportsbook Lines Matched.csv", index = False)  
     
# Print the total number of lines that were matched to a game in NBA.com   
print(f"\nThe number of lines matched to a game in the NBA.com data is {len(df)}") 
   
# Print the percent of lines where the sportsbook is the same as NBA.com 
print(f"\nThe percent of lines where the sportsbook and NBA.com results match is {matching:.1f}%")  

# Print the number of lines for each stat    
print(f"\nThe number of lines for each stat is:\n{df['Stat'].value_counts().to_string()}") 