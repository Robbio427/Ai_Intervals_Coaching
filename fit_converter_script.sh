#!/bin/bash

# Path to FitCSVTool.jar
FitCSVToolJar="/Users/robertannen/Downloads/FitSDKRelease_21.171.00/java/FitCSVTool.jar"

while read inputfile
do
    outputfile=${inputfile/.fit/}
    echo "Converting: $inputfile"
    
    # Convert to main CSV file
    java -jar "$FitCSVToolJar" -b "$inputfile" "$outputfile"
    
    # Convert to definitions CSV
    java -jar "$FitCSVToolJar" -b "$inputfile" "$outputfile".definitions --data none
    
    # Convert to records CSV
    java -jar "$FitCSVToolJar" -b "$inputfile" "$outputfile".records --defn none --data record
    
    echo "Conversion complete for: $(basename "$inputfile")"
done