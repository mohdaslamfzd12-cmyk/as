import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.figure()
plt.plot([1, 2, 3])
plt.title("Test Plot")
plt.savefig("test_plot.png")
print("Plot saved to test_plot.png")
