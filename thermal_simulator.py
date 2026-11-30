
import streamlit as st

st.set_page_config(
    page_title="Thermal Stress Simulator",
    page_icon="🏗️",
    layout="wide"
)

st.title("🏗️ Thermal Stress Simulator")
st.write("Mechanics of Solids — Interactive Simulation")

# Material properties
materials = {
    "Steel": {"E": 200e9, "alpha": 12e-6},
    "Aluminium": {"E": 70e9, "alpha": 23e-6},
    "Concrete": {"E": 30e9, "alpha": 10e-6}
}

# USER INPUTS
st.header("1. Structural Member Properties")

material = st.selectbox(
    "Select material",
    list(materials.keys())
)

length = st.slider(
    "Member length (m)",
    1.0, 20.0, 5.0
)

initial_temp = st.number_input(
    "Initial temperature (°C)",
    value=25.0
)

final_temp = st.slider(
    "Final temperature (°C)",
    0, 100, 65
)

condition = st.selectbox(
    "Support condition",
    ["Free", "Fully Restrained", "Limited Movement"]
)

gap_mm = 0.0

if condition == "Limited Movement":
    gap_mm = st.slider(
        "Available expansion gap (mm)",
        0.0, 10.0, 1.0
    )

# ENGINEERING CALCULATIONS
E = materials[material]["E"]
alpha = materials[material]["alpha"]

delta_T = final_temp - initial_temp

thermal_strain = alpha * delta_T

free_expansion = alpha * length * delta_T

if condition == "Free":
    actual_expansion = free_expansion
    stress = 0.0

elif condition == "Fully Restrained":
    actual_expansion = 0.0
    stress = -E * thermal_strain


else:
    gap = gap_mm / 1000

    # One-sided expansion stop:
    # Heating can close the gap and cause compression.
    # Cooling allows free contraction.
    if free_expansion > gap:
        actual_expansion = gap
        stress = -E * (
            thermal_strain - gap / length
        )
    else:
        actual_expansion = free_expansion
        stress = 0.0


# RESULTS
st.header("2. Simulation Results")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Free Thermal Expansion",
    f"{free_expansion * 1000:.3f} mm"
)

col2.metric(
    "Actual Length Change",
    f"{actual_expansion * 1000:.3f} mm"
)

col3.metric(
    "Thermal Stress",
    f"{stress / 1e6:.2f} MPa"
)

st.write(f"**Temperature change:** {delta_T:.1f} °C")
st.write(f"**Thermal strain:** {thermal_strain:.6f}")

if stress < 0:
    st.warning("Compressive thermal stress develops.")
elif stress > 0:
    st.info("Tensile thermal stress develops.")
else:
    st.success("No thermal stress due to axial restraint.")

# STEP 3: STRUCTURAL VISUALISATION

# STEP 3: IMPROVED STRUCTURAL VISUALISATION

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

st.header("3. Structural Behaviour")

fig, ax = plt.subplots(figsize=(10, 3.5))

# Schematic dimensions (not to physical scale)
left = 2.0
base_width = 5.0
beam_y = 1.2
beam_height = 0.5

# Visual magnification: 0.25 diagram units per mm
scale = 0.25
actual_mm = actual_expansion * 1000
visual_change = max(-1.0, min(1.0, actual_mm * scale))

# Choose beam colour based on stress
stress_mpa = stress / 1e6

if stress_mpa < -0.001:
    beam_color = "tomato"
    status = "Compression"
elif stress_mpa > 0.001:
    beam_color = "royalblue"
    status = "Tension"
else:
    beam_color = "mediumseagreen"
    status = "No axial stress"

# Draw beam
beam = Rectangle(
    (left, beam_y),
    base_width + visual_change,
    beam_height,
    facecolor=beam_color,
    edgecolor="black",
    linewidth=2
)
ax.add_patch(beam)

# Draw supports
support_color = "dimgray"

if condition in ["Fully Restrained", "Limited Movement"]:
    ax.add_patch(Rectangle(
        (left - 0.2, 0.9), 0.2, 1.1,
        facecolor=support_color
    ))

