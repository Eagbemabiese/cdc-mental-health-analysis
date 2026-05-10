from sqlalchemy import create_engine
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import psycopg2

# Connect to PostgreSQL
import os

password = os.environ.get("DB_PASSWORD")
engine = create_engine(f"postgresql+psycopg2://postgres:{password}@localhost/cdc_health")
conn = engine.connect()

# Pull social determinants by state
query = """
    SELECT state_desc,
           short_question_text,
           ROUND(AVG(data_value)::numeric, 2) AS avg_rate
    FROM places
    WHERE short_question_text IN ('Food Insecurity', 'Health Insurance', 'Housing Insecurity')
    AND data_value_type = 'Age-adjusted prevalence'
    GROUP BY state_desc, short_question_text
    ORDER BY state_desc;
"""

df = pd.read_sql(query, conn)
conn.close()

# Pivot for side by side bars
df_pivot = df.pivot(index="state_desc", columns="short_question_text", values="avg_rate")
df_pivot = df_pivot.sort_values("Food Insecurity", ascending=False).head(20)

# Plot
fig, ax = plt.subplots(figsize=(14, 9))
sns.set_style("whitegrid")

df_pivot.plot(
    kind="bar",
    ax=ax,
    color=["#c0392b", "#2E75B6", "#f39c12"],
    width=0.75
)

ax.set_xlabel("State", fontsize=12)
ax.set_ylabel("Rate (%)", fontsize=12)
ax.set_title("Social Determinants of Health by State — Top 20\nSource: CDC PLACES 2024",
             fontsize=14, fontweight="bold")
ax.legend(title="Measure", fontsize=10)
plt.xticks(rotation=45, ha="right")
plt.tight_layout()

# Save
plt.savefig("C:/social_determinants.png", dpi=150)
print("Chart saved!")