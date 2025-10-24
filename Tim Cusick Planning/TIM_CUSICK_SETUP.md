# Tim Cusick Periodization Planner Setup Guide

## API Key Integration Status ✅

Your Tim Cusick Periodization Planner is configured to automatically use your Intervals.icu API key!

**Authentication Fixed**: Now uses correct format (Username: "API_KEY", Password: your_key)
**Current Status**: API key detected, falls back to FTP estimates if power curve unavailable

## Current Configuration

**API Key**: Configured in `.env` file
**Status**: ✅ Automatically detected and used
**Python Version**: Must use `python3` (not `python`)

## How to Use

### Basic Command
```bash
python3 tim_cusick_periodization_planner.py --event-date 2025-07-15 --start-date 2025-03-01
```

### With Custom FTP
```bash
python3 tim_cusick_periodization_planner.py --event-date 2025-07-15 --start-date 2025-03-01 --ftp 290
```

### Available Options
- `--event-date`: Your race/event date (YYYY-MM-DD)
- `--start-date`: Training start date (YYYY-MM-DD)
- `--ftp`: Custom FTP in watts (default: 275)
- `--event-type`: ROAD_RACE, TIME_TRIAL, CRITERIUM, HILLY_GRAVEL
- `--intervals-key`: Override API key (optional, uses .env by default)

## What It Does Automatically

1. **Reads your API key** from `.env` file
2. **Attempts to fetch your power curve** from Intervals.icu
3. **Falls back to FTP estimates** if power curve unavailable
4. **Creates Tim Cusick phases** working backwards from event:
   - Base 1-3: Aerobic development progression
   - Build 1-2: Threshold and race-specific power
   - Peak: Taper with maintained intensity
5. **Saves detailed JSON plan** with phase-specific TSS targets

## Generated Output

- **Phase breakdown** with Tim Cusick methodology
- **Weekly TSS targets** for each phase
- **Key workout types** per phase
- **Recovery emphasis** ratios
- **Adaptation focus** explanations
- **JSON file** saved for detailed analysis

## Troubleshooting

**Power curve 404 errors**: Normal if athlete ID needs adjustment
**Use python3**: Required for proper module imports
**API key automatically loaded**: No need to specify manually

## Tim Cusick Methodology Applied

✅ Progressive overload with recovery integration
✅ Phase-appropriate training modalities
✅ Capacity vs power balance development
✅ LT1/LT2 based training zones
✅ Ramp rate management with deload integration

Your system is ready to create personalized Tim Cusick periodization plans!