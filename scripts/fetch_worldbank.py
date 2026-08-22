import csv
import datetime as dt
import json
import sys
import time
from pathlib import Path
 
import requests

WB_API = "https://api.worldbank.org/v2"

INDICATPRS_WB: dict[str: str] = {
    'violence_edp': '/country/all/indicator/VC.IHR.PSRC.P5',
    'women_wf_edp': '/country/all/indicator/SL.TLF.CACT.FE.NE.ZS',
    'gini_edp': '/country/all/indicator/SI.POV.GINI',
    'gdp_edp': '/country/all/indicator/NY.GDP.MKTP.CD',
    'fertility_edp': 'SP.DYN.TFRT.IN',
}
