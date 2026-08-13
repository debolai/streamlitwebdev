from pages import Trend_View, Summary_View, Comparison_View
import logging
from utils.sql import *
from error import handle_errors

logging.basicConfig(level=logging.INFO)

default = ""
ldap = get_ldap()

access_dict = get_access_data(ldap)

if access_dict is None:
    st.warning(
        "You do not have access to this product, please contact HRA to discuss further"
    )
    st.stop()

logging.info("USER: " + ldap + " has access to" + str(access_dict))
print("USER: " + ldap + " has access to" + str(access_dict))


@handle_errors
def main(ldap, access_dict):

    if default == "trend":
        # Run the main function from Trend_View
        Trend_View.main(ldap, access_dict)

    elif default == "summary":
        # Run the main function from Trend_View
        Summary_View.main(ldap, access_dict)

    else:
        Comparison_View.main(ldap, access_dict)


if __name__ == "__main__":
    main(ldap, access_dict)
