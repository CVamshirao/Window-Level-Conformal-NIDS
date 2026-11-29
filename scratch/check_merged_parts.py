import pyarrow.parquet as pq
import glob

files = glob.glob('deliverables/bigflow_cohort_design/colab_empirical_audit/data/*.parquet')
print("Checking merged parts:")
for f in set(files):
    t = pq.read_table(f, columns=['norm_label', 'day'])
    df = t.to_pandas()
    print(f"\nFile: {f} | Rows: {len(df):,}")
    print(df['norm_label'].value_counts())
    print("Days:", df['day'].unique())

