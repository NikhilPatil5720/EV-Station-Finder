import matplotlib.pyplot as plt
import pandas as pd

# Your metrics
mae = 32.29
rmse = 40.73
throughput = 27.71

# Calculate normalized scores
wait_accuracy = max(0, 100 - (mae / 60) * 100)
throughput_score = min(100, (throughput / 50) * 100)
overall_accuracy = (wait_accuracy + throughput_score) / 2

# Prepare data for plotting
metrics = ["Wait Time Accuracy", "Throughput Score", "Overall Accuracy"]
values = [wait_accuracy, throughput_score, overall_accuracy]

# Create bar chart
plt.figure(figsize=(8,6))
bars = plt.bar(metrics, values, color=["skyblue", "orange", "green"])
plt.ylim(0, 100)
plt.ylabel("Score (%)")
plt.title("EV Charging Project Performance Metrics")

# Add value labels on top of bars
for bar in bars:
    yval = bar.get_height()
    plt.text(bar.get_x() + bar.get_width()/2, yval + 2, f"{yval:.1f}%", ha='center', va='bottom')

plt.grid(axis='y', linestyle='--', alpha=0.7)
plt.tight_layout()
plt.savefig("project_accuracy_chart.png")
plt.show()
print("Chart saved as project_accuracy_chart.png")
