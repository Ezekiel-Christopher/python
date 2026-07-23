from importlib.metadata import distribution

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px

df = pd.read_csv("gtd_crime_west_africa.csv")
df = df.drop(columns=['attack_type'])
df = df.rename(columns={'weapon_type': 'attack_type'})
df['Date'] = pd.to_datetime(df['Date'])
df['fatalities'] = pd.to_numeric(df['fatalities'], errors='coerce')
df['injured'] = pd.to_numeric(df['injured'], errors='coerce')
df['target_type_primary'] = df['target_type'].str.split(',').str[0]
df['attack_type_primary'] = df['attack_type'].str.split(',').str[0]
df['Year'] = df['Date'].dt.year
df["Total_Casualties"] = df["fatalities"] + df["injured"]
df["attack_outcome"] = df["fatalities"].apply(
    lambda x: "Successful" if x > 0 else "Unsuccessful"
)
st.sidebar.header("Filters")
selected_countries = st.sidebar.multiselect(
    "Select Country",
    options=df['Country'].unique(),
    default=df['Country'].unique()
)
min_year, max_year = int(df['Year'].min()), int(df['Year'].max())
selected_years = st.sidebar.slider(
    "Select Year Range",
    min_value=min_year,
    max_value=max_year,
    value=(min_year, max_year)
)
selected_groups = st.sidebar.multiselect(
    "Select Terrorist Organization",
    options=df['Perpetrator_group'].unique(),
    default=df['Perpetrator_group'].unique()
)
filtered_df = df[
    (df['Country'].isin(selected_countries)) &
    (df['Year'] >= selected_years[0]) &
    (df['Year'] <= selected_years[1]) &
    (df['Perpetrator_group'].isin(selected_groups))
]




df["attack_outcome"] = df["fatalities"].apply(
    lambda x: "Successful" if x > 0 else "Unsuccessful"
)

st.set_page_config(page_title="Terrorism in West Africa")
st.title("Terrorism in West Africa")
st.markdown("#### This is a collection of all the charts from the record of terrorist attacks in West Africa")


# calculating the kpis
col1, col2, col3, = st.columns(3)
with col1:
    st.metric("Total Number of Fatalities", f"{int(df['fatalities'].sum()):,}")
with col2:
    col2.metric("Total Injured", f"{int(df['injured'].sum()):,}")
with col3:
    mean_fatalities = (
        df.groupby("Country")["fatalities"]
        .mean()
        .sort_values(ascending=False))
    highest_country = mean_fatalities.idxmax()
    highest_mean = mean_fatalities.max()
    st.metric(
        label="Highest Mean Fatalities per Attack",
        value=highest_country,
        delta=f"{highest_mean:.2f} fatalities/attack" )

chart1, chart2 = st.columns([1,1])

# Frequency distribution of terrorist attacks across all countries
Attacks_across_countries = filtered_df['Country'].value_counts().sort_values(ascending=False)
with chart1:
    fig, ax = plt.subplots(figsize=(6, 5))
    Attacks_across_countries.plot(kind="barh", color="blue", ax=ax)
    plt.title("Terrorists attacks across all Countries")
    plt.xlabel("Number of attacks")
    plt.xticks(rotation=45)
    plt.ylabel("Countries")
    st.pyplot(fig)

# Distribution of fatalities by weapon type
distribution_of_fatalities_by_attack_type = (filtered_df.groupby("attack_type_primary")["fatalities"].sum()
.sort_values(ascending=False).head(10))
with chart2:
    fig, ax = plt.subplots(figsize=(6, 5))
    distribution_of_fatalities_by_attack_type.plot(kind="barh", color="blue", ax=ax)
    plt.title("Distribution of fatalities by type of attack")
    plt.xlabel("Number of attack")
    plt.xticks(rotation=45)
    plt.ylabel("Type of attack")
    st.pyplot(fig)

chart3, chart4 = st.columns([2,2])
# comparative analysis of successful versus unsuccessful terrorist attacks based on attack frequency and outcomes
with chart3:
    attack_frequency = filtered_df["attack_outcome"].value_counts()
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.pie(attack_frequency,
    labels=attack_frequency.index,
    autopct="%1.1f%%",
    startangle=90,
    wedgeprops={"width": 0.4})
    ax.set_title("Successful vs Unsuccessful Terrorist Attacks")
    st.pyplot(fig, use_container_width=True)

# Identify the terrorist organisations responsible for the highest cummulative casualty counts(fatalities and injuries)
df_known = filtered_df[ ~df["Perpetrator_group"].str.contains("Unknown", case=False, na=False) ]
casualties_by_terrorist_group = ( df_known.groupby("Perpetrator_group")["Total_Casualties"]
.sum() .sort_values(ascending=False) .head(5) )
with chart4:
    fig, ax = plt.subplots(figsize=(12,8))
    casualties_by_terrorist_group.plot(kind="bar",color="blue",ax=ax)
    ax.set_title("Top Terrorist Organisations by Total Casualties")
    plt.xlabel("Terror Groups")
    plt.ylabel("Number of attack")
    plt.xticks(rotation=45)
    st.pyplot(fig)

chart5, chart6 = st.columns(2)
# Determine the regions within west africa with the highest concentration of terrorist incidents
attacks_by_city = filtered_df['City'].value_counts().sort_values(ascending=False).head(5)
with chart5:
    fig, ax = plt.subplots(figsize=(10,8))
    attacks_by_city.plot(kind="bar", color="blue", ax=ax)
    ax.set_title("highest terrorists incidents")
    plt.xlabel("Name of city")
    plt.ylabel("Number of Incidents")
    plt.xticks(rotation=45)
    st.pyplot(fig)

# conduct a temporal trend analysis of terrorist attacks to examine changes in attack frequency over the years
df['Year'] = filtered_df['Date'].dt.year
terrorists_attacks_by_year = filtered_df['Year'].value_counts().sort_index()
with chart6:
        fig, ax = plt.subplots()
        terrorists_attacks_by_year.plot(kind="line", color="blue", marker="o", ax=ax)
        plt.title("Terrorists Attacks Over the Years")
        st.pyplot(fig)
peak_year = terrorists_attacks_by_year.idxmax()
peak_count = terrorists_attacks_by_year.max()
st.write(
    f"**Peak year:** {peak_year} with {peak_count} recorded attacks "
    f"— reflecting a sharp escalation compared to earlier decades."
)

chart7, = st.columns(1)
# evaluate casualty levels across different target categories to determine the most severely affected target types
casualties_by_target = filtered_df.groupby('target_type_primary')['Total_Casualties'].sum().sort_values(ascending=False).head(10)
fig, ax = plt.subplots(figsize=(10,8))
with chart7:
    casualties_by_target.plot(kind="barh", color="blue", ax=ax)
    ax.set_title("Casualties by Target type Category")
    plt.xlabel("Number of Casualties")
    plt.ylabel("Target Types")
    plt.xticks(rotation=45)
    st.pyplot(fig)

st.markdown("#### Data Preview")
st.dataframe(df.head(10))

