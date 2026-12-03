# religion-2036
# Religion in Hungary, 2036

Homework "Religion in Europe, 2036": a forecast of believing, belonging and practising in Hungary, based on the EVS Trend File 1981-2017 (GESIS ZA7503, v3.0.0).

## Files
- `MY_FORECAST.md`: my own forecast, written first and not edited afterwards.
- `analysis.py`: the code (cohort tables, forecast to 2036 with a range, back-cast).
- `table_*.csv`: results (shares by wave, by cohort and wave, forecast, back-cast).
- `cohorts_by_wave.png`, `forecast_2036.png`: charts.
- `scenario.md`: one-page scenario for a general reader.
- `AI_log.md`: AI-use log.

## How to run
1. Download the EVS Trend File 1981-2017 (ZA7503, SPSS or Stata) from GESIS (free after registration). The data file is not included here.
2. `pip install pandas numpy matplotlib pyreadstat`
3. `python analysis.py ZA7503_v3-0-0.sav`

The results are saved in a `results/` folder.

## Definitions
- Believing: believes in God (F050).
- Belonging: belongs to a denomination (F025).
- Practising: attends services at least once a month (F028).
- Birth cohorts: by decade (those born before 1940 are one group).

## Method in short
For each birth cohort the share is calculated in every wave. The forecast to 2036 keeps each cohort at its last level (scenario 1), or continues half (scenario 2) or all (scenario 3) of its own trend. New cohorts enter at the level of the youngest observed one, and old cohorts shrink with a simple survival assumption. The range combines the three scenarios and is widened by the error of the back-cast (predicting the 2018 wave from the earlier waves).

## Main results (2018 and 2036 forecast)
- Believing: 71% -> about 73% (range 65-80%)
- Belonging: 44% -> about 39% (range 28-50%)
- Practising: 17% -> about 16% (range 11-21%)

## Limits
Only four waves (1991, 1999, 2008, 2018) with 1,000-1,500 respondents each; the back-cast missed belonging by about 10 points and attendance by about 4; the file contains only EVS, not the joint EVS/WVS file. See `scenario.md` and `AI_log.md`.
