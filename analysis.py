"""
Religion in Hungary, 2036: believing, belonging, practising.

Data: EVS Trend File 1981-2017 (GESIS ZA7503, v3.0.0), Hungary only.

Usage:
    python analysis.py path/to/ZA7503_v3-0-0.sav

Outputs go to the results/ folder (tables as CSV, charts as PNG).

Variables (checked in the ZA7503 codebook):
    S003    country (ISO code; Hungary = 348)
    S002EVS EVS wave
    S020    survey year
    S017    weight
    X002    year of birth
    F050    believe in God            (0 = no, 1 = yes)
    F025    religious denomination    (0 = none, 1-9 = a denomination)
    F028    attendance at services    (1 = more than weekly ... 8 = never)

Definitions used here:
    believing  = 1 if believes in God (F050 == 1)
    belonging  = 1 if belongs to any denomination (F025 > 0)
    practising = 1 if attends services at least once a month (F028 in 1..3)
Negative codes in the file are missing values and are dropped.
"""
import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

# ----------------------------------------------------------------------------
# Settings and assumptions (all of them are stated in the one-page scenario)
# ----------------------------------------------------------------------------
HUNGARY = 348
TARGET_YEAR = 2036
MIN_N = 30  # a cohort-wave cell with fewer respondents is not used
OUT = Path("results")
DIMS = {
    "believing": "Believes in God",
    "belonging": "Belongs to a denomination",
    "practising": "Attends services at least monthly",
}
COLUMNS = ["S003", "S002EVS", "S020", "S017", "X002", "F050", "F025", "F028"]


def survival(age):
    """Rough share of people alive at a given age (assumption, not data).

    A logistic curve: about 96% alive at 60, 57% at 80, 20% at 90.
    Used only to shrink old cohorts between the last survey and the target year.
    """
    return 1.0 / (1.0 + np.exp((np.asarray(age, dtype=float) - 82.0) / 7.0))


# ----------------------------------------------------------------------------
# 1. Load and prepare
# ----------------------------------------------------------------------------
def load_hungary(path):
    import pyreadstat

    df, _ = pyreadstat.read_sav(
        path, usecols=COLUMNS, apply_value_formats=False, user_missing=False, encoding="latin1"
    )
    return df[df["S003"] == HUNGARY].copy()