if condition == "Fully Restrained":
    ax.add_patch(Rectangle(
        (left + base_width, 0.9), 0.2, 1.1,
        facecolor=support_color
    ))

elif condition == "Limited Movement":
    # Same visual scale as the member's movement
    visual_gap = gap_mm * scale
    stop_x = left + base_width + visual_gap

    ax.add_patch(Rectangle(
        (stop_x, 0.9), 0.2, 1.1,
        facecolor=support_color
    ))

    remaining_gap = max(0, gap_mm - actual_mm)

    ax.text(
        stop_x, 0.65,
        f"Remaining gap: {remaining_gap:.2f} mm",
        ha="center", fontsize=10
    )

# Labels
ax.text(
    5, 2.35,
    f"{material} | ΔT = {delta_T:.1f} °C",
    ha="center", fontsize=12
)

ax.text(
    5, 0.25,
    f"{status} | Stress = {stress_mpa:.2f} MPa",
    ha="center", fontsize=11
)

ax.set_xlim(0.5, max(9.5, left + base_width + gap_mm * scale + 0.7))
ax.set_ylim(0, 3)
ax.axis("off")

st.pyplot(fig)
plt.close(fig)

st.caption(
    "Schematic visualisation with exaggerated displacement. "
    "The member is not drawn to scale."
)


# STEP 4: ENGINEERING GRAPHS

import numpy as np

st.header("4. Engineering Analysis")

# Investigate heating from the initial temperature
temperature_changes = np.linspace(0, 80, 100)

# Calculate free thermal expansion in mm
expansion_values = (
    alpha * length * temperature_changes * 1000
)

# Calculate actual movement and stress
actual_values = []
stress_values = []

for dt in temperature_changes:
    free_movement = alpha * length * dt

    if condition == "Free":
        movement = free_movement
        thermal_stress = 0.0

    elif condition == "Fully Restrained":
        movement = 0.0
        thermal_stress = -E * alpha * dt

    else:
        allowed_gap = gap_mm / 1000
        movement = min(free_movement, allowed_gap)
        thermal_stress = -E * (
            alpha * dt - movement / length
        )

    actual_values.append(movement * 1000)
    stress_values.append(thermal_stress / 1e6)

# Create graphs
fig2, axes = plt.subplots(1, 2, figsize=(12, 4))

# GRAPH 1: Expansion
axes[0].plot(
    temperature_changes,
    expansion_values,
    label="Free expansion",
    linewidth=2
)

axes[0].plot(
    temperature_changes,
    actual_values,
    label="Actual movement",
    linestyle="--",
    linewidth=2
)

axes[0].set_title("Temperature vs Expansion")
axes[0].set_xlabel("Temperature change (°C)")
axes[0].set_ylabel("Expansion (mm)")
axes[0].legend()
axes[0].grid(True)

# GRAPH 2: Stress
axes[1].plot(
    temperature_changes,
    stress_values,
    linewidth=2
)

axes[1].set_title("Temperature vs Thermal Stress")
axes[1].set_xlabel("Temperature change (°C)")
axes[1].set_ylabel("Thermal stress (MPa)")
axes[1].grid(True)

plt.tight_layout()

st.pyplot(fig2)
plt.close(fig2)

# STEP 7: VIRTUAL LABORATORY

import pandas as pd

st.header("5. Virtual Laboratory")

st.write(
    "Investigate the effect of temperature on "
    "thermal expansion and thermal stress."
)

st.subheader("Experiment 1: Effect of Temperature")

# Temperature increments from 0 to 80 degrees Celsius
temperature_steps = np.arange(0, 81, 10)

experiment_results = []

for dt in temperature_steps:

    free_exp = alpha * length * dt

    if condition == "Free":
        actual_exp = free_exp
        sigma = 0.0

    elif condition == "Fully Restrained":
        actual_exp = 0.0
        sigma = -E * alpha * dt

    else:
        gap_m = gap_mm / 1000
        actual_exp = min(free_exp, gap_m)
        sigma = -E * (alpha * dt - actual_exp / length)

    experiment_results.append({
        "Temperature Change (°C)": dt,
        "Final Temperature (°C)": initial_temp + dt,
        "Free Expansion (mm)": round(free_exp * 1000, 4),
        "Actual Expansion (mm)": round(actual_exp * 1000, 4),
        "Thermal Stress (MPa)": round(sigma / 1e6, 4)
    })

