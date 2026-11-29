import pandas as pd

df = pd.read_csv('scratch/feature_comparison_summary.csv')
print('Total features compared:', len(df))

print('\nFeatures with negative values in 2017:')
neg17 = df[df['min17'] < 0]
for idx, r in neg17.iterrows():
    print(f"- {r['feature']}: min17={r['min17']:.4e}, min18={r['min18']:.4e}")

print('\nFeatures with negative values in 2018:')
neg18 = df[df['min18'] < 0]
for idx, r in neg18.iterrows():
    print(f"- {r['feature']}: min17={r['min17']:.4e}, min18={r['min18']:.4e}")

print('\nFeatures with zero standard deviation in 2017:')
zero_std17 = df[df['std17'] == 0]
for idx, r in zero_std17.iterrows():
    print(f"- {r['feature']}: std17={r['std17']}, std18={r['std18']}")

print('\nFeatures with zero standard deviation in 2018:')
zero_std18 = df[df['std18'] == 0]
for idx, r in zero_std18.iterrows():
    print(f"- {r['feature']}: std17={r['std17']}, std18={r['std18']}")

