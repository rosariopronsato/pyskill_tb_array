import matplotlib.pyplot as plt
import numpy as np

# Load the saved arrays
X = np.load("outpath/X_results.npy")
F = np.load("outpath/F_results.npy")

# Assuming X and F are already loaded
def add_margin(values, margin=0.1):
    """ Add margin to axis limits (10% by default) """
    min_val, max_val = np.min(values), np.max(values)
    range_val = max_val - min_val
    return min_val - margin * range_val, max_val + margin * range_val

print("X data:", X)
print("F data:", F)

'''
# ---- Plot Design Space (W vs L) and ar in colorbar ----
plt.figure(figsize=(7, 5))
plt.scatter(X[:, 0], X[:, 1], c=X[:, 2], s=40, cmap='Blues', edgecolors='k',linewidth=0.5)
plt.xlim(add_margin(X[:, 0]))
plt.ylim(add_margin(X[:, 1]))
plt.title("Design Space")
plt.xlabel("W (Width)")
plt.ylabel("L (Length)")
plt.colorbar().set_label("area ratio")
plt.grid(True)
plt.savefig("design_space.png")

# ---- Plot Design Space (W vs ar) ----
plt.figure(figsize=(7, 5))
plt.scatter(X[:, 0], X[:, 2], s=30, facecolors='none', edgecolors='g')
plt.xlim(add_margin(X[:, 0]))
plt.ylim(add_margin(X[:, 2]))
plt.title("Design Space")
plt.xlabel("W (Width)")
plt.ylabel("ar (Area Ratio)")
plt.grid(True)
plt.savefig("design_space_ar.png")

# ---- Plot Objective Space (Write Energy vs I ratio) ----
plt.figure(figsize=(7, 5))
plt.scatter(F[:, 1], F[:, 0], s=30, facecolors='none', edgecolors='blue')
plt.xlim(add_margin(F[:, 1]))
plt.ylim(add_margin(F[:, 0]))
plt.title("Objective Space")
plt.xlabel("Write Energy")
plt.ylabel("Ion/Ioff ratio")
plt.grid(True)
plt.savefig("objective_space.png")

# ---- Plot Objective Space logarithmic (Write Energy vs Ir) ----

plt.figure(figsize=(7, 5))
plt.scatter(F[:, 1], np.log(F[:, 0]), s=30, facecolors='none', edgecolors='blue')
plt.xlim(add_margin((F[:, 1])))
plt.ylim(add_margin(np.log(F[:, 0])))
plt.title("Objective Space in logarithmic scale")
plt.xlabel("Write Energy")
plt.ylabel("log(Ion/Ioff)")
plt.grid(True)
plt.savefig("objective_space_log.png")

# ---- Plot (W vs L) and i¿Ir in color ----
plt.figure(figsize=(7, 5))
plt.scatter(X[:, 0], X[:, 1], c=F[:, 0], s=40, cmap='Blues', edgecolors='k',linewidth=0.5)
plt.xlim(add_margin(X[:, 0]))
plt.ylim(add_margin(X[:, 1]))
plt.title("W vs L & Ion/Ioff ratio ")
plt.xlabel("W (Width)")
plt.ylabel("L (Length)")
plt.colorbar().set_label("Ion/Ioff")
plt.grid(True)
plt.savefig("w_l_MW.png")


# ---- Plot Objective Space logarithmic (Write Energy vs Ir) and ar in color ----

plt.figure(figsize=(7, 5))
plt.scatter(F[:, 1], np.log(F[:, 0]), c=X[:, 2], s=40, cmap='Blues', edgecolors='k',linewidth=0.5)
plt.xlim(add_margin((F[:, 1])))
plt.ylim(add_margin(np.log(F[:, 0])))
plt.title("Objective Space in logarithmic scale")
plt.xlabel("Write Energy")
plt.ylabel("log(Ion/Ioff)")
plt.colorbar().set_label("ar")
plt.grid(True)
plt.savefig("Ew_vs_Ir_colormap_ar.png")


# ---- Plot Ew vs Lw ----

plt.figure(figsize=(7, 5))
plt.scatter(F[:, 2], F[:, 1], c=X[:, 2], s=40, cmap='Blues', edgecolors='k',linewidth=0.5)
plt.xlim(add_margin((F[:, 2])))
plt.ylim(add_margin(F[:, 1]))
plt.title("Objective Space Ew vs Lw")
plt.xlabel("Write latency")
plt.ylabel("Write Energy")
plt.colorbar().set_label("ar")
plt.grid(True)
plt.savefig("Ew_vs_Lw_colormap_ar.png")

'''