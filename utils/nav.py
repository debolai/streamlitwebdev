import streamlit as st
from error import handle_errors


@handle_errors
def Navbar(access_dict):

    with st.sidebar:
        if "comparison" in access_dict["products"]:
            st.page_link("pages/Comparison_View.py", label="Comparison View")
        if "comparison" in access_dict["products"]:
            st.page_link("pages/Trend_View.py", label="Trend View")
        if "demographic" in access_dict["products"]:
            st.page_link("pages/Trend_View_With_Demographics.py", label="Trend View Demo")
        if "demographic" in access_dict["products"]:
            st.page_link("pages/Summary_View.py", label="Summary View")
        if "pto" in access_dict["products"]:
            st.page_link("pages/Working_Time.py", label="Working Time View")
        if "perf" in access_dict["products"]:
            st.page_link("pages/Performance_View.py", label="Performance View")
            