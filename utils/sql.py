import streamlit as st
import polars as pl
import pandas as pd
import snowflake.connector
import io
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import serialization
import os
import logging
from streamlit.web.server.websocket_headers import _get_websocket_headers
import json
from pins import board_connect
from error import handle_errors


@handle_errors
def get_private_key(key, passphrase):
    """
    Returns decrypted private key
    """

    p_key = serialization.load_pem_private_key(
        io.BytesIO(bytes(key, encoding="utf-8")).read(),
        password=passphrase.encode(),
        backend=default_backend(),
    )

    private_key_bytes = p_key.private_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    return private_key_bytes


@handle_errors
def init_connection():
    user = os.getenv("user")
    role = os.getenv("role")
    warehouse = os.getenv("warehouse")
    passphrase = os.getenv("passphrase")
    key = os.getenv("key").replace("\\n ", "\n")
    key = key[:37] + key[37:-35].replace(" ", "\n") + key[-35:]

    conn = snowflake.connector.connect(
        user=user,
        role=role,
        private_key=get_private_key(key, passphrase),
        warehouse=warehouse,
        account="indeed.us-east-2.aws",
    )

    return conn


@handle_errors
def close_database_connection(conn):
    conn.close()


@handle_errors
def get_user_info():
    headers = st.context.headers
    user_info_json = headers.get("Rstudio-Connect-Credentials")
    if user_info_json is None:
        return None
    return json.loads(user_info_json)


@handle_errors
def get_username():
    user_info = get_user_info()
    if user_info is None:
        return None        
    return user_info.get("user")

def get_ldap():

    if os.getenv("is_deployed") == "Yes":
        ldap = get_username()
    else:
        ldap = os.getenv("user")

    #return ldap
    return 'adebola'


@handle_errors
@st.cache_data(show_spinner=False, ttl=30 * 60)
def get_access_data(ldap):
    api_pass = os.getenv("api_pass")

    board = board_connect(
        server_url="https://posit-connect.indeed.tech/", api_key=api_pass
    )

    access_doc = board.pin_read("ckane/product_consolidation")
    access_doc = access_doc[access_doc["user_ldap"] == ldap]
    if access_doc.empty:
        access_dict = None
    else:
        access_dict = access_doc.to_dict(orient="records")[0]

    return access_dict

