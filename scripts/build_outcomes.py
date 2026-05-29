"""
Build fact_outcomes.csv
Calculates recall and conversion probabilities and outcomes
"""

import pandas as pd
import numpy as np
from config import config

# Set random seed for reproducibility
np.random.seed(42)


def build_outcomes():
    """
    Generate fact_outcomes.csv with recall and conversion outcomes.
    
    Returns:
        DataFrame with outcomes
    """
    
    print("=" * 80)
    print("BUILDING FACT_OUTCOMES")
    print("=" * 80)
    print()
    
    # ============================================
    # STEP 1: LOAD DATA
    # ============================================

    # Load data tables
    fact_memory_state = pd.read_csv('../data/facts/fact_memory_state.csv')
    print(f'Loaded {len(fact_memory_state):,} fact memory state records')

    users = pd.read_csv('../data/dimensions/dim_users.csv')
    print(f'Load {len(users):,} users')

    brands = pd.read_csv('../data/dimensions/dim_brands.csv')
    print(f"Loaded {len(brands)} brands")
        
    environments = pd.read_csv('../data/dimensions/dim_environments.csv')
    print(f"Loaded {len(environments)} environments")
        
    print()


    # ============================================
    # STEP 2: MERGE ATTRIBUTES
    # ============================================
    # Section A: Merging user, brand, and environment attributes
    # Start with memory states
    outcomes = fact_memory_state.copy()

    # Merge user attributes
    outcomes = outcomes.merge(
        users[['user_id', 'baseline_brand_affinity', 'price_sensitivity', 'city_id']],
        on = 'user_id',
        how = 'left'
    )
    print(f"  ✓ Merged user attributes")

    # Merge brands on attributes
    outcomes = outcomes.merge(
        brands[['brand_id', 'distinctiveness']],
        on = 'brand_id',
        how = 'left'
    )
    print(f"  ✓ Merged brand attributes")

    # Merge environment attributes (on city_id)
    outcomes = outcomes.merge(
        environments[['city_id','noise_index', 'competitive_density' ]],
        on = 'city_id',
        how = 'left'
    )
    print(f"  ✓ Merged environment attributes")
        
    print(f"  ✓ Total columns: {len(outcomes.columns)}")
    print()


    # ============================================
    # STEP 3: CALCULATE RECALL PROBABILITY
    # ============================================
    # Section A: Logistic Recall
    # Parameter for recall function
    recall_threshold = 0.5     # SNR needed for 50% recall
    recall_sensitivity = 5.0   # Steepness of logistic curve

    # Calculate recall signal (memory × distinctiveness)
    outcomes['recall_signal'] = outcomes['memory_stock'] * outcomes['distinctiveness']

    # Calculate SNR (signal-to-noise ratio)
    outcomes['snr'] = outcomes['recall_signal'] / outcomes['noise_index']

    # Convert SNR to probability using logistic function
    logit = (outcomes['snr'] - recall_threshold) * recall_sensitivity
    outcomes['p_recall'] = 1 / (1 + np.exp(-logit))

    # Cap at reasonable bounds (0 to 1)
    outcomes['p_recall'] = outcomes['p_recall'].clip(0.0,1.0)

    print(f"  ✓ Calculated recall probability")
    print(f"  ✓ Mean P(recall): {outcomes['p_recall'].mean():.3f}")
    print(f"  ✓ Min P(recall): {outcomes['p_recall'].min():.3f}")
    print(f"  ✓ Max P(recall): {outcomes['p_recall'].max():.3f}")
    print()


    # ============================================
    # STEP 4: CALCULATE CONVERSION PROBABILITY
    # ============================================
    # Start with recall as the base (can't convert if you dont recall)
    base_conversion = outcomes['p_recall'].copy()

    # Boost by brand affinity
    affinity_boost = outcomes['baseline_brand_affinity']

    # Calculate penalties 
    fatigue_penalty = outcomes['fatigue_stock']
    price_penalty = outcomes['price_sensitivity'] * 0.3             # sacle factor
    competition_penalty = outcomes['competitive_density'] * 0.2     # scale factor

    # Combine: boost * (1 - penalties)
    outcomes['p_convert'] = (
        base_conversion * 
        affinity_boost *
        (1 - fatigue_penalty) *
        (1 - price_penalty) *
        (1 - competition_penalty)
    )

    # Cap at reasonable bounds
    outcomes['p_convert'] = outcomes['p_convert'].clip(0.0, 1.0)

    print(f"  ✓ Calculated conversion probability")
    print(f"  ✓ Mean P(convert): {outcomes['p_convert'].mean():.3f}")
    print(f"  ✓ Min P(convert): {outcomes['p_convert'].min():.3f}")
    print(f"  ✓ Max P(convert): {outcomes['p_convert'].max():.3f}")
    print()

    # ============================================
    # STEP 5: SAMPLE BINARY OUTCOMES
    # ============================================
    # Sample recall (0 or 1) based on p_recall
    random_recall = np.random.random(len(outcomes))
    recall_bool = random_recall < outcomes['p_recall']
    outcomes['recall'] = recall_bool.astype('int64')

    # DEBUG: Check what happened
    print()
    print("DEBUG: Checking recall sampling...")
    print(f"  Random values generated: {len(outcomes)}")
    print(f"  P(recall) mean: {outcomes['p_recall'].mean():.3f}")
    print(f"  P(recall) > 0 count: {(outcomes['p_recall'] > 0).sum():,}")
    print(f"  Recall = 1 count: {(outcomes['recall'] == 1).sum():,}")
    print(f"  Sample of p_recall: {outcomes['p_recall'].head(10).tolist()}")
    print(f"  Sample of recall: {outcomes['recall'].head(10).tolist()}")
    print()

    # Sample conversions (0 to 1) based on p_convert
    random_convert = np.random.random(len(outcomes))
    outcomes['conversion'] = np.where(random_convert < outcomes['p_convert'], 1, 0)

    # DEBUG: Check conversion before applying recall rule
    print("DEBUG: Checking conversion sampling...")
    print(f"  Conversion dtype: {outcomes['conversion'].dtype}")
    print(f"  P(convert) mean: {outcomes['p_convert'].mean():.3f}")
    print(f"  Conversion = 1 count (before recall rule): {(outcomes['conversion'] == 1).sum():,}")
    print(f"  Sample of p_convert: {outcomes['p_convert'].head(10).tolist()}")
    print(f"  Sample of conversion: {outcomes['conversion'].head(10).tolist()}")
    print()

    # Can only be call if recalled
    # If recall = 0, force conversion = 0 
    outcomes['conversion'] = outcomes['conversion'] * outcomes['recall']

    # Calculate summary statistics 
    recall_rate = outcomes['recall'].mean()
    conversion_rate = outcomes['conversion'].mean()
    conversion_given_recall = outcomes.loc[outcomes['recall']==1, 'conversion'].mean()

    print(f"  ✓ Sampled recall outcomes")
    print(f"  ✓ Overall recall rate: {recall_rate:.1%}")
    print(f"  ✓ Overall conversion rate: {conversion_rate:.1%}")
    print(f"  ✓ Conversion rate (given recall): {conversion_given_recall:.1%}")
    print()

    # ============================================
    # STEP 6: SAVE OUTPUT
    # ============================================
    # Save to csv
    output_path = '../data/facts/fact_outcomes.csv'
    outcomes.to_csv(output_path, index=False)

    print(f"  ✓ Saved {len(outcomes):,} rows to {output_path}")
    print()

    # Print summary statistics
    print("=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"Total records: {len(outcomes):,}")
    print(f"Date range: {outcomes['date'].min()} to {outcomes['date'].max()}")
    print()

    print(f"Recall Statistics:")
    print(f"  Mean P(recall): {outcomes['p_recall'].mean():.3f}")
    print(f"  Actual recall rate: {outcomes['recall'].mean():.3f} ({outcomes['recall'].sum():,} users)")
    print()

    print(f"Conversion Statistics:")
    print(f"  Mean P(convert): {outcomes['p_convert'].mean():.3f}")
    print(f"  Actual conversion rate: {outcomes['conversion'].mean():.3f} ({outcomes['conversion'].sum():,} conversions)")
    print(f"  Conversion rate (given recall): {conversion_given_recall:.3f}")
    print()

    print(f"Fatigue vs Memory:")
    fatigue_over_memory = (outcomes['fatigue_stock'] > outcomes['memory_stock']).mean()
    print(f"  % where fatigue > memory: {fatigue_over_memory:.1%}")
    print()

    print("=" * 80)
    print("FACT_OUTCOMES.CSV COMPLETE!")
    print("=" * 80)

    return outcomes

if __name__ == "__main__":
    outcomes = build_outcomes()