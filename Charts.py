# Import pandas 
import pandas as pd 

# Import matplotlib to make charts 
import matplotlib.pyplot as plt  
 
# Load results from LinearModels.py   
linear = pd.read_csv("Results/Linear Model Results.csv") 
    
# Load results from OverUnder.py 
over_under = pd.read_csv("Results/Over Under Results.csv") 

# Names of the six stats to show on the charts  
labels = ["Points", "Rebounds", "Assists", "Steals", "Blocks", "3-Pointers Made"]
    
# MAE for baseline, Ridge, and Lasso
baseline_mae = linear[linear["Model"] == "Baseline"]["MAE"].values  
ridge_mae = linear[linear["Model"] == "Ridge"]["MAE"].values
lasso_mae = linear[linear["Model"] == "Lasso"]["MAE"].values 

# Percent that Ridge and Lasso improved on the baseline for each stat   
improvement = pd.DataFrame({"Ridge": (baseline_mae - ridge_mae) / baseline_mae * 100,
                            "Lasso": (baseline_mae - lasso_mae) / baseline_mae * 100}, index = labels) 

# Bar chart of the improvement for each stat
improvement.plot(kind = "bar", figsize = (10, 6), rot = 0)  
 
# Line at 0 to show which stats did better or worse than the baseline 
plt.axhline(0, color = "black") 

# Title for the plot 
plt.title("How Much Ridge and Lasso Improve on the Baseline MAE")

# x-label for the plot 
plt.xlabel("Stat")

# y-label for the plot 
plt.ylabel("Improvement Over the Baseline (%)")
 
# Save MAE chart in the Results folder  
plt.savefig("Results/MAE Chart.png")  

# Accuracy for the baseline and Logistic Regression for each stat 
accuracy = pd.DataFrame({"Baseline": over_under[over_under["Model"] == "Baseline"]["Accuracy"].values,
                         "Logistic Regression": over_under[over_under["Model"] == "Logistic Regression"]["Accuracy"].values}, index = labels)   
    
# Bar chart of the accuracy for each stat 
accuracy.plot(kind = "bar", figsize = (10, 6), rot = 0) 
 
# Dashed line at 52.4% since that is what is needed to make money 
plt.axhline(52.4, color = "black", linestyle = "--", label = "52.4% Needed to Make Money")  
 
# Title for the plot 
plt.title("Baseline vs Logistic Regression Accuracy on DraftKings Lines") 

# x-label for the plot 
plt.xlabel("Stat")

# y-label for the plot and start at 40% so the bars are easier to compare
plt.ylabel("Accuracy (%)") 
plt.ylim(40, 70)    
    
# Show legend with the dashed line in it 
plt.legend()    
 
# Save accuracy chart in the Results folder
plt.savefig("Results/Accuracy Chart.png") 

# Load cleaned box scores 
games = pd.read_csv("Cleaned Data/Cleaned Box Scores.csv") 

# Load DraftKings lines that were matched to NBA.com 
lines = pd.read_csv("Cleaned Data/Sportsbook Lines Matched.csv") 

# Six main stats in the same order as the labels 
stats = ["Pts", "Reb", "Ast", "Stl", "Blk", "Fg3M"] 

# Percent of games where a player had 0 of each stat 
zero_games = pd.DataFrame({"Games With 0": (games[stats] == 0).mean().values * 100}, index = labels) 

# Bar chart of the percent of games with 0 for each stat 
zero_games.plot(kind = "bar", figsize = (10, 6), rot = 0, legend = False) 

# Title for the plot 
plt.title("Percent of Games Where a Player Had 0 of Each Stat") 

# x-label for the plot 
plt.xlabel("Stat")

# y-label for the plot 
plt.ylabel("Games (%)") 

# Save zero games chart in the Results folder 
plt.savefig("Results/Zero Games Chart.png") 

# Percent of DraftKings lines that went over for each stat 
over = lines.groupby("Stat")["Sportsbook_Over"].mean().reindex(stats).values * 100

# Percent of DraftKings lines that went over and under for each stat  
hit_rate = pd.DataFrame({"Over": over, "Under": 100 - over}, index = labels) 

# Bar chart of the over and under for each stat 
hit_rate.plot(kind = "bar", figsize = (10, 6), rot = 0)  

# Dashed line at 50% to show which one hit more often  
plt.axhline(50, color = "black", linestyle = "--", label = "50%")   

# Title for the plot 
plt.title("How Often the Over and Under Hit on DraftKings Lines") 

# x-label for the plot 
plt.xlabel("Stat")

# y-label for the plot and start at 30% so the bars are easier to compare 
plt.ylabel("Lines (%)") 
plt.ylim(30, 70) 
    
# Show legend with the dashed line in it 
plt.legend() 

# Save over and under chart in the Results folder
plt.savefig("Results/Over Under Chart.png") 
 
# Load box score features to get the stats for the current players 
features = pd.read_csv("Cleaned Data/Box Score Features.csv")
 
# Print the average of each stat per game for the current players 
print(f"The average of each stat per game is:\n{features[stats].mean().round(2).to_string()}")

# Print the standard deviation of each stat for the current players 
print(f"\nThe standard deviation of each stat is:\n{features[stats].std().round(2).to_string()}")
 
# Print the percent of games where a player had 0 of each stat
print(f"\nThe percent of games where a player had 0 of each stat is:\n{zero_games['Games With 0'].round(1).to_string()}")

# Print the percent of DraftKings lines that went over and under for each stat
print(f"\nThe percent of DraftKings lines that went over and under for each stat is:\n{hit_rate.round(1).to_string()}") 

# Print the percent of all DraftKings lines that went over  
print(f"\nThe percent of all DraftKings lines that went over is {lines['Sportsbook_Over'].mean() * 100:.1f}%")  

# Print where the charts were saved at 
print("\nThe charts were saved in the Results folder as MAE Chart.png, Accuracy Chart.png, Zero Games Chart.png, and Over Under Chart.png")