@st.cache_data(show_spinner=False, ttl=30 * 60)
@handle_errors
def query(s, e, _conn, type):

    if type == "trend":
        date_select_str = f""",
            calendar_year::STRING AS calender_year,
            calendar_year_quarter AS calender_year_q,
            fiscal_year::STRING AS fiscal_year,
            fiscal_year_quarter AS fiscal_year_q,
            day_number_in_calendar_quarter AS day_in_cq,
            day_number_in_calendar_year AS day_in_cy,
            is_last_day_of_calendar_quarter AS last_day_in_cq,
            is_last_day_of_calendar_year AS last_day_in_cy,
            day_number_in_fiscal_quarter AS day_in_fq,
            day_number_in_fiscal_year AS day_in_fy,
            is_last_day_of_fiscal_quarter AS last_day_in_fq,
            is_last_day_of_fiscal_year AS last_day_in_fy,
            CASE
              WHEN record_effective_date < '2023-01-01' THEN CAST(calender_year AS STRING)
              WHEN record_effective_date > '2023-03-31' THEN CONCAT('FY', CAST(fiscal_year AS STRING))
              ELSE '2023-Q0'
            END AS year_marker,
            CASE
              WHEN record_effective_date < '2023-01-01' THEN CAST(calender_year_q AS STRING)
              WHEN record_effective_date > '2023-03-31' THEN CAST(fiscal_year_q AS STRING)
              ELSE '2023-Q0'
            END AS year_q_marker,
            CASE
              WHEN record_effective_date < '2023-04-01' THEN day_in_cy
              ELSE day_in_fy
            END AS first_day_marker,
            CASE
              WHEN year_marker = '2023-Q0' AND record_effective_date = '2023-03-31' THEN TRUE
              WHEN record_effective_date < '2023-01-01' THEN last_day_in_cy
              ELSE last_day_in_fy
            END AS last_day_marker,
            CASE
              WHEN record_effective_date < '2023-04-01' THEN day_in_cq
              ELSE day_in_fq
            END AS first_day_marker_q,
            CASE
              WHEN record_effective_date < '2023-04-01' THEN last_day_in_cq
              ELSE last_day_in_fq
            END AS last_day_marker_q"""
        date_join_str = f"""LEFT JOIN hr.hrdm.idw_dim_date date
                ON fct.record_effective_date_key = date.dim_date_key"""
        filter_str = f"""(day_number_in_calendar_quarter = 1 AND fct.record_effective_date<'2023-04-01')
                 or (day_number_in_calendar_year = 1 AND fct.record_effective_date<'2023-04-01')
                 or (is_last_day_of_calendar_quarter='True' AND fct.record_effective_date<'2023-04-01')
                 or (is_last_day_of_calendar_year='True' AND fct.record_effective_date<'2023-04-01') 
                 or (day_number_in_fiscal_quarter = 1 AND fct.record_effective_date>'2023-03-31')
                 or (day_number_in_fiscal_year = 1 AND fct.record_effective_date>'2023-03-31')
                 or (is_last_day_of_fiscal_quarter='True' AND fct.record_effective_date>'2023-03-31')
                 or (is_last_day_of_fiscal_year='True' AND fct.record_effective_date>'2023-03-31') 
                 or"""
    else:

        date_select_str = ""
        date_join_str = ""
        filter_str = ""

    query = f"""
        WITH manager_count_cte AS (
        SELECT
            mh.manager_source_id AS worker_id,
            COUNT(worker_id) AS direct_report_count,
            fct.record_effective_date_key AS rec_effect_date_key
        FROM hr.hrdm.fact_worker_by_date fct
            LEFT JOIN  hr.hrdm.dim_worker dm
                ON dm.dim_worker_key = fct.dim_worker_key
            LEFT JOIN hr.hrdm.dim_manager_hierarchy mh
                ON mh.dim_manager_hierarchy_key = fct.dim_manager_hierarchy_key
            {date_join_str}
        WHERE 
            worker_type_name IN ('Regular','Expatriate (Fixed Term)','Recruit Employee (inactive)','Seconded','Fixed Term (Fixed Term)')
            AND fct.record_effective_date between '{s}' AND '{e}'
            AND  ({filter_str}
                    fct.record_effective_date = '{s}' 
                 OR fct.record_effective_date = '{e}')
        GROUP BY 
            mh.MANAGER_SOURCE_ID,
            rec_effect_date_key
        ), 

        ttp AS (

        SELECT 
            worker_id,
            fwbd.record_effective_date_key AS rec_effect_date_key,
            fwbd.record_effective_date AS ttp_record_effective_date,
            LAG(ttp_record_effective_date) OVER (PARTITION BY worker_id ORDER BY ttp_record_effective_date) AS previous_promo_date,
            dm.hire_date AS hire_date,
            CASE
                WHEN previous_promo_date > hire_date THEN previous_promo_date
                ELSE hire_date
            END AS ttp_date
        FROM hr.hrdm.fact_worker_by_date fwbd
            LEFT JOIN  hr.hrdm.dim_worker dm
                ON dm.dim_worker_key = fwbd.dim_worker_key
        WHERE promotion_count = 1

        ),
        
        rates AS (
        SELECT 
            fromc.currency_code_alphabetic AS from_usd_rate,
            a.exchange_rate,
            dd.dim_date_key AS dim_date_key
        FROM  
            idw.warehouse.fact_currency_exchange_rates a
            INNER JOIN idw.warehouse.dim_currency toc on toc.dim_currency_key = a.dim_to_currency_key
            INNER JOIN idw.warehouse.dim_currency fromc on fromc.dim_currency_key = a.dim_from_currency_key
            LEFT JOIN hr.hrdm.idw_dim_date dd
                ON a.dim_date_key = dd.dim_date_key
        WHERE 
            dd.date BETWEEN '{s}' AND '{e}'
            AND (dd.is_last_day_of_calendar_quarter='True'
                OR dd.date = '{e}')
            AND toc.currency_code_alphabetic = 'USD'
        ),
        
        pip AS (
        SELECT 
            worker_id,
            fact_investigation_snapshot_key,
            dt.date, 
            investigation_start_date, 
            investigation_end_date, 
            investigation_status, 
            CASE 
                WHEN investigation_status = 'Terminated' THEN inves.termination_date
                ELSE investigation_end_date
            END AS investigation_end_date_actual,
            sanction_reason,
            inves.IS_TERMINATION_VOLUNTARY
            FROM hr.hrdm.fact_investigation_snapshot inves
            LEFT JOIN  hr.hrdm.dim_worker dm
                ON dm.dim_worker_key = inves.dim_worker_key
            JOIN hr.hrdm.idw_dim_date dt
                ON dt.date BETWEEN inves.investigation_start_date AND investigation_end_date_actual
            WHERE 1=1
                AND dt.date between '{s}' AND '{e}'
            QUALIFY ROW_NUMBER() OVER (PARTITION BY fact_investigation_snapshot_key ORDER BY dt.date DESC) = 1
            ORDER BY worker_id
        )
    

        SELECT 
            dm.worker_id AS "Employee ID",
            dm.hire_date AS hire_date,
            workspace_type,
            fct.git_commit_previous_13_week_sum as git_commit_count,
            fct.promotion_count AS promo_count,
            fct.record_effective_date AS record_effective_date,
            dm.base_pay_local,
            dm.base_pay_local_annualized AS base_pay_local,
            dm.pay_range_local_midpoint,
            dm.base_pay_local_currency AS currency,
            rt.exchange_rate AS ex_rate,
            CASE
                WHEN currency = 'USD' then dm.base_pay_local_annualized
                ELSE dm.base_pay_local_annualized * rt.exchange_rate
            END AS usd_base_pay_annual,
            DIV0(dm.base_pay_local, dm.pay_range_local_midpoint) as compa_ratio,
            (record_effective_date - dm.hire_date)/365::numeric AS tenure,
            CASE 
              WHEN tenure <= 0.25 THEN 'Less Than 3 Months'
              WHEN tenure > 0.25 AND tenure <= 1 THEN '3 Months - 1 Year'
              WHEN tenure > 1 AND tenure  <=3 THEN '1 - 3 Years' 
              WHEN tenure >3 AND tenure <= 5 THEN '3 - 5 Years'
              ELSE 'Greater Than 5 Years'
            END AS tenure_cat,
            fct.active_count AS active_count,
            fct.hire_count AS hire_count,
            fct.manager_count AS manager_count,
            fct.terminated_count AS term_count,
            dm.is_termination_voluntary AS term_vol,
            dm.termination_reason AS term_reason,
            fct.individual_contributor_count AS ic_count,
            dm.is_on_leave AS on_leave,
            dm.is_manager AS "Is Manager", 
            mh.manager_name AS "Manager Name", 
            mh.slt_worker_name AS "SLT",
            mh.slt_plus_one_worker_name AS "SLT +1",
            mh.ldap_hierarchy AS "ldap_hier",
            jp.internal_job_profile_name AS job_profile, 
            jp.internal_job_profile_id AS "Job Profile ID",
            jp.internal_job_profile_family_group AS "Job Profile Group",
            jp.radford_job_level_code AS "Job Level",
            cc.cost_center_level_2_name AS "Cost Center Hierarchy 2",
            cc.cost_center_level_3_name AS "Cost Center Hierarchy 3",
            cc.cost_center_level_4_name AS "Cost Center Hierarchy 4",
            cc.cost_center_level_5_name AS "Cost Center Hierarchy 5", 
            loc.location_type AS "Location Type", 
            loc.location_country_name AS "Country", 
            loc.location_region AS "Region",
            ARRAY_TO_STRING(fct.job_change_reason, ', ') AS job_change_reason_str,
            ARRAY_TO_STRING(fct.job_change_reason_category, ', ') AS job_change_reason_category_str,
            CASE 
                WHEN CONTAINS(job_change_reason_category_str, 'Reorganization') THEN 1
                ELSE 0
            END AS is_reorganization,
            CASE 
                WHEN ARRAY_SIZE(ARRAY_INTERSECTION(fct.job_change_reason, ARRAY_CONSTRUCT('Promotion (via Internal Careers Team)', 'Promotional (Interview Required)', 'Promotion (via Delivery Team)','Promotional (Internal Mobility)'))) >=1 THEN 1
                ELSE 0
            END AS is_competitive_promotion,
            CASE 
                WHEN fct.promotion_count = 1 AND is_competitive_promotion = 0 THEN 1
                ELSE 0
            END AS is_in_seat_promotion,
            CASE 
                WHEN CONTAINS(job_change_reason_str, 'Lateral (via Internal Careers Team)')
                OR CONTAINS(job_change_reason_str, 'Lateral Move (Interview Required)')
                OR CONTAINS(job_change_reason_str, 'Lateral (via Delivery Team)')
                OR CONTAINS(job_change_reason_str, 'Lateral Move (Internal Mobility)')
                THEN 1
                ELSE 0
            END AS is_competitive_lateral_move,
            CASE 
                WHEN (CONTAINS(job_change_reason_str, 'Lateral Move') OR CONTAINS(job_change_reason_str, 'Lateral')) 
                AND is_competitive_lateral_move = 0 THEN 1
                ELSE 0
            END AS is_in_seat_lateral_move,
            ttp_date,
            (record_effective_date - ttp_date)/365::numeric AS time_to_promotion,
            CASE
                WHEN Country = 'United States of America' AND underrepresented_minority_group_name = 'URM' THEN 'URM'
                WHEN Country = 'United States of America' AND underrepresented_minority_group_name = 'Majority' THEN 'Majority'
                WHEN Country = 'United States of America' AND (underrepresented_minority_group_name = 'Chose Not to Disclose/Not Reported' or underrepresented_minority_group_name = 'Unknown Selection')  THEN 'Unknown/Chose Not to Disclose'
                ELSE 'Not US Based'
            END AS ethnicity_group,
           CASE
                WHEN underrepresented_gender_group_name = 'Women & URG'  THEN 'URG'
                WHEN underrepresented_gender_group_name = 'Majority' THEN 'Majority'
                ELSE 'Unknown/Chose Not to Disclose'
            END AS gender_group,
            mc.direct_report_count AS dc_count,
            CASE
                WHEN manager_count = 1 AND dc_count IS NULL THEN 0 
                WHEN manager_count = 1 AND dc_count IS NOT NULL then dc_count
                ELSE NULL
            END AS full_dc_count,
            pp.investigation_start_date, 
            pp.investigation_end_date,
            pp.investigation_status,
            pp.sanction_reason,
            pp.fact_investigation_snapshot_key,
            CASE 
                WHEN pp.investigation_status = 'Success' THEN 'Success'
                WHEN pp.investigation_status = 'Active' THEN 'Active'
                WHEN pp.investigation_status = 'Terminated' and pp.IS_TERMINATION_VOLUNTARY = TRUE THEN 'Voluntary'
                WHEN pp.investigation_status = 'Terminated' and pp.IS_TERMINATION_VOLUNTARY = FALSE THEN 'In-Voluntary'
            END as investigation_status_outcome,
            {date_select_str}
        FROM hr.hrdm.fact_worker_by_date fct
            LEFT JOIN  hr.hrdm.dim_worker dm
                ON dm.dim_worker_key = fct.dim_worker_key
            LEFT JOIN hr.hrdm.dim_hr_location loc
                ON fct.dim_hr_location_key = loc.dim_hr_location_key
            LEFT join hr.hrdm.dim_cost_center cc
                ON fct.dim_cost_center_key = cc.dim_cost_center_key
            LEFT JOIN hr.hrdm.dim_demographic_identification demo
                ON fct.dim_demographic_identification_key = demo.dim_demographic_identification_key
            LEFT JOIN hr.hrdm.dim_manager_hierarchy mh
                ON mh.dim_manager_hierarchy_key = fct.dim_manager_hierarchy_key
            LEFT JOIN hr.hrdm.dim_job_profile jp
                ON jp.dim_job_profile_key = fct.dim_job_profile_key
            {date_join_str}
            LEFT JOIN rates rt
                ON rt.from_usd_rate = dm.BASE_PAY_LOCAL_CURRENCY 
                    AND fct.record_effective_date_key = rt.dim_date_key
            LEFT JOIN ttp tp
                ON dm.worker_id = tp.worker_id
                    AND fct.record_effective_date_key = tp.rec_effect_date_key
            LEFT JOIN manager_count_cte mc
                ON dm.worker_id = mc.worker_id
                    AND fct.record_effective_date_key = mc.rec_effect_date_key
            LEFT JOIN pip pp
                ON dm.worker_id = pp.worker_id
                    AND fct.record_effective_date = pp.date
        WHERE 
            worker_type_name IN ('Regular','Expatriate (Fixed Term)','Recruit Employee (inactive)','Seconded','Fixed Term (Fixed Term)')
            AND fct.record_effective_date BETWEEN '{s}' AND '{e}'
            AND dm.hire_date != dm.termination_date
            AND ({filter_str}
                promo_count = 1 
                 or hire_count = 1 
                 or term_count=1
                 or is_competitive_lateral_move = 1
                 or is_in_seat_lateral_move = 1
                 or pp.investigation_start_date is not null
                 or fct.record_effective_date = '{s}'
                 or fct.record_effective_date = '{e}')"""


    df = pl.read_database(query=query, connection=_conn)
    return df

