"""
Build fact_memory_state.csv
Tracks daily memory and fatigue for each user-brand pair
"""
import pandas as pd
import numpy as np
from datetime import timedelta
from config import config


def build_memory_states():
    """
    Generate fact_memory_state.csv with daily memory and fatigue snapshots.
    
    Returns:
        DataFrame with memory and fatigue states
    """
    
    print("=" * 80)
    print("BUILDING MEMORY & FATIGUE STATES")
    print("=" * 80)
    print()

# ============================================
# STEP 1: LOAD DATA
# ============================================
print('Step 1: Loading data...')

# Load exposures (the event we're processing)
exposures = pd.read_csv('../data/facts/fact_exposures.csv')
print(f'Loaded {len(exposures):,} exposures')

# Drop columns we're going to recalculate
# (In case they exist from previous runs)
columns_to_drop = ['frequency_fatigue_multiplier', 'fatigue_sensitivity', 
                       'memory_stock', 'fatigue_stock']
    
for col in columns_to_drop:
    if col in exposures.columns:
        exposures = exposures.drop(columns=[col])
        print(f"  ✓ Dropped existing '{col}' column (will recalculate)")
    

# Load users (for fatigue_sensitivity)
users = pd.read_csv('../data/dimensions/dim_users.csv')
print(f'Loaded {len(users):,} users')

# Load channels (for frequency_fatigue_multiplier)
channels = pd.read_csv('../data/dimensions/dim_channels.csv')
print(f'Loaded {len(channels):,} channels')

# Get config values
memory_decay_rate = config.Memory_Ceiling
fatigue_decay_rate = config.Fatigue_Decay_Rate
Memory_Ceiling = config.Memory_Ceiling
fatigue_ceiling = config.Fatigue_Ceiling
memory_gain_scale = config.Memory_Gain_Scale
fatigue_gain_base = config.Fatigue_Gain_Base_Rate
start_date = config.Start_Date
num_days = config.Num_Days

print(f"  ✓ Config: Memory decay = {memory_decay_rate}, Fatigue decay = {fatigue_decay_rate}")
print()

memory_decay = config.Memory_Decay_Rate

# ============================================
# STEP 2: PREPARE EXPOSURES FOR PROCESSING
# ============================================
print("Step 2: Preparing exposures for processing...")

# Merge in channel fatigue multiplier
# We need this to caluculate how much fatigue each channel creates
exposures = exposures.merge(
    channels[['channel', 'frequency_fatigue_multiplier']],
    on = 'channel'
)
# Convert date column to datetime 
exposures['date'] = pd.to_datetime(exposures['date'])

# Merge in user fatigue sensitivity  ← THIS LINE
exposures = exposures.merge(
    users[['user_id', 'fatigue_sensitivity']], 
    on='user_id'
)

print(f'Check Merged channel and user attributes')

# Sort chronologically
# Process exposures in time order, otherwise memory calculation will be wrong
exposures = exposures.sort_values(['user_id', 'brand_id', 'timestamp']).reset_index(drop=True)

print(f'Check Sorted {len(exposures):,} exposures chronologically')
print()

# ============================================
# DEBUG: Check what columns we have
# ============================================
print("\nDEBUG: Columns in exposures after merges:")
print(exposures.columns.tolist())
print()

# ============================================
# STEP 3: PROCESS EXPOSURES SEQUENTIALLY
# ============================================
print('Step 3: Processing exposures chronologically...')

# Section A:
# Initialize tracking dictionaries
# key format (user_id, brand_id) -> value
memory_states = {}        # current memory level for each user-brand
fatigue_states = {}        # current fatigue level for each user-brand
last_exposure_dates = {}  # last date we saw this user-brand pair

print(f'Check Inistialized state tracking')

# Section B:
# Loop through each exposure in chronological order
total_exposures = len(exposures)