def prepare(raw):
    d = raw.copy()
    d = d[d["X002"] > 0]  # year of birth must be valid
    d["weight"] = d["S017"].where(d["S017"] > 0, 1.0)
    d["birth"] = d["X002"].astype(int)
    d["cohort"] = (d["birth"] // 10 * 10).clip(lower=1930)  # 1930 = "1939 or earlier"

    d["believing"] = np.where(d["F050"].isin([0, 1]), d["F050"], np.nan)
    d["belonging"] = np.where(d["F025"] >= 0, (d["F025"] > 0).astype(float), np.nan)
    d["practising"] = np.where(
        d["F028"].between(1, 8), (d["F028"] <= 3).astype(float), np.nan
    )
    wave_year = d.groupby("S002EVS")["S020"].median().round().astype(int)
    d["wave"] = d["S002EVS"].map(wave_year)
    return d


def wmean(x, w):
    m = x.notna()
    return np.nan if m.sum() == 0 else np.average(x[m], weights=w[m])


# ----------------------------------------------------------------------------
# 2. Table: dimension by birth cohort and by wave
# ----------------------------------------------------------------------------
def cohort_table(d, dim):
    rows = []
    for (c, w), g in d.groupby(["cohort", "wave"]):
        valid = g[dim].notna()
        rows.append(
            dict(cohort=c, wave=w, n=int(valid.sum()), share=wmean(g[dim], g["weight"]))
        )
    return pd.DataFrame(rows)


def overall_by_wave(d, dim):
    return d.groupby("wave").apply(
        lambda g: wmean(g[dim], g["weight"]), include_groups=False
    )


# ----------------------------------------------------------------------------
# 3. Forecast: cohort replacement with three scenarios
# ----------------------------------------------------------------------------
def project(d, dim, target_year, scenarios=("frozen", "half_trend", "trend")):
    """Forecast the population share for `target_year` using only waves in `d`.

    Each birth cohort gets a level in the target year:
      frozen      - stays at its last observed level
      trend       - continues its own straight-line change across waves
      half_trend  - half of that change
    Cohorts born after the last survey (not observed yet) start at the level of
    the youngest observed cohort, plus (or not) the cohort-to-cohort trend.
    The population mix of cohorts is the last survey's mix, aged forward with
    the survival() assumption, plus new cohorts of the same yearly size as the
    youngest observed cohort.
    """
    tab = cohort_table(d, dim)
    tab = tab[tab["n"] >= MIN_N].dropna(subset=["share"])
    last_wave = int(d["wave"].max())

    # --- levels of observed cohorts -------------------------------------
    info = {}
    for c, g in tab.groupby("cohort"):
        g = g.sort_values("wave")
        last_y, last_v = int(g["wave"].iloc[-1]), float(g["share"].iloc[-1])
        slope = 0.0
        if len(g) >= 2:
            slope = float(
                np.polyfit(g["wave"], g["share"], 1, w=np.sqrt(g["n"]))[0]
            )
        info[int(c)] = dict(last_y=last_y, last_v=last_v, slope=slope)

    youngest = max(info)
    # slope across cohorts: change in share per decade of birth, fitted on the
    # last up to 4 observed cohorts (their last observed levels)
    keys = sorted(info)[-4:]
    cohort_slope_per_decade = (
        np.polyfit(keys, [info[k]["last_v"] for k in keys], 1)[0] * 10
        if len(keys) >= 2
        else 0.0
    )

    # --- population mix in the target year ------------------------------
    last = d[(d["wave"] == last_wave) & d[dim].notna()]
    wsum = last["weight"].sum()
    pop = {}
    for c, g in last.groupby("cohort"):
        c = int(c)
        if c not in info:
            continue
        mid_now = g["birth"].mean()
        age_now = last_wave - mid_now
        age_then = target_year - mid_now
        pop[c] = (g["weight"].sum() / wsum) * float(
            survival(age_then) / survival(age_now)
        )
    yg = last[last["cohort"] == youngest]
    per_year = (yg["weight"].sum() / wsum) / max(yg["birth"].nunique(), 1)

    new_cohorts = []
    c = youngest + 10
    while c <= target_year - 18:
        years = min(c + 9, target_year - 18) - c + 1
        new_cohorts.append((c, per_year * years))
        c += 10

    results = {}
    for sc in scenarios:
        k = {"frozen": 0.0, "half_trend": 0.5, "trend": 1.0}[sc]
        num = den = 0.0
        for c, w in pop.items():
            i = info[c]
            level = i["last_v"] + k * i["slope"] * (target_year - i["last_y"])
            level = min(max(level, 0.0), 1.0)
            num += w * level
            den += w
        for c, w in new_cohorts:
            steps = (c - youngest) / 10.0
            level = info[youngest]["last_v"] + k * cohort_slope_per_decade * steps
            level = min(max(level, 0.0), 1.0)
            num += w * level
            den += w
        results[sc] = num / den
    return results


# ----------------------------------------------------------------------------
# 4. Back-cast: pretend the last wave is unknown and predict it
# ----------------------------------------------------------------------------
def backcast(d, dim):
    last_wave = int(d["wave"].max())
    earlier = d[d["wave"] < last_wave]
    pred = project(earlier, dim, last_wave)
    actual = wmean(d.loc[d["wave"] == last_wave, dim], d.loc[d["wave"] == last_wave, "weight"])
    naive = wmean(
        earlier.loc[earlier["wave"] == earlier["wave"].max(), dim],
        earlier.loc[earlier["wave"] == earlier["wave"].max(), "weight"],
    )
    row = dict(
        dimension=dim,
        predicted_year=last_wave,
        actual=actual,
        naive_last_value=naive,
        **{f"pred_{k}": v for k, v in pred.items()},
    )
    lo, hi = min(pred.values()), max(pred.values())
    row["range_low"], row["range_high"] = lo, hi
    row["actual_inside_range"] = bool(lo <= actual <= hi)
    row["error_half_trend_pp"] = 100 * (pred["half_trend"] - actual)
    row["error_naive_pp"] = 100 * (naive - actual)
    return row


# ----------------------------------------------------------------------------
# 5. Charts
# ----------------------------------------------------------------------------
def plot_cohorts(d):
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.5), sharey=True)
    for ax, (dim, label) in zip(axes, DIMS.items()):
        t = cohort_table(d, dim)
        t = t[t["n"] >= MIN_N]
        for c, g in t.groupby("cohort"):
            name = "born <=1939" if c == 1930 else f"born {int(c)}s"
            ax.plot(g["wave"], g["share"] * 100, marker="o", label=name)
        ax.set_title(label)
        ax.set_xlabel("Survey wave")
        ax.set_ylim(0, 100)
        ax.grid(alpha=0.3)
    axes[0].set_ylabel("Share, %")
    axes[2].legend(fontsize=8, loc="upper right")
    fig.suptitle("Hungary: religion by birth cohort and wave (EVS)")
    fig.tight_layout()
    fig.savefig(OUT / "cohorts_by_wave.png", dpi=150)
    plt.close(fig)


