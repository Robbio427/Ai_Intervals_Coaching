# CSV to FIT File Conversion Guide

## Overview
Converting CSV data back to FIT format requires specialized tools since the FIT format is a binary protocol. Here are your options:

## Option 1: JavaScript SDK (Recommended if you have Node.js)

The FIT JavaScript SDK has an **Encoder** class that can create FIT files from structured data.

### Setup
```bash
# Install Node.js if you don't have it
brew install node  # macOS with Homebrew
# or download from https://nodejs.org/

# Create a project and install the SDK
mkdir fit-converter
cd fit-converter
npm init -y
npm install @garmin/fitsdk
```

### Basic JavaScript Example
```javascript
import { Encoder, Profile, Utils } from '@garmin/fitsdk';
import * as fs from 'fs';

// Read and parse your CSV data
const csvData = [
  { timestamp: 1000000000, heart_rate: 120, cadence: 80, power: 200 },
  { timestamp: 1000000001, heart_rate: 122, cadence: 82, power: 205 },
  // ... more records
];

const encoder = new Encoder();

// File ID message (required)
encoder.writeMesg({
  mesgNum: Profile.MesgNum.FILE_ID,
  type: "activity",
  manufacturer: "development",
  product: 0,
  timeCreated: Utils.convertDateToDateTime(new Date())
});

// Write record messages from your CSV data
csvData.forEach(record => {
  encoder.writeMesg({
    mesgNum: Profile.MesgNum.RECORD,
    timestamp: record.timestamp,
    heartRate: record.heart_rate,
    cadence: record.cadence,
    power: record.power
  });
});

// Required messages for activity files
encoder.writeMesg({
  mesgNum: Profile.MesgNum.SESSION,
  messageIndex: 0,
  sport: "generic"
});

encoder.writeMesg({
  mesgNum: Profile.MesgNum.ACTIVITY,
  numSessions: 1
});

// Save the file
const fitData = encoder.close();
fs.writeFileSync("output.fit", fitData);
```

## Option 2: Using FIT SDK Examples (Java)

The FIT SDK includes encoding examples in Java that you can modify:

### Location
```bash
/Users/robertannen/Downloads/FitSDKRelease_21.171.00/java/FitEncodeExample.jar
```

### Create Custom Encoder
You can modify the Java source code to read CSV data and create FIT files. The source would be in the `java/com/garmin/fit` directory.

## Option 3: Third-Party Tools

### fitparse (Python) - Decoder Only
The `fitparse` Python library can decode FIT files but cannot encode them.

### python-fitparse - Decoder Only
Similar to fitparse, this is also decode-only.

### Online Converters
Some online tools can convert between FIT and other formats, but they may not preserve all data fields.

## Option 4: Reverse Engineering Approach

If you have the original FIT file, you can:

1. **Decode to CSV**: Use FitCSVTool to convert FIT → CSV
2. **Modify CSV**: Edit your CSV data as needed
3. **Use template**: Create a new FIT file using the JavaScript SDK with your CSV data

## Practical Steps for Your Use Case

### Step 1: Analyze Your CSV Format
First, let's see what fields your CSV contains:

```bash
head -1 your_file.csv
```

### Step 2: Choose the Right Approach

**If you can install Node.js**: Use the JavaScript SDK (most flexible)

**If you prefer staying with current tools**: Modify existing FIT files using the Java encoding examples

**If you have simple data**: Create a minimal Python script that generates the binary FIT format manually (complex)

### Step 3: Field Mapping

Common CSV → FIT field mappings:
- `timestamp` → `timestamp` (FIT epoch seconds)
- `heart_rate` → `heart_rate` (BPM)
- `cadence` → `cadence` (RPM)
- `power` → `power` (watts)
- `speed` → `speed` or `enhanced_speed` (m/s)
- `distance` → `distance` (meters)
- `latitude` → `position_lat` (semicircles)
- `longitude` → `position_long` (semicircles)
- `altitude` → `altitude` or `enhanced_altitude` (meters)

## Quick Test with Your Data

Would you like me to:
1. **Install Node.js** and create a JavaScript converter for your specific CSV format?
2. **Analyze your CSV file** to determine the best conversion approach?
3. **Create a custom solution** based on your exact requirements?

## Next Steps

Let me know:
1. What's in your CSV file (share a sample or describe the columns)
2. What type of activity data this represents
3. Whether you're willing to install Node.js
4. What you plan to do with the resulting FIT file

This will help me provide the most appropriate solution for your specific needs!