pto_grouping_str = f"""WITH TimeOffMapping AS (
    SELECT
      * 
    FROM
      (VALUES
        ('Australia', 'Civic Holiday', 'Civic Duty'),
        ('Australia', 'Jury Duty', 'Civic Duty'),
        ('Canada', 'Civic Holiday', 'Civic Duty'),
        ('Canada', 'Jury Duty', 'Civic Duty'),
        ('Japan', 'Civic Holiday', 'Civic Duty'),
        ('Singapore', 'Civic Holiday', 'Civic Duty'),
        ('Singapore', 'National Service Leave', 'Civic Duty'),
        ('United States of America', 'Civic Holiday', 'Civic Duty'),
        ('Australia', 'Indeed Family Care Leave', 'Indeed Family Care Leave'),
        ('Belgium', 'Indeed Family Care Leave', 'Indeed Family Care Leave'),
        ('Brazil', 'Indeed Family Care Leave', 'Indeed Family Care Leave'),
        ('Canada', 'Indeed Family Care Leave', 'Indeed Family Care Leave'),
        ('France', 'Indeed Family Care Leave', 'Indeed Family Care Leave'),
        ('Germany', 'Indeed Family Care Leave', 'Indeed Family Care Leave'),
        ('India', 'Indeed Family Care Leave', 'Indeed Family Care Leave'),
        ('Ireland', 'Indeed Family Care Leave', 'Indeed Family Care Leave'),
        ('Italy', 'Indeed Family Care Leave', 'Indeed Family Care Leave'),
        ('Japan', 'Indeed Family Care Leave', 'Indeed Family Care Leave'),
        ('Mexico', 'Indeed Family Care Leave', 'Indeed Family Care Leave'),
        ('Netherlands', 'Indeed Family Care Leave', 'Indeed Family Care Leave'),
        ('Singapore', 'Indeed Family Care Leave', 'Indeed Family Care Leave'),
        ('Spain', 'Indeed Family Care Leave', 'Indeed Family Care Leave'),
        ('Sweden', 'Indeed Family Care Leave', 'Indeed Family Care Leave'),
        ('Switzerland', 'Indeed Family Care Leave', 'Indeed Family Care Leave'),
        ('United Kingdom', 'Indeed Family Care Leave', 'Indeed Family Care Leave'),
        ('United States of America', 'Indeed Family Care Leave', 'Indeed Family Care Leave'),
        ('Australia', 'Bereavement', 'Other Paid Leave'),
        ('Australia', 'Keeping in Touch', 'Other Paid Leave'),
        ('Australia', 'Religious Floating Holiday', 'Other Paid Leave'),
        ('Australia', 'Secondary Parental', 'Other Paid Leave'),
        ('Belgium', 'Bereavement', 'Other Paid Leave'),
        ('Belgium', 'Civic Holiday', 'Other Paid Leave'),
        ('Belgium', 'Religious Floating Holiday', 'Other Paid Leave'),
        ('Belgium', 'Time in Lieu', 'Other Paid Leave'),
        ('Brazil', 'Bereavement', 'Other Paid Leave'),
        ('Canada', 'Bereavement', 'Other Paid Leave'),
        ('Canada', 'Covid Vaccine Leave', 'Other Paid Leave'),
        ('Canada', 'Religious Floating Holiday', 'Other Paid Leave'),
        ('Canada', 'Wedding or Civil Union', 'Other Paid Leave'),
        ('France', 'Additional Rest Days', 'Other Paid Leave'),
        ('France', 'Bereavement', 'Other Paid Leave'),
        ('France', 'Birth of Child', 'Other Paid Leave'),
        ('France', 'Civic Holiday', 'Other Paid Leave'),
        ('France', 'Delegation Hours', 'Other Paid Leave'),
        ('France', 'Marriage Leave', 'Other Paid Leave'),
        ('France', 'Religious Floating Holiday', 'Other Paid Leave'),
        ('France', 'Time in Lieu', 'Other Paid Leave'),
        ('Germany', 'Bereavement', 'Other Paid Leave'),
        ('Germany', 'Civic Holiday', 'Other Paid Leave'),
        ('Germany', 'Garden Leave', 'Other Paid Leave'),
        ('Germany', 'Religious Floating Holiday', 'Other Paid Leave'),
        ('Germany', 'Time in Lieu', 'Other Paid Leave'),
        ('India', 'Bereavement', 'Other Paid Leave'),
        ('India', 'Casual Leave', 'Other Paid Leave'),
        ('India', 'Religious Floating Holiday', 'Other Paid Leave'),
        ('India', 'Secondary Parental', 'Other Paid Leave'),
        ('Ireland', 'Bereavement', 'Other Paid Leave'),
        ('Ireland', 'Civic Holiday', 'Other Paid Leave'),
        ('Ireland', 'Force Majeure', 'Other Paid Leave'),
        ('Ireland', 'Jury Duty', 'Other Paid Leave'),
        ('Ireland', 'Prenatal Leave', 'Other Paid Leave'),
        ('Ireland', 'Religious Floating Holiday', 'Other Paid Leave'),
        ('Ireland', 'Time in Lieu', 'Other Paid Leave'),
        ('Italy', 'Bereavement', 'Other Paid Leave'),
        ('Italy', 'Civic Holiday', 'Other Paid Leave'),
        ('Italy', 'Paid Hourly Leave', 'Other Paid Leave'),
        ('Italy', 'Paid Leave for Disabled People and their Families', 'Other Paid Leave'),
        ('Italy', 'Religious Floating Holiday', 'Other Paid Leave'),
        ('Italy', 'Time in Lieu', 'Other Paid Leave'),
        ('Italy', 'Sick Children Leave', 'Other Paid Leave'),
        ('Italy', 'Marriage Leave', 'Other Paid Leave'),
        ('Japan', 'Condolence Leave', 'Other Paid Leave'),
        ('Japan', 'Marriage Leave', 'Other Paid Leave'),
        ('Japan', 'Other Paid', 'Other Paid Leave'),
        ('Japan', 'Religious Floating Holiday', 'Other Paid Leave'),
        ('Japan', 'Secondary Parental', 'Other Paid Leave'),
        ('Mexico', 'Religious Floating Holiday', 'Other Paid Leave'),
        ('Netherlands', 'Bereavement', 'Other Paid Leave'),
        ('Netherlands', 'Carers Leave', 'Other Paid Leave'),
        ('Netherlands', 'Civic Holiday', 'Other Paid Leave'),
        ('Netherlands', 'Religious Floating Holiday', 'Other Paid Leave'),
        ('Netherlands', 'Time in Lieu', 'Other Paid Leave'),
        ('Singapore', 'Bereavement', 'Other Paid Leave'),
        ('Singapore', 'Childcare', 'Other Paid Leave'),
        ('Singapore', 'Primary Caregiver', 'Other Paid Leave'),
        ('Singapore', 'Religious Floating Holiday', 'Other Paid Leave'),
        ('Singapore', 'Secondary Parental', 'Other Paid Leave'),
        ('Spain', 'Civic Holiday', 'Other Paid Leave'),
        ('Spain', 'Compassionate Leave', 'Other Paid Leave'),
        ('Spain', 'Marriage Leave', 'Other Paid Leave'),
        ('Spain', 'Moving Homes', 'Other Paid Leave'),
        ('Spain', 'Time in Lieu', 'Other Paid Leave'),
        ('Spain', 'Bereavement', 'Other Paid Leave'),
        ('Sweden', 'Bereavement', 'Other Paid Leave'),
        ('Switzerland', 'Bereavement', 'Other Paid Leave'),
        ('Switzerland', 'Civic Holiday', 'Other Paid Leave'),
        ('Switzerland', 'Religious Floating Holiday', 'Other Paid Leave'),
        ('Switzerland', 'Time in Lieu', 'Other Paid Leave'),
        ('United Kingdom', 'Bereavement', 'Other Paid Leave'),
        ('United Kingdom', 'Civic Holiday', 'Other Paid Leave'),
        ('United Kingdom', 'Jury Duty', 'Other Paid Leave'),
        ('United Kingdom', 'Keeping in Touch', 'Other Paid Leave'),
        ('United Kingdom', 'Religious Floating Holiday', 'Other Paid Leave'),
        ('United Kingdom', 'Time Off for Dependants', 'Other Paid Leave'),
        ('United States of America', 'Bereavement', 'Other Paid Leave'),
        ('United States of America', 'Continuous Caregiver Transition Period', 'Other Paid Leave'),
        ('United States of America', 'Covid Vaccine Leave', 'Other Paid Leave'),
        ('United States of America', 'Elimination Period', 'Other Paid Leave'),
        ('United States of America', 'Jury Duty', 'Other Paid Leave'),
        ('United States of America', 'Military Leave', 'Other Paid Leave'),
        ('United States of America', 'Non-Continuous Caregiver  Time Off', 'Other Paid Leave'),
        ('United States of America', 'Religious Floating Holiday', 'Other Paid Leave'),
        ('Australia', 'Unpaid', 'Other Un-Paid Leave'),
        ('Belgium', 'Unpaid Parental Leave', 'Other Un-Paid Leave'),
        ('Canada', 'Unpaid', 'Other Un-Paid Leave'),
        ('France', 'Unpaid', 'Other Un-Paid Leave'),
        ('India', 'Unpaid', 'Other Un-Paid Leave'),
        ('Ireland', 'Unpaid', 'Other Un-Paid Leave'),
        ('Ireland', 'Unpaid Parental Leave', 'Other Un-Paid Leave'),
        ('Japan', 'Childbirth Leave', 'Other Un-Paid Leave'),
        ('Japan', 'Unpaid', 'Other Un-Paid Leave'),
        ('Netherlands', 'Unpaid Parental Leave', 'Other Un-Paid Leave'),
        ('Singapore', 'Unpaid', 'Other Un-Paid Leave'),
        ('Spain', 'Unpaid', 'Other Un-Paid Leave'),
        ('United States of America', 'Crime Victims/Witness Leave', 'Other Un-Paid Leave'),
        ('United States of America', 'FMLA', 'Other Un-Paid Leave'),
        ('United States of America', 'Reduced Schedule', 'Other Un-Paid Leave'),
        ('United States of America', 'Unpaid', 'Other Un-Paid Leave'),
        ('Australia', 'Sick Leave', 'Paid Sick Leave'),
        ('Belgium', 'Sick Leave', 'Paid Sick Leave'),
        ('Brazil', 'Sick Leave', 'Paid Sick Leave'),
        ('France', 'Sick Leave', 'Paid Sick Leave'),
        ('Germany', 'Sick Leave', 'Paid Sick Leave'),
        ('India', 'Sick Leave', 'Paid Sick Leave'),
        ('Ireland', 'Enhanced Sick Leave', 'Paid Sick Leave'),
        ('Ireland', 'Sick Leave', 'Paid Sick Leave'),
        ('Italy', 'Sick Leave', 'Paid Sick Leave'),
        ('Netherlands', 'Pregnancy Sick Leave', 'Paid Sick Leave'),
        ('Netherlands', 'Reduced Pay Sick Leave', 'Paid Sick Leave'),
        ('Netherlands', 'Sick Leave', 'Paid Sick Leave'),
        ('Singapore', 'Sick Leave - Hospitalization', 'Paid Sick Leave'),
        ('Singapore', 'Sick Leave - Outpatient', 'Paid Sick Leave'),
        ('Spain', 'Enhanced Sick Leave', 'Paid Sick Leave'),
        ('Spain', 'Sick Leave', 'Paid Sick Leave'),
        ('Sweden', 'Sick Leave', 'Paid Sick Leave'),
        ('Switzerland', 'Sick Leave', 'Paid Sick Leave'),
        ('United Kingdom', 'Enhanced Sick Leave', 'Paid Sick Leave'),
        ('United Kingdom', 'Sick Leave', 'Paid Sick Leave'),
        ('United States of America', 'Emergency Sick Leave', 'Paid Sick Leave'),
        ('United States of America', 'Sick Leave', 'Paid Sick Leave'),
        ('Australia', 'Annual Leave', 'PTO'),
        ('Australia', 'Encashment', 'PTO'),
        ('Australia', 'Open PTO', 'PTO'),
        ('Australia', 'PTO/Vacation', 'PTO'),
        ('Australia', 'Statutory PTO', 'PTO'),
        ('Belgium', 'Open PTO', 'PTO'),
        ('Belgium', 'PTO/Vacation', 'PTO'),
        ('Belgium', 'Statutory PTO', 'PTO'),
        ('Belgium', 'Statutory PTO Advance', 'PTO'),
        ('Brazil', 'Open PTO', 'PTO'),
        ('Brazil', 'Vacation', 'PTO'),
        ('Brazil', 'Vacation - Cash Out', 'PTO'),
        ('Brazil', 'Vacation - Long Request', 'PTO'),
        ('Brazil', 'Vacation - Short Request', 'PTO'),
        ('Canada', 'Annual Leave', 'PTO'),
        ('Canada', 'Open PTO', 'PTO'),
        ('Canada', 'Personal Leave', 'PTO'),
        ('Canada', 'PTO/Vacation', 'PTO'),
        ('Canada', 'Vacation', 'PTO'),
        ('Canada', 'PTO/Vacation Payout', 'PTO'),
        ('France', 'Open PTO', 'PTO'),
        ('France', 'PTO/Congés Conventionnels Auto', 'PTO'),
        ('France', 'Statutory PTO', 'PTO'),
        ('France', 'Statutory PTO Advance', 'PTO'),
        ('France', 'Tenure PTO', 'PTO'),
        ('Germany', 'Non-Statutory PTO', 'PTO'),
        ('Germany', 'Open PTO', 'PTO'),
        ('Germany', 'Statutory PTO', 'PTO'),
        ('Germany', 'Vacation', 'PTO'),
        ('India', 'Earned Leave', 'PTO'),
        ('India', 'Encashment', 'PTO'),
        ('India', 'Open PTO', 'PTO'),
        ('India', 'Annual Leave', 'PTO'),
        ('Ireland', 'Non-Statutory PTO', 'PTO'),
        ('Ireland', 'Open PTO', 'PTO'),
        ('Ireland', 'PTO/Vacation', 'PTO'),
        ('Ireland', 'Statutory PTO', 'PTO'),
        ('Ireland', 'Personal Leave', 'PTO'),
        ('Ireland', 'PTO/Annual Leave', 'PTO'),
        ('Italy', 'Open PTO', 'PTO'),
        ('Italy', 'Statutory PTO', 'PTO'),
        ('Italy', 'Vacation', 'PTO'),
        ('Japan', 'Annual Leave', 'PTO'),
        ('Japan', 'Open PTO', 'PTO'),
        ('Japan', 'PTO/Vacation', 'PTO'),
        ('Japan', 'Statutory PTO', 'PTO'),
        ('Japan', 'Vacation', 'PTO'),
        ('Mexico', 'Statutory PTO', 'PTO'),
        ('Netherlands', 'Non-Statutory PTO', 'PTO'),
        ('Netherlands', 'Statutory PTO', 'PTO'),
        ('Singapore', 'Annual Leave', 'PTO'),
        ('Singapore', 'PTO/Annual Leave', 'PTO'),
        ('Singapore', 'Vacation', 'PTO'),
        ('Singapore', 'Open PTO', 'PTO'),
        ('Spain', 'Statutory PTO', 'PTO'),
        ('Sweden', 'Annual Leave', 'PTO'),
        ('Sweden', 'Open PTO', 'PTO'),
        ('Sweden', 'Statutory PTO', 'PTO'),
        ('Switzerland', 'Statutory PTO', 'PTO'),
        ('United Kingdom', 'Annual Leave', 'PTO'),
        ('United Kingdom', 'Open PTO', 'PTO'),
        ('United Kingdom', 'PTO/Annual Leave', 'PTO'),
        ('United Kingdom', 'PTO/Vacation', 'PTO'),
        ('United Kingdom', 'Statutory PTO', 'PTO'),
        ('United Kingdom', 'Time in Lieu', 'PTO'),
        ('United Kingdom', 'Vacation', 'PTO'),
        ('United States of America', 'Annual Leave', 'PTO'),
        ('United States of America', 'Open PTO', 'PTO'),
        ('United States of America', 'PTO/Vacation', 'PTO'),
        ('United States of America', 'Statutory PTO', 'PTO'),
        ('United States of America', 'Vacation', 'PTO'),
        ('United States of America', 'PTO/Annual Leave', 'PTO'),
        ('Australia', 'Time in Lieu', 'Time in Lieu'),
        ('India', 'Time in Lieu', 'Time in Lieu'),
        ('Singapore', 'Time in Lieu', 'Time in Lieu'),
        ('Australia', 'Unpaid Sick Leave', 'Un-Paid Sick Leave'),
        ('Canada', 'Covid Related Unpaid Leave', 'Un-Paid Sick Leave'),
        ('France', 'Unpaid Sick Leave', 'Un-Paid Sick Leave'),
        ('Germany', 'Unpaid Sick Leave', 'Un-Paid Sick Leave'),
        ('Ireland', 'Unpaid Sick Leave', 'Un-Paid Sick Leave'),
        ('Switzerland', 'Unpaid Sick Leave', 'Un-Paid Sick Leave'),
        ('United Kingdom', 'Unpaid Sick Leave', 'Un-Paid Sick Leave'),
        ('Belgium', 'Work from Home', 'Working from Home'),
        ('France', 'Work from Home', 'Working from Home'),
        ('Germany', 'Work from Home', 'Working from Home'),
        ('Ireland', 'Work from Home', 'Working from Home'),
        ('Italy', 'Work from Home', 'Working from Home'),
        ('Netherlands', 'Work from Home', 'Working from Home'),
        ('Switzerland', 'Work from Home', 'Working from Home'),
        ('United Kingdom', 'Work from Home', 'Working from Home'),
        ('India', 'Civic Holiday', 'Other Paid Leave'),
        ('Japan', 'Flexible', 'Time in Lieu'),
        ('Japan', 'Holiday in Lieu', 'Time in Lieu'),
        ('Japan', 'Sick Leave', 'Paid Sick Leave'),
        ('Spain', 'Inexcusable Duty Leave', 'Civic Duty')
      ) as TimeOffMapping (LOCATION_COUNTRY_NAME, TIME_OFF_TYPE, TIME_OFF_CATEGORY)
    ),
    LeaveMapping AS (
      SELECT
        * 
      FROM
        (VALUES
          ('ALL - Paid Administrative Leave', 'Other Paid Leave'),
          ('AUS - Primary Parental Leave (Inactive)', 'Other Paid Leave'),
          ('ALL - Unpaid Medical Leave', 'Un-Paid Sick Leave'),
          ('AUS - Secondary Parental Leave (Inactive)', 'Other Paid Leave'),
          ('AUS - Secondary Parental Leave (Inactive)', 'Other Paid Leave'),
          ('AUS - Primary Caregiver Leave', 'Paid Guardian Leave'),
          ('AUS - Primary Caregiver Leave (50%% Paid)', 'Paid Guardian Leave'),
          ('AUS - Workers Compensation Leave', 'Other Paid Leave'),
          ('AUS - Secondary Caregiver Leave', 'Paid Guardian Leave'),
          ('BEL - Short Term Disability Leave', 'Other Paid Leave'),
          ('BRA - Continuous Caregiver Leave', 'Paid Guardian Leave'),
          ('CAN - Non-Continuous Caregiver Leave', 'Paid Guardian Leave'),
          ('CAN - Primary Caregiver Leave', 'Paid Guardian Leave'),
          ('BEL - Continuous Caregiver Leave', 'Paid Guardian Leave'),
          ('CAN - Secondary Caregiver Leave', 'Paid Guardian Leave'),
          ('BEL - Maternity Leave', 'Paid Guardian Leave'),
          ('BEL - Paternity Leave', 'Paid Guardian Leave'),
          ('CAN - Short Term Disability Elimination Period', 'Other Paid Leave'),
          ('IND - Continuous Caregiver Leave', 'Paid Guardian Leave'),
          ('BRA - Maternity Leave', 'Un-Paid Guardian Leave'),
          ('BRA - Parental Leave', 'Un-Paid Guardian Leave'),
          ('BRA - Statutory Maternity Leave', 'Un-Paid Guardian Leave'),
          ('IND - Primary Parental Leave', 'Paid Guardian Leave'),
          ('CAN - Additional Unpaid Primary Caregiver Leave', 'Un-Paid Guardian Leave'),
          ('CAN - Continuous Caregiver Leave', 'Paid Guardian Leave'),
          ('CAN - Critical Illness Leave', 'Paid Sick leave'),
          ('CAN - Family Caregiver Leave', 'Paid Guardian Leave'),
          ('CAN - Long Term Disability Leave', 'Un-Paid Sick Leave'),
          ('IND - Secondary Parental Leave', 'Paid Guardian Leave'),
          ('IND - Special Maternity Leave', 'Paid Guardian Leave'),
          ('JPN - Continuous Caregiver Leave', 'Paid Guardian Leave'),
          ('JPN - Maternity Leave', 'Paid Guardian Leave'),
          ('CAN - Short Term Disability Leave', 'Un-Paid Sick Leave'),
          ('JPN - Primary Parental Leave', 'Paid Guardian Leave'),
          ('CHE - Continuous Caregiver Leave', 'Paid Guardian Leave'),
          ('CHE - Maternity Leave', 'Paid Guardian Leave'),
          ('CHE - Paternity Leave', 'Paid Guardian Leave'),
          ('DEU - Continuous Caregiver Leave', 'Paid Guardian Leave'),
          ('DEU - Maternity Leave', 'Paid Guardian Leave'),
          ('DEU - Parental Leave', 'Paid Guardian Leave'),
          ('DEU - Statutory Maternity Leave', 'Un-Paid Guardian Leave'),
          ('DEU - Unpaid Sick Leave', 'Un-Paid Sick Leave'),
          ('DEU - Unpaid Statutory Parental Leave', 'Un-Paid Guardian Leave'),
          ('ESP - Primary Caregiver Leave', 'Paid Guardian Leave'),
          ('ESP - Secondary Caregiver Leave', 'Paid Guardian Leave'),
          ('ESP - Statutory Maternity Leave', 'Un-Paid Guardian Leave'),
          ('FRA - Continuous Caregiver Leave', 'Paid Guardian Leave'),
          ('JPN - Secondary Parental Leave', 'Paid Guardian Leave'),
          ('FRA - Maternity Leave', 'Paid Guardian Leave'),
          ('FRA - Parental Leave', 'Paid Guardian Leave'),
          ('FRA - Paternity Leave', 'Paid Guardian Leave'),
          ('FRA - Statutory Maternity Leave', 'Un-Paid Guardian Leave'),
          ('FRA - Statutory Paternity Leave', 'Un-Paid Guardian Leave'),
          ('GBR - Continuous Caregiver Leave', 'Paid Guardian Leave'),
          ('SGP - Continuous Caregiver Leave', 'Paid Guardian Leave'),
          ('GBR - Maternity Leave', 'Paid Guardian Leave'),
          ('GBR - Paternity Leave', 'Paid Guardian Leave'),
          ('GBR - Short Term Disability Leave', 'Paid Sick leave'),
          ('GBR - Statutory Maternity Leave', 'Un-Paid Guardian Leave'),
          ('GBR - Statutory Paternity Leave', 'Un-Paid Guardian Leave'),
          ('SGP - National Service Leave', 'Other Paid Leave'),
          ('SGP - National Service Leave (Inactive)', 'Other Paid Leave'),
          ('SGP - Primary Caregiver Leave', 'Paid Guardian Leave'),
          ('SGP - Primary Parental Leave (Inactive)', 'Other Paid Leave'),
          ('SGP - Secondary Caregiver Leave', 'Paid Guardian Leave'),
          ('IRL - Additional Unpaid Statutory Maternity Leave', 'Un-Paid Guardian Leave'),
          ('SGP - Secondary Parental Leave (Inactive)', 'Other Paid Leave'),
          ('IRL - Maternity Leave', 'Paid Guardian Leave'),
          ('IRL - Parental Leave', 'Paid Guardian Leave'),
          ('IRL - Parents Benefit Leave', 'Paid Guardian Leave'),
          ('IRL - Parents Leave', 'Paid Guardian Leave'),
          ('IRL - Paternity Leave', 'Paid Guardian Leave'),
          ('IRL - Short Term Disability Leave', 'Paid Sick leave'),
          ('IRL - Statutory Paternity Leave', 'Un-Paid Guardian Leave'),
          ('USA - Continuous Caregiver Leave', 'Paid Guardian Leave'),
          ('IRL- Continuous Caregiver Leave', 'Paid Guardian Leave'),
          ('ITA - Continuous Caregiver Leave', 'Paid Guardian Leave'),
          ('ITA - Maternity Leave', 'Paid Guardian Leave'),
          ('ITA - Parental Leave', 'Paid Guardian Leave'),
          ('ITA - Paternity Leave', 'Paid Guardian Leave'),
          ('USA - Military Leave', 'Other Paid Leave'),
          ('USA - Non-Continuous Caregiver Leave', 'Paid Guardian Leave'),
          ('USA - Primary Parental Leave (Inactive)', 'Paid Guardian Leave'),
          ('JPN - Illness/Injury Leave', 'Paid Sick leave'),
          ('USA - Secondary Parental Leave (Inactive)', 'Paid Guardian Leave'),
          ('SWE- Short Term Disability Leave', 'Other Paid Leave'),
          ('ALL - Administrative Leave', 'Other Un-Paid Leave'),
          ('ALL - Unpaid Non Medical Leave', 'Other Un-Paid Leave'),
          ('ALL - Voluntary Unpaid Leave', 'Other Un-Paid Leave'),
          ('AUS - Statutory Parental Leave', 'Un-Paid Guardian Leave'),
          ('MEX - Illness Elimination Period', 'Paid Sick leave'),
          ('MEX - Illness Leave', 'Paid Sick leave'),
          ('NLD - Continuous Caregiver Leave', 'Paid Guardian Leave'),
          ('NLD - Maternity Leave', 'Paid Guardian Leave'),
          ('NLD - Parental Leave', 'Paid Guardian Leave'),
          ('NLD - Paternity Leave', 'Paid Guardian Leave'),
          ('NLD - Reduced Pay Sick Leave', 'Paid Sick leave'),
          ('BEL - Long Term Disability Leave', 'Other Un-Paid Leave'),
          ('BRA - Statutory Paternity Leave', 'Un-Paid Guardian Leave'),
          ('CAN - Unpaid Statutory Parental Leave', 'Paid Guardian Leave'),
          ('FRA - Long Term Sickness Leave', 'Other Un-Paid Leave'),
          ('GBR - Long Term Disability Leave', 'Other Un-Paid Leave'),
          ('GBR - Unpaid Additional Statutory Leave', 'Other Un-Paid Leave'),
          ('IRL - Long Term Disability Leave', 'Other Un-Paid Leave'),
          ('IRL - Unpaid Additional Statutory Leave', 'Other Un-Paid Leave'),
          ('JPN - Child Care Leave', 'Un-Paid Guardian Leave'),
          ('JPN - Family Care Leave', 'Un-Paid Guardian Leave'),
          ('USA - Long Term Disability Leave', 'Un-Paid Sick Leave'),
          ('JPN - Statutory Child Care Leave', 'Un-Paid Guardian Leave'),
          ('JPN - Statutory Family Care Leave', 'Un-Paid Guardian Leave'),
          ('JPN - Statutory Maternity Leave', 'Un-Paid Guardian Leave'),
          ('USA - FMLA Leave', 'Other Un-Paid Leave'),
          ('USA - Involuntary Military Leave (Inactive)', 'Other Un-Paid Leave'),
          ('USA - Military Leave (Unpaid)', 'Other Un-Paid Leave'),
          ('USA - Short Term Disability Elimination Period', 'Paid Sick leave'),
          ('USA - Short Term Disability Leave', 'Un-Paid Sick Leave'),
          ('USA - Short Term Disability Leave (Inactive)', 'Un-Paid Sick Leave'),
          ('USA - STD Elimination Period (Inactive)', 'Paid Sick leave'),
          ('USA - New York Paid Family Leave', 'Paid Guardian Leave'),
          ('USA - Unpaid Parental Leave', 'Un-Paid Guardian Leave'),
          ('SWE - Continuous Caregiver Leave', 'Paid Guardian Leave'),
          ('USA - Unpaid Statutory Parental Leave', 'Un-Paid Guardian Leave'),
          ('SWE - Maternity Leave', 'Paid Guardian Leave'),
          ('SWE - Paternity Leave', 'Paid Guardian Leave'),
          ('SWE - Long Term Disability Leave', 'Other Un-Paid Leave')
        ) as LeaveMapping (LEAVE_TYPE, LEAVE_CATEGORY)),"""
