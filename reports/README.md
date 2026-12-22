# HTML Dashboard reports

Copy each run's `report` folder here: `baseline/`, `load150/`, `load300/`, `stress/`, `endurance/`.

# Runnning the report
python3 -m http.server 8080 --directory "$(cat results/LAST_RUN)/report"