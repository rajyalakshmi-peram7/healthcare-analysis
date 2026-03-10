import streamlit as st
import pandas as pd
from snowflake.snowpark import Session

# -------------------------------------------------------
# PAGE CONFIG
# -------------------------------------------------------

st.set_page_config(
    page_title="Healthcare Analytics Dashboard",
    layout="wide"
)

st.title("🏥 Healthcare Analytics Dashboard")
st.markdown("Snowflake Medallion Architecture: **Bronze → Silver → Gold**")

# -------------------------------------------------------
# SNOWFLAKE CONNECTION USING SECRETS
# -------------------------------------------------------

connection_parameters = {
    "account": st.secrets["snowflake"]["account"],
    "user": st.secrets["snowflake"]["user"],
    "password": st.secrets["snowflake"]["password"],
    "warehouse": st.secrets["snowflake"]["warehouse"],
    "database": st.secrets["snowflake"]["database"],
    "schema": st.secrets["snowflake"]["schema"]
}

session = Session.builder.configs(connection_parameters).create()

# -------------------------------------------------------
# LOAD GOLD LAYER DATA
# -------------------------------------------------------

@st.cache_data
def load_data():

    kpi = session.sql("SELECT * FROM GOLD.EXECUTIVE_KPIS").to_pandas()
    revenue_dept = session.sql("SELECT * FROM GOLD.REVENUE_BY_DEPARTMENT").to_pandas()
    hospital_perf = session.sql("SELECT * FROM GOLD.HOSPITAL_PERFORMANCE").to_pandas()
    doctor_perf = session.sql("SELECT * FROM GOLD.DOCTOR_PERFORMANCE").to_pandas()
    top_doctors = session.sql("SELECT * FROM GOLD.TOP_DOCTORS").to_pandas()
    city_dist = session.sql("SELECT * FROM GOLD.CITY_PATIENT_DISTRIBUTION").to_pandas()
    readmission = session.sql("SELECT * FROM GOLD.READMISSION_ANALYSIS").to_pandas()
    monthly_rev = session.sql("SELECT * FROM GOLD.MONTHLY_REVENUE").to_pandas()
    avg_stay = session.sql("SELECT * FROM GOLD.AVG_STAY_BY_HOSPITAL").to_pandas()
    age_group = session.sql("SELECT * FROM GOLD.AGE_GROUP_ANALYSIS").to_pandas()

    return (
        kpi,
        revenue_dept,
        hospital_perf,
        doctor_perf,
        top_doctors,
        city_dist,
        readmission,
        monthly_rev,
        avg_stay,
        age_group
    )


(
    kpi,
    revenue_dept,
    hospital_perf,
    doctor_perf,
    top_doctors,
    city_dist,
    readmission,
    monthly_rev,
    avg_stay,
    age_group
) = load_data()

# -------------------------------------------------------
# SIDEBAR FILTERS
# -------------------------------------------------------

st.sidebar.header("🔎 Filters")

city_filter = st.sidebar.multiselect(
    "Select City",
    city_dist["CITY"].unique()
)

hospital_filter = st.sidebar.multiselect(
    "Select Hospital",
    hospital_perf["HOSPITAL_NAME"].unique()
)

doctor_filter = st.sidebar.multiselect(
    "Select Doctor",
    doctor_perf["DOCTOR_NAME"].unique()
)

# -------------------------------------------------------
# EXECUTIVE KPIs
# -------------------------------------------------------

st.subheader("📊 Executive KPIs")

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Total Revenue", f"${kpi['TOTAL_REVENUE'][0]:,.0f}")
col2.metric("Total Patients", kpi["TOTAL_PATIENTS"][0])
col3.metric("Total Doctors", kpi["TOTAL_DOCTORS"][0])
col4.metric("Total Hospitals", kpi["TOTAL_HOSPITALS"][0])
col5.metric("Avg Stay (Days)", round(kpi["AVG_PATIENT_STAY"][0], 2))

st.divider()

# -------------------------------------------------------
# MONTHLY REVENUE TREND
# -------------------------------------------------------

st.subheader("📈 Monthly Revenue Trend")

monthly_rev["MONTH"] = pd.to_datetime(monthly_rev["MONTH"])

st.line_chart(
    monthly_rev.set_index("MONTH")["REVENUE"]
)

# -------------------------------------------------------
# REVENUE BY DEPARTMENT
# -------------------------------------------------------

st.subheader("💰 Revenue by Department")

st.bar_chart(
    revenue_dept.set_index("SPECIALIZATION")["TOTAL_REVENUE"]
)

# -------------------------------------------------------
# HOSPITAL PERFORMANCE
# -------------------------------------------------------

st.subheader("🏥 Hospital Performance")

filtered_hospital = hospital_perf

if hospital_filter:
    filtered_hospital = filtered_hospital[
        filtered_hospital["HOSPITAL_NAME"].isin(hospital_filter)
    ]

st.bar_chart(
    filtered_hospital.set_index("HOSPITAL_NAME")["HOSPITAL_REVENUE"]
)

st.dataframe(filtered_hospital)

# -------------------------------------------------------
# DOCTOR PERFORMANCE
# -------------------------------------------------------

st.subheader("👨‍⚕️ Doctor Performance")

filtered_doctor = doctor_perf

if doctor_filter:
    filtered_doctor = filtered_doctor[
        filtered_doctor["DOCTOR_NAME"].isin(doctor_filter)
    ]

st.bar_chart(
    filtered_doctor.set_index("DOCTOR_NAME")["REVENUE_GENERATED"]
)

st.dataframe(filtered_doctor)

# -------------------------------------------------------
# TOP DOCTORS
# -------------------------------------------------------

st.subheader("⭐ Top Doctors by Revenue")

st.bar_chart(
    top_doctors.set_index("DOCTOR_NAME")["REVENUE"]
)

st.dataframe(top_doctors)

# -------------------------------------------------------
# CITY PATIENT DISTRIBUTION
# -------------------------------------------------------

st.subheader("🌍 City Patient Distribution")

filtered_city = city_dist

if city_filter:
    filtered_city = filtered_city[
        filtered_city["CITY"].isin(city_filter)
    ]

st.bar_chart(
    filtered_city.set_index("CITY")["TOTAL_PATIENTS"]
)

st.dataframe(filtered_city)

# -------------------------------------------------------
# READMISSION ANALYSIS
# -------------------------------------------------------

st.subheader("🔁 Hospital Readmission Rate")

st.bar_chart(
    readmission.set_index("HOSPITAL_NAME")["READMISSION_RATE"]
)

st.dataframe(readmission)

# -------------------------------------------------------
# AGE GROUP ANALYSIS
# -------------------------------------------------------

st.subheader("👥 Patient Age Group Distribution")

st.bar_chart(
    age_group.set_index("AGE_GROUP")["PATIENT_COUNT"]
)

st.dataframe(age_group)

# -------------------------------------------------------
# AVERAGE STAY BY HOSPITAL
# -------------------------------------------------------

st.subheader("🛏 Average Length of Stay")

st.bar_chart(
    avg_stay.set_index("HOSPITAL_NAME")["AVG_STAY"]
)

st.dataframe(avg_stay)

# -------------------------------------------------------
# FOOTER
# -------------------------------------------------------

st.markdown("---")
st.caption("Healthcare Analytics Dashboard | Snowflake + Streamlit + GitHub Deployment")