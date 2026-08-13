rsconnect deploy streamlit -n rstudio-connect \
    -e main.py \
    -x .DS_Store \
    -x .idea/ \
    -x .gitignore \
    -x rsc_deploy.sh \
    . \
    --exclude "./venv/" \
    --app-id "ed962a71-5023-4d1e-9dc1-6f7769025fdd"