from datetime import datetime, date
import math
import traceback
from utils import getMatchupsForDate, calculateRating, getHistoricalData, saveHistoricalData

try:
    historical_data = getHistoricalData()
    date_formatted = datetime.today().strftime("%Y-%m-%d")

    if date_formatted in historical_data:
        rating = historical_data[date_formatted]
    else:
        matchup_data = getMatchupsForDate(datetime.today())
        rating = calculateRating(matchup_data)
        saveHistoricalData([(date_formatted, rating)])

    if len(historical_data) == 0:
        print("Unable to calculate a relative difficulty")
    else:
        is_friday = datetime.today().weekday() == 4

        # Fridays are outliers in difficulty starting on 2025-05-16
        first_difficult_friday = datetime(year=2025, month=5, day=16)
        min_value = rating
        max_value = rating
        
        for historical_data_point in historical_data:
            matchup_date = datetime.strptime(historical_data_point, "%Y-%m-%d")
            value = historical_data[historical_data_point]

            if is_friday and matchup_date >= first_difficult_friday and matchup_date.weekday() == 4:
                # Do calculations based on these outlier Friday values
                if value < min_value:
                    min_value = value
                
                if value > max_value:
                    max_value = value
            elif not is_friday and (matchup_date < first_difficult_friday or matchup_date.weekday() != 4):
                # Do calculations on a normal day
                if value < min_value:
                    min_value = value
                
                if value > max_value:
                    max_value = value

        if min_value == max_value:
            print("Unable to calculate a relative difficulty")
        else:
            difficulty = 10 * (rating - min_value) / (max_value - min_value)
            difficulty_description = "that's "

            if difficulty < 2.0:
                difficulty_description += f"pretty easy{' (for a Friday)' if is_friday else ''}."
            elif difficulty < 4.0:
                difficulty_description += f"an easy one{' (for a Friday)' if is_friday else ''}."
            elif difficulty < 6.0:
                difficulty_description += f"especially average{' (for a Friday)' if is_friday else ''}."
            elif difficulty < 8.0:
                difficulty_description += f"a little tricky{' (for a Friday)' if is_friday else ''}."
            else:
                difficulty_description += f"a tough one{' (for a Friday)' if is_friday else ''}!"

            if rating == 0:
                print("Today's Scrandle is special and I couldn't come up with a proper difficulty rating. Good luck!")
            else:
                # Based on historical Slack data + a trend line with an R^2 of 0.702, predict what people will score
                # Take the min so that super easy days don't result in predictions above a 10
                prediction = min(9.9, 62.1 * (rating ** -0.87))
                
                print(f"Today's Scrandle is a relative difficulty of {round(difficulty, 2)} from 0 to 10, {difficulty_description} :crystal_ball: I predict you will have a score around {math.floor(prediction)} or {math.ceil(prediction)}{'. Hey everyone, I\'ve got a surprise for you all! With the end of the year approaching I\'ve compiled some statistics for this year, now presenting Scrandle Wrapped!  https://austin-owensby.github.io/ScrandleWrapped/ ' if date.today() == date(2026, 11, 30) else ''}.")
except Exception as e:
    print("Hey @Austin Owensby you need to update my code, I hit an error. :sadblob:")

    # Print error in a file so it doesn't appear in Slack.
    with open("error.txt", "a") as f:
        traceback.print_exception(e, file=f)
