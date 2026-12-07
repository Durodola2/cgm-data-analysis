import mysql.connector
import pandas as pd
import json
from datetime import datetime, timedelta

# Connect to MySQL
conn = mysql.connector.connect(
    host='localhost',
    user='root',
    password='',
    database='cgm_database'
)

# Get all patient IDs
query_patients = "SELECT DISTINCT patient_id FROM cgm_dclp5_index ORDER BY patient_id"
df_patients = pd.read_sql(query_patients, conn)
patient_ids = df_patients['patient_id'].tolist()

print(f"Found {len(patient_ids)} patients: {patient_ids}")

all_results = []

WINDOW_SIZE = 14  # 14-day windows as requested

for patient_id in patient_ids:
    print(f"\n{'='*80}")
    print(f"ANALYZING PATIENT {patient_id}")
    print(f"{'='*80}")
    
    # Query patient data from cgm_dclp5_index table
    query = """
    SELECT date, cgm_value, cgm_alphabet 
    FROM cgm_dclp5_index 
    WHERE patient_id = %s 
    ORDER BY date
    """
    
    df = pd.read_sql(query, conn, params=(patient_id,))
    
    if len(df) == 0:
        print(f"No data found for patient {patient_id}")
        continue
    
    print(f"Total records: {len(df)}")
    print(f"Date range: {df['date'].min()} to {df['date'].max()}")
    
    # Parse CGM values and alphabet
    data = []
    for idx, row in df.iterrows():
        values = [float(x) for x in row['cgm_value'].split(',') if x.strip() and x.strip() != ',']
        alphabet = row['cgm_alphabet'].strip() if pd.notna(row['cgm_alphabet']) else ''
        # Convert date to string for consistency
        date_str = row['date'].strftime('%Y-%m-%d') if hasattr(row['date'], 'strftime') else str(row['date'])
        data.append({
            'date': date_str,
            'values': values,
            'alphabet': alphabet
        })
    
    # Identify consecutive day groups
    consecutive_groups = []
    if len(data) > 0:
        current_group = [data[0]]
        
        for i in range(1, len(data)):
            prev_date = datetime.strptime(data[i-1]['date'], '%Y-%m-%d')
            curr_date = datetime.strptime(data[i]['date'], '%Y-%m-%d')
            day_diff = (curr_date - prev_date).days
            
            if day_diff == 1:
                current_group.append(data[i])
            else:
                consecutive_groups.append(current_group)
                current_group = [data[i]]
        
        consecutive_groups.append(current_group)
    
    print(f"Consecutive day groups: {len(consecutive_groups)}")
    
    window_num = 1
    
    # Process each consecutive group
    for group_idx, group in enumerate(consecutive_groups):
        print(f"\n  Group {group_idx + 1}: {group[0]['date']} to {group[-1]['date']} ({len(group)} days)")
        
        if len(group) < WINDOW_SIZE:
            print(f"    Skipping - only {len(group)} days (need {WINDOW_SIZE})")
            continue
        
        # Create sliding windows within this group
        for i in range(len(group) - WINDOW_SIZE + 1):
            window_data = group[i:i + WINDOW_SIZE]
            start_date = window_data[0]['date']
            end_date = window_data[-1]['date']
            
            # Collect all values and alphabet
            all_values = []
            all_alphabet = ''
            for day in window_data:
                all_values.extend(day['values'])
                all_alphabet += day['alphabet']
            
            # Calculate GRI
            valid_values = [v for v in all_values if not pd.isna(v)]
            total_readings = len(all_values)
            total_valid = len(valid_values)
            
            if total_valid == 0:
                continue
            
            valid_pct = (total_valid / total_readings) * 100 if total_readings > 0 else 0
            
            # Band classification
            vlow = sum(1 for v in valid_values if v < 54)
            low = sum(1 for v in valid_values if 54 <= v < 70)
            in_range = sum(1 for v in valid_values if 70 <= v < 180)
            high = sum(1 for v in valid_values if 180 <= v < 250)
            vhigh = sum(1 for v in valid_values if v >= 250)
            
            # Calculate percentages
            vlow_pct = (vlow / total_valid) * 100
            low_pct = (low / total_valid) * 100
            in_range_pct = (in_range / total_valid) * 100
            high_pct = (high / total_valid) * 100
            vhigh_pct = (vhigh / total_valid) * 100
            
            # GRI formula
            gri = 3.0 * vlow_pct + 2.4 * low_pct + 1.6 * vhigh_pct + 0.8 * high_pct
            
            # Alphabet letter counts
            letter_counts = {}
            for letter in all_alphabet:
                letter_counts[letter] = letter_counts.get(letter, 0) + 1
            
            # Letter percentages
            letter_pcts = {}
            total_letters = len(all_alphabet)
            for letter in letter_counts:
                letter_pcts[letter] = round((letter_counts[letter] / total_letters) * 100, 2)
            
            # Store result
            result = {
                'patient_id': patient_id,
                'group': group_idx + 1,
                'window': window_num,
                'start_date': start_date,
                'end_date': end_date,
                'gri': round(gri, 2),
                'valid_reading_pct': round(valid_pct, 2),
                'reliable': valid_pct >= 70,
                'bands': {
                    'vlow': vlow, 'vlow_pct': round(vlow_pct, 2),
                    'low': low, 'low_pct': round(low_pct, 2),
                    'in_range': in_range, 'in_range_pct': round(in_range_pct, 2),
                    'high': high, 'high_pct': round(high_pct, 2),
                    'vhigh': vhigh, 'vhigh_pct': round(vhigh_pct, 2),
                    'total_valid': total_valid, 'total_readings': total_readings
                },
                'alphabet_string': all_alphabet,
                'alphabet_length': len(all_alphabet),
                'letter_counts': letter_counts,
                'letter_pcts': letter_pcts
            }
            
            all_results.append(result)
            window_num += 1
    
    print(f"  Total windows for patient {patient_id}: {window_num - 1}")

