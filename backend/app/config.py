import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://csueb_dev:dev_password_change_me@localhost:5432/csueb_advisor")
DEBUG = os.getenv("DEBUG", "True") == "True"
GUROBI_TIMEOUT = int(os.getenv("GUROBI_TIMEOUT", 30))
GUROBI_MIP_GAP = float(os.getenv("GUROBI_MIP_GAP", 0.05))
