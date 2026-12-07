import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Set style for better-looking charts
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 8)

print("Generating visualizations for CGM GRI Analysis...")

# Load data from CSV files
data_files = [
    'gri_all_patients_combined_14day_windows.csv',
    'gri_all_patients_combined_14day_windows_dclp3.csv',
    'gri_all_patients_combined_14day_windows_dclp5.csv'
]

all_data = []
for file in data_files:
    if os.path.exists(file):
        df = pd.read_csv(file)
        if 'dclp3' in file:
            df['dataset'] = 'DCLP3'
        elif 'dclp5' in file:
            df['dataset'] = 'DCLP5'
        else:
            df['dataset'] = 'Bionic'
        all_data.append(df)

if not all_data:
    print("No data files found. Please run the analysis first.")
    exit(1)

combined_df = pd.concat(all_data, ignore_index=True)
print(f"Loaded {len(combined_df)} records from {len(all_data)} datasets")

# Create output directory for charts
os.makedirs('visualizations', exist_ok=True)

# 1. GRI Distribution by Dataset
plt.figure()
sns.boxplot(data=combined_df, x='dataset', y='GRI')
plt.title('Glycemic Risk Index Distribution by Dataset', fontsize=14, fontweight='bold')
plt.xlabel('Dataset', fontsize=12)
plt.ylabel('GRI Score', fontsize=12)
plt.tight_layout()
plt.savefig('visualizations/1_gri_distribution.png', dpi=300, bbox_inches='tight')
plt.close()
print("[OK] Generated: 1_gri_distribution.png")

# 2. GRI Distribution Histogram
plt.figure()
sns.histplot(data=combined_df, x='GRI', bins=50, kde=True, hue='dataset', alpha=0.6)
plt.title('GRI Score Distribution', fontsize=14, fontweight='bold')
plt.xlabel('GRI Score', fontsize=12)
plt.ylabel('Frequency', fontsize=12)
plt.tight_layout()
plt.savefig('visualizations/2_gri_histogram.png', dpi=300, bbox_inches='tight')
plt.close()
print("[OK] Generated: 2_gri_histogram.png")

# 3. Valid Reading Percentage by Dataset
plt.figure()
sns.boxplot(data=combined_df, x='dataset', y='Valid_Reading_Percent')
plt.title('Valid Reading Percentage by Dataset', fontsize=14, fontweight='bold')
plt.xlabel('Dataset', fontsize=12)
plt.ylabel('Valid Reading %', fontsize=12)
plt.tight_layout()
plt.savefig('visualizations/3_valid_reading_percent.png', dpi=300, bbox_inches='tight')
plt.close()
print("[OK] Generated: 3_valid_reading_percent.png")

# 4. Band Distribution Analysis
band_cols = ['VLow_Percent', 'Low_Percent', 'InRange_Percent', 'High_Percent', 'VHigh_Percent']
band_data = combined_df[band_cols + ['dataset']].melt(id_vars=['dataset'], var_name='Band', value_name='Percentage')

plt.figure(figsize=(14, 6))
sns.boxplot(data=band_data, x='Band', y='Percentage', hue='dataset')
plt.title('Glucose Band Distribution by Dataset', fontsize=14, fontweight='bold')
plt.xlabel('Glucose Band', fontsize=12)
plt.ylabel('Percentage', fontsize=12)
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('visualizations/4_band_distribution.png', dpi=300, bbox_inches='tight')
plt.close()
print("[OK] Generated: 4_band_distribution.png")

# 5. Reliable vs Non-Reliable Windows
plt.figure()
reliable_counts = combined_df.groupby(['dataset', 'Reliable']).size().unstack(fill_value=0)
reliable_counts.plot(kind='bar', stacked=True, color=['#ff6b6b', '#51cf66'])
plt.title('Reliable vs Non-Reliable Windows by Dataset', fontsize=14, fontweight='bold')
plt.xlabel('Dataset', fontsize=12)
plt.ylabel('Number of Windows', fontsize=12)
plt.legend(['Not Reliable (<70%)', 'Reliable (>=70%)'])
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig('visualizations/5_reliable_windows.png', dpi=300, bbox_inches='tight')
plt.close()
print("[OK] Generated: 5_reliable_windows.png")

# 6. Alphabet Length Distribution
plt.figure()
sns.histplot(data=combined_df, x='Alphabet_Length', bins=50, kde=True, hue='dataset', alpha=0.6)
plt.title('Alphabet Length Distribution', fontsize=14, fontweight='bold')
plt.xlabel('Alphabet Length', fontsize=12)
plt.ylabel('Frequency', fontsize=12)
plt.tight_layout()
plt.savefig('visualizations/6_alphabet_length.png', dpi=300, bbox_inches='tight')
plt.close()
print("[OK] Generated: 6_alphabet_length.png")

# 7. GRI vs Valid Reading Percentage Scatter
plt.figure()
for dataset in combined_df['dataset'].unique():
    subset = combined_df[combined_df['dataset'] == dataset]
    plt.scatter(subset['Valid_Reading_Percent'], subset['GRI'], alpha=0.5, label=dataset, s=10)
plt.title('GRI vs Valid Reading Percentage', fontsize=14, fontweight='bold')
plt.xlabel('Valid Reading %', fontsize=12)
plt.ylabel('GRI Score', fontsize=12)
plt.legend()
plt.tight_layout()
plt.savefig('visualizations/7_gri_vs_valid_reading.png', dpi=300, bbox_inches='tight')
plt.close()
print("[OK] Generated: 7_gri_vs_valid_reading.png")

# 8. Dataset Summary Statistics
plt.figure(figsize=(10, 6))
summary_data = combined_df.groupby('dataset').agg({
    'GRI': ['mean', 'median', 'std'],
    'Valid_Reading_Percent': 'mean',
    'Total_Valid_Readings': 'sum'
}).round(2)
print("\nDataset Summary Statistics:")
print(summary_data)

# Create a summary bar chart
plt.figure()
dataset_counts = combined_df['dataset'].value_counts()
plt.bar(dataset_counts.index, dataset_counts.values, color=['#4e79a7', '#f28e2b', '#e15759'])
plt.title('Total Windows per Dataset', fontsize=14, fontweight='bold')
plt.xlabel('Dataset', fontsize=12)
plt.ylabel('Number of Windows', fontsize=12)
for i, v in enumerate(dataset_counts.values):
    plt.text(i, v + 100, f'{v:,}', ha='center', fontweight='bold')
plt.tight_layout()
plt.savefig('visualizations/8_windows_per_dataset.png', dpi=300, bbox_inches='tight')
plt.close()
print("[OK] Generated: 8_windows_per_dataset.png")

print("\n" + "="*60)
print("All visualizations generated successfully!")
print("Charts saved in 'visualizations/' directory")
print("="*60)
