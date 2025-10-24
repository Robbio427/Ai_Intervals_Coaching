# Intervals.icu Workout Upload Script

This Python script automatically uploads workout JSON files to your Intervals.icu calendar.

## Setup Instructions

### 1. Get Your Intervals.icu API Key

1. Log in to [Intervals.icu](https://intervals.icu)
2. Go to Settings → Developer Settings
3. Generate or copy your API key

### 2. Configure Your API Key

The script reads your API key from a `.env` file. Create a `.env` file in the same directory as the script:

```bash
# .env
INTERVALS_API_KEY=your_actual_api_key_here
```

**Note:** If you already have a `.env` file in your ai-intervals-coach directory with `INTERVALS_API_KEY`, the script will automatically find and use it.

**Important:** The script is already configured with the correct authentication format:
- Username: `API_KEY` (literally)
- Password: Your actual API key from the .env file
- Athlete ID: `0` (Intervals.icu automatically maps this to your personal athlete ID)

### 3. Install Python Dependencies

```bash
pip install requests python-dotenv
```

## Usage

### Create Your Workout JSON File

Edit the `trainings.json` file with your workouts. The file structure should be:

```json
{
    "trainings": [
        {
            "date": "2025-10-06",
            "name": "Bike - VO2 Max Intervals",
            "steps": [
                {"duration": "10m", "zone": "Z2", "description": "Warm-up"},
                {"duration": "5m", "zone": "Z5", "description": "Interval"}
            ]
        }
    ]
}
```

### Important JSON Format Rules:

1. **Workout Name Must Include Type:**
   - Cycling: Include "Bike" in the name (e.g., "Bike - Tempo")
   - Running: Include "Run" in the name (e.g., "Run - Easy")
   - Swimming: Include "Swim" in the name (e.g., "Swim - Technique")

2. **Duration Formats:**
   - Time: `"10m"` (minutes), `"30s"` (seconds)
   - Distance: `"5km"` (kilometers), `"200m"` (meters)
   - **Note:** Use `km` not `k` (the script requires full unit names)

3. **Zones:**
   - Power zones: `"Z1"`, `"Z2"`, `"Z3"`, `"Z4"`, `"Z5"`
   - Heart rate zones: `"Z1 HR"`, `"Z2 HR"`, etc.
   - Pace zones: `"Z1 Pace"`, `"Z2 Pace"`, etc.

4. **Optional Fields:**
   - `"cadence"`: e.g., `"85rpm"`, `"Free"`
   - Additional description text

### Upload Workouts

Run the script:

```bash
python3 upload_training.py
```

The script will:
1. Read `trainings.json` from the current directory
2. Format the data for the Intervals.icu API
3. Upload all workouts to your calendar
4. Display success/error messages

### Verify Upload

1. Go to [Intervals.icu](https://intervals.icu)
2. Check your calendar for the uploaded workouts

## Example Workouts

The included `trainings.json` contains three example workouts:
- Bike - VO2 Max Intervals
- Run - Easy Tempo
- Swim - Technique Focus

You can edit this file or create your own following the same format.

## Tips

- **Use ChatGPT:** The original author created a [Coach GPT for Intervals.icu](https://chatgpt.com/g/g-677d1b637658819198026d2a7daaa1d8-coach-gpt-for-intervals-icu) that can generate training plans in the correct JSON format
- **Bulk Upload:** You can include as many workouts as you want in one JSON file
- **Date Format:** Use ISO format: `YYYY-MM-DD`
- **Test First:** Try uploading a single workout first to verify everything works

## Troubleshooting

**"Failed to upload trainings. Status code: 401"**
- Check that your API key is correct
- Verify the API_KEY is set properly in the script

**"Invalid JSON format"**
- Validate your JSON at [jsonlint.com](https://jsonlint.com)
- Check for missing commas, brackets, or quotes

**"Workouts uploaded as wrong type (Swim instead of Run)"**
- Make sure the workout name includes "Bike", "Run", or "Swim"
- The script determines type based on keywords in the name

**"Duration not recognized"**
- Use `km` not `k` for distances
- Use `m` for minutes, `s` for seconds
- Example: `"10m"`, `"5km"`, `"30s"`

## Support Intervals.icu

Consider subscribing to [Intervals.icu](https://intervals.icu/settings) to support the platform!

## Credits

Based on the work by Jonasdlm: https://github.com/h3xh0und/intervals.icu-api