@st.cache_data(show_spinner=False, ttl=30 * 60)
@handle_errors
def pto_query(s, e, _conn):

    pto_query = f"""
        {pto_grouping_str}
         time_cte as (
        SELECT 
            dm.worker_id as eeid,
            CALENDAR_YEAR_MONTH as cal_month,
            time_off_category as time_off_cat,
            sum(time_off_hours)/8 as sum_time_off, 
        FROM hr.hrdm.fact_worker_by_date fct
            LEFT JOIN  hr.hrdm.dim_worker dm
                ON dm.dim_worker_key = fct.dim_worker_key
            LEFT JOIN hr.hrdm.dim_hr_location loc
                ON fct.dim_hr_location_key = loc.dim_hr_location_key
            LEFT JOIN hr.hrdm.idw_dim_date date
                ON fct.record_effective_date_key = date.dim_date_key
            left join TimeOffMapping tom on tom.TIME_OFF_TYPE = fct.TIME_OFF_TYPE AND tom.LOCATION_COUNTRY_NAME = loc.LOCATION_COUNTRY_NAME
            left join LeaveMapping lm on dm.LEAVE_TYPE = lm.LEAVE_TYPE
        WHERE 
            worker_type_name IN ('Regular','Expatriate (Fixed Term)','Recruit Employee (inactive)','Seconded','Fixed Term (Fixed Term)')
            AND fct.record_effective_date BETWEEN '{s}' AND '{e}'
            and time_off_category is not null
            and day_of_week not in ('Saturday', 'Sunday')
        group by dm.worker_id, CALENDAR_YEAR_MONTH , time_off_category
        order by dm.worker_id
        ),

        leave_cte as (
        SELECT 
            dm.worker_id as eeid,
            CALENDAR_YEAR_MONTH as cal_month,
            lm.leave_category as leave_cat,
            sum(on_leave_count) as sum_leave, 
        FROM hr.hrdm.fact_worker_by_date fct
            LEFT JOIN  hr.hrdm.dim_worker dm
                ON dm.dim_worker_key = fct.dim_worker_key
            LEFT JOIN hr.hrdm.dim_hr_location loc
                ON fct.dim_hr_location_key = loc.dim_hr_location_key
            LEFT JOIN hr.hrdm.idw_dim_date date
                ON fct.record_effective_date_key = date.dim_date_key
            left join TimeOffMapping tom on tom.TIME_OFF_TYPE = fct.TIME_OFF_TYPE AND tom.LOCATION_COUNTRY_NAME = loc.LOCATION_COUNTRY_NAME
            left join LeaveMapping lm on dm.LEAVE_TYPE = lm.LEAVE_TYPE
        WHERE 
            worker_type_name IN ('Regular','Expatriate (Fixed Term)','Recruit Employee (inactive)','Seconded','Fixed Term (Fixed Term)')
            AND fct.record_effective_date BETWEEN '{s}' AND '{e}'
            and lm.leave_category is not null
            and day_of_week not in ('Saturday', 'Sunday')
        group by dm.worker_id, CALENDAR_YEAR_MONTH , lm.leave_category
        order by dm.worker_id
        ), 

        business_days_cte as (
        SELECT 
            dm.worker_id as eeid,
            CALENDAR_YEAR_MONTH as cal_month,
            count(fact_worker_by_date_key) as business_days_sum 
        FROM hr.hrdm.fact_worker_by_date fct
            LEFT JOIN  hr.hrdm.dim_worker dm
                ON dm.dim_worker_key = fct.dim_worker_key
            LEFT JOIN hr.hrdm.dim_hr_location loc
                ON fct.dim_hr_location_key = loc.dim_hr_location_key
            LEFT JOIN hr.hrdm.idw_dim_date date
                ON fct.record_effective_date_key = date.dim_date_key
        WHERE 
            worker_type_name IN ('Regular','Expatriate (Fixed Term)','Recruit Employee (inactive)','Seconded','Fixed Term (Fixed Term)')
            AND fct.record_effective_date BETWEEN '{s}' AND '{e}'
            and day_of_week not in ('Saturday', 'Sunday')
        group by dm.worker_id, cal_month 
        order by dm.worker_id
        )

        



        SELECT 
            dm.worker_id AS "Employee ID",
            date.calendar_year_month,
            tct.sum_time_off,
            tct.time_off_cat,
            lct.sum_leave,
            lct.leave_cat,
            bct.business_days_sum,
            fct.record_effective_date AS record_effective_date,
            dm.hire_date AS hire_date,
            (record_effective_date - dm.hire_date)/365::numeric AS tenure,
            CASE 
              WHEN tenure <= 0.25 THEN 'Less Than 3 Months'
              WHEN tenure > 0.25 AND tenure <= 1 THEN '3 Months - 1 Year'
              WHEN tenure > 1 AND tenure  <=3 THEN '1 - 3 Years' 
              WHEN tenure >3 AND tenure <= 5 THEN '3 - 5 Years'
              ELSE 'Greater Than 5 Years'
            END AS tenure_cat,
            fct.active_count AS active_count,
            fct.hire_count AS hire_count,
            fct.manager_count AS manager_count,
            fct.terminated_count AS term_count,
            dm.is_termination_voluntary AS term_vol,
            fct.individual_contributor_count AS ic_count,
            dm.is_on_leave AS on_leave,
            dm.is_manager AS "Is Manager", 
            mh.manager_name AS "Manager Name", 
            mh.slt_worker_name AS "SLT",
            mh.slt_plus_one_worker_name AS "SLT +1",
            mh.ldap_hierarchy AS "ldap_hier",
            jp.internal_job_profile_name AS job_profile, 
            jp.internal_job_profile_id AS "Job Profile ID",
            jp.radford_job_level_code AS "Job Level",
            cc.cost_center_level_2_name AS "Cost Center Hierarchy 2",
            cc.cost_center_level_3_name AS "Cost Center Hierarchy 3",
            cc.cost_center_level_4_name AS "Cost Center Hierarchy 4",
            cc.cost_center_level_5_name AS "Cost Center Hierarchy 5", 
            loc.location_type AS "Location Type", 
            loc.location_country_name AS "Country", 
            loc.location_region AS "Region",
            calendar_month_name,
            calendar_year::STRING AS calender_year,
            calendar_year_quarter AS calender_year_q,
            fiscal_year::STRING AS fiscal_year,
            fiscal_year_quarter AS fiscal_year_q,
            day_number_in_calendar_quarter AS day_in_cq,
            day_number_in_calendar_year AS day_in_cy,
            is_last_day_of_calendar_quarter AS last_day_in_cq,
            is_last_day_of_calendar_year AS last_day_in_cy,
            is_last_day_of_calendar_month AS last_day_in_cm,
            day_number_in_fiscal_quarter AS day_in_fq,
            day_number_in_fiscal_year AS day_in_fy,
            is_last_day_of_fiscal_quarter AS last_day_in_fq,
            is_last_day_of_fiscal_year AS last_day_in_fy,
            CASE
              WHEN record_effective_date < '2023-01-01' THEN CAST(calender_year_q AS STRING)
              WHEN record_effective_date > '2023-03-31' THEN CAST(fiscal_year_q AS STRING)
              ELSE '2023-Q0'
            END AS year_q_marker,
            CASE
              WHEN record_effective_date < '2023-04-01' THEN last_day_in_cq
              ELSE last_day_in_fq
            END AS last_day_marker_q
        FROM hr.hrdm.fact_worker_by_date fct
            LEFT JOIN  hr.hrdm.dim_worker dm
                ON dm.dim_worker_key = fct.dim_worker_key
            LEFT JOIN hr.hrdm.dim_hr_location loc
                ON fct.dim_hr_location_key = loc.dim_hr_location_key
            LEFT join hr.hrdm.dim_cost_center cc
                ON fct.dim_cost_center_key = cc.dim_cost_center_key
            LEFT JOIN hr.hrdm.dim_manager_hierarchy mh
                ON mh.dim_manager_hierarchy_key = fct.dim_manager_hierarchy_key
            LEFT JOIN hr.hrdm.dim_job_profile jp
                ON jp.dim_job_profile_key = fct.dim_job_profile_key
            LEFT JOIN hr.hrdm.idw_dim_date date
                ON fct.record_effective_date_key = date.dim_date_key
            left join time_cte tct
            on tct.eeid = "Employee ID"
            and tct.cal_month = date.calendar_year_month
            left join leave_cte lct
            on lct.eeid = "Employee ID"
            and lct.cal_month = date.calendar_year_month
            left join business_days_cte bct
            on bct.eeid = "Employee ID"
            and bct.cal_month = date.calendar_year_month
        WHERE 
            worker_type_name IN ('Regular','Expatriate (Fixed Term)','Recruit Employee (inactive)','Seconded','Fixed Term (Fixed Term)')
            AND fct.record_effective_date BETWEEN '{s}' AND '{e}'
            AND dm.hire_date != dm.termination_date
            and (is_last_day_of_calendar_month='True' or fct.record_effective_date = '{e}')
            """
    df = pl.read_database(query=pto_query, connection=_conn)
    return df


