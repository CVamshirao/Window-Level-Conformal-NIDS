import json

with open('deliverables/phase_A/reconciled_benign_feasibility.json', 'r') as f:
    r = json.load(f)

print('Total test windows:', len(r))
print('Passing uniform (alpha=0.01/6):', len([x for x in r if x['pass_uniform']]))
print('Passing global (alpha=0.01):', len([x for x in r if x['pass_global']]))

min_mb = min(x['benign_flows'] for x in r)
max_mb = max(x['benign_flows'] for x in r)
print(f'Min m_b: {min_mb}, Max m_b: {max_mb}')

failed_u = [x for x in r if not x['pass_uniform']]
print('Failed uniform count:', len(failed_u))
for x in failed_u:
    print(f"{x['window_id']}: mb={x['benign_flows']}, val={x['val_uniform']:.2f}")

# Print first 5 and last 5
print('\nSample rows:')
for x in r[:5]:
    print(f"{x['window_id']}: mb={x['benign_flows']}, val_u={x['val_uniform']:.2f}, pass={x['pass_uniform']}")

