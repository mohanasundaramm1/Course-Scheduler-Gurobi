# Hardcoded Academic Knowledge Base
# "The Method to the Madness"

# Course Dependencies: Course -> [List of Prequisites]
# Students must have COMPLETED all courses in the list before taking the key course.
PREREQUISITES = {
    # MSBA Prerequisites
    "BAN602": ["BAN601"],
    "BAN610": ["BAN601"],
    "BAN612": ["BAN602"], # Data Analytics needs Quant
    "BAN620": ["BAN610"], # Data Mining needs Database
    "BAN630": ["BAN602"], # Optimization needs Quant
    "BAN676": ["BAN620"], # Deep Learning needs Data Mining
    
    # BSBA Prerequisites (Common patterns)
    "ACCT215": ["ACCT210"], # Managerial needs Financial
    "ECON205": ["ECON200"], # Macro needs Micro
    "FIN300": ["ACCT210", "STAT110"],
    "MKTG300": ["ECON200"],
    "MGMT310": ["MGMT300"],
}

# Core Courses: Mandatory for the degree.
# These will be prioritized in the optimization objective.
CORE_COURSES = {
    # MSBA Core (From Catalog)
    "BAN601", "BAN602", "BAN610", "BAN612", "BAN620", "BAN630", "BAN632",
    
    # BSBA Core (Sample)
    "ACCT210", "ACCT215", "ECON200", "ECON205", 
    "MGMT300", "MKTG300", "FIN300", "ITM300", "OMAN300"
}
