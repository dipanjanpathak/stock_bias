# config.py


"""
==========================================================
CONFIGURATION FILE
==========================================================

All project settings should be controlled from here.

Never hardcode values in other files.

==========================================================
"""

from pathlib import Path
from dotenv import load_dotenv
import os

# -------------------------------------------------------
# Load .env
# -------------------------------------------------------

load_dotenv()

# -------------------------------------------------------
# API
# -------------------------------------------------------

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# GPT model
LLM_MODEL = "gpt-5.5"

# -------------------------------------------------------
# SYMBOL
# -------------------------------------------------------

SYMBOL = "XAUTUSDT"

# Delta Exchange Interval
BASE_TIMEFRAME = "3m"

# -------------------------------------------------------
# Date Range
# -------------------------------------------------------

START_DATE = "2026-01-01"
END_DATE = "2026-07-31"

TIMEZONE = "Asia/Kolkata"

# -------------------------------------------------------
# Risk Management
# -------------------------------------------------------

RISK_REWARD = 5.0

ENTRY_FIB = 0.618

STOPLOSS_FIB = 0.786

ENTRY_BUFFER = 0.20

SL_BUFFER = 0.20

ALLOW_MULTIPLE_TRADES = False

# -------------------------------------------------------
# Bias Update
# -------------------------------------------------------

BIAS_UPDATE_TIMEFRAME = "4H"

# -------------------------------------------------------
# LLM
# -------------------------------------------------------

LLM_TEMPERATURE = 0.0

MAX_TOKENS = 2000

TOP_P = 1

# -------------------------------------------------------
# Swing Detection
# -------------------------------------------------------

SWING_LOOKBACK = 120

# -------------------------------------------------------
# Folder Structure
# -------------------------------------------------------

ROOT_DIR = Path(__file__).parent

DATA_DIR = ROOT_DIR / "data"

TRADE_DIR = ROOT_DIR / "trades"

PROMPT_DIR = ROOT_DIR / "prompts"

LOG_DIR = ROOT_DIR / "logs"

CACHE_DIR = ROOT_DIR / "cache"

# Create folders automatically

for folder in [
    DATA_DIR,
    TRADE_DIR,
    PROMPT_DIR,
    LOG_DIR,
    CACHE_DIR,
]:
    folder.mkdir(exist_ok=True)

# -------------------------------------------------------
# CSV Files
# -------------------------------------------------------

HISTORICAL_DATA_FILE = DATA_DIR / "xautusdt_3m.csv"

BIAS_FILE = DATA_DIR / "bias.csv"

TRADE_FILE = TRADE_DIR / "trades.csv"

# -------------------------------------------------------
# Prompt Files
# -------------------------------------------------------

BIAS_PROMPT = PROMPT_DIR / "bias_prompt.txt"

ENTRY_PROMPT = PROMPT_DIR / "entry_prompt.txt"

# -------------------------------------------------------
# Logging
# -------------------------------------------------------

LOG_LEVEL = "INFO"

LOG_FILE = LOG_DIR / "backtest.log"

# -------------------------------------------------------
# Trade Rules
# -------------------------------------------------------

STRICT_RR = True

EXIT_ON_BIAS_CHANGE = False

ALLOW_TRAILING_STOP = False

ALLOW_PARTIAL_BOOKING = False

ALLOW_BREAK_EVEN = False

# -------------------------------------------------------
# Data Rules
# -------------------------------------------------------

REMOVE_DUPLICATE = True

SORT_BY_TIME = True

AUTO_UPDATE_DATA = True

# -------------------------------------------------------
# Cache
# -------------------------------------------------------

CACHE_LLM_RESPONSE = True

# -------------------------------------------------------
# Progress
# -------------------------------------------------------

SHOW_PROGRESS_BAR = True

PRINT_LLM_RESPONSE = True

PRINT_TRADE = True

PRINT_BIAS = True


# ---------------------------------------------
# Backtest Intrabar Rule
# ---------------------------------------------

# Conservative = SL first
# Aggressive = TP first

INTRABAR_PRIORITY = "SL"