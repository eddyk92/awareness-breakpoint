"""
Add SNR to fact_exposure.csv file
Add signal-to-noise-ratio to measure the frequency of each ad
"""

import pandas as pd
import numpy as np
from pathlib import Path

DATA = Path(__file__).parent.parent / 'data'
EXPOSURES_PATH = DATA / 'facts/fact_exposures.csv'


def compute_effective_signal(signal_strength_raw, attention_available, creative_quality, base_signal_multiplier):
    return signal_strength_raw * attention_available * creative_quality * base_signal_multiplier


def compute_snr(effective_signal, noise_level_at_time):
    return effective_signal / noise_level_at_time.clip(lower=1e-6)


def add_snr_column(save=True):
    df = pd.read_csv(EXPOSURES_PATH, parse_dates=['date', 'timestamp'])
    df['snr'] = compute_snr(df['effective_signal'], df['noise_level_at_time'])
    if save:
        df.to_csv(EXPOSURES_PATH, index=False)
        print(f"[signal_noise] Added snr column — saved {len(df):,} rows to {EXPOSURES_PATH.name}")
    return df


if __name__ == '__main__':
    add_snr_column()