# Convert to a table
df = pd.DataFrame(experiment_results)

st.dataframe(df, use_container_width=True)

# Download results
csv = df.to_csv(index=False).encode("utf-8-sig")

st.download_button(
    label="📥 Download Experiment Results (CSV)",
    data=csv,
    file_name="thermal_stress_experiment.csv",
    mime="text/csv"
)

st.caption(
    "These are theoretical simulation results, "
    "not measurements from a physical experiment."
)

# STEP 8: ADDITIONAL VIRTUAL EXPERIMENTS

st.subheader("Experiment 2: Material Comparison")

st.write(
    "Compare the free thermal expansion and fully "
    "restrained thermal stress of different materials."
)

comparison_results = []

for name, properties in materials.items():
    E_mat = properties["E"]
    alpha_mat = properties["alpha"]

    expansion_mm = alpha_mat * length * delta_T * 1000
    restrained_stress = -E_mat * alpha_mat * delta_T / 1e6

    comparison_results.append({
        "Material": name,
        "Free Expansion (mm)": round(expansion_mm, 4),
        "Fully Restrained Stress (MPa)": round(restrained_stress, 3)
    })

material_df = pd.DataFrame(comparison_results)
st.dataframe(material_df, use_container_width=True)

# Material comparison graphs
fig3, axes3 = plt.subplots(1, 2, figsize=(12, 4))

axes3[0].bar(
    material_df["Material"],
    material_df["Free Expansion (mm)"]
)
axes3[0].set_title("Free Thermal Expansion")
axes3[0].set_ylabel("Expansion (mm)")
axes3[0].grid(axis="y", alpha=0.3)

axes3[1].bar(
    material_df["Material"],
    material_df["Fully Restrained Stress (MPa)"]
)
axes3[1].set_title("Fully Restrained Thermal Stress")
axes3[1].set_ylabel("Thermal Stress (MPa)")
axes3[1].grid(axis="y", alpha=0.3)

plt.tight_layout()
st.pyplot(fig3)
plt.close(fig3)

st.download_button(
    "📥 Download Material Comparison",
    material_df.to_csv(index=False).encode("utf-8-sig"),
    "material_comparison.csv",
    "text/csv"
)

# EXPERIMENT 3: EFFECT OF EXPANSION GAP

st.subheader("Experiment 3: Expansion Gap Analysis")

st.write(
    "Investigate how increasing the available expansion "
    "gap changes the thermal stress developed."
)

gap_values = np.linspace(0, 10, 21)
gap_results = []

for test_gap_mm in gap_values:
    test_gap_m = test_gap_mm / 1000

    if free_expansion > test_gap_m:
        test_movement = test_gap_m
        test_stress = -E * (
            thermal_strain - test_gap_m / length
        )
    else:
        test_movement = free_expansion
        test_stress = 0.0

    gap_results.append({
        "Expansion Gap (mm)": round(test_gap_mm, 2),
        "Actual Movement (mm)": round(
            test_movement * 1000, 4
        ),
        "Thermal Stress (MPa)": round(
            test_stress / 1e6, 3
        )
    })

gap_df = pd.DataFrame(gap_results)
st.dataframe(gap_df, use_container_width=True)

fig4, ax4 = plt.subplots(figsize=(9, 4))

ax4.plot(
    gap_df["Expansion Gap (mm)"],
    gap_df["Thermal Stress (MPa)"],
    marker="o",
    linewidth=2
)

ax4.axhline(0, color="gray", linestyle="--")
ax4.set_title("Effect of Expansion Gap on Thermal Stress")
ax4.set_xlabel("Available Expansion Gap (mm)")
ax4.set_ylabel("Thermal Stress (MPa)")
ax4.grid(True, alpha=0.3)

plt.tight_layout()
st.pyplot(fig4)
plt.close(fig4)

st.download_button(
    "📥 Download Expansion Gap Results",
    gap_df.to_csv(index=False).encode("utf-8-sig"),
    "expansion_gap_analysis.csv",
    "text/csv"
)
