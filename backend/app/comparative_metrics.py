# import pandas as pd

# # Replace these values with actual results from Step 1 & 2
# mae = 32.29   # copy from wait_time_accuracy.py output
# rmse = 40.73  # copy from wait_time_accuracy.py output
# throughput = 27.71  # copy from throughput_test.py output

# metrics = {
#     "Metric": ["MAE", "RMSE", "Throughput (req/sec)"],
#     "Value": [mae, rmse, throughput]
# }

# df = pd.DataFrame(metrics)
# df.to_csv("comparative_metrics.csv", index=False)
# print("Saved comparative_metrics.csv")



import pandas as pd
import matplotlib.pyplot as plt

# Load the comparative metrics CSV
df = pd.read_csv("comparative_metrics.csv")

# Plot bar chart
plt.figure(figsize=(8,5))
plt.bar(df['Metric'], df['Value'], color=['skyblue', 'lightgreen', 'salmon'])
plt.ylabel("Value")
plt.title("Comparative Metrics")
plt.grid(axis='y', linestyle='--', alpha=0.7)

# Save the figure
plt.savefig("comparative_metrics.png")
plt.show()
