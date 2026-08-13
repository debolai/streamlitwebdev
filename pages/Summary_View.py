import streamlit as st
from utils.sql import *
from utils.agg import *
from utils.filter import *
from main import *
from utils.nav import Navbar
from utils.visuals import *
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

    st.set_page_config("Summary View", page_icon="⚡", layout="wide")

    st.logo("utils/Indeed_Logo_RGB.png")

    logging.info("Summary view: " + "USER: " + ldap + " has access to" + str(access_dict))
    print("Summary view: " + "USER: " + ldap + " has access to" + str(access_dict))

    st.sidebar.header("Organisational Health Portfolio")
    st.header("Summary View")

    Navbar(access_dict)

    if "demographic" not in access_dict["products"]:
        st.warning(
            "You do not have access to this page, please contact HRA to discuss further"
        )
        return

    conn = init_connection()
    get_default_dates()
    with st.sidebar.form("my_form"):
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
    df = query(s, e, conn, "ohp")
    close_database_connection(conn)

    df_overall = df.clone()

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
        filter_df(df, "Summary", ldap)

    if "filtered_df" in st.session_state:
        result = st.session_state.pop("filtered_df")
        result = pl.from_pandas(result)
        df_agg_total = df_ohp_total_aggregation(result, s, e)
        (
            df_gender_hc,
            df_gender_promo_term,
            df_eth_hc,
            df_eth_promo_term,
        ) = overall_comparison(df_overall, result, s, e)

    else:
        df = pl.from_pandas(df)
        df_agg_total = df_ohp_total_aggregation(df, s, e)
        (
            df_gender_hc,
            df_gender_promo_term,
            df_eth_hc,
            df_eth_promo_term,
        ) = overall_comparison(df_overall, df, s, e)

    # st.dataframe(df_agg_total)

    avg_tenure = df_agg_total.select(pl.col("avg_tenure")).item()
    avg_ttp = df_agg_total.select(pl.col("avg_ttp")).item()
    avg_soc = df_agg_total.select(pl.col("avg_soc")).item()
    ic_manager = df_agg_total.select(pl.col("manager_ic_ratio")).item()

    avg_tenure = avg_tenure if avg_tenure is not None else 0
    avg_ttp = avg_ttp if avg_ttp is not None else 0
    avg_soc = avg_soc if avg_soc is not None else 0
    ic_manager = ic_manager if ic_manager is not None else 0

    if df_agg_total.select(pl.col("end_count")).item() < 20:
        st.warning(
            "You have selected less than 20 employees, please select a larger population group"
        )
        st.stop()

    col1, col2 = st.columns([1, 1])
    container = col1.container(border=True)
    container_mid = col1.container(border=True)
    container_right_top = col2.container(border=True)
    container_right_bottom = col2.container(border=True, height=700)
    container_bott = col1.container(border=True)
    cl1, cl2, cl3 = container.columns(3)
    clm1, clm2, clm3 = container_mid.columns(3)
    clr1, clr2, clr3 = container_right_top.columns(3)

    cl1.metric(
        label="Ending Headcount",
        value=df_agg_total["end_count"],
        delta=f"{df_agg_total.select(pl.col('hc_change')).item():.1%}",
    )
    cl2.metric(label="Average Tenure", value=f"{avg_tenure:.1f} Years")
    popover = cl2.popover("See Distribution", use_container_width=False)
    cl3.metric(label="Average Time to Promotion", value=f"{avg_ttp:.1f} Years")
    clm1.metric(label="Average Span of Control", value=f"{avg_soc:.1f}")
    clm2.metric(label="IC to Manager Ratio", value=f"{ic_manager:.1f}:1")
    clm3.metric(
        label="% in Management",
        value=f"{df_agg_total.select(pl.col('end_count_manager_norm')).item():.1%}",
    )
    clr1.metric(
        label="Promotion Rate",
        value=f"{df_agg_total.select(pl.col('promo_rate')).item():.1%}",
    )
    clr2.metric(
        label="Attrition Rate",
        value=f"{df_agg_total.select(pl.col('term_rate')).item():.1%}",
    )
    clr3.metric(label="Hire Count", value=df_agg_total["hire_count"])
    comp_pop = st.popover(
        "See Comparison for Selection to Indeed Overall", use_container_width=True
    )

    pie_fig = pie_visualisation(df_agg_total)
    bar_fig = bar_visualisation_summary(df_agg_total)

    tenure_fig = total_trend_bar(
        "Tenure Distribution",
        [
            "Less Than 3 Months",
            "3 Months - 1 Year",
            "1 - 3 Years",
            "3 - 5 Years",
            "Greater Than 5 Years",
        ],
        [
            df_agg_total.select(pl.col("tenure_cat_lt3")).item(),
            df_agg_total.select(pl.col("tenure_cat_3_1")).item(),
            df_agg_total.select(pl.col("tenure_cat_lt1_3")).item(),
            df_agg_total.select(pl.col("tenure_cat_3_5")).item(),
            df_agg_total.select(pl.col("tenure_cat_5_plus")).item(),
        ],
        [
            df_agg_total.select(pl.col("tenure_cat_lt3")).item(),
            df_agg_total.select(pl.col("tenure_cat_3_1")).item(),
            df_agg_total.select(pl.col("tenure_cat_lt1_3")).item(),
            df_agg_total.select(pl.col("tenure_cat_3_5")).item(),
            df_agg_total.select(pl.col("tenure_cat_5_plus")).item(),
        ],
        "tenure_dist",
    )

    popover.plotly_chart(tenure_fig, use_container_width=True)
    container_bott.plotly_chart(pie_fig, use_container_width=True)
    container_right_bottom.plotly_chart(bar_fig, use_container_width=True)
    comp_pop.subheader("Headcount Comparison - Gender")
    comp_pop.dataframe(df_gender_hc)
    comp_pop.subheader("Terms and Promos Comparison - Gender")
    comp_pop.dataframe(df_gender_promo_term)
    comp_pop.subheader("Headcount Comparison - US Ethnicity")
    comp_pop.dataframe(df_eth_hc)
    comp_pop.subheader("Terms and Promos Comparison - US Ethnicity")
    comp_pop.dataframe(df_eth_promo_term)


if __name__ == "__main__":
    ldap = get_ldap()
    access_dict = get_access_data(ldap)
    main(ldap, access_dict)