conn.close()

print(f"\n{'='*80}")
print(f"TOTAL WINDOWS ACROSS ALL PATIENTS: {len(all_results)}")
print(f"{'='*80}")

# Prepare data for export
export_data = []
for r in all_results:
    row = {
        'Patient_ID': r['patient_id'],
        'Group': r['group'],
        'Window': r['window'],
        'Start_Date': r['start_date'],
        'End_Date': r['end_date'],
        'GRI': r['gri'],
        'Valid_Reading_Percent': r['valid_reading_pct'],
        'Reliable': r['reliable'],
        'Alphabet_String': r['alphabet_string'],
        'Alphabet_Length': r['alphabet_length']
    }
    
    # Add letter counts and percentages as single columns in WLDEGFHVX order
    letter_order = ['W', 'L', 'D', 'E', 'G', 'F', 'H', 'V', 'X']
    letter_counts_str = []
    letter_pcts_str = []
    for letter in letter_order:
        if letter in r['letter_counts']:
            letter_counts_str.append(f"{letter}: {r['letter_counts'][letter]}")
            letter_pcts_str.append(f"{letter}: {r['letter_pcts'][letter]}%")
    row['Letter_Counts'] = ", ".join(letter_counts_str)
    row['Letter_Percentages'] = ", ".join(letter_pcts_str)
    
    # Add band counts
    if r['bands']:
        row.update({
            'VLow_Count': r['bands']['vlow'],
            'VLow_Percent': r['bands']['vlow_pct'],
            'Low_Count': r['bands']['low'],
            'Low_Percent': r['bands']['low_pct'],
            'InRange_Count': r['bands']['in_range'],
            'InRange_Percent': r['bands']['in_range_pct'],
            'High_Count': r['bands']['high'],
            'High_Percent': r['bands']['high_pct'],
            'VHigh_Count': r['bands']['vhigh'],
            'VHigh_Percent': r['bands']['vhigh_pct'],
            'Total_Valid_Readings': r['bands']['total_valid'],
            'Total_Readings': r['bands']['total_readings']
        })
    
    export_data.append(row)

# Export to CSV
df_export = pd.DataFrame(export_data)
df_export.to_csv('gri_all_patients_combined_14day_windows_dclp5.csv', index=False)
print("\n[OK] CSV saved: gri_all_patients_combined_14day_windows_dclp5.csv")

# Export to Excel
df_export.to_excel('gri_all_patients_combined_14day_windows_dclp5.xlsx', index=False)
print("[OK] Excel saved: gri_all_patients_combined_14day_windows_dclp5.xlsx")

# Export to JSON
with open('gri_all_patients_combined_14day_windows_dclp5.json', 'w') as f:
    json.dump(all_results, f, indent=2, default=str)
print("[OK] JSON saved: gri_all_patients_combined_14day_windows_dclp5.json")

print(f"\n{'='*80}")
print("Combined analysis complete - All patients with 14-day windows!")
print(f"{'='*80}")
