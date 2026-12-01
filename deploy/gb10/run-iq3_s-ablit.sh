#!/bin/sh
cd "/home/carterchan/working/Strata-DGX-Spark"
exec "/home/carterchan/working/Strata-DGX-Spark/.venv/bin/python" "/home/carterchan/working/Strata-DGX-Spark/serve/server.py" "--engine" "strata" "--config" "/home/carterchan/working/Strata-DGX-Spark/strata-iq3_s-ablit.json" "--port" "8081"
