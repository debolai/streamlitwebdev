import streamlit as st
from utils.sql import *
from utils.agg import *
from utils.filter import *
from utils.nav import Navbar
from utils.visuals import *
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
    st.set_page_config("Comparison View", page_icon="⚡", layout="wide")

    st.logo("utils/Indeed_Logo_RGB.png")

    logging.info("OHP view: " + "USER: " + ldap + " has access to" + str(access_dict))
    print("OHP view: " + "USER: " + ldap + " has access to" + str(access_dict))

    st.sidebar.header("Organisational Health Portfolio")
    st.header("Comparison View")

    Navbar(access_dict)

    if "comparison" not in access_dict["products"]:
        st.warning(
            "You do not have access to this page, please contact HRA to discuss further"
        )
        return

    conn = init_connection()

    get_default_dates()
    with st.sidebar.form("my_form"):
        yesterday = datetime.now() - timedelta(days=1)
        y_last_year = datetime.now() - timedelta(days=366)
        d = st.date_input(
            "Select your effective dates for your data pull",
            (st.session_state.start_date, st.session_state.end_date),
            format="MM.DD.YYYY",
            help="Changing these dates will allow you to pick a new dataset within that timeframe and will call to the database on change",
        )
        s, e = d

        submitted = st.form_submit_button("Get new data from HRDM")

    st.session_state.start_date = s
    st.session_state.end_date = e
    st.query_params.from_dict({"start_date": s, "end_date": e})
    s_text = s.strftime("%d %b, %Y")
    e_text = e.strftime("%d %b, %Y")

    df = query(s, e, conn, "ohp")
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
        filter_df(df, "OHP", ldap)

    if "filtered_df" and "view_by" in st.session_state:
        result = st.session_state.pop("filtered_df")
        view_by = st.session_state.pop("view_by")

        if view_by == "Job Level" and e < date(2024, 1, 19):
            st.warning(
                "You have selected an end date where we do not have job level data. Please select a date after 19th January 2024 to see this data."
                "If you would like to see this data, please contact HRA to discuss further"
            )
            return

        result = pl.from_pandas(result)
        df_term = result.filter(pl.col("TERM_COUNT") == 1)

        df_agg_total = df_ohp_total_aggregation(result, s, e)

        df_agg = ohp_aggregation(result, view_by, s, e)
        df_agg = df_agg.filter(pl.col(view_by) != "All")

        viz_ohp(df_agg, df_agg_total, df_term, view_by, s_text, e_text, s, e, result)
    else:
        df = pl.from_pandas(df)
        view_by = "SLT"
        df_term = df.filter(pl.col("TERM_COUNT") == 1)

        df_agg = ohp_aggregation(df, view_by, s, e)
        df_agg = df_agg.filter(pl.col(view_by) != "All")

        df_agg_total = df_ohp_total_aggregation(df, s, e)

        viz_ohp(df_agg, df_agg_total, df_term, view_by, s_text, e_text, s, e, df)


if __name__ == "__main__":
    ldap = get_ldap()
    access_dict = get_access_data(ldap)
    main(ldap, access_dict)
