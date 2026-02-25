import streamlit as st
import pandas as pd

st.set_page_config(page_title="EduPro Dashboard", layout="wide")
st.title("EduPro Student Segmentation & Recommendation System")

users = pd.read_csv("users.csv")
transactions = pd.read_csv("transactions.csv")
courses = pd.read_csv("courses.csv")

courses.columns = courses.columns.str.strip()
courses["COURSES LEVEL"] = courses["COURSES LEVEL"].astype(str).str.strip().str.upper()

users["USER ID"] = users["USER ID"].astype(str).str.strip()
transactions["USER ID"] = transactions["USER ID"].astype(str).str.strip()

user_spending = transactions.groupby("USER ID")["AMOUNT"].sum().reset_index()
users = users.merge(user_spending, on="USER ID", how="left")
users["AMOUNT"] = users["AMOUNT"].fillna(0)

def assign_cluster(amount):
    if amount > 5000:
        return "HIGH VALUE"
    elif amount > 3000:
        return "MEDIUM VALUE"
    else:
        return "LOW VALUE"

users["Cluster"] = users["AMOUNT"].apply(assign_cluster)

page = st.sidebar.selectbox(
    "Select Module",
    [
        "Learner Profile Explorer",
        "Cluster Visualization",
        "Personalized Recommendations",
        "Segment Comparison"
    ]
)

if page == "Learner Profile Explorer":
    st.header("Learner Profile Explorer")
    user_id = st.selectbox("Select User", users["USER ID"])
    selected_user = users[users["USER ID"] == user_id]
    user_transactions = transactions[transactions["USER ID"] == user_id]
    total_courses = user_transactions.shape[0]
    total_spending = user_transactions["AMOUNT"].sum()
    st.subheader("Basic Details")
    st.write(selected_user[["USER ID", "AGE", "GENDER"]])
    st.subheader("Engagement Metrics")
    st.write("Total Courses Enrolled:", total_courses)
    st.write("Total Spending:", total_spending)
    st.subheader("Assigned Cluster")
    st.write(selected_user["Cluster"].values[0])

elif page == "Cluster Visualization":
    st.header("Cluster Visualization Dashboard")
    cluster_counts = users["Cluster"].value_counts()
    st.bar_chart(cluster_counts)

elif page == "Personalized Recommendations":
    st.header("Personalized Course Recommendations")
    user_id = st.selectbox("Select User for Recommendation", users["USER ID"])
    selected_user = users[users["USER ID"] == user_id]
    user_cluster = selected_user["Cluster"].values[0]
    st.write("User belongs to cluster:", user_cluster)

    if user_cluster == "HIGH VALUE":
        recommended = courses[courses["COURSES LEVEL"] == "MODERATE"]
    elif user_cluster == "MEDIUM VALUE":
        recommended = courses
    else:
        recommended = courses[courses["COURSES LEVEL"] == "EASY"]

    recommended = recommended.sort_values("COURSES RATING", ascending=False)

    st.subheader("Recommended Courses")
    st.metric("Total Recommended Courses", len(recommended))

    if recommended.empty:
        st.warning("No suitable courses found.")
    else:
        st.dataframe(recommended, use_container_width=True)

elif page == "Segment Comparison":
    st.header("Segment Comparison Panel")
    cluster_summary = users.groupby("Cluster")["AMOUNT"].mean().reset_index()
    st.write("Average Spending per Cluster")
    st.dataframe(cluster_summary, use_container_width=True)