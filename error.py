import streamlit as st
import logging
from functools import wraps
import traceback


def handle_errors(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            # Extract the traceback object
            tb_object = e.__traceback__
            while tb_object.tb_next:
                tb_object = tb_object.tb_next
            file_name = tb_object.tb_frame.f_code.co_filename
            line_number = tb_object.tb_lineno

            logging.error(
                f"An unexpected error occurred in {func.__name__} (File: {file_name}, Line: {line_number}) with arguments {args} and {kwargs}: {e}",
                exc_info=True,
            )
            st.error(f"An error occurred. Could you reload and try again?")
            return None

    return wrapper