@handle_errors
def pto_query_daily(s, e, _conn, where_inject, time_off_where_inject):
    pto_query_daily = f"""
        {pto_grouping_str}
        
        ee_info AS
        (SELECT 
            dm.worker_id AS "Employee ID",
            fct.time_off_type,
            fct.time_off_hours,
            tom.time_off_category as time_off_cat,
            fct.record_effective_date AS record_effective_date,
            dm.is_manager AS "Is Manager", 
            mh.slt_worker_name AS "SLT",
            mh.slt_plus_one_worker_name AS "SLT +1",
            mh.ldap_hierarchy AS "ldap_hier",
            jp.radford_job_level_code AS "Job Level",
            cc.cost_center_level_2_name AS "Cost Center Hierarchy 2",
            cc.cost_center_level_3_name AS "Cost Center Hierarchy 3",
            cc.cost_center_level_4_name AS "Cost Center Hierarchy 4",
            cc.cost_center_level_5_name AS "Cost Center Hierarchy 5", 
            loc.location_type AS "Location Type", 
            loc.location_country_name AS "Country", 
            loc.location_region AS "Region",
            date.day_of_week AS dow,
        FROM hr.hrdm.fact_worker_by_date fct
            LEFT JOIN  hr.hrdm.dim_worker dm
                ON dm.dim_worker_key = fct.dim_worker_key
            LEFT JOIN hr.hrdm.dim_hr_location loc
                ON fct.dim_hr_location_key = loc.dim_hr_location_key
            LEFT join hr.hrdm.dim_cost_center cc
                ON fct.dim_cost_center_key = cc.dim_cost_center_key
            LEFT JOIN hr.hrdm.dim_manager_hierarchy mh
                ON mh.dim_manager_hierarchy_key = fct.dim_manager_hierarchy_key
            LEFT JOIN hr.hrdm.dim_job_profile jp
                ON jp.dim_job_profile_key = fct.dim_job_profile_key
            LEFT JOIN hr.hrdm.idw_dim_date date
                ON fct.record_effective_date_key = date.dim_date_key
            left join TimeOffMapping tom on tom.TIME_OFF_TYPE = fct.TIME_OFF_TYPE AND tom.LOCATION_COUNTRY_NAME = loc.LOCATION_COUNTRY_NAME
        WHERE 
            worker_type_name IN ('Regular','Expatriate (Fixed Term)','Recruit Employee (inactive)','Seconded','Fixed Term (Fixed Term)')
            AND fct.record_effective_date BETWEEN '{s}' AND '{e}'
            AND dm.hire_date != dm.termination_date
            and day_of_week not in ('Saturday', 'Sunday'))

            SELECT
            dow,
            COUNT("Employee ID") AS ee_count,
            SUM(CASE 
            WHEN (1 = 1 
            {time_off_where_inject}) 
            THEN time_off_hours/8 END) AS time_off_days
            FROM
            ee_info
            where 1 = 1
            {where_inject}
            group by dow
            """
    df = pl.read_database(query=pto_query_daily, connection=_conn)
    df = df.with_columns((pl.col("TIME_OFF_DAYS")/pl.col("EE_COUNT")).alias("time_off_rate_per_day"))
    data_days = {"DOW": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
                 "day_number": [1,2,3,4,5]}
    df_days = pl.DataFrame(data_days)
    df = df.join(df_days, on=["DOW"], how="left")
    df = df.sort("day_number")

    return df