def plot_forecast(d, fc, wide):
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.5), sharey=True)
    for ax, (dim, label) in zip(axes, DIMS.items()):
        obs = overall_by_wave(d, dim)
        ax.plot(obs.index, obs.values * 100, "o-", color="black", label="Observed")
        r = fc[dim]
        wlo, whi = wide[dim]
        ax.fill_between(
            [obs.index.max(), TARGET_YEAR],
            [obs.iloc[-1] * 100, wlo * 100],
            [obs.iloc[-1] * 100, whi * 100],
            alpha=0.12,
            color="tab:blue",
            label="Range + back-cast error",
        )
        ax.fill_between(
            [obs.index.max(), TARGET_YEAR],
            [obs.iloc[-1] * 100, min(r.values()) * 100],
            [obs.iloc[-1] * 100, max(r.values()) * 100],
            alpha=0.25,
            color="tab:blue",
            label="Scenario range",
        )
        ax.plot(
            [obs.index.max(), TARGET_YEAR],
            [obs.iloc[-1] * 100, r["half_trend"] * 100],
            "--",
            color="tab:blue",
            label="Central (half trend)",
        )
        ax.set_title(label)
        ax.set_xlabel("Year")
        ax.set_ylim(0, 100)
        ax.grid(alpha=0.3)
    axes[0].set_ylabel("Share, %")
    axes[0].legend(fontsize=8)
    fig.suptitle("Hungary: forecast to 2036")
    fig.tight_layout()
    fig.savefig(OUT / "forecast_2036.png", dpi=150)
    plt.close(fig)


# ----------------------------------------------------------------------------
# 6. Main
# ----------------------------------------------------------------------------
def run(d):
    OUT.mkdir(exist_ok=True)
    print("Waves found for Hungary:")
    print(d.groupby("wave").size().rename("respondents").to_string(), "\n")

    all_tabs, fc, wide, rows_back, rows_fc = [], {}, {}, [], []
    for dim in DIMS:
        t = cohort_table(d, dim)
        t.insert(0, "dimension", dim)
        all_tabs.append(t)
        fc[dim] = project(d, dim, TARGET_YEAR)
        b = backcast(d, dim)
        rows_back.append(b)
        err = abs(b["error_half_trend_pp"]) / 100
        wide[dim] = (
            max(min(fc[dim].values()) - err, 0.0),
            min(max(fc[dim].values()) + err, 1.0),
        )
        last_obs = overall_by_wave(d, dim).iloc[-1]
        rows_fc.append(
            dict(
                dimension=dim,
                last_observed_year=int(d["wave"].max()),
                last_observed=last_obs,
                **{f"{TARGET_YEAR}_{k}": v for k, v in fc[dim].items()},
                backcast_error_pp=b["error_half_trend_pp"],
                low_widened=wide[dim][0],
                high_widened=wide[dim][1],
                low=min(fc[dim].values()),
                high=max(fc[dim].values()),
            )
        )

    pd.concat(all_tabs).to_csv(OUT / "table_cohort_by_wave.csv", index=False)
    pd.DataFrame(
        {dim: overall_by_wave(d, dim) for dim in DIMS}
    ).to_csv(OUT / "table_overall_by_wave.csv")
    pd.DataFrame(rows_fc).to_csv(OUT / "table_forecast_2036.csv", index=False)
    pd.DataFrame(rows_back).to_csv(OUT / "table_backcast.csv", index=False)
    plot_cohorts(d)
    plot_forecast(d, fc, wide)

    pd.set_option("display.width", 200)
    print("OVERALL BY WAVE (share)\n", pd.DataFrame({k: overall_by_wave(d, k) for k in DIMS}).round(3), "\n")
    print("FORECAST 2036\n", pd.DataFrame(rows_fc).round(3).to_string(index=False), "\n")
    print("BACK-CAST (predict the last wave from earlier waves)\n",
          pd.DataFrame(rows_back).round(3).to_string(index=False))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Usage: python analysis.py path/to/ZA7503_v3-0-0.sav")
    run(prepare(load_hungary(sys.argv[1])))
