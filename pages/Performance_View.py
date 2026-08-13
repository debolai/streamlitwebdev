import streamlit as st
from utils.sql import *
from utils.agg import *
from utils.filter import *
from utils.nav import Navbar
from utils.visuals import *
from utils.visual_performance import *
from main import *
from datetime import date
import time
import polars as pl
import pandas as pd
from datetime import datetime, timedelta
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from error import handle_errors


@handle_errors
def main(ldap, access_dict):
    st.set_page_config("Performance View", page_icon="⚡", layout="wide")

    st.logo("utils/Indeed_Logo_RGB.png")

    logging.info("PE view: " + "USER: " + ldap + " has access to" + str(access_dict))
    print("PE view: " + "USER: " + ldap + " has access to" + str(access_dict))

    st.sidebar.header("Organisational Health Portfolio")
    st.header("Performance View")

    Navbar(access_dict)

    if "perf" not in access_dict["products"]:
        st.warning(
            "You do not have access to this page, please contact HRA to discuss further"
        )
        return

    conn = init_connection()

    with st.sidebar.form("my_form"):
        round_name = st.multiselect(
            "Select Performance Round",
            ['FY24 - H2', 'FY24 - H1'],
            default=['FY24 - H2', 'FY24 - H1'],
        )

        st.form_submit_button("Get new data from HRDM")

    round_name_mappings = {
        'FY24 - H2': 'Workday-2024-Q4-FY',
        'FY24 - H1': 'Workday-2024-Q2-FY'
    }

    round_name_hrdm_list = [round_name_mappings[name] for name in round_name]
    round_name_hrdm_str = ', '.join(f"'{item}'" for item in round_name_hrdm_list)

    df = performance_query(round_name_hrdm_str, round_name_mappings, conn)
    close_database_connection(conn)

    logging.info("calling rls_filter: " + "USER: " + ldap + " has access to" + str(access_dict))
    print("calling rls_filter: " + "USER: " + ldap + " has access to" + str(access_dict))
    df = rls_filter(access_dict, df)

    df = df.to_pandas()

    new_row_data = {
        "Cost Center Hierarchy 2": "All",
        "Cost Center Hierarchy 3": "All",
        "Cost Center Hierarchy 4": "All",
        "Country": "All",
        "Region": "All",
        "Job Level": "All",
        "Job Profile Group": "All",
        "SLT": "All",
        "SLT +1": "All",
        "Is Manager": "All",
    }

    new_row = pd.DataFrame([new_row_data])
    df = pd.concat([df, new_row], ignore_index=True)

    with st.sidebar:
        filter_df(df, "Performance", ldap)

    if "filtered_df" and "view_by" in st.session_state:
        result = st.session_state.pop("filtered_df")
        view_by = st.session_state.pop("view_by")
        result = pl.from_pandas(result)
        pe_visuals(result, view_by, round_name, round_name_hrdm_str)
    else:
        df = pl.from_pandas(df)
        view_by = "SLT"
        pe_visuals(df, view_by, round_name, round_name_hrdm_str)


if __name__ == "__main__":
    ldap = get_ldap()
    access_dict = get_access_data(ldap)
    main(ldap, access_dict)