@handle_errors
def performance_query(round_names, round_name_mappings, _conn):
    print(round_names)
    pe_query = f"""
        WITH perf_review_cte AS (
        SELECT
            reviewee_id,
            round_name,
            MAX(CASE 
            WHEN (feedback_type_name = 'Quarterly Review' 
            AND (current_metric_name = 'Overall' OR current_metric_name = 'Overall Rating')) 
            THEN recorded_value END) AS "Manager Overall",
            MAX(CASE 
            WHEN (feedback_type_name = 'Quarterly Review' 
            AND (current_metric_name = 'What' OR current_metric_name ='''What'' Rating'))
            THEN recorded_value END) AS "Manager What",
            MAX(CASE 
            WHEN (feedback_type_name = 'Quarterly Review' 
            AND (current_metric_name = 'How' OR current_metric_name ='''How'' Rating')) 
            THEN recorded_value END) AS "Manager How",
            MAX(CASE 
            WHEN (feedback_type_name = 'Self Evaluation' 
            AND (current_metric_name = 'Overall' OR current_metric_name = 'Overall Rating'))  
            THEN recorded_value END) AS "Self Eval Overall",
            MAX(CASE 
            WHEN (feedback_type_name = 'Self Evaluation' 
            AND (current_metric_name = 'What' OR current_metric_name ='''What'' Rating')) 
            THEN recorded_value END) AS "Self Eval What",
            MAX(CASE 
            WHEN (feedback_type_name = 'Self Evaluation' 
            AND (current_metric_name = 'How' OR current_metric_name ='''How'' Rating')) 
            THEN recorded_value END) AS "Self Eval How",
        FROM hr.hrdm.dim_reviewee AS reviewee
            LEFT JOIN hr.hrdm.fact_performance_metric AS fct
                ON reviewee.dim_reviewee_key = fct.dim_reviewee_key
            LEFT JOIN hr.hrdm.dim_performance_metric AS dpm
                ON dpm.dim_performance_metric_key = fct.dim_performance_metric_key
            LEFT JOIN hr.hrdm.dim_performance_round AS dpr
                ON dpr.dim_performance_round_key = fct.dim_performance_round_key
            LEFT JOIN hr.hrdm.dim_performance_form AS dpf
                ON dpf.dim_performance_form_key = fct.dim_performance_form_key
        WHERE 
            round_name in ({round_names})
            AND feedback_type_name IN ('Quarterly Review','Self Evaluation')
        GROUP BY reviewee_id, round_name
        order by round_name
        ), 
        
        employee_data AS (
        SELECT 
            dm.worker_id AS "Employee ID",
            dm.hire_date AS hire_date,
            dm.workspace_type,
            fct.git_commit_previous_13_week_sum as git_commit_count,
            fct.promotion_count AS promo_count,
            fct.record_effective_date AS record_effective_date,
            (record_effective_date - dm.hire_date)/365::numeric AS tenure,
            CASE 
              WHEN tenure <= 0.25 THEN 'Less Than 3 Months'
              WHEN tenure > 0.25 AND tenure <= 1 THEN '3 Months - 1 Year'
              WHEN tenure > 1 AND tenure  <=3 THEN '1 - 3 Years' 
              WHEN tenure >3 AND tenure <= 5 THEN '3 - 5 Years'
              ELSE 'Greater Than 5 Years'
            END AS tenure_cat,
            dm.is_on_leave AS on_leave,
            dm.is_manager AS "Is Manager",  
            mh.manager_name AS "Manager Name", 
            mh.slt_worker_name AS "SLT",
            mh.slt_plus_one_worker_name AS "SLT +1",
            mh.ldap_hierarchy AS "ldap_hier",
            jp.internal_job_profile_name AS job_profile, 
            jp.internal_job_profile_id AS "Job Profile ID",
            jp.radford_job_level_code AS "Job Level",
            jp.internal_job_profile_family_group AS "Job Profile Group",
            cc.cost_center_level_2_name AS "Cost Center Hierarchy 2",
            cc.cost_center_level_3_name AS "Cost Center Hierarchy 3",
            cc.cost_center_level_4_name AS "Cost Center Hierarchy 4",
            cc.cost_center_level_5_name AS "Cost Center Hierarchy 5", 
            loc.location_type AS "Location Type", 
            loc.location_country_name AS "Country", 
            loc.location_region AS "Region",
            CASE 
              WHEN record_effective_date = '2024-09-30' THEN 'Workday-2024-Q2-FY'
              WHEN record_effective_date = '2025-03-23' THEN 'Workday-2024-Q4-FY'
              ELSE 'Other Round'
            END as round_name_ee
        FROM hr.hrdm.fact_worker_by_date fct
            LEFT JOIN hr.hrdm.dim_worker dm
                ON dm.dim_worker_key = fct.dim_worker_key
            LEFT JOIN hr.hrdm.dim_hr_location loc
                ON fct.dim_hr_location_key = loc.dim_hr_location_key
            LEFT JOIN hr.hrdm.dim_cost_center cc
                ON fct.dim_cost_center_key = cc.dim_cost_center_key
            LEFT JOIN hr.hrdm.dim_manager_hierarchy mh
                ON mh.dim_manager_hierarchy_key = fct.dim_manager_hierarchy_key
            LEFT JOIN hr.hrdm.dim_job_profile jp
                ON jp.dim_job_profile_key = fct.dim_job_profile_key
        WHERE 
            worker_type_name IN ('Regular','Expatriate (Fixed Term)','Recruit Employee (inactive)','Seconded','Fixed Term (Fixed Term)')
            AND (fct.record_effective_date in ('2024-09-30') OR
            fct.record_effective_date in ('2025-03-23'))
        
            )


        SELECT *
        FROM employee_data ed
            LEFT JOIN perf_review_cte pf
            ON ed."Employee ID" = pf.reviewee_id
            AND ed.round_name_ee = pf.round_name
            """

    df = pl.read_database(query=pe_query, connection=_conn)

    round_name_mappings = {v: k for k, v in round_name_mappings.items()}

    df = df.with_columns(
        pl.col("ROUND_NAME").map_dict(round_name_mappings).alias("ROUND_NAME")
    )

    return df