for idx, row in exposures.iterrows():

    # Extract what we need from this exposure
    user_id = row['user_id']
    brand_id = row['brand_id']
    date = row['date']
    effective_signal = row['effective_signal']
    channel_fatigue_mult = row['frequency_fatigue_multiplier']
    user_fatigue_sens = row['fatigue_sensitivity']

    # Create state key (user-brand pair)
    state_key = (user_id, brand_id)

    # Progress indicator every 10%
    if (idx + 1) % (total_exposures // 10) == 0:
        progress = (idx + 1) / total_exposures * 100
        print(f' {progress:.0f}% complete ({idx + 1:,} / {total_exposures:,})')


    # Section C: Check if first exposure
    # Is this the first time we've seen this user-brand pair?
    if state_key not in memory_states:
        # First exposure -> initialize everything to 0
        memory_states[state_key] = 0.0
        fatigue_states[state_key] = 0.0 
        last_exposure_dates[state_key] = date

    # Section D: Applyu decay rate from last exposure
    # How many days have passed since we last saw this user-brand pair?
    days_since_last = (date - last_exposure_dates[state_key]).days

    # If time has passed apply exponential decay
    if days_since_last > 0:
        # Memory decays faster (rate from config)
        memory_decay_factor = np.exp(-memory_decay_rate * days_since_last)
        memory_states[state_key] = memory_states[state_key] * memory_decay_factor

        # Fatigue decay slower (rate from config)
        fatigue_decay_factor = np.exp(-fatigue_decay_rate * days_since_last)
        fatigue_states[state_key] = fatigue_states[state_key] * memory_decay_factor

    # Section E: Add new memory (with saturation)
    # Get current memory level
    current_memory = memory_states[state_key]

    # Calculate saturation factor (diminishing returns as memory fills)
    saturation_factor = 1.0 - (current_memory / Memory_Ceiling)

    # Calculate memory gain
    memory_gain = effective_signal * saturation_factor * memory_gain_scale

    # Add to memory
    new_memory = min(current_memory + memory_gain, Memory_Ceiling)

    # Update the memory
    memory_states[state_key] = new_memory

    # Section F: Add new fatigue (no saturation)
    # Get current fatigue level
    current_fatigue = fatigue_states[state_key]

    # Calculate fatigue gain (linear no satuation)
    fatigue_gain = channel_fatigue_mult * user_fatigue_sens * fatigue_gain_base

    # Add to fatigue capped at ceiling
    new_fatigue = min(current_fatigue + fatigue_gain, fatigue_ceiling)

    # Update the state
    fatigue_states[state_key] = new_fatigue

# Section G: Update last exposure date
# Remember when we last saw this user-brand pair
last_exposure_dates[state_key] = date

print()
print("  ✓ All exposures processed")
print(f"  ✓ Tracked {len(memory_states):,} unique user-brand pairs")
print()


# After Step 3 loop ends
print()
print("  ✓ All exposures processed")

# ADD THESE DEBUG LINES:
print()
print("DEBUG: Checking what we tracked...")
print(f"  memory_states has {len(memory_states)} entries")
print(f"  Sample keys: {list(memory_states.keys())[:5]}")
print(f"  Sample values: {list(memory_states.values())[:5]}")
print()

print(f"  ✓ Tracked {len(memory_states):,} unique user-brand pairs")

# ============================================
# STEP 4: CREATE DAILY SNAPSHOTS
# ============================================
print("Step 4: Creating daily snapshots for all user-brand-days...")
print("  (This creates a row for every day from first exposure to Day 90)")

# Section A: Initialize
# Initialize list to collect all daily snapshots
state_records = []

# Find first exposure date for each user-brand pair
first_exposure_dates = {}

print()
print("DEBUG: Checking dates...")
print(f"  start_date type: {type(start_date)}")
print(f"  start_date value: {start_date}")
print(f"  num_days: {num_days}")
print(f"  First date in loop will be: {start_date + timedelta(days=0)}")
print(f"  Last date in loop will be: {start_date + timedelta(days=num_days-1)}")
print()


for state_key in memory_states.keys():
    user_id, brand_id = state_key

    # Find first exposure for this user-brand pair
    user_brand_exposures = exposures[
        (exposures['user_id'] == user_id) &
        (exposures['brand_id'] == brand_id)
    ]
    first_exposure_dates[state_key] = user_brand_exposures['date'].min()

print(f'Check found first exposure date for {len(first_exposure_dates):,} pairs')

# Section B: Loop through days and calculate states
# Loop through each day from day 0 to day 89
for day in range(num_days):
    current_date = start_date + timedelta(days = day)
    # DEBUG: Print first few dates
    if day < 3:
        print(f"  DEBUG: Day {day}, current_date = {current_date}")

    # Progress indicator (every 10 days)
    if (day + 1) % 10 == 0:
        print(f'Day {day + 1}/{num_days} processed... ({len(state_records):,} records so far)')
        
    # For each user-brand pair we've tracked
    for state_key in memory_states.keys():
        user_id, brand_id = state_key

        # Only include this pair if they've been exposed to this date
        first_exposure_date = first_exposure_dates[state_key]

        if current_date >= first_exposure_date:
            # Calculate how many days since their last exposure
            last_exposure_date = last_exposure_dates[state_key]
            days_since_last = (current_date - last_exposure_date).days

            # Calculate what memory and fatigue would be on this date
            if days_since_last >0:
                # Apply decay from the last known state
                current_memory = memory_states[state_key] * np.exp(-memory_decay_rate * days_since_last)
                current_fatigue = fatigue_states[state_key] * np.exp(-fatigue_decay_rate * days_since_last)
            else:
                # Same day as last exposure - use exact state
                current_memory = memory_states[state_key]
                current_fatigue = fatigue_states[state_key]

            # Save this daily snapshot
            state_records.append({
                'user_id' : user_id,
                'brand_id' : brand_id,
                'date' : current_date,
                'memory_stock' : current_memory,
                'fatigue_stock' : current_fatigue,
                'days_since_last_exposure' : days_since_last
            })
            
print()
print(f" Created {len(state_records):,} daily state snapshots")

# ============================================
# STEP 5: SAVE OUTPUT
# ============================================
print()
print("Step 5: Saving fact_memory_state.csv...")

# Convert list of of dictionaries to dataframe
fact_memory_state = pd.DataFrame(state_records)

# DEBUG: Check the DataFrame before saving
print()
print("DEBUG: Checking DataFrame before saving...")
print(f"  DataFrame shape: {fact_memory_state.shape}")
print(f"  Columns: {fact_memory_state.columns.tolist()}")
print(f"  Date column type: {fact_memory_state['date'].dtype}")
print(f"  First 5 dates:")
print(fact_memory_state['date'].head())
print(f"  Last 5 dates:")
print(fact_memory_state['date'].tail())
print(f"  Unique dates: {fact_memory_state['date'].nunique()}")
print()

# Save to CSV
output_path = '../data/facts/fact_memory_state.csv'
fact_memory_state.to_csv(output_path, index=False)

print(f" Saved {len(fact_memory_state):,} rows to {output_path}")
print()

# Print Summary Stats
print("=" * 80)
print("SUMMARY")
print("=" * 80)
print(f"Total user-brand pairs tracked: {len(memory_states):,}")
print(f"Total daily snapshots created: {len(fact_memory_state):,}")
print(f"Date range: {fact_memory_state['date'].min()} to {fact_memory_state['date'].max()}")
print()
print(f"Memory stock statistics:")
print(f"  Mean: {fact_memory_state['memory_stock'].mean():.3f}")
print(f"  Min:  {fact_memory_state['memory_stock'].min():.3f}")
print(f"  Max:  {fact_memory_state['memory_stock'].max():.3f}")
print()
print(f"Fatigue stock statistics:")
print(f"  Mean: {fact_memory_state['fatigue_stock'].mean():.3f}")
print(f"  Min:  {fact_memory_state['fatigue_stock'].min():.3f}")
print(f"  Max:  {fact_memory_state['fatigue_stock'].max():.3f}")
print()
print(f"Fatigue > Memory: {(fact_memory_state['fatigue_stock'] > fact_memory_state['memory_stock']).mean():.1%}")
print()
print("=" * 80)
print("✅ FACT_MEMORY_STATE.CSV COMPLETE!")
print("=" * 80)
# %%
